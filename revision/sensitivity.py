"""Paired transitions with reproducible order sensitivity. No independence across prompts is assumed."""
from design import *
import evaluate
from collections import Counter,defaultdict
def agreement(row,method):
 if method=='mean':return row['pred']
 votes=Counter(row['votes'])
 return next((c for c in '012' if votes[c]>=4),'?')
def calculate():
 new=[r for m in evaluate.models for r in evaluate.preds(m,'external_')]
 assert len(new)==84
 write('results/external_predictions.csv',new)
 raw=load('results/predictions.csv')
 decisions={}
 for method in ['mean','majority']:
  for r in raw+new:
   g,d,v=r['group'],r['doc'],r['view']
   if g=='external':
    case=d; label='number'; cond='alone' if v=='alone' else v[:-1]
    slot='-' if v=='alone' else v[-1]
   elif g=='cut':
    label,cond=d.split('-');case='Bringsjord';slot='01'[int(v=='last')]
   elif g=='single' and d=='body' and r['axis'] in 'VH':
    case='Bringsjord';label='number';cond='alone';slot='-'
   else:continue
   key=method,case,r['axis'],label,r['model'],str(r['style']),slot
   decisions.setdefault(key,{})[cond]=agreement(r,method)
 transitions=[];stats=defaultdict(Counter);strata=defaultdict(Counter)
 for key,obs in decisions.items():
  method,case,axis,lab,m,q,pos=key
  gold='1' if axis=='H' else '2'
  for cond,y in obs.items():
   for model in (m,'all'):
    z=stats[method,case,axis,lab,model,cond]
    z['n']+=1;z['correct']+=int(y==gold);z['import']+=int(y=='0');z['other_substantive']+=int(y not in ('0',gold,'?'));z['unresolved']+=int(y=='?')
   if pos!='-':
    for mode,val in [('position',pos),('prompt',q)]:
     k=strata[method,case,axis,lab,cond,mode,val]
     k['n']+=1;k['import']+=int(y=='0');k['correct']+=int(y==gold)
  if pos=='-':continue
  single=decisions[method,case,axis,'number',m,q,'-']['alone']
  a,b,c=(obs[j] for j in ('intact','minus','sham'))
  transitions.append(dict(method=method,case=case,axis=axis,label=lab,model=m,prompt=q,order=pos,alone=single,intact=a,targeted=b,comparison=c,
   import_removed=int(a=='0' and b!='0'),import_added=int(a!='0' and b=='0'),correct_restored=int(a!=gold and b==gold),restored_both=int(a=='0' and c=='0' and b==gold)))
 write('results/paired_changes.csv',transitions)
 rows=[dict(method=u,case=v,axis=a,label=l,model=m,condition=c,**z) for (u,v,a,l,m,c),z in stats.items()]
 write('results/paired_summary.csv',rows)
 write('results/paired_strata.csv',[dict(method=u,case=v,axis=a,label=l,condition=c,split=f,value=q,**z) for (u,v,a,l,c,f,q),z in strata.items()])
 for v in rows:
  if v['model']=='all' and v['label']=='number':
   print(v['method'],v['case'][:3],v['axis'],v['condition'],v['n'],v['correct'],v['import'],v['unresolved'])
 return rows
if __name__=='__main__':calculate()
