"""Recompute the new decisions, order sensitivity and finite comparisons from logits."""
from design import *
from collections import defaultdict,Counter
models=['qwen','phi','olmo']
def best(logits):
 largest=max(logits)
 return str(logits.index(largest)) if logits.count(largest)==1 else '?'
def preds(model,prefix):
 scores=load('results/'+prefix+model+'.csv')
 cfg=json.loads((ROOT/'results'/(prefix+model+'.json')).read_text())
 assert len({r['input_sha'] for r in scores})==cfg['inputs']
 assert cfg['design']==sha((ROOT/'design.py').read_bytes())
 spec_name={'boundary_':'boundaries.csv','gap_':'ellipsis.csv','switch_':'switch.csv','external_':'external.csv','edit_':'edits.csv','factor_':'factors.csv','extra_':'extra.csv'}
 spec=load(spec_name[prefix]) if prefix else [{k:str(v) for k,v in public(r).items()} for r in grid()]+load('windows.csv')
 prompts={}
 assert len(scores)==6*len(spec)
 for i,row in enumerate(spec):
  part=scores[6*i:6*i+6];votes=[];totals=[0.]*3
  for r,perm in zip(part,perms):
   assert all(row[k]==r[k] for k in row)
   assert r['order']==''.join(map(str,perm))
   z=[float(r['s'+str(j)]) for j in range(3)]
   assert prompts.setdefault(r['input_sha'],z)==z
   totals=[x+y for x,y in zip(totals,z)]
   votes.append(best(z))
  y=best(totals)
  yield dict(model=model,**row,pred=y,correct=int(row['target']==y) if row['target']!='-' else '',votes=''.join(votes),unanimous=int(len(set(votes))==1 and '?' not in votes))
def summary(rows,out):
 z=defaultdict(list)
 for r in rows:
  for a in [r['axis'],'all']:
   z[r['model'],r['group'],r['view'],a].append(r)
 def result():
  for (m,g,v,a),records in z.items():
   c=[r for r in records if r['target']!='-']
   yield dict(model=m,group=g,view=v,axis=a,n=len(c),correct=sum(r['correct'] for r in c),unanimous=sum(r['unanimous'] for r in c),ties=sum(r['pred']=='?' for r in c),unspecified=sum(r['pred']=='2' for r in c),nonempty=sum(r['target']!='2' for r in c),nonempty_correct=sum(r['correct'] for r in c if r['target']!='2'))
 write('results/'+out+'.csv',result())
def transfer(rows):
 index={(r['model'],r['doc'],r['axis'],r['style']):r for r in rows if r['group']=='single'}
 first=[];by=defaultdict(list)
 for r in rows:
  if r['group']!='context':continue
  a,b=r['doc'].split('-')
  x,y=[index[r['model'],doc,r['axis'],r['style']] for doc in (a,b)]
  diff=x['target']!=y['target']
  first.append(dict(model=r['model'],focus=a,other=b,axis=r['axis'],style=r['style'],position=r['view'],gold=x['target'],other_gold=y['target'],alone=x['pred'],with_other=r['pred'],different=int(diff),
                    correct=r['correct'],lost=int(x['correct'] and not r['correct']),gained=int(not x['correct'] and r['correct']),to_other=int(diff and r['pred']==y['target'])))
 for r in first:
  for mode in ('all',r['position'],r['axis']):
   by[r['model'],r['different'],mode].append(r)
 def results():
  for (m,d,k),v in by.items():
   yield dict(model=m,different=d,part=k,n=len(v),alone_correct=sum(r['alone']==r['gold'] for r in v),**{f:sum(r[f] for r in v) for f in ('correct','lost','gained','to_other')})
 write('results/transfer.csv',first);write('results/context.csv',results())
def cross(rows):
 z=defaultdict(list)
 base={(r['model'],r['doc'],r['axis']):r['pred'] for r in rows if r['group'] in ['reading','single'] and r['style']=='0' and r['view']=='full'}
 for r in rows:
  if r['group']!='factor':continue
  for key in [r['model'],'total']:
   z[key,r['axis'],r['style'],r['view']].append(r)
 def records():
  for (m,a,q,v),vs in z.items():
   def original(r):return base[r['model'],r['doc'],a]
   choices=[r for r in vs if r['doc'] in ['Joy','sep_2019','film_2026']]
   yield dict(model=m,axis=a,q=q,options=v,size=len(vs),correct=sum(r['correct'] for r in vs),changed=sum(original(r)!=r['pred'] for r in vs),
    n3=len(choices),alt=sum(r['pred']=='0' for r in choices),link=sum(r['pred']=='1' for r in choices),other=sum(r['pred'] not in '01' for r in choices),hewitt_link=sum(r['pred']=='1' and r['doc']=='hewitt_2026' for r in vs))
 write('results/cross.csv',records())
def redact(rows):
 base={(r['model'],r['axis'],r['style'],r['view']):r['pred'] for r in rows if r['group']=='context' and (r['doc'],r['axis']) in [('body-entry','H'),('body-appendix','V')]}
 counts=defaultdict(Counter)
 for r in rows:
  if r['group']!='cut':continue
  lab,edit=r['doc'].split('-')
  for m in [r['model'],'total']:
   z=counts[m,r['axis'],lab,edit]
   z['total']+=1;z['correct']+=r['correct'];z['imported']+=int(r['pred']=='0');z['tie']+=int(r['pred']=='?')
   z['change']+=int(r['pred']!=base[r['model'],r['axis'],r['style'],r['view']])
 write('results/redactions.csv',[dict(model=m,axis=a,label=l,edit=e,**v) for (m,a,l,e),v in counts.items()])
def calculate(partial=False):
 rows=[]
 for m in models:
  for p in ('','extra_','factor_','edit_'):
   if partial and not (ROOT/'results'/(p+m+'.json')).exists():continue
   rows.extend(preds(m,p))
 write('results/predictions.csv',rows)
 summary(rows,'summary')
 if any(r['group']=='cut' for r in rows):redact(rows)
 if any(r['group']=='factor' for r in rows):cross(rows)
 if any(r['group']=='context' for r in rows):transfer(rows)
 for m in models:
  h=[r for r in rows if r['model']==m]
  for g in ['reading','single']:
   for d in dict.fromkeys(r['doc'] for r in h if r['group']==g):
    picks=[r for r in h if r['group']==g and r['view']=='full' and r['doc']==d]
    print(m,d,*[''.join(r['pred'] for r in picks if r['style']==q) for q in '01'])
if __name__=='__main__':calculate('--partial' in __import__('sys').argv)
