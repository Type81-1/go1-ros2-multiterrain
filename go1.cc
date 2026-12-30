#include <gazebo/physics/physics.hh>
#include <gazebo/common/Events.hh>
#include <gazebo/common/Plugin.hh>
#include <fstream>
namespace gazebo {
class Go1 : public ModelPlugin {
  physics::ModelPtr m;
  physics::JointPtr j[12];
  event::ConnectionPtr loop;
  std::ofstream log;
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
    log<<"t,x,y,z,roll,pitch,yaw"<<std::endl;
    loop=event::Events::ConnectWorldUpdateBegin([this](const common::UpdateInfo&){step();});
  }
  void step(){
    double now=m->GetWorld()->SimTime().Double();
    if(now<start || now-start<next-.06){ start=now; next=0; }
    double t=now-start;
    auto pose=m->WorldPose(); auto pos=pose.Pos(), rot=pose.Rot().Euler();
    double turn=std::clamp(steer*(rot.Z()+1.5*pos.Y()),-.012,.012);
    double gain=std::clamp(std::min(t-2.,2.+duration-t)*2.,0.,1.);
    for(int i=0;i<4;i++){
      double a=(t-2)*2*freq*M_PI+((i==0||i==3)?0:M_PI);
      double x=-(stride+(i%2?turn:-turn))*cos(a)*gain, h=.426*cos(.8)-lift*pow(std::max(0.,sin(a)),2)*gain;
      double b=acos(hypot(x,h)/.426);
      double q[]={0.,b-atan2(x,h),-2*b};
      for(int n=0;n<3;n++){
        auto p=j[i*3+n];
        double u=kp*(q[n]-p->Position(0))-kd*p->GetVelocity(0);
        double limit=n==2?35.55:23.7;
        p->SetForce(0,std::clamp(u,-limit,limit));
      }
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
