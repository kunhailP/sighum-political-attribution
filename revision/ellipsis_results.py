"""Score the advance comparisons. Each observation is indexed by text, model and wording."""
from design import *
from evaluate import models,preds
from sensitivity import agreement
from collections import Counter,defaultdict
def code(z):
 return '?' if '?' in (z['L'],z['S']) else z['L'] if z['S']=='0' else '2'
def compute(partial=False):
 raw=[];full=[];cells=[];paired=[];metrics=[]
 for m in models:
  if partial and not (ROOT/f'results/gap_{m}.json').exists():continue
  raw.extend(preds(m,'gap_'))
 for method in ('mean','majority'):
  d=defaultdict(dict);targets=defaultdict(dict)
  for r in raw:
   key=(r['model'],r['group'],r['doc'],r['style'])
   d[key][r['axis']]=agreement(r,method);targets[key][r['axis']]=r['target']
  for k,x in d.items():
   m,g,t,w=k
   y=targets[k]
   if g=='fork':assert y['R']==code(y)
   full.append(dict(method=method,model=m,group=g,doc=t,wording=w,**{a:x.get(a,'-') for a in 'HSVTLR'},composed=code(x),gold_R=y['R'],gold_L=y['L'],gold_S=y['S']))
  for m in sorted(set(k[0] for k in d)):
   for g,w in itertools.product(['course','rewrite'],'01'):
    for a,b in [('B','C'),('B2','C2'),('D','E'),('D','J'),('D','F'),('D','G'),('E','G'),('E','F'),('M','G'),('E','citizens'),('E','denial')]:
     x=d[m,g,a,w];y=d[m,g,b,w]
     for f in ['H','S','V','T','L','R','composed']:
      u,v=(x[f],y[f]) if f!='composed' else (code(x),code(y))
      paired.append(dict(method=method,model=m,group=g,wording=w,first=a,second=b,field=f,x=u,y=v,change=int(u!=v)))
 for row in full:
  assert len(row)==15
 idx=defaultdict(list);subsets=defaultdict(list)
 for r in full:
  for model in [r['model'],'pool']:
   if r['group']!='fork':
    idx[r['method'],model,r['group'],r['doc']].append(r);continue
   t=r['doc']
   for key in ['all','actor'+t[3],'link'+t[4],'qualifier'+t[2],'form'+t[1],'domain'+t[0],'wording'+r['wording'],'gold'+r['gold_R']]:
    subsets[r['method'],model,key].append(r)
 for (method,m,g,t),rs in idx.items():
  for f in ['H','S','V','T','L','R','composed']:
   c=Counter(r[f] for r in rs)
   cells.append(dict(method=method,model=m,group=g,doc=t,field=f,n=len(rs),option0=c['0'],option1=c['1'],unspecified=c['2'],unresolved=c['?']))
 for (method,m,tag),rs in subsets.items():
  stats=dict(method=method,model=m,subset=tag,n=len(rs))
  for f in ['S','L','R','composed']:
   gold='gold_'+('R' if f=='composed' else f)
   stats[f+'_ok']=sum(r[f]==r[gold] for r in rs)
   for k,v in zip('012?',['alt','cause','silent','tie']):
    if f in ('R','composed'):stats[f+'_'+v]=sum(r[f]==k for r in rs)
  stats['direct_only']=sum(r['R']==r['gold_R']!=r['composed'] for r in rs)
  stats['composed_only']=sum(r['composed']==r['gold_R']!=r['R'] for r in rs)
  stats['exclusive']=sum(r['composed']!=r['R'] for r in rs)
  assert stats['R_ok']-stats['composed_ok']==stats['direct_only']-stats['composed_only']
  metrics.append(stats)
 for name,rs in [('votes',raw),('decisions',full),('answers',cells),('changes',paired),('metrics',metrics)]:
  write('results/ellipsis_'+name+'.csv',rs)
if __name__=='__main__':
 import sys
 compute('--partial' in sys.argv)
