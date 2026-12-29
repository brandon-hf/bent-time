"""Run inside the extracted source folder after installing the dependencies."""
import os,sys,subprocess as sp
from pathlib import Path
def run(*args,**opts):
 print(*args,flush=True)
 sp.run(args,check=True,**opts)
if os.name=='nt':
 run('cmd.exe','/d','/c','build.cmd')
 run('cmd.exe','/d','/c','build.cmd','mix')
else:
 for name in ('engine','mix'):
  run('c++','-std=c++17','-O3',name+'.cpp','-o',name)
run(sys.executable,'render.py')
run(str(Path('mix.exe' if os.name=='nt' else 'mix').resolve()))
run(sys.executable,'deliver.py')

