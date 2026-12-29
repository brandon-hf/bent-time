from pathlib import Path
import os,subprocess as sp,sys,shutil,numpy as np,soundfile as sf
def run(*args,**kw):
 print(*args,flush=True)
 sp.run(args,check=True,**kw)
def raw(file,path):
 x,s=sf.read(file,dtype='float32')
 assert x.shape[1]==2 and s==48000 and len(x)>=N
 x[:N].tofile(path)
 print(path,x.min(),x.max(),x.std())
sel=sys.argv[1] if len(sys.argv)>1 else '0123456789'
run(sys.executable,'score.py')
N=int(open('notes.txt').readline())
if '9' in sel:
 cs=shutil.which('csound') or next(Path('cs').rglob('csound.exe')).resolve()
 run(str(cs),'-d','-m0','-W','-f','-o','air.wav','air.orc','air.sco')
 raw('air.wav','dry9.raw')
if set(sel)&set('012345678'):
 run(str(Path('engine.exe' if os.name=='nt' else 'engine').resolve()),sel)
if '6' in sel or 'f' in sel:
 sf.write('chords.wav',.082*np.fromfile('dry6.raw',dtype='f').reshape(-1,2),48000,'PCM_24')
 with open('faust.log','w') as log:
  run('node','node_modules/@grame/faustwasm/scripts/faust2sndfile.js','chords.dsp','chordfx.wav','-in','chords.wav','-c',str(N),'-bs','16384','-bd','32','-sr','48000',stdout=log)
 raw('chordfx.wav','chordfx.raw')

