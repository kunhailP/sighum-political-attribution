"""Offline reconstruction from scored rows and cached coordinates. No external documents needed."""
from design import *
from statistics import mean
from collections import defaultdict,Counter
models=['roberta','deberta','phi','qwen','olmo']
def bit(z):
 return 1 if float(z)<0 else (0 if float(z)>0 else .5)
def xor(u,v):return u+v-2*u*v
def data(path):
 a=list(map(json.loads,(ROOT.parent/path).read_text().splitlines()))
 d={r['id']:r for r in a}
 assert len(d)==len(a)
 return d
def prior():
 forms=[('matched','control','direct'),('mixed','mixed','direct'),('swapped','swapped','compare')]
 orig={f:data(f'study/data/{f}.jsonl') for f in ['control','mixed','swapped','direct','compare']}
 log=[];stats=[];flips=[]
 for m in models:
  ref={}
  for form,f,d in forms:
   rows=defaultdict(dict)
   for v in load('../study/results/'+f+'_'+m+'.csv'):
    r=orig[f][v['id']]
    if r['topic']%4:continue
    assert int(v['gold'])==r['gold'] and r['premise'].split('. ')[r['order']].rstrip('.')==r['isolate'].rstrip('.')
    rows[r['premise']][r['focus']]=(r,bit(v['full']),bit(v['isolate']))
   direct={}
   for v in load('../study/results/'+d+'_'+m+'.csv'):
    if v['kind']!=form:continue
    r=orig[d][v['id']]
    assert int(v['gold'])==r['gold']
    assert r['premise'] not in direct
    direct[r['premise']]=r['gold'],bit(v['full'])
   assert len(rows)==576 and rows.keys()==direct.keys()
   cases=[]
   for t,pair in rows.items():
    a,u,s=pair[0];b,v,t0=pair[1];y,w=direct[t]
    assert a['gold']^b['gold']==y
    k=a['id']
    inv=tuple(a[x] for x in ('question','opt','isolate','gold','other','order'))
    if form=='matched':ref[k]=(inv,u)
    assert inv==ref[k][0]
    paired=xor(u,v);local=xor(s,t0)
    cases.append(dict(model=m,form=form,id=k,truth=y,paired=paired,direct=w,isolated=local,discord=xor(paired,w),
                      paired_correct=1-xor(y,paired),direct_correct=1-xor(y,w),iso_correct=1-xor(y,local),
                      author_flip=int(u!=ref[k][1]),strict_flip=int(u!=ref[k][1] and .5 not in (u,ref[k][1])),
                      tied=int(.5 in (u,v,w)),author_tie_either=int(.5 in (u,ref[k][1]))))
   assert sum(r['truth'] for r in cases)==288
   log.extend(cases)
   stats.append(dict(model=m,form=form,n=len(cases),**{f:round(100*mean(r[f] for r in cases),3) for f in ['paired','direct','isolated','paired_correct','direct_correct','iso_correct']},**{f:sum(r[f] for r in cases) for f in ['discord','author_flip','strict_flip','tied','author_tie_either']},hard_discord=sum(r['discord'] for r in cases if not r['tied'])))
 assert len(log)==8640
 write('results/pairs.csv',log);write('results/interfaces.csv',stats)
 for r in stats:
  if r['form']=='swapped':print(*r.values())
def scope():
 base=data('scope/items.jsonl');bucket=[];log=[]
 for m in models:
  z=defaultdict(dict)
  for v in load('../scope/results/'+m+'.csv'):
   r=base[v['id']]
   if r['kind']!='board-assembly':continue
   assert int(v['gold'])==r['gold'] and r['opt'][0].endswith(('board','committee')) and r['opt'][1].endswith('assembly')
   z[r['premise'],r['focus']//2][r['focus']%2]=(r['gold'],bit(v['full']),bit(v['isolate']),r['id'])
  assert len(z)==512
  for view,idx in [('full',1),('local',2)]:
   outcomes=Counter()
   for pair in z.values():
    a,b=pair[0],pair[1]
    if a[0]==b[0]:continue
    x,y=a[idx],b[idx]
    outcome='tie' if .5 in (x,y) else ('board' if x==y==0 else 'assembly' if x==y==1 else 'correct' if x==a[0] else 'reversed')
    log.append(dict(model=m,id=a[3],view=view,instance=a[0],rule=b[0],prediction_instance=x,prediction_rule=y,outcome=outcome))
    outcomes[outcome]+=1
   assert sum(outcomes.values())==256
   bucket.append(dict(model=m,view=view,**{o:outcomes[o] for o in ['correct','board','assembly','reversed','tie']}))
   if view=='full':print(*bucket[-1].values())
 write('results/authority.csv',bucket);write('results/authority_pairs.csv',log)
def chains():
 sizes={k:int(v['n']) for k,v in json.loads((ROOT.parent/'study/history/fingerprints.json').read_text()).items()}
 offsets={172:0,173:sizes['172'],174:sizes['172']+sizes['173']}
 runs=defaultdict(list)
 for v in load('../study/history/results/runs.csv'):
  p=int(v['p']);n=int(v['length'])
  if p in offsets and n>=4:runs[v['doc']].append((int(v['page_start']),offsets[p]+int(v['source_start']),n,p))
 sweep=load('../study/history/results/sweep.csv')
 out=[]
 for doc in regions:
  def cover(k,p):return next(int(r['covered_tokens']) for r in sweep if r['doc']==doc and int(r['min_run'])==k and int(r['para'])==p)
  for ds,dt in itertools.product((20,60,100,140),(6,12,16,24,36)):
   bag={}
   for q in sorted(runs[doc]):
    t,s,n,p=q
    prev=max([v for (a,b,c,_),v in bag.items() if 0<=t-a-c<=dt and 0<=s-b-c<=ds]+[(0,())])
    bag[q]=(n+prev[0],prev[1]+(q,))
   total,route=max(bag.values(),default=(0,()))
   v174,end174=max([v for x,v in bag.items() if x[-1]==174],default=(0,()))
   out.append(dict(doc=doc,source_gap=ds,page_gap=dt,**{f'k8_{p}':cover(8,p) for p in offsets},k4_174=cover(4,174),k6_174=cover(6,174),chain=total,end174=v174,path174='+'.join(str(x[2]) for x in end174),
                   length='+'.join(str(x[2]) for x in route),path=' '.join(f'{p}.{s-offsets[p]}@{t}' for t,s,n,p in route)))
   if ds==100 and dt==16:print(*out[-1].values())
 write('results/chains.csv',out)
if __name__=='__main__':prior();scope();chains()
