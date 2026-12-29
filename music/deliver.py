"""Dithered 24-bit print and phase-aligned stem pack, with round-trip QC."""
from pathlib import Path
import numpy as np, soundfile as sf, mido, subprocess as sp, shutil
import sys,zipfile,re,contextlib,hashlib
from meter import measure
out=Path(sys.argv[1] if len(sys.argv)>1 else 'release')
stems=out/'Club Mix - Stems'
stems.mkdir(parents=True,exist_ok=True)
title='Bent Time - Club Mix'
wav=out/(title+'.wav')
mp3=out/(title+'.mp3')
mid=out/(title+'.mid')
names=['Kick','Claps and rolls','Hi-hats and cymbals','Lip clicks and shaker','Bounce bass','Glass pluck','Saw chords','Drop lead','Vowel chops','Sweeps and impacts','Room and echoes']
N=int(open('notes.txt').readline())
def read(file):
 x=np.memmap(file+'.raw',mode='r',dtype='float32',shape=(N,2))
 assert np.isfinite(x).all()
 return x
x=read('print')
gain=np.fromfile('automation.raw',dtype='float32')
assert gain.size==N and np.isfinite(gain).all()
gen=np.random.default_rng(93776)
def export(path,a,dither=False):
 with sf.SoundFile(path,mode='w',samplerate=48000,channels=2,subtype='PCM_24') as stream:
  for i in range(0,N,131072):
   block=a[i:i+131072].astype(np.float64)
   if dither:block+=(gen.random(block.shape)-gen.random(block.shape))/2**23
   assert np.max(np.abs(block))<1
   stream.write(np.rint(block*2**23)/2**23)
export(wav,x,True)
sp.run(['ffmpeg','-v','error','-y','-i',str(wav),'-c:a','libmp3lame','-b:a','320k','-compression_level','0','-metadata','title=Bent Time - Club Mix','-metadata','genre=House',str(mp3)],check=True)
shutil.copyfile(title+'.mid',mid)
def verify():
 print('BENT TIME   /   delivery checks')
 measure(wav)
 y,s=sf.read(wav,dtype='float32')
 assert y.shape==(N,2) and s==48000 and sf.info(wav).subtype=='PCM_24'
 for path in (wav,mp3):
  log=sp.run(['ffmpeg','-nostats','-hide_banner','-i',str(path),'-af','ebur128=peak=true:framelog=verbose','-f','null','-'],capture_output=True,text=True,check=True).stderr.split('Summary:')[-1]
  print(path.name,log.split('[out#')[0])
  tp=float(re.search(r'Peak:\s+([-\d.]+)',log)[1])
  assert tp<0
  print('SHA-256',hashlib.sha256(path.read_bytes()).hexdigest())
 decode=sp.check_output(['ffmpeg','-v','error','-i',str(mp3),'-f','f32le','-'])
 mpa=np.frombuffer(decode,dtype='<f4').reshape(-1,2)
 assert mpa.shape==y.shape
 print('MP3 decoded frames',len(mpa),'correlation',np.corrcoef(y[::16,0],mpa[::16,0])[0,1])
 del mpa,decode
 clips=mido.MidiFile(mid)
 assert len(clips.tracks)==11
 count=0
 for tr in clips.tracks:
  active=set()
  for e in tr:
   if e.type=='note_on':
    assert e.note not in active,(tr.name,e.note)
    active.add(e.note);count+=1
   if e.type=='note_off':active.remove(e.note)
  assert not active
 assert count==len(open('notes.txt').readlines())-1
 print('MIDI',count,'events on 10 instrument tracks and one conductor track')
 total=np.zeros_like(y,dtype='float64')
 for i,name in enumerate(names):
  path=stems/('%02d '%(i+1)+name+'.wav')
  bus=read('stem'+str(i))*gain[:,None]
  export(path,bus)
  b,s=sf.read(path,dtype='float32')
  assert b.shape==y.shape and s==48000 and np.max(abs(b))>.0001
  total+=b
  print(path.name,len(b),'frames, peak %.2f dBFS'%(20*np.log10(np.max(abs(b)))))
 delta=total-y
 print('Stem reconstruction residual RMS %.2f dBFS, peak %.2f dBFS'%(10*np.log10(np.mean(delta**2)),20*np.log10(abs(delta).max())))
 assert abs(delta).max()<2e-6
 print('PASS')
with open(out/'Club mix checks.txt','w') as f,contextlib.redirect_stdout(f):verify()
print((out/'Club mix checks.txt').read_text())


