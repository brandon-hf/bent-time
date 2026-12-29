import numpy as np, parselmouth as pm, soundfile as sf, scipy.signal as ss
x,s=sf.read('in.wav')
p=pm.Sound(x,s).to_pitch(.005,70,pitch_ceiling=510)
freq=p.selected_array['frequency']
t=p.xs()
f=69+12*np.log2(np.maximum(1,freq)/440)
def power(x):
 return np.array([10*np.log10(np.mean(x[max(0,int(i*s)-240):int(i*s)+240]**2)+1e-12) for i in t])
db=power(x)
hi=power(ss.sosfilt(ss.butter(3,2500,fs=s,btype='high',output='sos'),x))
for i in range(0,len(t)-9,200):
 def item(j):
  k=slice(j,j+10)
  return '%3d%s'%(np.median(f[k])*10 if np.median(f[k])>0 else 0,'*' if hi[k].max()>-32 else '+' if db[k].max()>-20 else ' ' if db[k].max()>-34 else '.')
 print('%2d'%int(t[i]),' '.join(item(j) for j in range(i,min(i+200,len(t)),10)))
import librosa as lr
o=lr.onset.onset_strength(y=x,sr=s,hop_length=120,n_fft=960)
for a,b in [(1,9.55),(9.6,19.8),(20.5,30.2),(30,38.7),(38.7,51)]:
 z=db[(t>a)&(t<b)]
 z=ss.detrend(np.maximum(z,-49))
 ac=ss.correlate(z,z)[len(z)-1:]/np.sum(z*z)
 peaks=ss.find_peaks(ac,distance=14)[0]
 print(a,[(round(i*.005,3),round(ac[i],2)) for i in sorted(peaks[peaks<480],key=lambda i:-ac[i])[:9]])
 print('accents',np.round((ss.find_peaks(o[int(a*200):int(b*200)],distance=16,prominence=1.1)[0])/200+a,3))
np.savetxt('performance.csv',np.stack([t,f,db,hi,o[:len(t)]],1),delimiter=',',fmt='%.4f',header='seconds,midi (-36.38 = unvoiced),rms_db,hf_db,onset')
