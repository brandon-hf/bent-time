import mido,numpy as np
from math import *
from scipy.ndimage import gaussian_filter1d
import sys
fps=int(sys.argv[1]) if len(sys.argv)>1 else 60
n=150*fps
score=mido.MidiFile('score.mid')
t=np.arange(n)/fps
events=[]
for j,track in enumerate(score.tracks[1:]):
 sec=0; envelope=np.zeros(n)
 for msg in track:
  sec+=msg.time/score.ticks_per_beat*60/128
  if msg.type!='note_on' or not msg.velocity:continue
  i=round(sec*fps)
  dt=t[max(0,i-2):i+fps]-sec
  tau=[.115,.10,.072,.075,.105,.15,.19,.122,.117,.31][j]
  a=np.where(dt<0,np.exp(dt/.009),np.exp(-dt/tau))*(msg.velocity/[106,88,75,80,90,75,68,105,88,115][j])
  envelope[max(0,i-2):i+fps]=np.maximum(envelope[max(0,i-2):i+fps],a)
 events.append(envelope)
kick,clap,hat,click,bass,pluck,chord,lead,vox,fx=events
samples=np.fromfile('mono.f32',np.float32)
spec=np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(np.pad(samples,(1024,1024)),2048)[::24000//fps][:n]*np.hanning(2048)))
def band(l,r):
 v=(spec[:,l:r]**2).sum(1)**.5
 return gaussian_filter1d(np.clip(v/np.percentile(v,99),0,1),fps*.018)
sub,mid,high=band(2,12),band(22,165),band(460,920)
spectrum=np.array([band(int(lo),max(int(lo)+1,int(hi))) for lo,hi in zip(np.geomspace(3,985,33)[:-1],np.geomspace(3,985,33)[1:])]).T
spectrum=gaussian_filter1d(spectrum,.026*fps,axis=0)
mel=np.maximum(lead,vox*.83)
movement=np.cumsum(.44+.54*kick+.5*bass+.55*mel+.17*clap)/fps
def sm(a,b,x):
 y=min(max((x-a)/(b-a),0),1)
 return y*y*(3-2*y)
def mix(a,b,x):return a+(b-a)*x
fire=[1,.064,.008]
ice=[.025,.36,1]
gold=[1,.26,.022]
pink=[1,.018,.128]
cyan=[.012,.77,1]
white=[.78,.88,1]
# beat, winding, lobes, amplitude, thickness, scale, orbit, tilt, angle, accent, mode
shots=[
 (0,2,3,.43,.27,.90,.33,.32,.3,fire,0),
 (16,2,3,.50,.21,1.05,.65,.45,1.1,fire,1),
 (32,1,3,.49,.29,.99,.47,.64,.5,gold,2),
 (48,2,3,.40,.22,1.06,.32,.53,.9,fire,1),
 (64,2,3,.51,.25,1.01,.66,.56,.1,fire,0),
 (80,2,5,.46,.19,.94,.38,.33,.7,gold,1),
 (88,2,5,.46,.19,1.34,.88,.83,.3,fire,1),
 (96,1,4,.44,.27,1.02,.52,.5,1.6,ice,2),
 (112,2,3,.46,.26,.97,.48,.65,.2,fire,0),
 (128,1,2,.31,.17,.79,.42,.92,1.5,ice,1),
 (144,1,2,.46,.218,.89,.71,.51,.1,cyan,1),
 (160,1,3,.51,.24,1,.72,.36,.7,ice,2),
 (176,2,3,.46,.24,1,.5,.38,1.2,fire,1),
 (184,2,3,.47,.264,.94,.27,.27,.45,fire,0),
 (192,2,3,.535,.249,1.01,.46,.46,.0,fire,0),
 (200,2,3,.50,.24,1.16,.79,.89,.6,gold,1),
 (208,1,4,.46,.29,.99,.46,.40,1.3,ice,2),
 (216,2,5,.48,.187,.98,.45,.25,.5,cyan,1),
 (224,3,4,.5,.202,.95,.39,.40,1.6,pink,0),
 (232,2,3,.535,.23,1.38,.72,.8,.3,fire,1),
 (240,1,3,.525,.299,1.02,.44,.58,1,gold,2),
 (248,2,3,.5,.25,.99,.4,.3,.2,fire,0),
 (256,1,2,.61,.33,1.04,.87,.63,1.53,fire,0),
 (272,2,5,.47,.19,.96,.29,.31,.74,pink,1),
 (288,2,3,.48,.195,.92,.5,.48,.75,ice,1),
 (304,2,3,.46,.25,.89,.28,.3,.4,fire,0)]
def render(i):
 sec=t[i]; b=sec*128/60; u=movement[i]
 j=max(j for j,s in enumerate(shots) if s[0]<=b)
 start,p,q,amp,thick,scale,rx,ry,rz,col,mode=shots[j]
 l=b-start; span=(shots[j+1][0] if j+1<len(shots) else 320)-start
 a=l/span; phase=u-movement[round(start*fps*60/128)]
 k=kick[i]; sn=clap[i]; m=mel[i]; h=max(hat[i],click[i]); pl=pluck[i]
 drop=1 if 64<=b<128 or 192<=b<256 else 0
 build=max(sm(48,62,b)*(b<64),sm(176,190,b)*(b<192))
 quiet=1 if 128<=b<160 else 0
 flash=max(fx[i]*.65,exp(-l*4)*(.84 if drop else .3)) if i else 0
 accent=max(m,pl*.78)
 rotX=rx*sin(1.3*phase+rz)+.14*cos(.43*u)
 rotY=ry*sin(.96*phase+.5)+.1*sin(.7*u)
 rotZ=rz+phase*(.45+.23*drop+.2*build)*(-1 if start in (80,96,208,232,256) else 1)+.16*sin(phase*2.1)
 zoom=scale*(1+.083*k+.035*sub[i]+.029*accent+.072*sin(phase*1.65)+.12*flash)
 if start in (88,200,232):zoom*=1.33-.46*a
 if start in (48,184):zoom*=1-.48*sm(span-2,span-.12,l)
 if start in (64,192,224):zoom*=1+.52*exp(-l*2.9)
 if quiet: zoom*=.92
 title=max(1-sm(6,8,b),sm(310,312,b))
 fade=1-sm(318.6,320,b)
 amount=amp+.065*sin(2.61*phase)+.029*accent
 width=thick*(1+.19*accent+.12*bass[i]+.082*k+.045*sn)
 ripples=.10+.43*mid[i]+.32*m+.27*bass[i]+.22*build
 if quiet:ripples*=.63
 dial=.804+.032*k+.018*sn+.045*sin(phase*1.42)+.05*flash
 if start in (48,184):dial*=1-.46*sm(span-2,span-.12,l)
 if start in (88,200,232):dial*=1.3-.33*a
 return [sec,b,k,sn,h,bass[i],m,pl,sub[i],mid[i],high[i],chord[i],
 rotX,rotY,rotZ,zoom,p,q,amount,width,u,mode,ripples,phase,
 *col,flash,dial,drop,build,quiet,title,fade,accent,l,
 fx[i],click[i],a,0,0,0,0,0,0,0,0,0,*spectrum[i]]
# The clip uses 0:07.5 to 1:00 of the song.
np.array([render(i) for i in range(round(7.5*fps),60*fps)],np.float32).tofile('clip.bin')
