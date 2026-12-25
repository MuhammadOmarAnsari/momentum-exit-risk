"""Run with Python 3.10+ and NumPy in the manuscript directory. Input is derived wealth, not raw prices."""
import csv,os,math,json,sys,gzip,hashlib
from pathlib import Path
import numpy as np
os.chdir(Path(__file__).resolve().parent)
if '--assemble' in sys.argv:
 keys={};series={};dates=[]
 for f in ('v27','v27p'):
  for r in csv.DictReader(open('../'+f+'-curves.csv')):
   k=r['rule']
   if f=='v27p' and k.startswith('Nested'): k='Pairs'+k
   if k=='PA10C':k='Pair'
   a=keys.setdefault((f,k),[]);a.append(float(r['net']))
   if f=='v27' and k=='Hold':dates.append(r['date'])
 for (f,k),v in keys.items():
  if k in series:assert series[k]==v
  series[k]=v
 assert len(series)==130 and len(dates)==6288
 with gzip.open('wealth.csv.gz','wt',newline='') as h:
  w=csv.writer(h);w.writerow(['date',*series]);w.writerows(zip(dates,*series.values()))
 for n in ('all','mc','attribution','omit-event','omit','stock','deflation','bootstrap','selection'):
  Path(n+'.csv').write_bytes(Path('../v27-'+n+'.csv').read_bytes())
 for n in ('bootstrap','selection'):Path('pairs-'+n+'.csv').write_bytes(Path('../v27p-'+n+'.csv').read_bytes())
with gzip.open('wealth.csv.gz','rt') as h:
 c=csv.reader(h);names=next(c)[1:];m=list(c)
dates=np.array([r[0] for r in m]);W=np.array([r[1:] for r in m],float);X=np.diff(np.log(np.vstack([np.ones(len(names)),W])),axis=0)
assert np.all(np.isfinite(X)) and len(names)==130
R={r['rule']:r for r in csv.DictReader(open('all.csv')) if r['tax']=='30' and r['bp']=='5'}
sel=['Hold','TOM2','R','D35','D40','D50','MIX','R-A10','R-C','Pair','D35-I','D35-HI','Nested','NestedPair','PairsNested','PairsNestedPair']
ix=[names.index(k) for k in sel]
def save(n,h,rows):
 with open(n+'.csv','w',newline='') as f:
  w=csv.writer(f);w.writerow(h.split());w.writerows(rows)
def dd(x):
 z=np.cumsum(x,axis=0);return np.expm1(z-np.maximum.accumulate(np.maximum(z,0),axis=0))
summary=[]
for a,b in [('2001','2027'),('2001','2026'),('2012','2026'),('2001','2012'),('2026','2027')]:
 mask=(dates>=a)&(dates<b);x=X[mask];d=dd(x);r=np.expm1(x);N=len(x)
 for j,k in enumerate(names):
  g=100*np.expm1(252*x[:,j].mean());loss=d[:,j].min()*100
  if a+b in ('20012027','20122026'):
   p='netFull' if a=='2001' else 'net'
   assert abs(g-float(R[k][p+'G']))<1e-5 and abs(loss-float(R[k][p+'DD']))<1e-5
  t=np.arange(N);under=d[:,j]<-1e-10
  streak=(t-np.maximum.accumulate(np.where(under,-1,t))).max()
  z=r[:,j];tail=100*np.sort(z)[:math.ceil(.05*N)].mean()
  row=[a+'-'+str(int(b)-1),k,N,g,loss,100*np.std(z,ddof=1)*252**.5,tail,streak,100*under.mean(),100*np.expm1(x[:,j].sum()),np.cov(z,r[:,0])[0,1]/np.var(r[:,0],ddof=1)]
  summary.append(row)
  if k in ('Hold','R','D35','Pair','D35-I','PairsNestedPair') and b!='2012':print(*[round(q,3) if isinstance(q,float) else q for q in row])
save('risk','years model N CAGR MDD vol ES05 longestUnderwater underwaterPct total beta',summary)
x=X[(dates>='2012')&(dates<'2026')];n=len(x)
# Common circular moving blocks. Max of centered log-growth differentials, nonstudentized.
out=[];test=[];B=5000
for L in [21,63,126]:
 rng=np.random.default_rng(271900+L);Y=[];Z=[]
 for t in range(0,B,50):
  starts=rng.integers(0,n,(50,math.ceil(n/L)))
  idx=((starts[:,:,None]+np.arange(L))%n).reshape(50,-1)[:,:n]
  y=x[:,ix][idx];z=y.cumsum(axis=1)
  Z.append(100*np.expm1((z-np.maximum.accumulate(np.maximum(z,0),axis=1)).min(axis=1)))
  weights=np.array([np.bincount(rr,minlength=n) for rr in idx])
  Y.append(weights@x*(252/n))
 A=np.vstack(Y);D=np.vstack(Z);G=100*np.expm1(A[:,ix]);theta=x.mean(axis=0)*252
 for ref in ['Hold','R','D35']:
  h=names.index(ref);b=sel.index(ref)
  diff=theta-theta[h];errors=(A-A[:,[h]])-diff
  maximum=errors.max(axis=1);best=np.argmax(diff)
  test.append([L,ref,names[best],diff[best]*100,(1+sum(maximum>=diff.max()))/(B+1)])
  for j,k in enumerate(sel):
   g=G[:,j]-G[:,b];d=D[:,j]-D[:,b]
   out.append([L,ref,k,*np.percentile(g,[2.5,97.5]),*np.percentile(d,[2.5,97.5]),100*np.mean((g>0)&(d>0))])
   if L==63 and (ref,k) in [('R','D35'),('D35','Pair'),('D35','D35-I'),('Hold','Pair'),('Hold','D35'),('Hold','PairsNestedPair')]:print(out[-1])
save('intervals','block ref model g025 g975 dd025 dd975 jointPct',out)
save('max-test','block ref winner logGrowthPp p',test);print(test)
