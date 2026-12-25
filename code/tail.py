import csv,gzip,numpy as np,os
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
with gzip.open('wealth.csv.gz','rt') as h:
 rows=list(csv.reader(h));hdr=rows[0];rows=rows[1:]
k=['Hold','R','D35','Pair','D35-I','PairsNestedPair']
x=np.array([[float(r[hdr.index(t)]) for t in k] for r in rows if '2011-12-30'<=r[0]<'2026'])
x=x[1:]/x[:-1]-1
assert len(x)==3520
def tail(z):
 return np.partition(z,175,axis=1)[:,:176].mean(axis=1)*100
def dd(z):
 v=np.cumprod(1+z,axis=0);return (v/np.maximum.accumulate(np.maximum(v,1),axis=0)-1).min(axis=0)*100
rng=np.random.default_rng(271900+63)
a=[]
for i in range(100):
 idx=(rng.integers(0,len(x),(50,56))[:,:,None]+np.arange(63))%len(x)
 a.append(tail(x[idx.reshape(50,-1)[:,:len(x)]]))
a=np.vstack(a)
with open('tails.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow('model ref difference p025 p975'.split())
 for i in range(1,len(k)):
  for j in range(3):
   es=tail(x[None])[0];r=[k[i],k[j],es[i]-es[j],*np.percentile(a[:,i]-a[:,j],[2.5,97.5])];w.writerow(r)
   if i in [2,3] and i!=j:print(k[i],k[j],*[round(t,3) for t in r[2:]])
ratio=x[:,0].std()/x.std(axis=0);y=x*ratio
print('equal vol')
for a,b,c,d in zip(k,ratio,np.expm1(np.log1p(y).mean(axis=0)*252)*100,dd(y)):print(a,round(b,3),round(c,2),round(d,2))
with open('rescaled.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['model','ratio','CAGR','DD','ES']);w.writerows(zip(k,ratio,np.expm1(np.log1p(y).mean(axis=0)*252)*100,dd(y),tail(y[None])[0]))
