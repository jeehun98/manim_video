import subprocess as sp,sys
from pathlib import Path
import os
os.chdir(Path(__file__).parent)
args=sys.argv[1:] or list(map(str,range(16)))
jobs=[sp.Popen([sys.executable,'film.py',*map(str,group)]) for group in [args[i::3] for i in range(3)] if group]
assert all(p.wait()==0 for p in jobs)
sp.run([sys.executable,'finish.py'],check=True)

