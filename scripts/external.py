"""Offline P2 preparation. No requests, model access or billing. Python 3.12."""
import json,sys,random,hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'scope'))
from generate import grid
from reorder import reverse
from analyze import summarize

def cases():
 for name,items in [('original',grid()),('adviser',reverse())]:
  for row in items:
   for order in [0,1]:
    opaque=hashlib.sha256(f"scope-D-v1|{name}|{row['id']}|{order}".encode()).hexdigest()[:24]
    yield (opaque,(name,row['id'],order),dict(id=opaque,passage=row['premise'],question=row['question'],A=row['opt'][order],B=row['opt'][1-order],instruction="Read only the passage. Reply with just A or B."))

def evaluate(pred):
 answers={}
 for oid,(name,fid,order),_ in cases():
  a=pred[oid]
  if a not in ('A','B'):raise ValueError('Expected A or B')
  answers.setdefault((name,fid),[]).append((1 if a=='A' else -1)*(1-2*order))
 if len(pred)!=2*len(answers):raise ValueError('Wrong number of responses')
 results={}
 for name in ['original','adviser','matched_original']:
  g={}
  for (condition,fid),signs in answers.items():
   cell,a,k=fid.split('.')
   if name=='matched_original':
    if condition!='original' or ('adviser',fid) not in answers:continue
   elif condition!=name:continue
   g[cell,int(a),int(k)]=sum(signs)//2
  results[name]=summarize(g)
 return results

if __name__=='__main__':
 items=list(cases())
 assert len(items)==len(set(i[0] for i in items))==5120
 if sys.argv[1:]==['export']:
  folder=root/'private';folder.mkdir(exist_ok=True)
  path=folder/'external-v1.jsonl'
  random.Random(20261214).shuffle(items)
  path.write_text(''.join(json.dumps(x[-1])+'\n' for x in items))
  print(path,len(items),hashlib.sha256(path.read_bytes()).hexdigest())
 elif sys.argv[1:]==['test']:
  ideal={oid:'AB'[((int(key.split('.')[1])>>int(key[-1]))&1)^o] for oid,(_,key,o),_ in items}
  for x in evaluate(ideal).values():
   assert x['item_accuracy']==x['target_rate']==1 and x['within_voice_estimated']==.5 and x['object_rate']==x['voice_rate']==0
  for x in evaluate(dict.fromkeys(ideal,'A')).values():assert x['ties']==x['queries']
  print('Offline ideal-reader and fixed-letter tests passed.')
 elif len(sys.argv)==3 and sys.argv[1]=='score':
  rows=[json.loads(l) for l in Path(sys.argv[2]).read_text().splitlines()]
  answers={x['id']:x['answer'] for x in rows}
  if len(rows)!=len(answers):raise ValueError('Repeated ID')
  print(json.dumps(evaluate(answers),indent=2))
 else:raise SystemExit('Use test, export, or score private/predictions.jsonl')
