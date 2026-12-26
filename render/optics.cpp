// Drift / CPU studio renderer. All creative shading here, geometry in geometry.py.
// Embree supplies the triangle acceleration structure. Linear-light RGB internally.
#include <pybind11/pybind11.h>
#include <pybind11/numpy.h>
#include <pybind11/stl.h>
#include <embree4/rtcore.h>
#include <omp.h>
#include <vector>
#include <cstdio>
#include <algorithm>
#include <memory>
#include <cmath>
#include <cstring>
#include <cstdint>
namespace py=pybind11;
using namespace std;
using F=py::array_t<float, py::array::c_style|py::array::forcecast>;
using I=py::array_t<int, py::array::c_style|py::array::forcecast>;
constexpr float PI=3.14159265359f;
struct V {
 float x,y,z;
 V(float f=0):x(f),y(f),z(f){}
 V(float a,float b,float c):x(a),y(b),z(c){}
 V(const float*p):x(p[0]),y(p[1]),z(p[2]){}
 V operator+(V b)const{return {x+b.x,y+b.y,z+b.z};}
 V operator-(V b)const{return {x-b.x,y-b.y,z-b.z};}
 V operator-()const{return {-x,-y,-z};}
 V operator*(V b)const{return {x*b.x,y*b.y,z*b.z};}
 V operator*(float b)const{return {x*b,y*b,z*b};}
 V operator/(float b)const{return *this*(1.f/b);}
 V &operator+=(V b){x+=b.x;y+=b.y;z+=b.z;return *this;}
 V &operator*=(float b){x*=b;y*=b;z*=b;return *this;}
};
inline V operator*(float a,V b){return b*a;}
inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
inline float sqr(float x){return x*x;}
inline float sat(float x){return std::min(1.f,std::max(x,0.f));}
inline float smooth(float a,float b,float x){float t=sat((x-a)/(b-a));return t*t*(3-2*t);}
inline float len(V a){return sqrtf(dot(a,a));}
inline V norm(V a){return a/sqrtf(dot(a,a)+1.e-19f);}
inline V cross(V a,V b){return V(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
inline float fract(float x){return x-floorf(x);}
inline unsigned hash32(unsigned x) {
 x^=x>>16;x*=0x7feb352du;x^=x>>15;x*=0x846ca68bu;x^=x>>16;return x;
}
inline float noise(unsigned x){return float(hash32(x))*(1.f/4294967296.f);}
inline float pow5(float x){return sqr(sqr(x))*x;}
inline V mix(V a,V b,float f){return a*(1-f)+b*f;}
inline float mix(float a,float b,float f){return a+(b-a)*f;}
inline V pos(V a){return V(max(0.f,a.x),max(0.f,a.y),max(0.f,a.z));}
struct Mat {V color;float metal,rough,emit,mode,amount,tex;};
struct Vert{V p,n;float u,v;};
struct Face{int a,b,c;};
struct Part{
 V c0,c1,c2,orig; // An orthogonal similarity transform.
 int set=0;
 void setmat(const float* tm){c0=V(tm[0],tm[4],tm[8]);c1=V(tm[1],tm[5],tm[9]);c2=V(tm[2],tm[6],tm[10]);orig=V(tm[3],tm[7],tm[11]);}
 V vec(V v)const{return c0*v.x+c1*v.y+c2*v.z;}
 V inv(V v)const{return V(dot(c0,v),dot(c1,v),dot(c2,v))/dot(c0,c0);}
};
struct LightScene{
 V cam,r,u,f,bgTop,bgBottom;
 float width,focus,time,power,light,shadow;
 int look,detail;float param[12]={0};
};
struct Geo{
 vector<Vert> v;vector<Face> f;vector<Mat> mat;vector<int> imat;
 vector<float> ao;RTCScene scene;
 ~Geo(){if(scene)rtcReleaseScene(scene);}
};
struct Texture{
 int w,h;vector<V> img;
 V sample(float x,float y)const{
  x=sat(x)*(w-1);y=sat(y)*(h-1);
  int i=std::min(w-2,(int)x),j=std::min(h-2,(int)y);float u=x-i,v=y-j;
  return mix(mix(img[j*w+i],img[j*w+i+1],u),mix(img[(j+1)*w+i],img[(j+1)*w+i+1],u),v);
 }
};
struct Studio{
 RTCDevice dev;
 RTCScene world=nullptr;
 vector<Part> objects;
 vector<unique_ptr<Geo>> models;
 vector<Texture> textures;
 int threads;
 Studio(int nth):threads(nth){omp_set_num_threads(nth);dev=rtcNewDevice(("threads="+std::to_string(nth)).c_str());}
 ~Studio(){if(world)rtcReleaseScene(world); models.clear();rtcReleaseDevice(dev);}
 void texture(int key,F pixels){
  if((int)textures.size()<=key)textures.resize(key+1);
  auto& tx=textures[key];tx.w=pixels.shape(1);tx.h=pixels.shape(0);
  tx.img.resize(tx.w*tx.h);memcpy(tx.img.data(),pixels.data(),tx.img.size()*sizeof(V));
 }
 int add(F vertices,I triangles,I mi,F materials){
  int id=models.size();models.emplace_back(make_unique<Geo>());Geo& g=*models.back();
  g.v.resize(vertices.shape(0));g.f.resize(triangles.shape(0));g.ao.resize(g.v.size(),1.f);
  g.mat.resize(materials.shape(0));g.imat.resize(g.f.size());
  if(vertices.shape(1)!=8||triangles.shape(1)!=3||mi.size()!=int(g.f.size())||materials.shape(1)!=9)throw runtime_error("Inconsistent vertex and material arrays");
  memcpy(g.v.data(),vertices.data(),g.v.size()*sizeof(Vert));memcpy(g.f.data(),triangles.data(),g.f.size()*sizeof(Face));memcpy(g.mat.data(),materials.data(),g.mat.size()*sizeof(Mat));memcpy(g.imat.data(),mi.data(),g.imat.size()*sizeof(int));
  g.scene=rtcNewScene(dev);rtcSetSceneBuildQuality(g.scene,RTC_BUILD_QUALITY_HIGH);
  auto geom=rtcNewGeometry(dev,RTC_GEOMETRY_TYPE_TRIANGLE);
  rtcSetSharedGeometryBuffer(geom,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT3,g.v.data(),0,sizeof(Vert),g.v.size());
  rtcSetSharedGeometryBuffer(geom,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT3,g.f.data(),0,sizeof(Face),g.f.size());
  rtcCommitGeometry(geom);rtcAttachGeometry(g.scene,geom);rtcReleaseGeometry(geom);rtcCommitScene(g.scene);
  return id;
 }
 void ao_in(int id,F a){
  auto&g=*models.at(id);if(size_t(a.size())!=g.ao.size())throw runtime_error("Invalid light cache. Rebuild with --bake.");
  std::copy(a.data(),a.data()+a.size(),g.ao.begin());
 }
 F bake(int id,int rays,float radius){
  auto& g=*models.at(id);int count=g.v.size();
  const float eps=radius*.00021f;
  #pragma omp parallel for schedule(dynamic,256)
  for(int j=0;j<count;j++){
   const V n=g.v[j].n;if(dot(n,n)<.8f)continue;
   V p=g.v[j].p+n*eps;
   V x=norm(cross(n,abs(n.z)<.97f?V(0,0,1):V(1,0,0))),y=cross(n,x);
   float angle=noise(j*711)*6.2831853f;
   float sa=sinf(angle),ca=cosf(angle),sum=0;
   for(int k=0;k<rays;k++){
    float u=(k+.5f)/rays;
    V d=(x*ca+y*sa)*sqrtf(u)+n*sqrtf(1-u);
    float c=ca*(-.73736888f)-sa*.67549029f;sa=ca*.67549029f+sa*(-.73736888f);ca=c;
    RTCRayHit ray{};ray.ray={p.x,p.y,p.z,eps*.5f,d.x,d.y,d.z,0.f,radius,~0u,0u,0u};ray.hit.geomID=RTC_INVALID_GEOMETRY_ID;
    rtcIntersect1(g.scene,&ray);
    if(ray.hit.geomID!=RTC_INVALID_GEOMETRY_ID)sum+=sqr(1.f-ray.ray.tfar/radius);
   }
   g.ao[j]=1.f-sum/rays;
  }
  F result(count);std::copy(g.ao.begin(),g.ao.end(),result.mutable_data());return result;
 }
 void arrange(I ids,F xforms){
  if(world)rtcReleaseScene(world);
  world=rtcNewScene(dev);objects.resize(ids.size());
  for(int j=0;j<int(ids.size());j++){
   auto& ob=objects[j];ob.set=ids.data()[j];ob.setmat(xforms.data()+16*j);
   auto inst=rtcNewGeometry(dev,RTC_GEOMETRY_TYPE_INSTANCE);
   rtcSetGeometryInstancedScene(inst,models.at(ob.set)->scene);
   rtcSetGeometryTransform(inst,0,RTC_FORMAT_FLOAT3X4_ROW_MAJOR,xforms.data()+16*j);
   rtcCommitGeometry(inst);rtcAttachGeometryByID(world,inst,j);rtcReleaseGeometry(inst);
  }
  rtcCommitScene(world);
 }
 // A continuously graded infinity wall and a contact plane.
 V background(const LightScene& s,V raydir,float xx,float yy)const{
  float radial=sqr(xx-.25f)+.67f*sqr(yy-.30f);
  V back=mix(s.bgTop,s.bgBottom,smooth(-.25f,1.2f,yy));
  if(s.look==1){ // pearl sweep
   back*=1.075f-.16f*radial+.09f*(1-xx);
   if(raydir.z<-.0001f&&s.shadow>0){
    V p=s.cam+raydir*(-s.cam.z/raydir.z);
    float d=sqr((p.x-42)/247)+sqr((p.y-12)/205);
    float e=sqr((p.x-5)/153)+sqr((p.y-4)/124);
    float k=sqr(sqr((p.x-2)/122))+sqr(sqr((p.y-1)/98));
    float grad=(.33f*expf(-.80f*d)+.34f*expf(-1.47f*e)+.43f*expf(-.60f*k))*s.shadow;
    back=back*V(1-grad,1-grad*.957f,1-grad*.915f);
   }
  }else if(s.look==2){
   back*=.34f+1.35f*expf(-sqr((xx-.42f)*1.58f)-sqr((yy-.46f)*1.63f));
  }else if(s.look==3){
   back*=.52f+1.42f*expf(-sqr((xx-.33f)*1.50f)-sqr((yy-.45f)*1.38f));
  }else if(s.look==4){
   back*=.6f+1.1f*expf(-sqr((xx-.55f)*1.75f)-sqr((yy-.55f)*1.64f));
  }else if(s.look==5){
   back*=.72f+.48f*expf(-sqr((xx-.35f)*1.48f)-sqr((yy-.32f)*1.48f));
  }
  return back;
 }
 static inline float polycard(float a,float b,float r,float x,float y){
  return smooth(a+r,a-r,fabsf(x))*smooth(b+r,b-r,fabsf(y));
 }
 inline V studio(V d,float rough,const LightScene& s)const{
  // Wide softboxes, strip lights and flags for metal.
  float p=s.light;
  V q={d.x*cosf(p)+d.y*sinf(p),d.y*cosf(p)-d.x*sinf(p),d.z};
  float r=.012f+.52f*rough;
  V env=mix(V(.22f,.26f,.30f),V(.34f,.42f,.47f),.5f+.5f*q.z);
  env*=.14f+.85f*smooth(-.1f,.38f,fabsf(q.z));
  env+=V(1,.95f,.87f)*(5.2f*polycard(.58f,.43f,r,q.x*.79f+q.z*.61f,q.y+.32f)*smooth(.12f,.28f,q.z-.35f*q.x));
  env+=V(.84f,.95f,1)*(4.8f*polycard(.23f,.85f,r,q.y-.20f,q.z-.16f)*smooth(.12f,.36f,q.x));
  env+=V(.8f,.94f,1)*(2.35f*polycard(.68f,.12f,r,q.x+.22f,q.z-.25f)*smooth(.08f,.24f,q.y));
  env+=V(1,.97f,.89f)*(1.7f*polycard(.105f,.77f,r,q.y+.42f,q.z+.035f)*smooth(-.12f,-.37f,q.x));
  env+=V(1,.66f,.39f)*(.98f*polycard(.23f,.4f,r,q.x-.40f,q.z+.18f)*smooth(.08f,.22f,q.y));
  env*=1-.59f*polycard(.11f,.42f,r,q.x+.065f,q.z-.04f)*smooth(-.14f,-.4f,q.y);
  return env;
 }
 inline V trace(const LightScene&s,V dir,float fx,float fy,float& depth,float rnd)const{
  V o=s.cam;
  RTCRayHit ray{};ray.ray={o.x,o.y,o.z,.001f,dir.x,dir.y,dir.z,0.f,1e9f,~0u,0u,0u};ray.hit.geomID=RTC_INVALID_GEOMETRY_ID;
  rtcIntersect1(world,&ray);
  if(ray.hit.geomID==RTC_INVALID_GEOMETRY_ID){depth=1e6f;return background(s,dir,fx,fy);}
  depth=ray.ray.tfar*dot(dir,s.f);
  const auto& ob=objects[ray.hit.instID[0]];const auto& g=*models[ob.set];
  const int fid=ray.hit.primID;
  const Face face=g.f[fid];const auto&a=g.v[face.a];const auto&b=g.v[face.b];const auto&c=g.v[face.c];
  float u=ray.hit.u,v=ray.hit.v,w=1-u-v;
  V p=o+dir*ray.ray.tfar,local=a.p*w+b.p*u+c.p*v;
  V n=norm(ob.vec(a.n*w+b.n*u+c.n*v));
  if(dot(n,dir)>0)n=-n;
  float nv=sat(-dot(n,dir)),fres=pow5(1-nv);
  float ao=g.ao[face.a]*w+g.ao[face.b]*u+g.ao[face.c]*v;
  const Mat& m=g.mat[g.imat[fid]];int mode=(int)m.mode;
  V base=m.color;
  V refl=dir+n*(2*nv);
  if(mode==6){ // true screen texture on the phone
   V col=textures[(int)m.tex].sample(w*a.u+u*b.u+v*c.u,w*a.v+u*b.v+v*c.v);
   return col*(1-.24f*fres)+studio(refl,.08f,s)*(.0035f+.14f*fres);
  }
  if(mode==1){
   base*=1.f+m.amount*(rnd-.5f);
   if(m.metal<.5f){
    ao=1.f; 
    float dz=local.z-169;
    float r=sqrtf(sqr(local.x*.82f)+sqr(dz));
    if(local.y<-89)ao*=1.f-.115f*(1.f-smooth(87,100,r));
    // Contact shadows immediately behind the status screen and sensors
    if(local.y<-110) {
     float dist=sqrtf(sqr(std::max(0.f,std::abs(local.x)-26.5f))+sqr(local.z-60.65f));
     ao*=1.f-.26f*expf(-sqr(max(0.f,dist-6.f)*.39f));
     float d=sqr(abs(local.x)-135.2f)+sqr(dz);
     ao*=1-.22f*expf(-.17f*d);
    }
   }
  }
  if(mode==2){
   float k=sinf(local.x*8.5f+local.y*4.75f)*sinf(local.y*8.65f);
   ao=.52f+.45f*smooth(52,175,abs(local.y));
   if(local.z<124.6f)ao*=1-.32f*smooth(30,46,abs(local.x));
   base*=1+.09f*k+.13f*(rnd-.5f);
  }
  if(mode==5){
   float g=.87f+.13f*sin(local.y*.032f+local.x*.035f);
   base=base*V(1,g*.19f+.81f,g*.32f+.68f)*(1+.034f*(rnd-.5f));
  }
  if(s.look==3||s.look==4||mode>=7){ // bio-optics
   V L=norm(V(-.52,-.70,.78));V R=norm(V(.67,.55,.35));
   float nl=dot(n,L),nr=dot(n,R),side=dot(n,norm(V(-.5,.69,-.47)));
   float spec=sat(dot(refl,L));float edge=sat(dot(refl,R));float back=sqr(sat(1-nv));
   V col=base*(V(1,.967,.95)*(.09f+.9f*sqr(sat((nl+.48f)*.68f)))+V(.36,.59,.86)*(.27f*sqr(sat(nr+.28f)))+V(.65,.4,.28)*(.31f*sat(side)));
   col*=.27f+ao*.73f;
   if(mode==7){ // erythrocytes
    col=base*(.066f+1.04f*sqr(sat((nl+.61f)*.62f))+.39f*sqr(sat(nr)))*(.4f+ao*.6f);
    float membrane=sinf(local.x*158.f+3.25f*sinf(local.z*32+local.y*84.f))*sinf(local.y*134.f-3.45f*sinf(local.z*37.f+local.x*42));
    float micro=sinf(local.z*324.f+local.x*196.f)*sinf(local.y*470.f-3.45f*sinf(local.z*37.f+local.x*42));
    col*=1.f+.052f*membrane+.045f*micro+.026f*(rnd-.5f);
    col+=V(.88,.065,.015)*back*(.17f+.85f*sat(nr))+V(1,.14,.035)*.95f*powf(edge,9);
    col+=V(1,.62,.47)*(.122f*powf(spec,18)+.25f*powf(spec,63))*(1.f+.26f*membrane+.24f*micro);
    col+=V(1,.16,.06)*(.19f*sat(side)*sat(.45f-nl));
    return mix(col,s.bgBottom*.75f,smooth(s.param[0],s.param[1],depth)*.94f);
   }
   if(mode==11){return base*(.85f+.13f*sat(nl))+m.emit*base;}
   if(mode==13){ // Transparent representation of the tag and receive stations
    float lum=.72f+.28f*sat(nl);
    return base*lum*(.38f+.68f*ao+m.emit*(.08f+s.param[2+(int)m.amount]))+V(1,.9,.74)*.41f*powf(spec,24)+base*back*.45f;
   }
   if(mode==12){ // stylized specular enamel / contrasting coil
    return base*(.16f+.78f*sat(nl)+m.emit+back*.35f)+V(1,.92,.84)*.52f*powf(spec,23)+base*powf(edge,25);
   }
   float shine=powf(spec,7.f+64.f*(1-m.rough));
   float ridge=powf(edge,8.f+17.f*(1-m.rough));
   V reflect=mix(V(.93f,1.f,1.f),base,m.metal);
   col+=reflect*(.63f*shine+.14f*powf(spec,6.f)+.11f*ridge)*(.35f+.65f*ao);
   col+=mix(base,V(.67f,.94f,1),.32f)*(.18f+.61f*sqr(sat(nr)))*back*(.29f+.71f*ao);
   col+=base*(m.emit+.8f*ridge*sat(nr)+.52f*back*sat(side));
   if(mode==8||mode==9||mode==10){
    float t=sat(-.72f*local.x+.80f*local.z+.26f);
    col*=.67f+.52f*t;
    col+=mix(V(.08,.23,.25),base,.8f)*sqr(sat(.28f+local.z*.85f+local.y*.66f))*.8f;
   }
   if(s.param[1]>s.param[0])col=mix(col,s.bgBottom*1.28f,smooth(s.param[0],s.param[1],depth)*.90f);
   return col;
  }
  V light=norm(V(-.64f,-.89f,.81f));V rim=norm(V(.42f,.65f,.48f));
  float nl=dot(n,light),nr=dot(n,rim);
  float hemis=sat(.5f+.5f*n.z);
  float side=sat(dot(n,norm(V(.89f,-.19f,.37f))));
  float diffuse=sqr(sat((nl+.25f)*.80f));
  V amb=V(.055,.075,.091)+V(.115,.137,.15)*hemis;
  V lit=V(1.f,.972f,.903f)*(1.08f*diffuse)+V(.63f,.80f,.95f)*(.18f*side)+V(.84f,.9f,1.f)*(.96f*sqr(sat(nr)));
  // Broad flags and asymmetrical sweep across the matte case.
  if(s.look==1&&mode!=5){
   float screen=0.75f+.32f*smooth(152,-160,p.x+.43f*p.z-62);
   float pad=1-.24f*smooth(170.f,0.f,p.z);
   float streak=1-.12f*expf(-sqr((local.y-52.f+.34f*local.z)/62.f));
   lit*=screen*streak*pad;
   amb*=.7f+pad*.3f;
   if(mode==1&&m.metal<.5f){
    float rim=smooth(46,123,local.y);
    lit+=V(.75,.84,.91)*(.28f*rim);
   }
  }
  V env=studio(refl,m.rough,s);
  V color=base*(amb+lit)*((1-m.metal)*(.15f+.85f*ao)*(.33f+.67f*ao));
  float f0=(mode==3)?.051f:(mode==5?.018f:.034f);
  float r=m.rough;
  V f=mix(V(f0),base,m.metal);
  f=f+(V(1)-f)*fres*(1-.6f*r);
  color+=f*mix(env,amb+lit,sat(r*r*1.23f))*(.28f+.72f*ao);
  if(mode==5)color+=base*(.16f*(1.f-nv)+.24f*sqr(sat(dot(n,norm(V(.74f,.11f,-.42f))))));
  if(mode==1&&m.metal<.5f&&local.y<-95){
   float dz=local.z-169;
   float ring=sqrtf(sqr(.814f*local.x)+sqr(dz));
   color+=V(.1f,.56f,.56f)*(.09f*expf(-sqr((ring-84)*.105f)));
   color*=1.f-.11f*expf(-sqr((ring-96)*.045f))*(1-smooth(90,155,local.z));
  }
  if(mode==2)color+=V(.2f,.23f,.25f)*fres*.21f;
  color+=base*m.emit*(mode==4?(1.f+.09f*sinf(s.time*4)):1);
  if(mode==5) {
   // Soft contact with the entry and exit pupil
   float s1=smooth(20,173,abs(p.y));
   float inner=1-s1;
   float floor=smooth(123,160,p.z);
   color= color*V(.945,1,.98)*(0.29f+0.71f*s1)*(.46f+.54f*floor);
   color+=V(.13,.315,.30)*(.22f*expf(-sqr((p.y+98.f)/18.5f))*sqr(1-nv)+.08f*inner);
   color+=base*.055f*sqr(sat(dot(n,norm(V(.34f,-.24f,1)))));
  }
  if(s.look==1&&mode!=5){
   float dy=.36f*local.x+local.y;
   if(local.z<128.5f&&local.z>104.3f&&abs(local.x)<58.f&&abs(local.y)<202.f){
    color*=.28f+.72f*smooth(34,143,abs(local.y));
    if(s.param[3]>.5f) {
       float l=smooth(10,51,abs(local.x));
       color*=1.f-(.90f-.44f*l)*smooth(s.param[4]+306,s.param[4]+231,local.y);
    }
   }
   // Direct light from the bezel spills into the lining.
   if(local.y>-103&&local.y<101&&abs(local.x)<94&&abs(local.z-169)<80)
    color+=V(.04,.22,.20)*(.14f*expf(-sqr((local.y+94)*.073f))+.068f*expf(-sqr((local.y-96)*.091f)))*ao;
  }
  if(s.look==1&&p.z<38)color*=.32f+.68f*smooth(-3,36,p.z);
  if(s.look==2){
   if(mode==5){
    float edge=sqr(1-nv);
    float grid=powf(sat(cosf(1.047f*local.y)),35.f)*.19f+powf(sat(cosf(1.047f*local.x)),35.f)*.14f;
    color=V(.055,.26,.31)*(.18f+.47f*edge+.3f*grid)+V(.21,.87,.83)*(.05f*grid+.52f*pow5(1-nv));
   }else color=color*V(.39f,.69f,.84f)+V(.07,.21,.22)*sqr(1-nv);
  }
  return color*s.power;
 }
 static inline float encode(float x){
  x=max(x,0.f);
  if(x>.72f)x=.72f+.28f*(1.f-expf(-3.57f*(x-.72f)));
  return (x<.0031308f?x*12.92f:1.055f*powf(x,.41666667f)-.055f);
 }
 py::tuple frame(int W,int H,F info,int samples){
  const float* x=info.data();LightScene s;
  s.cam=V(x);V at(x+3),up(x+6);
  s.f=norm(at-s.cam);s.r=norm(cross(s.f,up));s.u=cross(s.r,s.f);
  s.width=x[9]/len(at-s.cam);s.focus=x[10];s.time=x[11];s.power=x[12];s.light=x[13];s.shadow=x[14];s.look=(int)x[15];s.bgTop=V(x+16);s.bgBottom=V(x+19);memcpy(s.param,x+22,sizeof(s.param));
  py::array_t<unsigned char> im({H,W,3});F depth({H,W});
  auto*out=im.mutable_data();float* dep=depth.mutable_data();
  const float iw=1.f/W,ih=1.f/H;
  #pragma omp parallel for schedule(dynamic,6)
  for(int y=0;y<H;y++){
   for(int x=0;x<W;x++){
    V color;float depth=1e6f;
    int j=y*W+x;
    const float rnd=noise(j*12891u),fy=(y+.5f)*ih,fx=(x+.5f)*iw;
    for(int k=0;k<samples;k++){
     float dx=samples==1?.5f:(samples==2?(k==0?.25f:.75f):(k+.5f)/samples);
     float dy=samples==1?.5f:(samples==2?((k==0)^((x+y)&1)?.33f:.67f):fract((k*3+.5f)/samples));
     if(samples==3)dy=fract((k*2+.5f)/samples);
     if(samples==9)dy=fract((k*5+.5f)/samples);
     V d=norm(s.f+(s.r*((x+dx)-.5f*W)+s.u*(.5f*H-y-dy))*(iw*s.width));
     float dist;V sample=trace(s,d,fx,fy,dist,rnd);
     depth=min(depth,dist);
     color+=sample;
    }
    color*=1.f/samples;
    float noiseAdd=(rnd-.5f)*1.52f;
    out[3*j+0]=int(max(0.f,min(255.f,encode(color.x)*255.f+.5f+noiseAdd)));
    out[3*j+1]=int(max(0.f,min(255.f,encode(color.y)*255.f+.5f+noiseAdd)));
    out[3*j+2]=int(max(0.f,min(255.f,encode(color.z)*255.f+.5f+noiseAdd)));
    dep[j]=depth;
   }
  }
  return py::make_tuple(im,depth);
 }
};
PYBIND11_MODULE(optics,m){
 py::class_<Studio>(m,"Studio").def(py::init<int>()).def("add",&Studio::add).def("ao_in",&Studio::ao_in).def("bake",&Studio::bake).def("arrange",&Studio::arrange).def("texture",&Studio::texture).def("frame",&Studio::frame);
}

