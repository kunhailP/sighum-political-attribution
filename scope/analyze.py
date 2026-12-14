"""Derive the four effects and the two paired estimates. No external dependencies."""
from collections import Counter
from itertools import product
from statistics import mean
from pathlib import Path
import csv,hashlib,json
from generate import grid,validate
here=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return list(csv.DictReader(p.open()))
def write(p,r):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=r[0].keys());w.writeheader();w.writerows(r)
def sign(v):return (v>0)-(v<0)
def summarize(g):
 out=dict(queries=len(g),ties=sum(s==0 for s in g.values()))
 out['item_accuracy']=mean((1+s*(1-2*((a>>k)&1)))/2 for (_,a,k),s in g.items())
 for delta,name in enumerate(['target','object','voice','both']):
  X=[(v,g[(b,a^(1<<(k^delta)),k)]) for (b,a,k),v in g.items() if not (a>>(k^delta))&1]
  assert 2*len(X)==len(g)
  out[name+'_flips']=sum(v*w<0 for v,w in X)
  out[name+'_rate']=out[name+'_flips']/len(X)
 for d,name in [(2,'across_voices'),(1,'within_voice')]:
  pairs=[]
  for (b,a,k),v in g.items():
   if k&d:continue
   u=g[b,a,k^d];prob=(1-u*v)/2
   yes=((a>>k)^(a>>(k^d)))&1
   pairs.append((yes,prob))
  assert len(pairs)==len(g)//2 and sum(y for y,p in pairs)*2==len(pairs)
  out[name+'_estimated']=mean(p for _,p in pairs)
  out[name+'_accuracy']=mean(p if y else 1-p for y,p in pairs)
  out[name+'_sensitivity']=mean(p for y,p in pairs if y)
  out[name+'_false_positive']=mean(p for y,p in pairs if not y)
 out['object_mismatch_error']=mean(((a>>(k^2))^(a>>(k^3)))&1 for b,a,k in g)
 assert out['object_mismatch_error']==.5
 return out
def main():
 rows=list(grid());validate(rows)
 assert rows==list(map(json.loads,(here/'items.jsonl').read_text().splitlines()))
 data={r['id']:r for r in rows};r=[]
 for m in ['roberta','deberta','phi','qwen','olmo']:
  p=here/'results';meta=json.load((p/(m+'.json')).open())
  assert sha(here/'items.jsonl')==meta['data_sha'] and sha(here/'inference.py')==meta['runner_sha']
  assert sha(here.parent/'study/src/generative.py')==meta['model_code_sha']
  assert meta['sha']==json.load((here.parent/'study/results'/('control_'+m+'.json')).open())['sha']
  t=load(p/(m+'.csv'))
  assert set(u['id'] for u in t)==set(data) and len(t)==len(data)
  for view in ['full','isolate']:
   G={}
   for x in t:
    it=data[x['id']]
    assert all(str(it[z])==x[z] for z in ['cell','topic','focus','kind','frame','order','gold','other'])
    b,a,k=x['id'].split('.');k=int(k);a=int(a)
    assert (a>>k)&1==it['gold']
    u,v=map(float,[x[view+'_v0'],x[view+'_v1']])
    assert abs((u-v)/(1 if m in ['roberta','deberta'] else 2)-float(x[view]))<1e-9
    G[b,a,k]=sign(float(x[view]))
   for axis,j in [('all',None),('form',2),('actor',1),('domain',0)]:
    for val in ['0','1'] if j is not None else ['pooled']:
     g={k:v for k,v in G.items() if j is None or k[0][j]==val}
     a=summarize(g);r.append(dict(model=m,view=view,axis=axis,level=val,**a))
     if axis=='all':
      print(m,view,' '.join(k+'=%.1f'%(a[k]*100) for k in ['item_accuracy','target_rate','object_rate','voice_rate','both_rate','across_voices_estimated','within_voice_estimated']),a['ties'])
     if view=='isolate':assert a['object_flips']==a['voice_flips']==a['both_flips']==0
 write(here/'metrics.csv',r)
 write(here/'summary.csv',[x for x in r if x['axis']=='all' and x['view']=='full'])
if __name__=='__main__':main()
