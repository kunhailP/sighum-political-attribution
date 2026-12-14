"""Offline checks with Python 3 only. Recompute article-level metrics independently from the raw model margins."""
from pathlib import Path
from collections import defaultdict
import csv,hashlib,math,json,re
def rows(k):
 with open('results/'+k+'.csv') as f:return list(csv.DictReader(f))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def close(a,b):assert abs(float(a)-float(b))<1e-10,(a,b)
def mean(X):return sum(X)/len(X)
def sgn(y):return (y>0)-(y<0)
core={i['id']:i for i in map(json.loads,open('data/control.jsonl'))}
assert len(core)==4608
assert len({x['premise'] for x in core.values()})==2304
holds=defaultdict(list);grids=defaultdict(set)
for x in core.values():
 holds[x['premise']].append(x['focus'])
 grids[x['cell']].add(tuple(sorted(re.findall(r"[\w']+",x['premise'].lower()))))
assert all(sorted(v)==[0,1] for v in holds.values())
assert len(grids)==288 and all(len(v)==1 for v in grids.values())
assert len(rows('cv_scores'))==4608
models=['roberta','deberta','phi','qwen','olmo']
kin={'control':4608,'news':904,'alias':1536,'bridge':128,'stress':400,'tags':2048,'mixed':1152,'swapped':1152,'direct':1152,'compare':576,'windows':6}
total=0
def check(k,m,n):
 r=rows(k);meta=json.load(open('results/'+k+'.json'))
 assert len(r)==len({x['id'] for x in r})==n
 actual=Path('data/'+k.split('_')[0]+'.jsonl')
 if actual.exists():assert sha(actual)==meta['data_sha']
 assert meta['inference_sha'] in {sha('src/infer.py'),sha('src/generative.py')}
 for x in r:
  for v in ['full','isolate']:
   score=(float(x[v+'_v0'])-float(x[v+'_v1']))/(1 if m in ['roberta','deberta'] else 2)
   close(score,x[v])
 return r
for m in models:
 for d,n in kin.items():
  r=check(d+'_'+m,m,n);total+=n
  if d=='news':
   acc=mean([(1+sgn(float(x['full']))*(1-2*int(x['gold'])))/2 for x in r])
   close(acc,next(y for y in rows('dq') if y['model']==m)['acc'])
 if m in ('qwen','phi','olmo'):check('bridge_'+m+'_alt',m,128);total+=128
 d=next(x for x in rows('overview') if x['model']==m)
 g=defaultdict(dict);acc=[]
 for x in rows('control_'+m):
  data=core[x['id']];k=data['premise']
  assert int(x['gold'])==data['gold']
  pr=(1-sgn(float(x['full'])))/2
  g[k][int(x['focus'])]=(data['gold'],pr)
  acc.append(pr if data['gold'] else 1-pr)
 agree=[];conf=[];both=[];rev=[]
 for pair in g.values():
  a,u=pair[0];b,v=pair[1];diff=u*(1-v)+(1-u)*v
  if a==b:agree.append(diff)
  else:
   conf.append(diff);both.append(u*(1-v) if a else (1-u)*v);rev.append(u*(1-v) if b else (1-u)*v)
 assert len(agree)==len(conf)==1152
 for y,k in [(mean(acc),'accuracy'),(mean(agree),'false_positive'),(mean(conf),'sensitivity'),(mean(both),'correct_pair'),(mean(rev),'reverse'),(mean(agree+conf),'measured_rate')]:close(y,d[k])
 print(m,round(mean(acc),5),round(mean(agree+conf),5))
assert len(rows('cue_cells'))==40 and len(rows('calibration_folds'))==5*3*16*3
assert len(rows('model_runs'))==30
src=Path('../paper/paper.tex').read_text()
for f in ['main','actor','orient','order','interfaces','real']:
 body=Path('paper/t_'+f+'.tex').read_text().strip()
 assert body in src and len(body.splitlines())==5
assert len(set(re.findall(r'^@\w+\{(\S+?),',Path('../paper/references.bib').read_text(),re.M)))==35
print('Verified 5 models, %d model decision rows across tasks, 2304 paired policy passages, 6 primary model tables.'%total)

def match(k,m,**kwargs):
 u=[r for r in rows(k) if r['model']==m and all(str(v)==r[x] for x,v in kwargs.items())]
 assert len(u)==1
 return u[0]
for idx,m in enumerate(models):
 for cond,base,direct in [('matched','control','direct'),('mixed','mixed','direct'),('swapped','swapped','compare')]:
  lookup={r['id']:r for r in map(json.loads,open('data/'+base+'.jsonl'))}
  pair=defaultdict(dict);dm={}
  for x in rows(base+'_'+m):
   y=lookup[x['id']]
   if y['topic']%4:continue
   assert y['gold']==int(x['gold'])
   pair[y['premise']][y['focus']]=(y['gold'],sgn(float(x['full'])))
  D={r['id']:r for r in map(json.loads,open('data/'+direct+'.jsonl'))}
  for x in rows(direct+'_'+m):
   if x['kind']!=cond:continue
   y=D[x['id']]
   assert y['gold']==int(x['gold'])
   dm[y['premise']]=(y['gold'],sgn(float(x['full'])))
  assert len(pair)==576 and set(dm)==set(pair)
  for t in ['paired','direct']:
   vals=[]
   for premise,((a,u),(b,v)) in ((k,(g[0],g[1])) for k,g in pair.items()):
    y,w=dm[premise]
    assert y==int(a!=b)
    vals.append((y,(1-(u*v if t=='paired' else w))/2))
   rec=match('all_interfaces',m,form=cond,method=t)
   close(mean([p for y,p in vals]),rec['q'])
   close(mean([p if y else 1-p for y,p in vals]),rec['balanced_accuracy'])
   for flag,col in [(1,'s'),(0,'f')]:close(mean([p for y,p in vals if y==flag]),rec[col])
   pos=['matched','mixed','swapped'].index(cond)*2+int(t=='direct')
   fields=Path('paper/t_interfaces.tex').read_text().splitlines()[idx].rstrip(' \\').split(' & ')
   assert len(fields)==13
   for j,c in enumerate(['q','balanced_accuracy']):
    assert fields[1+pos+6*j]=='%.1f'%(float(rec[c])*100)
 g=defaultdict(list)
 for r in rows('control_'+m):
  if r['gold']!=r['other']:g[r['cell'],int(r['focus'])^int(r['order']),int(r['focus'])^int(r['gold'])].append(sgn(float(r['full']))==1-2*int(r['gold']))
 assert len(g)==1152 and all(len(r)==2 for r in g.values())
 p=mean([all(v) for v in g.values()])
 assert '%.1f'%(100*p)==Path('paper/t_order.tex').read_text().splitlines()[idx].split(' & ')[1]
 W=rows('windows_'+m)
 for i in range(0,6,2):
  pair=[''.join({1:'M',0:'?',-1:'E'}[sgn(float(r[k]))] for r in W[i:i+2]) for k in ['full','isolate']]
  assert '/'.join(pair) in Path('paper/t_real.tex').read_text().splitlines()[idx]
for k in ['K','K94','Kurtz','Hewitt','Phillipson','Joy','Fleming24','Fleming26']:
 assert k in src
sweep=list(csv.DictReader(open('history/results/sweep.csv',encoding='utf-8-sig')))
for doc,values in [('Joy',[79,248,280,0]),('hewitt_2026',[0,24,0,0]),('persaud',[79,183,0,0]),('levine_2026',[0,121,0,0]),('film_2026',[0,250,57,137])]:
 assert [int(r['covered_tokens']) for r in sweep if r['min_run']=='8' and r['doc']==doc and 172<=int(r['para'])<=175]==values
 assert '&'+'&'.join(map(str,values))+'\\\\' in src
assert total==68694
assert len(rows('all_interfaces'))==30 and len(rows('documentary'))==15
print('All six interfaces per system, strict success column, three document windows and five historical span counts verified.')

assert '53.6'+r'\%' in src and '94.0'+r'\%' in src
assert float(match('grammar','qwen')['earlier_detected'])==2.
assert float(match('grammar','qwen')['revised_detected'])==4.
assert 'two before correction' in src
print('Grammar sensitivity counts verified.')
