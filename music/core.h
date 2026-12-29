// Offline voice renderer. One double precision voice at a time, stereo float buses.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <vector>
#include <array>
#include <string>
#include <iostream>
using namespace std;
constexpr double S=48000, tau=6.283185307179586;
double hz(double n){return 440*exp2((n-69)/12);}
double sq(double a){return a*a;}
double sat(double x){return x/sqrt(1+x*x);}
double lim(double x){return clamp(x,0.,1.);}
double ease(double x){x=lim(x);return x*x*(3-2*x);}
struct RNG{
 uint32_t r=1123854;
 double operator()(){r^=r<<13;r^=r>>17;r^=r<<5;return (int32_t)r/2147483648.;}
};
struct F{
 double b0,b1,b2,a1,a2,z=0,y=0;
 F(double hz=1000,double Q=1,int kind=0,double sr=S){
  double w=tau*hz/sr, c=cos(w), a=sin(w)/(2*Q), d=1/(1+a);
  a1=-2*c*d; a2=(1-a)*d;
  if(!kind){b0=a*d;b1=0;b2=-b0;}
  else{b0=(1-kind*c)*d*.5;b1=2*kind*b0;b2=b0;}
 }
 double operator()(double x){
  double out=b0*x+z;z=b1*x-a1*out+y;y=b2*x-a2*out;return out;
 }
};
struct Event{int k; double t,d; int n; double v; int style;double bend,pan,r,src;};
struct Stereo{float l=0,r=0;};
using Wave=vector<double>;
void kit(Event e,Wave& x,RNG& rand){
 auto [k,start,d,n,v,style,bend,pan,r,src]=e;
 double tune=1+.036*(r-.5);
 F slap(3200,1.1),wire(6100,.96),crack(1350,.85),thud(815,1.1),hip(5750,.65,-1);
 double ph=0;
 for(int j=0;j<(int)x.size();++j){
  double t=j/S,w=rand(),s=0;
  if(k==0){
   // Tension falls as the membrane returns to rest.
   ph+=tau*tune*(49+49*exp(-t/.039)+103*exp(-t/.007)+170*exp(-t/.0013))/S;
   double skin=sin(ph)*exp(-t/.165)+.22*sin(1.57*ph)*exp(-t/.042)+.18*sin(2.05*ph)*exp(-t/.025);
   double beater=(slap(w)*.64+thud(w)*1.05)*exp(-t/.006);
   s=tanh(1.75*skin+beater)*ease(t/.00065)*exp(-t/.38);
  }else if(k==1){
   bool rim=n==37,tom=n<46&&n>40;
   double f=(rim?382:tom?(n==45?136:94):194)*tune;
   ph+=tau*f*(1+.27*exp(-t/.019)+.61*exp(-t/.002))/S;
   double modes=.72*sin(ph)*exp(-t/(tom?.157:.064))+.34*sin(1.598*ph+.1)*exp(-t/.042)
     +.28*sin(2.13*ph)*exp(-t/.051)+.19*sin(3.31*ph)*exp(-t/.033)+.15*sin(4.15*ph)*exp(-t/.016);
   double nw=.82*slap(w)+1.32*wire(w)+.92*crack(w)+.24*hip(w);
   double snares=(1-exp(-t/.0017))*nw*(.92*exp(-t/.031)+.59*exp(-t/(.063+.024*r)));
   double flam=0;
   for(double delay:{.006,.014,.021,.029}){
    double a=t-delay*(.93+.17*r);if(a>0)flam+=.63*exp(-a/.0065);
   }
   double stick=crack(rand())*exp(-t/.012)+.47*slap(rand())*exp(-t/.005);
   if(rim)s=modes*exp(-t/.029)+stick+.27*snares;
   else if(tom)s=modes+.39*stick+.07*snares;
   else s=modes*1.21+(snares*(.44+.29*v)+.6*stick+flam*nw*.34)*(.65+.43*v);
   s=sat(s*1.31)*ease(t/.00048);
  }else if(k==3 && n==75){
   ph+=tau*(754+145*r+1917*exp(-t/.005))/S;
   s=ease(t/.00036)*(.55*sin(ph)*exp(-t/.014)+.25*sin(1.71*ph)*exp(-t/.016)+1.5*slap(w)*exp(-t/.008)+.34*thud(w)*exp(-t/.032));
  }else{
   bool crash=n==49,ride=n==51,open=n==46,sh=n==82;
   double a=style==2?max(0.,d-t):t;
   double decay=crash?.66:ride?.27:open?.119:sh?.023:.023+.026*r;
   double grain=hip(w)*.74+.4*wire(w)+.14*slap(w);
   if(sh)grain*=.4+.6*abs(rand());
   s=grain*ease(a/(sh?.017:style==2?.07:.0013))*(exp(-a/decay)+.63*exp(-a/.008));
   if(style==2)s*=ease((d-a)/.3)*(t<d);
  }
  x[j]=s;
 }
 if(k==2 && style!=2){
  // Dispersive metallic modes. Adjacent cymbal strikes vary their relative phases.
  bool big=n==49 || n==51;
  for(int l=0;l<(big?68:23);l++){
   double freq=(n==51?1490:n==49?2120:4120)*pow(big?7.1:3.8,(l+.44*rand())/(big?68.:23.));
   double D=(n==49?.75:n==51?.39:n==46?.17:.05)*(1+.48*rand())*pow(6300/freq,.41);
   double amp=(big?.047:.065)*(1+.65*rand());
   double a=exp(-1/(D*S)),b=2*a*cos(tau*freq/S);
   double y=amp*rand(),z=0;
   for(int j=0;j<min(int(x.size()),int(6*D*S));j++){
    double p=b*y-a*a*z;z=y;y=p;x[j]+=p*min(1.,j/84.);
   }
  }
 }
}
