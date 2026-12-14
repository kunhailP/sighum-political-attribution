"""Post hoc, descriptive estimand diagnostics. No transport of error rates to historical texts."""
from pathlib import Path
from analysis import *
from ablate import replace
import itertools
def avgf(rows,k):return np.mean([r[k] for r in rows])
def join(R):
 # Pair rows by the same presented premise, querying both voices.
 by=collections.defaultdict(dict)
 for r in R:
  f=r['focus'];o=f^r['order'];a,b=(r['gold'],r['other']) if not f else (r['other'],r['gold'])
  assert f not in by[r['cell'],o,a,b]
  by[r['cell'],o,a,b][f]=r
 J=[]
 for (cell,o,a,b),pair in by.items():
  u,v=pair[0],pair[1];A=u['pred'];B=v['pred']
  J.append(dict(cell=cell,topic=int(u['topic']),frame=int(u['frame']),kind=u['kind'],first=o,a=a,b=b,
    observed=(1-A*B)/2,true=float(a!=b),correct=u['acc']*v['acc'],
    wrong=(1-u['acc'])*(1-v['acc']),ties=int(A==0 or B==0)))
 return J
def rates(J):
 same=[r for r in J if not r['true']];diff=[r for r in J if r['true']]
 assert len(same)==len(diff)>0
 f=avgf(same,'observed');s=avgf(diff,'observed')
 return dict(n=len(J),false_change=f,detected=s,slope=s-f,measured=avgf(J,'observed'),directed=avgf(diff,'correct'),
  reversed=avgf(diff,'wrong'),erased=1-s,balanced_bias=avgf(J,'observed')-.5,p20=.8*f+.2*s,p80=.2*f+.8*s,ties=sum(r['ties'] for r in J))
def getV(R):
 idx={(r['cell'],r['focus'],r['gold'],r['other'],r['order']):r['full'] for r in R}
 v=[.5*(r['full']+idx[r['cell'],r['focus'],r['gold'],r['other'],1-r['order']]) for r in R]
 return [('full',R),('reordered',replace(R,v)),('isolated',replace(R,[r['isolate'] for r in R]))]
def summarize():
 vals=[];cal=[];stress=[];slices=[];base=[]
 for p in sorted(Path('results').glob('control_*.csv')):
  model=p.stem[8:]
  for m,rr in getV(read(p)):
   J=join(rr)
   for kind in ['ALL','ME','MP','EP']:
    rows=J if kind=='ALL' else [r for r in J if r['kind']==kind]
    x=rates(rows)
    vals.append(dict(model=model,mode=m,kind=kind,**x))
    if kind=='ALL' and m=='full':print(model,*(f'{key}={x[key]:.3f}' for key in ['false_change','detected','slope','measured','p20','p80']))
   for ax in ['topic','frame']:
    for (k,),g in group(J,[ax]).items():slices.append(dict(model=model,mode=m,axis=ax,level=k,**rates(g)))
   for t,f in itertools.product(range(4),repeat=2):
    train=[r for r in J if r['topic']%4!=t and r['frame']//2!=f]
    test=[r for r in J if r['topic']%4==t and r['frame']//2==f]
    assert len(train)==1296 and len(test)==144
    X,Y=rates(train),rates(test)
    for prev in [.2,.5,.8]:
     observed=Y['false_change']+prev*Y['slope']
     corr=(observed-X['false_change'])/X['slope'] if abs(X['slope'])>1e-9 else np.nan
     cal.append(dict(model=model,mode=m,topic_group=t,frame_group=f,prevalence=prev,train_f=X['false_change'],train_slope=X['slope'],test_f=Y['false_change'],test_slope=Y['slope'],observed=observed,corrected=corr,raw_abs=abs(observed-prev),corr_abs=abs(corr-prev),outside=int(corr<0 or corr>1)))
  for name in ['bridge','stress','alias','bridge_'+model+'_alt']:
   p=Path(f'results/{name}_{model}.csv' if not name.endswith('_alt') else f'results/{name}.csv')
   if not p.exists():continue
   R=read(p)
   for (k,),G in group(R,['kind']).items():
    v='alt_prompt' if name.endswith('_alt') else k
    h=rates(join(G));a=score(G)
    stress.append(dict(model=model,variant=v,**h,acc=a['acc'],isolated=a['isolated'],conf=a['conf'],agree=a['agree']))
 write('measurement',vals);write('calibration_folds',cal);write('stress_summary',stress);write('variation',slices)
 for (m,mode,pr),g in group(cal,['model','mode','prevalence']).items():
  base.append(dict(model=m,mode=mode,prevalence=pr,n=len(g),raw_mae=avg(g,'raw_abs'),corrected_mae=avg(g,'corr_abs'),outside=sum(r['outside'] for r in g),min_slope=min(r['train_slope'] for r in g)))
 write('calibration',base)
if __name__=='__main__':summarize()

