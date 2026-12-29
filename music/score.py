"""Bent Time / 128. Positions in quarter notes, exact 22500 samples per beat."""
import mido,random,numpy as np
from melody import A,L,B
U=random.Random(7103).uniform
take=np.loadtxt('performance.csv',delimiter=',')
beat=60/128
bars=80
tracks=['Kick','Claps and rolls','Hats and rides','Click percussion','Bounce bass','Glass pluck','Saw chords','Drop lead','Vowel chops','Sweeps and impacts']
programs=[0,0,0,0,38,81,90,81,54,96]
ev=[[] for _ in tracks]
def add(k,q,n,d,v,s=0,b=0,p=0,src=0):
 if src:
  seg=take[(take[:,0]>=src)&(take[:,0]<src+.14),2]
  v*=np.clip(10**((np.percentile(seg,80)+24)*.006),.91,1.07)
 ev[k].append([q,n,d,v,s,b,p,U(.01,.99),src])
# Notes come from the three sung takes, scaled independently. Keep a portion
# of the original push and pull relative to the 128 grid.
def phrase(bar,k,seq,vol=1,tr=0,lo=-3,hi=16,style=0):
 m,o,P=[(A,2.22,2.23),(L,11.29,2.36),(B[0],20.05,2.49),(B[1],30,2.505),(B[2],40.06,2.515)][seq]
 def pos(t):
  a=(t-o)*4/P
  return .42*a+.58*round(a*4)/4
 for j,(t,n,d) in enumerate(m):
  a=pos(t)
  if not lo<=a<hi:continue
  gap=pos(m[j+1][0])-a if j+1<len(m) else .69
  v=vol*(.98 if d>.37 else .89 if j%2==0 else .81)
  bend=-1.65 if d>=.51 or j==0 else .41 if n<m[j-1][1] else -.48
  add(k,bar*4+a,n+tr,min(.93*gap,d*1.07),v,style,bend,0,t)
for i in (0,4):phrase(i,8,2 if not i else 3,.73 if i==0 else .85,0,0,6 if not i else 10,1)
phrase(8,5,0,.95,12)
phrase(12,8,1,.93,0,hi=10.5)
for i,h in [(16,2),(20,3),(24,2),(28,4),(48,3),(52,2),(56,4),(60,2)]:
 phrase(i,7,h,1,0,0,14.55 if i%8 else 16,int(i>=48))
 if i in (24,28,48,52,56,60):phrase(i,8,h,.73,-12,0,14 if i%8 else 16,2)
 if i in (20,28,52,60):
  for a,n in [(14.5,65),(14.77,68),(15,70),(15.5,70 if i!=60 else 77)]:
   add(7,i*4+a,n,.19 if a<15 else .32,.88,1,-1.3)
phrase(32,5,1,.85,12,lo=0)
phrase(36,8,0,.91,12)
phrase(40,5,4,.87,0)
phrase(44,7,2,.86,0,0,8,2)
phrase(64,8,3,1)
phrase(68,7,2,.93,0,0,12,0)
phrase(72,8,2,.71,0,0,6,1)
for bar in (15,47):
 for j in range(8):
  a=j*.25 if j<4 else 1+(j-4)*.125
  add(8,4*bar+a,70,.17 if j<4 else .092,.7+.035*j,0,-1)
 add(8,4*bar+2.52,65,.24,.96,0,-1)
 add(8,4*bar+3,70,.43,1.08,0,-.75)
# Harmony in B-flat minor with a Dorian fourth chord.
H={'B':(34,[53,58,61,65]),'S':(34,[53,56,60,65]),'G':(30,[53,58,61,68]),
 'E':(39,[55,58,63,67]),'M':(39,[54,58,63,65]),'A':(32,[51,56,60,63]),
 'F':(29,[53,56,60,63]),'D':(37,[53,56,61,65]),'T':(29,[53,57,60,63])}
order='BBBBBBGF'+'MBGABMET'+'BEAMBGAF'+'BGAEBEMF'+'BEAMBMGF'+'GDAFBBMT'+'BGAFBEAM'+'BDAGBEAF'+'BEAMBGAT'+'BBBBBBBB'
assert len(order)==bars
for i,ch in enumerate(order):
 q=4*i;r,ns=H[ch];nxt=H[order[(i+1)%bars]][0]
 drop=16<=i<32 or 48<=i<72
 br=32<=i<40
 build=8<=i<16 or 40<=i<48
 last=i in (15,31,47,71,79)
 # Four on the floor, leaving room for the pickup and downbeat impacts.
 for j in range(4):
  if not br and i not in (15,47) and not (i in [14,46] and j>=2) and not (i in [31,71] and j==3):
   add(0,q+j,36,.42,1 if drop else .92 if not build else .87,1 if 12<=i<15 or 44<=i<47 else 0)
  if j%2 and not last and not (br and i<36) and i not in (14,46):
   add(1,q+j+.009,39,.18,.92 if drop else .74 if not br else .42,0,p=U(-.038,.038))
  if not br and not (last and j>=2) and i not in [14,15,46,47]:
   add(2,q+j+.502,46 if i>=2 and i<78 else 42,.3,U(.73,.85) if drop else U(.55,.71),p=-.19)
   if drop or 4<=i<12 or 40<=i<44 or 72<=i<76:
    add(2,q+j+.015,42,.1,U(.29,.43),p=.17)
    if (i+j)%3:add(2,q+j+.775,42,.11,U(.32,.48),p=.32)
    if i in range(24,31) or i in range(56,64):add(2,q+j+.009,51,.7,.38,p=.43)
  if not last and (drop or i%4==3) and (j+i)%3:
   add(3,q+j+.26+U(.002,.024),82,.12,U(.34,.58),p=.48)
 if i in [4,8,16,24,32,40,48,56,64,72]:add(2,q,49,1.7,.85 if drop else .57,p=-.33)
 if i%4==3 and not br and not last and i not in [11,43]:
  for a in [3.26,3.52,3.76]:add(1,q+a,38,.12,.41+(a-3)*.42,1)
 if i in (31,71):
  for j in range(5):add(1,q+2.5+j/4,38,.12,.54+.075*j,1)
 if i in range(12,16) or i in range(44,48):
  b=i%4
  for j in range([8,8,16,16][b]):
   a=j/[2,2,4,8][b]
   add(1,q+a,38,.097,.39+.095*b+.027*a+(.15 if j%2==0 else 0),2,1.8*b+.34*a)
 # Lock the sub to the offbeats. Extra notes act as pickups into the next root.
 if drop or 4<=i<12 or 40<=i<44 or 72<=i<76:
  for j in range(4):
   if last and j>=3:continue
   short=drop and (i+j)%4 in (1,3)
   v=.98 if drop else .72 if not build else .57
   add(4,q+j+.465,r,.29 if short else .47,v,1 if i>=48 and i<64 else 0,-.37)
   if short:add(4,q+j+.785,r+12 if j!=3 else nxt,.168,.67,2,-.76)
   if drop and (j==2 or j==0 and i%4==2):add(4,q+j+.233,r,.18,.56,2,-.5)
 elif br:
  add(4,q,r,3.24,.48,3)
 # Gated saw chords fold into open pads in the breakdown.
 if i<72 and i>=4:
  if br or build:pat=[(.015,3.75,.63 if br else .72)]
  elif i%4==3:pat=[(.48,.34,.74),(1.52,.26,.73),(2.245,.47,.85)]
  elif i%2:pat=[(0,.82,.77),(1.76,.33,.72),(2.5,.42,.82),(3.5,.28,.62)]
  else:pat=[(0,1.31,.81),(1.52,.31,.65),(2.51,.52,.78),(3.26,.38,.67)]
  for a,d,v in pat:
   if i in (15,47):d=1.57
   for z,n in enumerate(ns):
    add(6,q+a+.004*z,n,d,v*(.71 if i<8 or i>=64 else 1),1 if build or br else 0,p=[-.37,.42,-.54,.51][z])
 if i in [2,3,5,6,7,12,13,14,35,36,37,38,39,44,45,46,65,66,67,72,73,74,75] or (drop and i%4==3):
  for j,z in enumerate([0,2,3,1,2,0,3,2]):
   if drop and i<64 and j<5:continue
   add(5,q+j*.5+.01,ns[z]+12,.24,.54 if not br else .64,p=(-1)**j*.29)
for i in range(0,76,4):
 if i in [32,40]:continue
 for t in ([21.205,22.395,23.61,25.77,29.885] if i%8==0 else [21.1,22.42,23.6,25.7,28.98]):
  a=(t-20.05)*1.6
  if i in [12,28,44] and a>12:continue
  add(3,i*4+a,75,.13,.85,p=U(-.3,.3),src=t)
# In the second drop thin out the first bar, then add a syncopated
# high answer, a bass octave and extra sixteenths. The breakdown remains dry.
for i in range(48,64):
 q=i*4
 r,ns=H[order[i]]
 if i in [48,49,55,63]:
  ev[6]=[e for e in ev[6] if not (q<=e[0]<q+(4 if i==48 else 2))]
 if i==48:
  ev[2]=[e for e in ev[2] if not (q+.1<=e[0]<q+3.5)]
 if i in (51,55,59,63):
  for a,n in [(2.25,ns[0]+12),(2.51,ns[2]+12),(2.77,ns[3]+12),(3.03,ns[2]+12)]:
   add(5,q+a,n,.18,.78,p=.42 if a<2.6 else -.47)
 if i>=52:
  for j in [1,3]:
   add(4,q+j+.235,r+12,.158,.71,2,-.44)
 if i>=56 and i%2==0:
  for a,n in [(0,ns[3]+12),(.75,ns[2]+12),(1.5,ns[1]+12),(2.27,ns[0]+12),(3,ns[2]+12)]:
   add(5,q+a,n,.38,.61,p=.44 if a<1.2 else -.4)
# A quarter-bar gap before the octave lift.
for k in range(9):
 ev[k]=[e for e in ev[k] if not (223.04<e[0]<224)]
for a,n in [(223.22,70),(223.51,72),(223.75,77)]:
 add(8,a,n,.173,.9,0,-1.6)
# Filter rises, tonal risers and sub impacts.
for i in [8,16,24,32,40,48,56,64,72]:
 big=i in (16,48)
 add(9,i*4-(16 if big else 4),58,15.38 if big else 3.94,1 if big else .52,1)
 add(9,i*4,46,7.7 if big else 4,.99 if big else .67,2)
 if big:add(9,i*4-32,70,30.1,.85,3)
N=bars*4*22500
np.savetxt('sections.txt',np.arange(bars+1)*beat*4)
m=mido.MidiFile(ticks_per_beat=960)
con=mido.MidiTrack();m.tracks.append(con)
con.append(mido.MetaMessage('set_tempo',tempo=468750))
con.append(mido.MetaMessage('time_signature',numerator=4,denominator=4))
last=0
for i,name in [(0,'Mix in'),(8,'Build'),(16,'Drop 1'),(32,'Break'),(40,'Build 2'),(48,'Drop 2'),(64,'Bounce'),(72,'Mix out'),(80,'End')]:
 con.append(mido.MetaMessage('marker',text=name,time=(i-last)*3840));last=i
with open('notes.txt','w') as f,open('air.sco','w') as sc:
 print(N,file=f)
 for k,track in enumerate(ev):
  track.sort()
  mt=mido.MidiTrack();mt.name=tracks[k];m.tracks.append(mt)
  channel=9 if k<4 else k-4
  if k>=4:mt.append(mido.Message('program_change',channel=channel,program=programs[k]))
  msgs=[]
  for j,(q,n,d,v,s,b,p,r,src) in enumerate(track):
   if k in [4,7,8] and j<len(track)-1:d=min(d,track[j+1][0]-q-.005)
   if d<.015:continue
   print(k,q*beat,d*beat,n,v,s,b,p,r,src,file=f)
   if k==9:print('i',s,q*beat,d*beat,v,r,file=sc)
   a,end=round(q*960),round((q+d)*960)
   for nxt in track[j+1:]:
    if nxt[0]>q+d+.002:break
    if nxt[1]==n:end=min(end,round(nxt[0]*960)-1);break
   if k in [4,7,8] and b:
    for z in range(6):msgs.append((a+round(min(111,(end-a)*.9)*z/5),mido.Message('pitchwheel',channel=channel,pitch=round(b*4000*(1-z/5)**2))))
   msgs.extend([(a,mido.Message('note_on',channel=channel,note=n,velocity=min(round(v*115),127))),(end,mido.Message('note_off',channel=channel,note=n,velocity=0))])
  last=0
  for t,msg in sorted(msgs,key=lambda pair:pair[0]):
   msg.time=t-last;mt.append(msg);last=t
 print('f 0 150',file=sc)
m.save('Bent Time - Club Mix.mid')

