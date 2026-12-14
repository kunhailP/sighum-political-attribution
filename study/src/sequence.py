"""Score all three pairings and deterministic lexical controls. No models are fit to these baseline labels."""
from diagnostics import *
import re,collections
def checkdata():
 baselines=[]
 for task,file,direct in [('matched','control','direct'),('mixed','mixed','direct'),('swapped','swapped','compare')]:
  U={x['premise']:x for x in map(json.loads,open('data/'+direct+'.jsonl')) if x['kind']==task}
  groups=collections.defaultdict(list)
  rows=[]
  for r in map(json.loads,open('data/'+file+'.jsonl')):
   if r['topic']%4:continue
   g=U[r['premise']]
   assert g['gold']==int(r['gold']!=r['other'])
   parts=re.split(r'(?<=\.) ',r['premise'])
   assert len(parts)==2 and parts[r['order']]==r['isolate']
   assert ('author' if r['focus']==0 else 'reviewer') in parts[r['order']]
   groups[r['premise']].append(r['focus'])
   if r['focus']:continue
   sent=[re.sub(r'\b(author|reviewer)\b','VOICE',p) for p in parts]
   def first(s):
    return int(s.lower().index(r['opt'][1])<s.lower().index(r['opt'][0]))
   rows.append((g['gold'],int(first(parts[0])!=first(parts[1])),int(sent[0]!=sent[1])))
  assert len(groups)==len(U)==len(rows)==576 and all(sorted(z)==[0,1] for z in groups.values())
  for idx,b in enumerate(['first','literal'],1):
   h=rate([dict(d=r[0],p=r[idx]) for r in rows])
   baselines.append(dict(form=task,method=b,**h))
  assert baselines[-2]['balanced_accuracy']==(0. if task=='swapped' else 1.)
  assert baselines[-1]['balanced_accuracy']==(1. if task=='matched' else .5)
 write('shortcuts',baselines)
def main(strict):
 checkdata()
 pool=[];tex=[];runs=[]
 for m,n in [('roberta','RoBERTa'),('deberta','DeBERTa'),('phi','Phi-4'),('qwen','Qwen3'),('olmo','OLMo 3')]:
  if not all(Path('results/'+d+'_'+m+'.csv').exists() for d in ['direct','compare']):continue
  line=[n]
  for key in ['swapped','compare']:
   meta=json.load(open('results/'+key+'_'+m+'.json'))
   runs.append(dict(model=m,task=key,**{j:meta[j] for j in ['sha','inference_sha','data_sha','n_unique','total_tokens']}))
  for task,file,direct in [('matched','control','direct'),('mixed','mixed','direct'),('swapped','swapped','compare')]:
   pv=pairs(file,m,[0,4,8])
   dv=[dict(d=int(x['gold']),p=prob(x['full'])) for x in read(direct+'_'+m) if x['kind']==task]
   assert len(pv)==len(dv)==576
   for method,y in [('paired',pv),('direct',dv)]:
    z=rate(y);o=mean(x['both'] for x in y if x['d']) if method=='paired' else ''
    pool.append(dict(model=m,form=task,method=method,**z,orientation=o))
    line.append('%.1f / %.1f'%(100*z['q'],100*z['balanced_accuracy']))
  print(line);tex.append([n]+[x.split(' / ')[j] for j in (0,1) for x in line[1:]])
 if strict:
  assert len(pool)==30 and len(runs)==10
  write('all_interfaces',pool);write('opposite_runs',runs)
  Path('paper/t_interfaces.tex').write_text(tab(tex))
if __name__=='__main__':main('--preview' not in sys.argv)
