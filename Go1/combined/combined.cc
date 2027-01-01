#include <gazebo/physics/physics.hh>
#include <gazebo/common/Events.hh>
#include <gazebo/common/Plugin.hh>
#include <fstream>
#include <iomanip>
#include <algorithm>
#include <cstdlib>
namespace gazebo {
class Go1 : public ModelPlugin {
  physics::ModelPtr m;
  physics::JointPtr j[12];
  event::ConnectionPtr loop;
  std::ofstream log,feet;
  double tick=0;
  enum class State { Stand, Flat, Stairs, Landing, Ramp, Finish, Stop, Timeout };
  State state=State::Stand;
  std::ofstream transitions;
  double cycles=0, lastT=0, blend=0;
  const double standSec=param("STAND_SEC",2), stairsX=param("STAIRS_X",.08),
    landingX=param("LANDING_X",1.45), rampX=param("RAMP_X",1.70),
    finishX=param("FINISH_X",3.08), stopX=param("STOP_X",3.405);

  void enter(State target, double t, double x){
    static const char* names[]={"STAND","FLAT","STAIRS","LANDING","RAMP","FINISH","STOP","TIMEOUT"};
    state=target;
    transitions<<std::setprecision(10)<<t<<","<<x<<","<<names[static_cast<int>(state)]<<std::endl;
    gzmsg<<"[Go1] "<<names[static_cast<int>(state)]<<" t="<<t<<" x="<<x<<std::endl;
  }

  void updateState(double t,double x){
    if(state==State::Stop || state==State::Timeout) return;
    if(t>standSec+duration){enter(State::Timeout,t,x);return;}
    // Latch each crossing so body sway cannot reverse the gait.
    switch(state){
      case State::Stand:   if(t>=standSec) enter(State::Flat,t,x); break;
      case State::Flat:    if(x>=stairsX) enter(State::Stairs,t,x); break;
      case State::Stairs:  if(x>=landingX) enter(State::Landing,t,x); break;
      case State::Landing: if(x>=rampX) enter(State::Ramp,t,x); break;
      case State::Ramp:    if(x>=finishX) enter(State::Finish,t,x); break;
      case State::Finish:  if(x>=stopX) enter(State::Stop,t,x); break;
      default: break;
    }
  }
  double start, next=0;
  static double param(const char* key,double def){
    const char* v=getenv(key); return v?atof(v):def;
  }
  const double freq=param("HZ",2.8), lift=param("LIFT",.014), stride=param("STRIDE",.028),
    kp=param("KP",260), kd=param("KD",5), steer=param("STEER",.07), duration=param("WALK",6);
 public:
  void Load(physics::ModelPtr model, sdf::ElementPtr) override {
    m=model;
    int k=0;
    for(std::string leg:{"FR","FL","RR","RL"})
      for(std::string part:{"hip","thigh","calf"}) {
        auto joint=m->GetJoint(leg+"_"+part+"_joint");
        if(!joint) {gzerr<<"Missing joint "<<leg<<part; return;}
        j[k++]=joint;
        joint->SetPosition(0,part=="hip"?0:part=="thigh"?.8:-1.6);
      }
    resetRun();
    loop=event::Events::ConnectWorldUpdateBegin([this](const common::UpdateInfo&){step();});
  }
  void resetRun(){
    start=m->GetWorld()->SimTime().Double();
    next=tick=lastT=cycles=blend=0;
    for(auto f:{&log,&feet,&transitions}) if(f->is_open()) f->close();
    transitions.open("states.csv");
    transitions<<"t,x,state"<<std::endl;
    enter(State::Stand,0,m->WorldPose().Pos().X());
    log.open("pose.csv");
    feet.open("feet.csv");
    feet<<"t,FRx,FRy,FRz,FLx,FLy,FLz,RRx,RRy,RRz,RLx,RLy,RLz\n";
    log<<"t,x,y,z,roll,pitch,yaw"<<std::endl;
  }
  void step(){
    double now=m->GetWorld()->SimTime().Double();
    if(now-start<lastT-1e-6) resetRun();
    double t=now-start;
    auto pose=m->WorldPose(); auto pos=pose.Pos(), rot=pose.Rot().Euler();
    double turn=std::clamp(steer*(rot.Z()+1.5*pos.Y()),-.012,.012);
    updateState(t,pos.X());
    // Blend over distance, integrating instantaneous frequency for continuous phase.
    if(state==State::Landing)
      blend=std::max(blend,std::clamp((pos.X()-landingX)/(rampX-landingX),0.,1.));
    if(state==State::Ramp || state==State::Finish) blend=1;
    double duty=.62-.01*blend, bias=.29+(param("BIAS",.17)-.29)*(1-blend);
    double dt=std::max(0.,t-std::max(lastT,standSec));
    if(blend==0) cycles=freq*std::max(0.,t-standSec);
    else cycles+=(freq+(3-freq)*blend)*dt;
    lastT=t;
    double height=lift+(.026-lift)*blend;
    double stepLength=stride+(.036-stride)*blend;
    // Project the foot targets downhill to keep the mass over the support pair.
    double offset=bias*std::clamp(rot.Y(),-.19,.03);
    double gain=std::clamp((t-standSec)*2.,0.,1.);
    if(state==State::Finish) gain=std::clamp((stopX+.045-pos.X())*10.,0.,1.);
    if(state==State::Stand || state==State::Stop || state==State::Timeout) gain=0;
    for(int i=0;i<4;i++){
      double phase=fmod(cycles+((i==0||i==3)?0:.5),1.);
      double u=std::max(0.,(phase-duty)/(1-duty));
      // Linear stance and smooth swing with matching endpoint velocities.
      double path=1-2*phase/duty+(2/duty)*(u-sin(2*M_PI*u)/(2*M_PI));
      double x=offset+(stepLength+(i%2?turn:-turn))*path*gain;
      double h=.426*cos(.8)-height*pow(sin(M_PI*u),2)*gain;
      double b=acos(hypot(x,h)/.426);
      double q[]={0.,b-atan2(x,h),-2*b};
      for(int n=0;n<3;n++){
        auto p=j[i*3+n];
        double u=kp*(q[n]-p->Position(0))-kd*p->GetVelocity(0);
        double limit=n==2?35.55:23.7;
        p->SetForce(0,std::clamp(u,-limit,limit));
      }
    }
    if(t>=tick){
      tick+=.01;
      feet<<t;
      for(int i=0;i<4;i++){
        auto calf=j[3*i+2]->GetChild()->WorldPose();
        auto foot=calf.Pos()+calf.Rot().RotateVector(ignition::math::Vector3d(0,0,-.213));
        feet<<","<<foot.X()<<","<<foot.Y()<<","<<foot.Z()-.020;
      }
      feet<<std::endl;
    }
    if(t>=next){
      next+=.05;
      auto pose=m->WorldPose(); auto p=pose.Pos(), r=pose.Rot().Euler();
      log<<t<<","<<p.X()<<","<<p.Y()<<","<<p.Z()<<","<<r.X()<<","<<r.Y()<<","<<r.Z()<<std::endl;
    }
  }
};
GZ_REGISTER_MODEL_PLUGIN(Go1)
}
