import numpy as np, soundfile as sf, scipy.signal as sig,sys
from pathlib import Path
def measure(path):
 x,s=sf.read(path,dtype='float32')
 assert s==48000 and x.shape[1]==2 and np.isfinite(x).all()
 def db(x):return float(10*np.log10(x+1e-18))
 def rms(x):return db(np.mean(x*x))
 print(path, x.shape,len(x)/s,'seconds')
 print('rms %.2f peak %.2f crest %.2f mid %.2f side %.2f corr %.4f'%(rms(x),db(x.max()**2 if x.max()>-x.min() else x.min()**2),db(np.max(x**2))-rms(x),rms(x.mean(1)),rms((x[:,0]-x[:,1])*.5),np.corrcoef(x.T)[0,1]))
 edges=[0,30,65,105,165,265,420,710,1200,2300,4200,7000,12000,16500,24000]
 def bands(x):
  f,p=sig.welch(x,s,nperseg=8192,axis=0)
  p=p.mean(1)
  return ' '.join('%5.1f'%db(p[(f>=a)&(f<b)].sum()*s/8192) for a,b in zip(edges,edges[1:]))
 print('Band power (dBFS) by lower bound in Hz')
 print('Song  ',' '.join('%5d'%a for a in edges[:-1]))
 print('Full  ',bands(x))
 for j,(a,b) in enumerate(zip(np.loadtxt('sections.txt')[::4],np.loadtxt('sections.txt')[4::4])):
  z=x[int(a*s):int(b*s)]
  print('%5.1fs'%a,bands(z),'rms %4.1f'%(rms(z)))
if __name__=='__main__':measure(sys.argv[1])

