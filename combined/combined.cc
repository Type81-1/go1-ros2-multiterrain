#include <gazebo/physics/physics.hh>
#include <gazebo/common/Events.hh>
#include <gazebo/common/Plugin.hh>
#include <fstream>
namespace gazebo {
class Go1 : public ModelPlugin {
  physics::ModelPtr m;
  physics::JointPtr j[12];
  event::ConnectionPtr loop;
  std::ofstream log,feet;
  double tick=0;
  bool stopped=false;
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
    start=m->GetWorld()->SimTime().Double();
    log.open("pose.csv");
    feet.open("feet.csv");
    feet<<"t,FRx,FRy,FRz,FLx,FLy,FLz,RRx,RRy,RRz,RLx,RLy,RLz\n";
    log<<"t,x,y,z,roll,pitch,yaw"<<std::endl;
    loop=event::Events::ConnectWorldUpdateBegin([this](const common::UpdateInfo&){step();});
  }
  void step(){
    double now=m->GetWorld()->SimTime().Double();
    if(now<start || now-start<next-.06){ start=now; next=0; }
    double t=now-start;
    auto pose=m->WorldPose(); auto pos=pose.Pos(), rot=pose.Rot().Euler();
    double turn=std::clamp(steer*(rot.Z()+1.5*pos.Y()),-.012,.012);
    // Blend from ramp to stair gait on the landing, integrating frequency
    // so the leg phase remains continuous throughout the transition.
    static const double goal=param("GOAL",3.45), change=param("CHANGE",8.45);
    double r=std::clamp((t-change)/.5,0.,1.);
    double duty=.61+.01*r, bias=.29+(param("BIAS",.17)-.29)*r;
    double cycles=3*std::max(0.,t-2)+(freq-3)*(.25*r*r+std::max(0.,t-change-.5));
    double height=.026+(lift-.026)*r;
    double stepLength=.036+(stride-.036)*r;
    // Project the foot targets downhill to keep the mass over the support pair.
    double offset=bias*std::clamp(rot.Y(),-.19,.03);
    double gain=std::clamp(std::min((t-2.)*2.,(goal-pos.X())*10.),0.,1.);
    if(pos.X()>goal-.045 || t>2+duration) stopped=true;
    if(stopped) gain=0;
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
