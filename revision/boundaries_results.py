"""Within-window comparisons across three openings, three endings and three discourse cues."""
from ellipsis_results import *
def compute_bounds():
 scores=[];trials=[];repeats=[]
 for m in models:
  r=list(preds(m,'boundary_'))
  assert len(r)==144
  scores+=r
  old={s['input_sha']:p for s,p in zip(load('results/gap_'+m+'.csv')[::6],preds(m,'gap_'))}
  for s,p in zip(load('results/boundary_'+m+'.csv')[::6],r):
   if s['input_sha'] in old:
    a=old[s['input_sha']]
    repeats.append(dict(model=m,doc=p['doc'],style=p['style'],before=a['pred'],after=p['pred'],changed=int(a['pred']!=p['pred'])))
  for method in ['mean','majority']:
   for i,j,w in itertools.product('012','012','0123'):
    x={v['group']:agreement(v,method) for v in r if v['doc']==i+j and v['style']==w}
    trials.append(dict(method=method,model=m,start=i,end=j,style=w,**x,flip=int(x['alternative']=='0' and x['consequence']=='1'),same=int(x['alternative']==x['consequence']!='?')))
 groups=defaultdict(list);out=[]
 for r in trials:
  for m in [r['model'],'pool']:
   for tag in ['all','start'+r['start'],'end'+r['end'],'style'+r['style'],'orig' if int(r['style'])<2 else 'new','span'+r['start']+r['end']]:
    groups[r['method'],m,tag].append(r)
 for (method,m,tag),rs in groups.items():
  record=dict(method=method,model=m,subset=tag,n=len(rs),flip=sum(r['flip'] for r in rs),same=sum(r['same'] for r in rs))
  for g in ('source','alternative','consequence'):
   c=Counter(r[g] for r in rs)
   record.update({g+'_'+k:c[v] for k,v in zip(['alt','cause','unspec','tie'],'012?')})
  out.append(record)
 for name,rs in [('votes',scores),('trials',trials),('summary',out),('repeat',repeats)]:write('results/boundary_'+name+'.csv',rs)
if __name__=='__main__':compute_bounds()
