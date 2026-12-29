#include "core.h"
double wrap(double a){return a-floor(a);}
double ramp(double a,double dt){
 double x=2*a-1;
 if(a<dt)x+=sq(1-a/dt);
 else if(a>1-dt)x-=sq((a-1)/dt+1);
 return x;
}
void club(Event e,Wave& l,Wave& r,RNG& rnd){
 const auto [k,start,d,n,v,style,bend,pan,seed,src]=e;
 double f=hz(n),p=0,lp=0,rp=0,low=0,right=0;
 F click(4160,.91),clack(1650,.85),hit(7210,1.3),body(815,1.1),hp(640,.8,-1);
 F vowel(820,4.5),nasal(1280,6.5),air(3350,4);
 F down(11600,.73,1,S*2),down2(12500,.68,1,S*2);
 double phase[9]={}, det[9]={-.147,.156,-.076,.084,-.034,.03,0,-.05,.051},step[9];
 for(int h=0;h<9;h++){
  phase[h]=wrap(.5+(.32+.12*seed)*rnd());
  step[h]=f*exp2(det[h]/12)/S*(h>=7?2:1);
 }
 for(int j=0;j<(int)l.size();j++){
  double t=j/S, a=0,b=0,w=rnd();
  if(k==0){
   // Stable phase and tail pitch on every kick. Tune to the sub's fifth.
   p+=tau*(44.1+62*exp(-t/.038)+187*exp(-t/.009)+960*exp(-t/.00094))/S;
   double snap=click(w)*1.35+clack(w)*.94+hit(w)*.46;
   double skin=sin(p)+.194*sin(p*2+.44)*exp(-t/.125)+.155*sin(3*p)*exp(-t/.056);
   a=b=(sat(2.53*skin)*exp(-t/.193)+snap*exp(-t/.0064)*.66)*ease(t/.00028)*ease((.294-t)/.092);
  }else if(k==1){
   double burst=0;
   for(double delay:{0.,.0091,.0157,.0235}){
    double z=t-delay*(.95+.1*seed);if(z>0)burst+=exp(-z/.0043);
   }
   double z=hp(w),grain=.55*z+clack(w)*1.45+click(w)*.91+body(w)*.46;
   p+=tau*202*exp2(bend/12)*(1+.91*exp(-t/.009))/S;
   double sn=sin(p)*exp(-t/.063)+.35*sin(p*1.74)*exp(-t/.026);
   double cl=grain*(burst*.74+.52*exp(-max(0.,t-.022)/.069))*ease(t/.00033);
   double side=rnd()*.35*exp(-t/.072);
   double mid=style?sat(sn*1.81+cl*.9)*exp(-t/.136):sat(.56*sn+cl);
   a=mid+side;b=mid-side;
  }else if(k==4){
   for(int z=0;z<2;z++){
    p+=tau*f*exp2((bend*exp(-t/.011)+.135*exp(-t/.025))/12)/(S*2);
    double env=exp(-t/(style==2?.052:.102));
    double fm=sin(p*2+(1.75+style*.68)*env*sin(p*3+.24));
    double osc=sin(p)+.24*sin(2*p+.57)+(.13+.10*env)*sin(p*3)+(.27+.36*env)*fm+.11*env*sin(7*p);
    if(style==1)osc+=.38*sin(4*p+2.46*sin(2*p)*env)+.23*sin(6*p+.55*sin(p));
    double sub=style==3?sin(p)+.12*sin(2*p):.66*sin(p)+.64*sat(osc*1.8);
    if(style==1)sub=.84*sub+.31*sat(osc*2.45);
    a=b=down2(down(sub))*(.82+.18*env)*ease(t/.0029)*exp(-max(t-d,0.)/.013);
   }
  }else if(k==5){
   p+=tau*f*exp2(bend*.4*exp(-t/.011)/12)/S;
   double s=sin(p+1.72*exp(-t/.048)*sin(2.001*p))+.35*sin(p*2.006)+.18*exp(-t/.082)*sin(p*4.01);
   a=b=s*ease(t/.0024)*exp(-t/.175)*exp(-max(0.,t-d)/.088);
  }else if(k==8){
   // Synthetic syllable formed from a swept glottal source and three formants.
   double dt=f*exp2((bend*exp(-t/.018)+.15*exp(-t/.054)-.79*ease((t-d+.026)/.071))/12)/S;
   p=wrap(p+dt);
   double s=ramp(p,dt)-.67*ramp(wrap(p+.32+.08*seed),dt);
   double open=ease(t/.045)*(1-.63*ease((t-.055)/.147));
   double tone=.38*sin(p*tau)+vowel(s)*(.48+open*1.72)+nasal(s)*(1.1-.65*open)+air(s)*.4;
   a=b=sat(1.51*tone)*ease(t/.007)*(.79+.21*exp(-t/.09))*exp(-max(0.,t-d)/.029);
  }else{
   bool pad=k==6;
   double pitch=pad?1:exp2((bend*exp(-t/.018)+.106*sin(32*t)*ease(t/.29)-.22*ease((t-d+.025)/.068))/12);
   int cnt=pad?5:9;
   for(int h=0;h<cnt;h++){
    double dt=pitch*step[h];phase[h]=wrap(phase[h]+dt);
    double z=ramp(phase[h],dt);
    if(h==6)z=1.56*z-.77*ramp(wrap(phase[h]+.46+.07*seed),dt);
    if(h>6)z*=style==1?1.15:.43;
    if(style==1&&!pad&&h<6)z-=.76*ramp(wrap(phase[h]+.27+.16*exp(-t/.08)),dt);
    a+=z*(h==6?1:h%2?.25:1);
    b+=z*(h==6?1:h%2?1:.25);
   }
   double base=sin(phase[6]*tau);
   if(!pad&&style==1&&start>=105){
    double top=sin(tau*2*phase[6]+1.38*exp(-t/.03)*sin(tau*4*phase[6]));
    a+=1.16*top;b+=1.16*top;
   }
   if(!pad){a+=base*.83;b+=base*.83;}
   double cutoff=pad?(style?1900:1250+5250*exp(-t/.084)):
     (style==2?1460:2120)+5900*exp(-t/.094)+770*ease(t/.22);
   double coeff=1-exp(-tau*cutoff/S);
   lp+=coeff*(a-lp);rp+=coeff*(b-rp);
   low+=coeff*(lp-low);right+=coeff*(rp-right);
   double env=ease(t/(pad&&style?.058:.0036))*exp(-max(0.,t-d)/(pad?.057:.023));
   env*=pad?(style?1:.42+.58*exp(-t/.159)):(.77+.23*exp(-t/.093));
   a=sat(low*.59)*env;b=sat(right*.59)*env;
  }
  l[j]=a;r[j]=b;
 }
}
void render(int k,int N,const vector<Event>&events){
 vector<Stereo> bus(N);
 for(auto e:events)if(e.k==k){
  RNG noise{k==0?23460u:uint32_t(17489+2e9*e.r)};
  double dur=k==0?.32:k==1?.46:k==2?(e.n==49?3.2:e.n==51?1.26:.48):k==3?.22:e.d+(k==5?.53:.32);
  Wave x(int(S*dur)),y(x.size());
  if(k==2||k==3){kit(e,x,noise);y=x;}else club(e,x,y,noise);
  int m=min(int(x.size()),k==6&&e.style?10560:4410);
  double ss=0;
  for(int j=0;j<m;j++)ss+=.5*(sq(x[j])+sq(y[j]));
  double gain=e.v/sqrt(ss/m+1e-10);
  int at=round(S*e.t);
  for(int j=0;j<(int)x.size()&&at+j<N;j++){
   double a=gain*min(1.,(x.size()-j)/530.);
   bus[at+j].l+=float(a*x[j]*sqrt(1-e.pan));bus[at+j].r+=float(a*y[j]*sqrt(1+e.pan));
  }
 }
 ofstream out("dry"+to_string(k)+".raw",ios::binary);out.write((char*)bus.data(),N*sizeof(Stereo));
 cout<<"Rendered "<<k<<endl;
}
