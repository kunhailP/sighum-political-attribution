import sys,json,os,hashlib,csv
from pathlib import Path
from generate import grid,DOMAINS
root=Path(__file__).resolve().parent
def reverse():
 for r in grid():
  if r['topic'] or r['kind']!='software-board':continue
  b,a,k=r['id'].split('.');off=int(b[-2])*2+int(b[-1])
  lines=[]
  for i in range(4):
   f=(int(a)>>i)&1;x,y=r['opt'][f],r['opt'][1-f];v=['author','commentator'][i//2]
   o=DOMAINS[0][i%2];be=['is','are'][i%2]
   if r['frame']==0:t=f'The {v} states that while {y} only advises, {x} determines {o}.'
   else:t=f'According to the {v}, after advice from {y}, {o} {be} determined by {x}.'
   assert t.index(y)<t.index(x)
   lines.append(t)
  r['premise']=' '.join(lines[i^off] for i in range(4))
  r['isolate']=lines[int(k)]
  assert r['premise'].split('. ')[r['order']].rstrip('.')==r['isolate'].rstrip('.')
  yield r
def run():
 sys.path.insert(0,str(root.parent/'study/src'))
 from generative import prepare,score,digest
 os.chdir(os.environ.get('CHECKPOINT_PARENT',str(root.parent/'study')))
 for key in ['roberta','deberta','qwen','phi','olmo']:
  m,t=prepare(key)
  items=list(reverse())
  assert len(items)==512
  rows,meta=score(m,t,key,items)
  meta.update(runner_sha=digest(__file__),data_sha=hashlib.sha256(json.dumps(items,sort_keys=True).encode()).hexdigest(),model_code_sha=digest(root.parent/'study/src/generative.py'))
  with (root/'results'/f'front_{key}.csv').open('w',newline='') as f:
   w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
  (root/'results'/f'front_{key}.json').write_text(json.dumps(meta,indent=2)+'\n')
  del m,t
if __name__=='__main__':run()
