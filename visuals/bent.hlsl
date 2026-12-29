cbuffer Data : register(b0) {
 float time,beat,kick,snare;
 float hat,bass,lead,pluck;
 float sub,mid,high,chord;
 float rx,ry,rz,zoom;
 float wind,lobes,amp,thickness;
 float clock,mode,wrinkle,phase;
 float3 tint; float flash;
 float dial,drop,build,quiet;
 float title,fade,note,shot;
 float impact,clicks,progress,spare;
 float4 extra;
 float2 pad;float pixel,ss;
 float4 bands[8];
};
Texture2D tex:register(t0);
Texture2D glow:register(t1);
Texture2D ink:register(t2);
SamplerState linearClamp:register(s0);
#define PI 3.14159265
#define TAU 6.2831853
float2 rot(float2 v,float a){
 float s,c;sincos(a,s,c);return float2(c*v.x-s*v.y,s*v.x+c*v.y);
}
float hash(float2 p){
 float3 a=frac(p.xyx*float3(.1031,.1030,.0973));a+=dot(a,a.yzx+33.33);
 return frac((a.x+a.y)*a.z);
}
float noise(float2 p){
 float2 i=floor(p), f=frac(p);f=f*f*(3-2*f);
 return lerp(lerp(hash(i),hash(i+float2(1,0)),f.x),lerp(hash(i+float2(0,1)),hash(i+1),f.x),f.y);
}
float fall(float v){return 1/(1+v*v);}
struct Screen {float4 pos:SV_POSITION;float2 uv:TEXCOORD0;};
Screen screen(uint id:SV_VertexID){
 Screen s;s.uv=float2((id<<1)&2,id&2);s.pos=float4(s.uv*float2(2,-2)+float2(-1,1),.1,1);return s;
}
float3 sky(Screen s):SV_Target{
 float2 p=s.uv*2-1;
 float r=length(p),a=atan2(p.y,p.x+.00001);
 float d=r-dial;
 float2 pos=p/(r+.001);
 float2 w=rot(pos,clock*.12);
 float cloud=noise(w*3.2+r*1.85)+.52*noise(w*8-r*4.3)+.24*noise(w*19+r*9+time*.3)+.13*noise(w*48-r*6+time*.86)+.07*noise(w*128-r*19);
 cloud=saturate(cloud-.36);
 float halo=fall(d*8)*.23+fall(d*3.8)*.072;
 float lum=pow(abs(cos(a*1.5+clock*.42)),6);
 float3 light=tint*(.36+.92*cloud*cloud+.7*lum)*(.46+kick*.34+snare*.15+build*.31+flash);
 float3 col=light*(halo+.47*fall(d*52)+1.2*fall(d*170));
 col+=float3(.003,.004,.006)+tint*.008*cloud;
 col+=(tint+.27)*fall(d*690)*3.4;
 float turn=a/TAU+.5;
 float tick=turn-clock/96;
 tick=frac(tick);
 float num=round(tick*120);
 uint channel=(uint)abs(30-fmod(num,60));
 float freq=bands[channel/4][channel%4];
 float size=frac(abs(num)/10)<.02?.06:.013;
 size+=.011*hash(float2(num,1))+.087*freq*freq;
 float len=abs(d-.025-size*.5);
 float ticks=smoothstep(.113,0,abs(tick*120-num))*smoothstep(size*.5+.001,size*.5-.001,len);
 col+=ticks*(tint+.42)*(.39+.44*hat+.19*snare+1.05*freq);
 float sweep=frac(turn-beat/16);
 col+=(tint+.25)*exp(-sweep*12)*fall(480*(d+.028))*2;
 col+=tint*fall(660*(d+.11))*(.25+.2*note)*smoothstep(.1,.9,sin(6*a+clock));
 col+=tint*pow(max(0,1-r),3)*(.008+.023*note);
 return col*(1-.53*quiet)*smoothstep(.0,.33,r);
}
float3 orient(float3 p){
 p.yz=rot(p.yz,rx);p.xz=rot(p.xz,ry);p.xy=rot(p.xy,rz);return p;
}
struct Surf {float4 pos:SV_POSITION;float3 xyz:TEXCOORD0;float3 norm:TEXCOORD1;float2 uv:TEXCOORD2;float ao:TEXCOORD3;};
float3 shape(float t,float v,out float3 base){
 float u=t*wind;
 float g=t*lobes+clock*.83;
 float2 dir=float2(cos(u),sin(u));
 float3 D=float3(dir,0),B=float3(-dir.y,dir.x,0),Z=float3(0,0,1);
 float C=cos(g),S=sin(g);
 float radius=1+amp*C;
 base=D*radius+Z*(amp*S*1.14);
 float3 tangent=normalize(B*radius*wind+amp*lobes*(-S*D+1.14*C*Z));
 float3 normal=normalize(D*C+Z*S/1.14);
 float3 side=normalize(cross(tangent,normal));
 float phi=v+2*t+.7*clock;
 float groove=sin(t*18-3*clock+2*v);
 float wave=sin(7*t+3*v+clock*2.4)+.72*cos(13*t-v-3.1*clock)+.44*groove;
 float r=thickness*(1+.14*cos(8*t-3.6*clock)+.13*wrinkle*wave);
 if(mode==1)r*=1+.09*cos(5*phi+1.2*sin(t*3))+.018*cos(10*phi);
 if(mode==2)r*=1+.115*cos(4*v+8*t+clock)+.085*sin(19*t-clock*3+2*v);
 return base+r*(normal*cos(v)+side*sin(v));
}
Surf sculpt(uint id:SV_VertexID){
 Surf s;
 float t=(id/81)*(TAU/512),v=(id%81)*(TAU/80);
 float3 C,unused;
 float3 x=shape(t,v,C);
 float3 dx=shape(t+.0006,v,unused)-shape(t-.0006,v,unused);
 float3 dy=shape(t,v+.001,unused)-shape(t,v-.001,unused);
 float3 N=normalize(cross(dy,dx));
 if(dot(N,x-C)<0)N=-N;
 s.ao=1;
 [unroll]for(int j=1;j<=2;++j){
  float f=t+j*(TAU/wind);
  float a=f*lobes+clock*.83;
  float3 q=float3(float2(cos(t*wind),sin(t*wind))*(1+amp*cos(a)),amp*sin(a)*1.14)-x;
  float dist=max(length(q),.01);
  if(j<wind)s.ao*=1-.88*saturate(dot(N,q)/dist)*saturate(thickness*2.9/dist);
 }
 s.xyz=orient(x);s.norm=orient(N);s.uv=float2(t,v);
 float zcam=6.8-s.xyz.z;
 s.pos=float4(s.xyz.xy*zoom*2.90, zcam-3.0,zcam);
 return s;
}
float strip(float d,float width,float edge){return 1-smoothstep(width,width+edge,abs(d));}
float3 metal(Surf s):SV_Target{
 float3 n=normalize(s.norm),p=s.xyz;
 float3 v=normalize(float3(0,0,6.8)-p);
 float3 r=reflect(-v,n);
 float fres=pow(1-saturate(dot(v,n)),3.3);
 float2 uv=s.uv;
 float flow=uv.y*3+uv.x*11-clock*4.5;
 float3 a=r;
 a.xy=rot(a.xy,.32*sin(clock*.29)+.21);
 float h=a.y-.24*a.x+.12*sin(5*a.z+clock*.72);
 float3 white=float3(.85,.92,1);
 float3 col=float3(.008,.011,.018);
 col+=white*(.016+.16*smoothstep(.3,1,h))*smoothstep(.02,.53,h);
 col+=white*(strip(h-.59,.103,.036)*1.7+strip(h-.37,.017,.014)*2.8+strip(h-.86,.017,.03)*.72)*smoothstep(-.81,.1,a.z);
 col+=float3(.49,.67,1)*strip(h+.35,.095,.125)*(.055+.67*smoothstep(-.02,.81,a.x));
 col+=white*strip(h+.48,.012,.019)*1.3*smoothstep(-.05,.5,a.x);
 col+=white*exp(-34*abs(a.x+.58-.19*a.z))*smoothstep(-.7,.82,a.y)*2.4;
 col+=white*exp(-11*abs(a.x-.84))*smoothstep(.2,.97,-a.y+.53*a.z)*2;
 float ring=length(r.xy+.13*p.xy);
 float link=strip(ring-.737,.041,.032)*smoothstep(-.12,.32,-r.z);
 float3 color=tint+ .006;
 col+=color*(.15+kick*.2+chord*.11)*smoothstep(.17,.86,-r.z);
 col+=(color+.075)*link*(4+2*lead);
 col+=color*(strip(h+.79,.128,.16)*1.9+strip(h+.17,.027,.022)*2.3)*(.54+.64*note);
 col+=(white+.15)*pow(saturate(dot(a,normalize(float3(-.34,.4,.71)))),120)*5;
 col+=white*fres*(.38+snare*.7);
 col+=tint*fres*(.68+2*sub)*smoothstep(-.4,.7,dot(n.xy,p.xy));
 float ridge=pow(abs(sin(flow*.5)),38);
 col*=.93+.073*cos(flow*2)+.026*sin(flow*19);
 col*=s.ao*(.4+.50*saturate(.41+p.z)+.12*snare);
 col+=color*(.6+2.1*note)*ridge*smoothstep(.35,1,sin(uv.x*5-clock*4));
 if(mode==1)col+=color*pow(abs(cos(2.5*(uv.y+2*uv.x+.7*clock)+.6*sin(uv.x*3))),32)*(.45+hat+lead*.35);
 return col;
}
struct Dot{float4 pos:SV_POSITION;float2 uv:TEXCOORD0;float power:TEXCOORD1;};
Dot dust(uint id:SV_VertexID){
 Dot s;
 float i=id/4;
 float a=hash(float2(i,8))*TAU;
 float z=frac(hash(float2(i,3))+clock*(.105+.081*hash(float2(i,2))));
 float r=.17+1.54*z*z;
 float2 dir=float2(cos(a),sin(a));
 float2 corner=float2(id%2,(id%4)/2)*2-1;
 float size=(.0016+.0043*z)*(.45+hash(float2(i,4)));
 float2 uv=corner*float2(1+z*(2.2+drop*2+build*6+snare*4+flash*8),1)*size;
 float2 p=rot(float2(r,0)+uv,a+clock*.084);
 s.pos=float4(p,0,1);s.uv=corner;
 s.power=smoothstep(.25,.89,r)*(.35+hat+.5*snare+flash)*(.17+pow(hash(float2(i,7)),8)*3)*(.68+.32*sin(i+time*5));
 return s;
}
float3 spark(Dot s):SV_Target{
 return (tint+.41)*s.power*1.55*pow(saturate(1-length(s.uv)),2);
}
float3 get(float2 p){return tex.SampleLevel(linearClamp,p,0).rgb;}
float3 reduce(Screen s):SV_Target{
 float2 e=float2(1,1)*pixel;
 float3 c=(get(s.uv-e)+get(s.uv+e)+get(s.uv+float2(e.x,-e.y))+get(s.uv+float2(-e.x,e.y)))*.25;
 return min(c,6)*smoothstep(.22,1.55,max(c.x,max(c.y,c.z)));
}
float3 blur(float2 p,float2 off){
 float3 sum=0; float total=0;
 [unroll]for(int j=-9;j<=9;j++){float w=exp(-j*j*.044);sum+=w*get(p+off*j*1.65);total+=w;}
 return sum/total;
}
float3 blurX(Screen s):SV_Target{return blur(s.uv,float2(pixel*4,0));}
float3 blurY(Screen s):SV_Target{return blur(s.uv,float2(0,pixel*4));}
float3 film(float3 x){
 float3 y=saturate((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14));
 return pow(y,.4545);
}
float4 finish(Screen s):SV_Target{
 float2 p=s.uv-.5;
 float2 shift=p*(.0013+.0017*snare+.006*flash)*(.75+dot(p,p));
 float3 col=get(s.uv);
 col.r=get(s.uv+shift).r;col.b=get(s.uv-shift).b;
 float3 bloom=glow.SampleLevel(linearClamp,s.uv,0).rgb;
 col+=bloom*(.105+.08*flash+.042*high);
 col*=1.08-smoothstep(.29,.715,length(p))*.74;
 col+=flash*flash*(tint+.1)*.27;
 
 col=pow(film(max(0,col-.006)*.79),1.23);
 col*=1-title*.76*exp(-p.y*p.y*32);
 col+=.029*(hash(s.pos.xy+frac(time)*773)-.5);
 if(title>0){
  float2 pos=p/(1.0+.012*kick+.45*pow(1-title,2));
  pos.y+=.1*(1-title)*sin(pos.x*13+time*8);
  float alpha=ink.SampleLevel(linearClamp,.5+pos,0).r;
  col=lerp(col,1,alpha*title);
 }
 return float4(col*fade,1);
}
float luma(float3 c){return dot(c,float3(.2126,.7152,.0722));}
float2 chroma(float3 c){return (c.br-luma(c))*float2(.53891,.6350)*224/255+128./255;}
float4 nv12(Screen s):SV_Target{
 int2 xy=int2(s.pos.xy)*int2(4,1);
 int n=int(round(1/pixel));
 if(xy.y<n){
  return (16+219*float4(luma(tex.Load(int3(xy,0)).rgb),luma(tex.Load(int3(xy+int2(1,0),0)).rgb),luma(tex.Load(int3(xy+int2(2,0),0)).rgb),luma(tex.Load(int3(xy+int2(3,0),0)).rgb)))/255.;
 }
 xy.y=(xy.y-n)*2;
 return float4(chroma(get((xy+float2(1,1))*pixel)),chroma(get((xy+float2(3,1))*pixel)));
}



