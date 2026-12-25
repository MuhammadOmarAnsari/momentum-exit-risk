"""Read-only check of archived engines. Pass the Trading directory as the argument."""
import sys,shutil,subprocess,csv,hashlib,tempfile,os
from pathlib import Path
src=Path(sys.argv[1]).resolve()
root=Path(__file__).resolve().parent
def hashfile(f):return hashlib.sha256(f.read_bytes()).hexdigest()
inputs='v14-calendar.csv v14-panel.bin v14-actions.csv v16-assets.csv v23-meta.txt v21-calendar.txt v20-open.bin v27-range.bin v27-exempt.txt'.split()
with tempfile.TemporaryDirectory(dir=root) as td:
 d=Path(td)
 for f in inputs:shutil.copyfile(src/f,d/f)
 rows=[]
 for name in ('v27','v27p'):
  for f in [name+'.cpp',name+'-grid.txt']:shutil.copyfile(src/f,d/f)
  app=d/(name+'.exe')
  subprocess.run(['g++','-O3','-std=c++17','-fopenmp',name+'.cpp','-o',str(app)],cwd=d,check=True)
  subprocess.run([str(app),'0'],cwd=d,check=True)
  for suffix in ['curves','results','selection']:
   f=name+'-'+suffix+'.csv';a=hashfile(src/f);b=hashfile(d/f)
   rows.append([f,a,b,a==b]);print(f,a==b)
   if a!=b:
    with open(src/f) as u,open(d/f) as v:assert list(csv.reader(u))==list(csv.reader(v))
 with open(root/'replay.csv','w',newline='') as h:
  w=csv.writer(h);w.writerow(['file','archive_sha256','replayed_sha256','identical_bytes']);w.writerows(rows)
