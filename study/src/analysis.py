"""Score binary binding and order effects. Accuracy ties count 1/2, strict passes omit ties."""
import csv,numpy as np,collections,itertools,json
from pathlib import Path
def write(name,rows):
 if not rows:return
 with open('results/'+name+'.csv','w',newline='') as f:
  w=csv.DictWriter(f,list(rows[0]));w.writeheader();w.writerows(rows)
def group(R,cols):
 g=collections.defaultdict(list)
 for r in R:g[tuple(r[x] for x in cols)].append(r)
 return g
def read(path):
 rows=list(csv.DictReader(open(path)))
 for r in rows:
  for k in ['focus','gold','other','order','topic']:r[k]=int(r[k])
  for k in ['full','isolate','full_v0','full_v1','full_support']:r[k]=float(r[k])
  r['same']=r['gold']==r['other']
  r['target']=1-2*r['gold'];r['nuisance']=1-2*r['other']
  r['pred']=np.sign(r['full']);r['acc']=.5+.5*r['target']*r['pred']
  r['single']=.5+.5*r['target']*np.sign(r['isolate'])
 return rows
def avg(R,k):return float(np.mean([r[k] for r in R]))
def where(R,**filters):return [r for r in R if all(r[k]==v for k,v in filters.items())]
def rate(R,fields,func,size):
 batches=list(group(R,fields).values());assert all(len(g)==size for g in batches)
 return float(np.mean([func(g) for g in batches]))
def score(R):
 agree=where(R,same=True);C=where(R,same=False)
 assert len(C)==len(agree)
 flip=lambda g:g[0]['pred']*g[1]['pred']==-1
 success=lambda g:all(r['acc']==1 for r in g)
 d=dict(n=len(R),acc=avg(R,'acc'),agree=avg(agree,'acc'),conf=avg(C,'acc'),isolated=avg(R,'single'),
   effect=avg(agree,'acc')-avg(C,'acc'),non_target_flip=rate(R,['cell','focus','order','gold'],flip,2),
   focal_flip=rate(R,['cell','focus','order','other'],flip,2),
   order_flip=rate(C,['cell','focus','gold','other'],flip,2),
   first=avg(where(C,order=0),'acc'),last=avg(where(C,order=1),'acc'),
   joint4=rate(R,['cell','focus','order'],success,4),ties=sum(r['pred']==0 for r in R))
 for r in C:r['leadvoice']=r['focus']^r['order'];r['author_actor']=r['focus']^r['gold']
 d['both']=rate(C,['cell','leadvoice','author_actor'],success,2)
 d['collapse']=rate(C,['cell','leadvoice','author_actor'],lambda g:g[0]['pred']==g[1]['pred']!=0,2)
 d['reverse']=rate(C,['cell','leadvoice','author_actor'],lambda g:all(r['acc']==0 for r in g),2)
 d['contrast']=2*d['conf']-1
 assert abs(d['effect']-np.mean([r['nuisance']*r['pred'] for r in R]))<1e-9
 assert abs(d['contrast']-d['both']+d['reverse'])<=2*d['ties']/len(C)+1e-9
 return d
def newsmetrics(R):
 blocks=list(group(R,['cell']).values());assert all(len(g)==4 for g in blocks)
 rng=np.random.default_rng(20261214)
 z=np.array([[avg(g,'acc'),avg(g,'single'),avg(where(g,order=0),'acc')-avg(where(g,order=1),'acc')] for g in blocks])
 bs=z[rng.integers(len(blocks),size=(10000,len(blocks)))].mean(1)
 def ci(x):return np.quantile(x,[.025,.975]).tolist()
 return dict(n=len(R),pairs=len(blocks),acc=avg(R,'acc'),first=avg(where(R,order=0),'acc'),last=avg(where(R,order=1),'acc'),isolated=avg(R,'single'),all4=np.mean([all(r['acc']==1 for r in g) for g in blocks]),acc_low=ci(bs[:,0])[0],acc_high=ci(bs[:,0])[1],order_low=ci(bs[:,2])[0],order_high=ci(bs[:,2])[1],ties=sum(r['pred']==0 for r in R))
def main():
 S=[];hetero=[];news=[];opts=[];bounds=[]
 for p in sorted(Path('results').glob('control_*.csv')):
  model=p.stem[8:];R=read(p);assert len(R)==4608
  for k in ['ALL','ME','EP','MP']:
   z=R if k=='ALL' else where(R,kind=k);d=score(z);S.append(dict(model=model,kind=k,**d))
   if k=='ALL':print(model,' '.join(f'{x}:{round(d[x]*100,1)}' for x in ['acc','isolated','agree','conf','effect','non_target_flip','first','last','joint4','both','collapse','reverse']))
  for c in ['topic','frame']:
   loo=[]
   for (val,),G in group(R,[c]).items():
    gg=score(G);hetero.append(dict(model=model,axis=c,unit=val,**gg))
    loo.append({k:(d0*len(R)-gg[k]*len(G))/(len(R)-len(G)) for k,d0 in ((x,S[-4][x]) for x in ['acc','conf','effect','collapse','joint4'])})
   for k in loo[0]:bounds.append(dict(model=model,axis=c,metric=k,low=min(x[k] for x in loo),high=max(x[k] for x in loo)))
  qpath=Path('results/news_'+model+'.csv')
  if qpath.exists():news.append(dict(model=model,**newsmetrics(read(qpath))))
  if model.startswith(('qwen','olmo','phi')):
   for ds,rows in [('control',R),('news',read(qpath) if qpath.exists() else [])]:
    if not rows:continue
    x=np.array([[r['target'],np.sign(r['full_v0']),-np.sign(r['full_v1'])] for r in rows])
    opts.append(dict(model=model,dataset=ds,normal=np.mean(.5+.5*x[:,0]*x[:,1]),swapped=np.mean(.5+.5*x[:,0]*x[:,2]),order_disagree=np.mean(x[:,1]!=x[:,2]),avg_ab_prob=avg(rows,'full_support')))
 write('summary',S);write('heterogeneity',hetero);write('leaveoneout',bounds);write('dq',news);write('option_order',opts)
if __name__=='__main__':main()

