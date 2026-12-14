"""Reproduce the diagnostic from the stored score margins. Standard library only."""
from collate import ROOT, read, save, sha, NAMES
from statistics import mean
from itertools import product
import json,math

def sign(x): return (x>0)-(x<0)
def evaluate():
 cases={r['id']:r for r in read('cases.csv')}
 assert len(cases)==22
 aligned={r['id']:r for r in read('coverage.csv')}
 for d in NAMES:
  assert cases[d]['sha256']==aligned[d]['sha256']
  assert ''.join(aligned[d][j] for j in 'BCD')==cases[d]['BCD']
 for version in 'LS':
  assert sorted(c['BCD'] for d,c in cases.items() if d.startswith(version) and c['kind']=='diagnostic')==[f'{i:03b}' for i in range(8)]
 out=[]; predictions=[]; details=[]
 for model in ['qwen','phi','olmo']:
  meta=json.loads((ROOT/(model+'.json')).read_text())
  assert meta['inputs']==sha((ROOT/'cases.csv').read_bytes())
  assert meta['script']==sha((ROOT/'infer.py').read_bytes())
  assert meta['inference']==sha((ROOT.parent/'study/src/generative.py').read_bytes())
  assert meta['sha']==json.loads((ROOT.parent/'study/results'/('control_'+model+'.json')).read_text())['sha']
  scores=read(model+'.csv')
  assert len(scores)==132 and {x['id'] for x in scores}=={f'{d}.{j}.{i}' for d in cases for j,i in product(range(2),range(3))}
  for j in range(2):
   g={}
   for row in scores:
    d,h,i=row['id'].split('.')
    if j!=int(h):continue
    i=int(i)
    a,b,m=[float(row[k]) for k in ('yes_first','yes_second','margin')]
    assert math.isfinite(m) and (a+b)/2==m
    gold=2*int(cases[d]['BCD'][i])-1
    g[d,i]=dict(gold=gold,ans=sign(m),correct=(1+gold*sign(m))/2,disagree=int(a*b<0),tie=int(m==0),letter_tie=int(a*b==0))
   for k in ['witness','diagnostic']:
    keys=[d for d in cases if cases[d]['kind']==k]
    vals=[g[d,i] for d in keys for i in range(3)]
    row=dict(model=model,prompt=j,kind=k,n=len(vals),correct=sum(u['correct'] for u in vals),ties=sum(u['tie'] for u in vals),sensitivity=mean(u['correct'] for u in vals if u['gold']==1),specificity=mean(u['correct'] for u in vals if u['gold']==-1),order_flips=sum(u['disagree'] for u in vals),order_ties=sum(u['letter_tie'] for u in vals))
    for d in keys:
     p=''.join({1:'1',-1:'0',0:'?'}[g[d,i]['ans']] for i in range(3))
     predictions.append(dict(model=model,prompt=j,kind=k,id=d,BCD=cases[d]['BCD'],answer=p))
    if k=='diagnostic':
     pairs={'target':[],'other':[],'variant':[]}
     for v,i,a in product('LS',range(3),range(8)):
      d=v+f'{a:03b}'
      y=g[d,i]['ans']
      for h in range(3):
       mask=4>>h
       if a&mask:continue
       pairs['target' if h==i else 'other'].append(y*g[v+f'{a^mask:03b}',i]['ans']<0)
      if v=='L':pairs['variant'].append(y*g['S'+d[1:],i]['ans']<0)
     assert list(map(len,pairs.values()))==[24,48,24]
     row.update({k:sum(v) for k,v in pairs.items()})
    else:row.update({k:'' for k in ['target','other','variant']})
    for i,name in enumerate('BCD'):
     vals=[g[d,i] for d in keys]
     details.append(dict(model=model,prompt=j,kind=k,block=name,n=len(vals),fp=sum(1-u['correct'] for u in vals if u['gold']==-1),fn=sum(1-u['correct'] for u in vals if u['gold']==1)))
    out.append(row)
 save('scores.csv',out);save('predictions.csv',predictions);save('errors.csv',details)
if __name__=='__main__':evaluate()
