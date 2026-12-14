"""Unpack the capacity statement from a neighboring sentence. Uses only authorized local sources."""
import os,json,itertools
from pathlib import Path
from collate import ROOT,save,sha
def create():
 data=json.loads((ROOT.parent/'private/evidence.json').read_text())
 full={i:s for k,i,b,s in data if k=='diagnostic'}
 items=[]
 for v,cue,a in itertools.product('LS',('complex','difficult','numerous','removed'),range(16)):
  bits=f'{a:04b}'
  s=full[v+bits[0]+'1'+bits[3]]
  if bits[2]=='0':
   s=s[:s.index(' At that stage')]+s[s.index('in effective control.')+len('in effective control.'):]
  if bits[1]=='0':
   s=s[:s.index(' Eventually a stage')]+s[s.index('intelligently.')+len('intelligently.'):]
  if cue=='removed':s='As '+s[s.index('machines become more'):]
  else:s=s.replace('complex and',cue+' and',1)
  assert ('intelligently' in s)==(bits[1]=='1') and ('effective control' in s)==(bits[2]=='1')
  items.append((cue,f'{v}_{cue}_{bits}',bits,s))
 assert len(set(s for *_,s in items))==128
 return items
if __name__=='__main__':
 from infer import prepare,score,torch,QUESTIONS
 cases=create()
 save('probe-cases.csv',[dict(id=d,sha256=sha(s.encode())) for _,d,b,s in cases])
 os.chdir(os.environ.get('CHECKPOINT_PARENT',ROOT.parent/'study'))
 items=[]
 for j in (0,1):
  for cue,d,b,s in cases:items.append(dict(id=d+'.'+str(j),premise=s,isolate=s,question=QUESTIONS[j][1],opt=['Yes','No'],gold=1-int(b[1]),kind='diagnostic',cell=d,topic=j,frame=b,focus=1,other=0,order=0))
 for model in ('qwen','phi','olmo'):
  m,t=prepare(model);raw,info=score(m,t,model,items)
  assert info['n_unique']==512
  save('probe-'+model+'.csv',[dict(id=r['id'],yes_first=r['full_v0'],yes_second=-r['full_v1'],margin=r['full']) for r in raw])
  info.update(script=sha(Path(__file__).read_bytes()),inputs=sha((ROOT/'probe-cases.csv').read_bytes()),interface=sha((ROOT/'infer.py').read_bytes()))
  (ROOT/f'probe-{model}.json').write_text(json.dumps(info,indent=2)+chr(10))
  print(model,info['elapsed'],flush=True)
  del m,t
  torch.cuda.empty_cache()
