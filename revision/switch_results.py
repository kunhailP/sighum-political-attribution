"""Finite, within-display comparisons. A unit includes the ordering and question wording."""
import sys
from collections import Counter,defaultdict
from itertools import product
from design import *
from evaluate import models,preds
from sensitivity import agreement
def outcome(z,y):
 if '?' in z:return 'tie'
 if z==y:return 'exact'
 if z[0]==z[1]:return 'same'
 if z==y[::-1]:return 'reversed'
 return 'other'
def pair_records(model,raw):
 for j in range(0,len(raw),4):
  a,b,c,d=raw[j:j+4]
  assert [r['view'] for r in (a,b,c,d)]==['both0','selected0','both1','selected1']
  assert all(a[k]==c[k] for k in ('group','sha256','style','doc'))
  group=a['group']; name,loc=a['doc'].split('-')
  y=a['target']+c['target']
  assert y==b['target']+d['target']
  if group!='balanced':assert y==('20' if loc=='0' else '02')
  for method in ['mean','majority']:
   x=agreement(a,method)+agreement(c,method)
   z=agreement(b,method)+agreement(d,method)
   t=outcome(x,y);k=outcome(z,y)
   yield dict(model=model,method=method,group=group,name=name,positions=loc,question=a['style'],labels=y,both=x,selected=z,both_type=t,selected_type=k,
     case='equal' if y[0]==y[1] else 'omission' if '2' in y else 'opposed',
     both_exact=int(x==y),selected_exact=int(z==y),joint_only=int(x==y and z!=y),
     selected_only=int(x!=y and z==y),both_pass=int(x==z==y),both_fail=int(x!=y and z!=y),
     yes_twice=int(x=='00'),n_both=sum(a==b for a,b in zip(x,y)),n_selected=sum(a==b for a,b in zip(z,y)))
def compare_to_prior(m,current):
 old=defaultdict(list)
 for prefix in ['extra_','edit_','external_']:
  prior=list(preds(m,prefix))
  ids=load('results/'+prefix+m+'.csv')[::6]
  for r,s in zip(prior,ids):old[s['input_sha']].append((prefix,r))
 out=[]
 for r,s in zip(current,load('results/switch_'+m+'.csv')[::6]):
  for prefix,o in old.get(s['input_sha'],[]):
   assert r['target']==o['target']
   out.append(dict(model=m,doc=r['doc'],question=r['style'],view=r['view'],origin=prefix,old=o['pred'],new=r['pred'],changed=int(o['pred']!=r['pred']),prompt=s['input_sha']))
 return out
def summarize(pairs):
 bucket=defaultdict(list)
 for r in pairs:
  keys=['all','code_'+r['labels'],'text_'+r['name'],'question_'+r['question']]
  if r['case']!='equal':
   keys+=['different',r['case'],'diff_'+r['name'],'diff_q'+r['question']]
  else:keys+=['equal']
  for m,tag in product([r['model'],'pool'],keys):
   bucket[r['method'],m,r['group'],tag].append(r)
 for (method,m,g,tag),rs in bucket.items():
  stats=Counter(r['both_type'] for r in rs)
  row=dict(method=method,model=m,group=g,subset=tag,n=len(rs))
  row.update({k:sum(x[k] for x in rs) for k in ('both_exact','selected_exact','selected_only','joint_only','both_pass','both_fail','yes_twice','n_both','n_selected')})
  row.update({k:stats[k] for k in ('same','reversed','other','tie')})
  assert row['selected_only']+row['joint_only']+row['both_pass']+row['both_fail']==len(rs)
  assert row['both_exact']+row['same']+row['reversed']+row['other']+row['tie']==len(rs)
  yield row
def main(partial=False):
 votes=[];pairs=[];overlap=[]
 for m in models:
  if partial and not (ROOT/'results'/('switch_'+m+'.json')).exists():continue
  v=list(preds(m,'switch_'));votes.extend(v)
  assert len(v)==704
  new=list(pair_records(m,v));pairs.extend(new)
  assert set(Counter(r['labels'] for r in new if r['group']=='balanced' and r['method']=='mean').values())=={16}
  overlap.extend(compare_to_prior(m,v))
 stats=list(summarize(pairs))
 for k,records in [('votes',votes),('pairs',pairs),('summary',stats),('repeat',overlap)]:write('results/switch_'+k+'.csv',records)
 for r in stats:
  if (r['method']=='mean' and r['model']!='pool' and r['subset']=='different') or (r['model']=='pool' and r['subset'] in ('different','omission','opposed','equal') and r['group']=='balanced'):
   print(*[r[k] for k in ['method','model','group','subset','n','both_exact','selected_exact','same','yes_twice','selected_only','joint_only','tie']])
 print('paired rows',len(pairs),'repeat comparisons',len(overlap),'changed',sum(r['changed'] for r in overlap))
if __name__=='__main__':main('--partial' in sys.argv)
