"""Generate new tables and ancillary checks directly from component margins."""
import csv,json,hashlib,sys
from pathlib import Path
from statistics import mean
def read(k):return list(csv.DictReader(open('results/'+k+'.csv')))
def prob(score):return 1. if float(score)<0 else 0. if float(score)>0 else 0.5
def write(k,rs):
 if not rs:return
 with open('results/'+k+'.csv','w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rs[0]));w.writeheader();w.writerows(rs)
def signed(v):return 'E' if float(v)<0 else 'M' if float(v)>0 else '?'
def rate(rr):
 f=mean(x['p'] for x in rr if not x['d'])
 s=mean(x['p'] for x in rr if x['d'])
 q=mean(x['p'] for x in rr)
 assert abs((s+f)/2-q)<1e-9
 return dict(n=len(rr),f=f,s=s,q=q,balanced_accuracy=.5*(1+s-f))
def pairs(key,model,topics=None):
 rows=read(key+'_'+model)
 data={r['id']:r for r in map(json.loads,open('data/'+key+'.jsonl'))}
 g={}
 for x in rows:
  y=data[x['id']]
  if topics and y['topic'] not in topics:continue
  assert y['gold']==int(x['gold'])
  g.setdefault(y['premise'],{})[y['focus']]=(y['gold'],prob(x['full']))
 v=[]
 for j in g.values():
  a,p=j[0];b,q=j[1]
  v.append(dict(d=int(a!=b),p=p+q-2*p*q,both=(p if a else 1-p)*(q if b else 1-q)))
 return v
def tab(rows):return '\n'.join([' & '.join(r)+r' \\' for r in rows])+'\n'
def main(strict):
 r=[];panels=[];t=[];u=[];core=[];v=[];ledger=[]
 for m,n in [('roberta','RoBERTa'),('deberta','DeBERTa'),('phi','Phi-4'),('qwen','Qwen3'),('olmo','OLMo 3')]:
  if Path('results/windows_'+m+'.csv').exists():
   W=read('windows_'+m)
   assert [i['id'] for i in W]==[a+str(b) for a in ['Joy','hewitt_2026','film_2026'] for b in range(2)]
   line=[n]
   for i in [0,2,4]:
    code=[''.join(signed(k[v]) for k in W[i:i+2]) for v in ('full','isolate')]
    line.append('/'.join(code))
    panels.append(dict(model=m,doc=W[i]['cell'],full=code[0],local=code[1]))
   u.append(line);print(line)
  if not Path('results/direct_'+m+'.csv').exists():continue
  ds=read('direct_'+m)
  line=[n]
  for task,file in [('matched','control'),('mixed','mixed')]:
   pv=pairs(file,m,[0,4,8]);dv=[dict(d=int(x['gold']),p=prob(x['full'])) for x in ds if x['kind']==task]
   assert len(pv)==len(dv)==576
   for method,y in [('paired',pv),('direct',dv)]:
    z=rate(y)
    o=mean(x['both'] for x in y if x['d']) if method=='paired' else ''
    r.append(dict(model=m,form=task,method=method,**z,orientation=o))
    line.extend(['%.1f'%(100*z[k]) for k in ('q','balanced_accuracy')])
  t.append(line)
  print('compare',line)
  A=pairs('control',m);S=rate(A);f,s=S['f'],S['s']
  e=f/(1-s+f)
  core.append(dict(model=m,**S,break_even=e))
  if Path('results/calibration_folds.csv').exists():
   F=[x for x in read('calibration_folds') if x['model']==m and x['mode']=='full' and float(x['prevalence'])==.5]
   assert len(F)==16
   clip=lambda q:max(0,min(1,float(q)))
   v.append(dict(model=m,raw=mean(float(x['raw_abs']) for x in F),unconstrained=mean(float(x['corr_abs']) for x in F),bounded=mean(abs(clip(x['corrected'])-.5) for x in F),out_of_range=sum(int(x['outside']) for x in F)))
  for k in ['mixed','direct','windows']:
   file=Path('results/'+k+'_'+m+'.json')
   if file.exists():
    meta=json.loads(file.read_text())
    ledger.append(dict(model=m,task=k,**{j:meta[j] for j in ['sha','inference_sha','data_sha','n_unique','total_tokens']}))
 if strict:
  assert len(t)==len(u)==len(v)==5 and len(ledger)==15
  Path('paper/t_comp.tex').write_text(tab(t));Path('paper/t_real.tex').write_text(tab(u))
  write('interfaces',r);write('documentary',panels);write('balance',core);write('bounded',v);write('additional_runs',ledger)
 print('crossovers',[round(i['break_even']*100,2) for i in core]);print('bounded',v)
if __name__=='__main__':main('--preview' not in sys.argv)
