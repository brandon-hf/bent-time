#include <deque>
struct EQ{
 F hp,lp,cut,boost;
 double c,b;
 EQ(double lo,double hi,double f1,double g1,double f2,double g2):
  hp(lo,.71,-1),lp(hi,.74,1),cut(f1,.95),boost(f2,.76),c(pow(10,g1/20)-1),b(pow(10,g2/20)-1){}
 double operator()(double x){
  x=lp(hp(x));x+=cut(x)*c;return x+boost(x)*b;
 }
};
struct Line{
 vector<double> data=vector<double>(131072);
 int at=0;
 void write(double x){data[(at++)&131071]=x;}
 double read(double n){
  int i=int(n);double a=data[(at-i)&131071];return a+(n-i)*(data[(at-i-1)&131071]-a);
 }
};
struct Space{
 array<Line,8> tap; Line pre[2],dub[2];
 double memory[8]={},phase[8]={},speed[8]={},feed[8]={};
 int times[8]={1493,1853,2081,2311,2707,3011,3253,3571};
 F lo[2]={F(235,.72,-1),F(235,.72,-1)},hi[2]={F(7260,.78,1),F(7260,.78,1)};
 F echo[2]={F(3400,.71,1),F(3050,.71,1)};
 F thin[2]={F(380,.6,-1),F(405,.67,-1)};
 Space(){for(int i=0;i<8;i++){speed[i]=tau*(.29+.068*i)/S;phase[i]=i*5.73;feed[i]=pow(.001,times[i]/(2.32*S));}}
 Stereo step(Stereo x,Stereo echoIn){
  double a=thin[0](echo[0](dub[0].read(16875))),b=thin[1](echo[1](dub[1].read(11250)));
  dub[0].write(echoIn.l+.34*b);dub[1].write(echoIn.r+.31*a);
  pre[0].write(lo[0](hi[0](x.l+.24*a)));pre[1].write(lo[1](hi[1](x.r+.24*b)));
  double L=pre[0].read(1204),R=pre[1].read(1344);
  double z[8],sum=0;
  for(int j=0;j<8;j++){
   double wet=tap[j].read(times[j]+11*sin(phase[j]));phase[j]+=speed[j];
   memory[j]+=.56*(wet-memory[j]);z[j]=memory[j];sum+=z[j];
  }
  for(int j=0;j<8;j++){
   double inj=(j%2?R:L)*((j==0||j==3||j==6||j==7)?.47:-.47);
   tap[j].write(inj+feed[j]*(z[j]-.25*sum));
  }
  double l=.36*(z[0]-z[2]+z[5]+z[7])+pre[1].read(797)*.31+pre[0].read(1601)*.24-pre[1].read(2341)*.17;
  double r=.36*(z[1]-z[3]+z[4]+z[6])+pre[0].read(563)*.31+pre[1].read(1829)*.24-pre[0].read(2619)*.17;
  return {float(l+a),float(r+b)};
 }
};
using Bus=vector<Stereo>;
void store(string name,Bus& a){ofstream out(name+".raw",ios::binary);out.write((char*)a.data(),a.size()*sizeof(Stereo));}
