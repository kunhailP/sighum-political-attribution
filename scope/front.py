from analyze import *
from reorder import reverse
def front():
 data=list(reverse());ids={x['id'] for x in data};out=[]
 h=hashlib.sha256(json.dumps(data,sort_keys=True).encode()).hexdigest()
 for m in ['roberta','deberta','phi','qwen','olmo']:
  info=json.load((here/'results'/f'front_{m}.json').open())
  assert info['data_sha']==h and info['runner_sha']==sha(here/'reorder.py') and info['model_code_sha']==sha(here.parent/'study/src/generative.py')
  assert info['sha']==json.load((here/'results'/f'{m}.json').open())['sha']
  for p in ['','front_']:
   rows=[r for r in load(here/'results'/f'{p}{m}.csv') if r['id'] in ids]
   assert len(rows)==512 and {r['id'] for r in rows}==ids
   for view in ['full','isolate']:
    g={}
    for row in rows:
     b,a,k=row['id'].split('.');v0=float(row[view+'_v0']);v1=float(row[view+'_v1'])
     assert abs((v0-v1)/(1 if m in ['roberta','deberta'] else 2)-float(row[view]))<1e-10
     g[b,int(a),int(k)]=sign(float(row[view]))
    r=summarize(g)
    out.append(dict(model=m,view=view,order='adviser-first' if p else 'decider-first',**r))
    if view=='full':print(m,p,*[round(100*r[k],1) for k in ['item_accuracy','object_rate','voice_rate','target_rate','within_voice_estimated']])
 write(here/'front.csv',out)
if __name__=='__main__':front()
