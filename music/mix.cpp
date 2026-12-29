#include "core.h"
#include "desk.h"
int main(){
 int N;ifstream("notes.txt")>>N;
 Bus sum(N),aux(N),echo(N),input(N);
 EQ filters[]={
 {26,15100,310,-2.7,3190,1.8},{156,14900,600,-2,2200,1.5},
 {3400,17200,7210,-1,11100,1.5},{720,14900,1830,-2,6800,.9},
 {29,4900,171,-1,660,2.6},{190,10700,600,-1.5,3700,1.5},
 {172,13200,444,-2.4,3420,1.3},{204,14500,820,-1.7,3170,1.35},
 {143,10100,810,-2.6,2510,1.2},{55,15600,1660,-1.3,5670,.5}};
 double gain[]={.234,.098,.043,.034,.197,.091,.489,.141,.093,.234};
 double send[]={.011,.235,.145,.24,.01,.36,.24,.28,.32,.38};
 double depth[]={0,0,.14,.17,.77,.43,.84,.49,.41,.51};
 double drive[]={.4,.28,.141,.138,.4,.23,1.39,.32,.36,.73};
 for(int k=0;k<10;k++){
  ifstream file(k==6?"chordfx.raw":"dry"+to_string(k)+".raw",ios::binary);
  if(!file.read((char*)input.data(),N*sizeof(Stereo)))return 2;
  EQ L=filters[k],R=filters[k];Line decor;
  double levels=0,high=0,aa=0,bb=0;
  for(int j=0;j<N;j++){
   double t=j/S,q=j/22500.,bar=q/4;
   int i=int(bar);
   bool drop=i>=16&&i<32||i>=48&&i<72;
   bool br=i>=32&&i<40,build=i>=8&&i<16||i>=40&&i<48;
   double a=L(input[j].l),b=R(input[j].r);
   double phase=q-floor(q);
   double sc=ease((phase-.033)/.429)*(1-ease((phase-.942)/.058));
   double v=gain[k]*(1-depth[k]*(1-sc)*(br?.4:1));
   if(k==0){
    if(i==12||i==44||i==13||i==45||i==14||i==46)v*=.67;
    if(i>=76)v*=.86;
   }
   if(k==4&&i>=72)v*=1-.87*ease((bar-72)/4);
   if(k==1&&build)v*=.76;
   if(k==0&&i<8)v*=.89;
   if(k==1&&i<8)v*=.86;
   if(k==5&&br)v*=.84;
   if(k==6&&br)v*=.88;
   if(k==8&&br)v*=.83;
   if(k==9&&drop)v*=1.15;
   if(k==5&&drop)v*=i>=48?.83:.55;
   if(k==6&&drop)v*=.94;
   if(k==7&&i>=48)v*=1.025;
   if(k==8&&drop&&i<64)v*=.89;
   if(k==8&&i<8)v*=1.13;
   if(k==9&&((t>29.43&&t<30)||(t>89.43&&t<90)))v*=1-ease((fmod(t,30)-29.43)/.22);
   if(k==6||k==7||k==8||k==5){
    double cutoff=15000;
    if(i<8)cutoff=825+7000*ease(bar/8);
    if(build)cutoff=1020+10800*ease(fmod(bar,8)/6.45);
    if(br)cutoff=1700+5100*ease((bar-32)/6);
    if(i>=72)cutoff=4600-4130*ease((bar-72)/3.4);
    double c=1-exp(-tau*cutoff/S);aa+=c*(a-aa);bb+=c*(b-bb);a=aa;b=bb;
   }
   if(k==5||k==8||k==2||k==7){
    decor.write(.5*(a+b));double spread=k==7?.17:k==2?.15:.29;
    double off=spread*(decor.read(527+53*k+28*sin(t*3.51))-.52*decor.read(1200+90*k+38*sin(t*3.95)));
    a+=off;b-=off;
   }
   double g=drive[k];a=sat(g*a)*v/g;b=sat(g*b)*v/g;
   input[j]={float(a),float(b)};
   sum[j].l+=float(a);sum[j].r+=float(b);
   aux[j].l+=float(a*send[k]);aux[j].r+=float(b*send[k]);
   if(k==5||k==7||k==8||k==3){
    double fx=k==8?.239:k==3?.128:k==7?.143:.205;
    if(br)fx*=1.6;
    if(i==15||i==47)fx*=1.43;
    echo[j].l+=float(b*fx);echo[j].r+=float(a*fx*.67);
   }
   levels+=.5*(a*a+b*b);high=max(high,max(abs(a),abs(b)));
  }
  store("stem"+to_string(k),input);
  cout<<k<<" rms "<<10*log10(levels/N)<<" peak "<<20*log10(high)<<endl;
 }

 Space space;
 vector<double> peak(N),gainCurve(N);
 double rms=0,side=0,reverb=0,pre=0,energy=0;
 for(int j=0;j<N;j++){
  input[j]=space.step(aux[j],echo[j]);
  double a=sum[j].l+input[j].l,b=sum[j].r+input[j].r;
  reverb+=sq(input[j].l)+sq(input[j].r);
  rms+=sq(a+b);side+=sq(a-b);
  // Gentle linked bus compression and peak rounding via common stereo gain.
  double power=.5*(a*a+b*b);
  energy+=(power-energy)*(power>energy?.00075:.000135);
  double mult=2.48/pow(1+max(0.,energy-.031)*7,.24);
  double m=max(abs(a),abs(b));
  pre=max(pre,m);
  mult/=sqrt(1+.389*sq(m*mult));
  gainCurve[j]=mult;peak[j]=m*mult;
  sum[j]={float(a),float(b)};
 }
 store("stem10",input);
 cout<<"Pre "<<pre<<" mid "<<10*log10(rms/N/4)<<" side "<<10*log10(side/N/4)<<" wet "<<10*log10(reverb/N/2)<<endl;
 deque<int> look;
 vector<float> controls(N);
 double reduce=1,gr=1,acc=0;
 for(int j=0;j<N;j++){
  while(!look.empty()&&peak[look.back()]<peak[j])look.pop_back();
  look.push_back(j);while(look.front()<j-287)look.pop_front();
   // Peak window held for the backward attack.
  controls[j]=float(min(1.,.814/(peak[look.front()]+1e-10)));
 }
 for(int j=N-2;j>=0;j--)controls[j]=min(controls[j],controls[j+1]+.0023f);
 for(int j=0;j<N;j++){
  reduce=min(double(controls[j]),reduce+.00031*(1-reduce));
  gr=min(gr,reduce);acc+=1-reduce;
  controls[j]=float(reduce*gainCurve[j]*ease(j/23.)*ease((N-j)/5600.));
  sum[j].l*=controls[j];sum[j].r*=controls[j];
 }
 cout<<"Peak limiter "<<-20*log10(gr)<<" dB, mean attenuation "<<acc/N<<endl;
 store("print",sum);
 ofstream out("automation.raw",ios::binary);out.write((char*)controls.data(),4*N);
 return 0;
}


