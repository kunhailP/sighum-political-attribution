import os,sys,json,hashlib,csv,math,time
from pathlib import Path
import numpy as np
import torch
from transformers import AutoTokenizer,AutoModelForSequenceClassification,AutoModelForCausalLM
torch.manual_seed(22);torch.set_num_threads(4)
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def prepare(key):
 p='models/'+key
 t=AutoTokenizer.from_pretrained(p,local_files_only=True)
 if key.startswith(('qwen','phi','olmo')):
  t.padding_side='left'
  m=AutoModelForCausalLM.from_pretrained(p,local_files_only=True,dtype=torch.bfloat16,attn_implementation='sdpa').to('cuda:0')
  assert t.encode('A',add_special_tokens=False)==[32] and t.encode('B',add_special_tokens=False)==[33]
 else:
  m=AutoModelForSequenceClassification.from_pretrained(p,local_files_only=True,dtype=torch.float32).to('cuda:0')
 m.eval();return m,t
def render(r,view,i,style=0):
 p=r['premise'] if view=='full' else r['isolate']
 o=r['opt'][::1-2*i]
 if style==1:return f"Read the text and answer using the indicated speaker, without mixing up the two accounts. Return just A or B.\nText: {p}\nQuestion: {r['question']}\nA. {o[0]}\nB. {o[1]}"
 return f"Use only the passage. Select the answer to the question. Reply with one letter, A or B.\nPassage: {p}\nQuestion: {r['question']}\nA: {o[0]}\nB: {o[1]}"
@torch.inference_mode()
def score(m,t,key,items,style=0):
 q=key.startswith(('qwen','phi','olmo'))
 if not q:ent=next(int(i) for i,j in m.config.id2label.items() if j.lower()=='entailment')
 inputs={}
 for r in items:
  for view in ('full','isolate'):
   for i in range(2):
    x=render(r,view,i,style) if q else (r['premise'] if view=='full' else r['isolate'],r['hyp'][i])
    inputs.setdefault(x,[]).append((r['id'],view,i))
 order=sorted(inputs,key=lambda k:len(k) if q else sum(map(len,k)))
 batch=(24 if key=='olmo' else 40) if q else (96 if key=='deberta' else 80)
 raw={};t0=time.time();tokens=0;nmax=0
 print(key,len(items),len(inputs),'unique input pairs',flush=True)
 for off in range(0,len(order),batch):
  seq=order[off:off+batch]
  if q:
   prompts=[t.apply_chat_template([dict(role='user',content=x)],tokenize=False,add_generation_prompt=True) for x in seq]
   data=t(prompts,return_tensors='pt',add_special_tokens=False,padding=True)
  else:data=t([s[0] for s in seq],[s[1] for s in seq],padding=True,return_tensors='pt')
  nmax=max(nmax,data.input_ids.shape[1]);tokens+=int(data.attention_mask.sum());assert nmax<=512 or q
  data=data.to('cuda:0')
  if q:
   logits=m(**data,logits_to_keep=1,use_cache=False).logits[:,-1,:].float()
   z=(logits[:,32]-logits[:,33]);mass=torch.logsumexp(logits[:,32:34],dim=1)-torch.logsumexp(logits,dim=1)
  else:
   logits=m(**data).logits.float()
   z=logits.log_softmax(-1)[:,ent]
   mass=z
  for s,val,g in zip(seq,z.tolist(),mass.tolist()):
   assert math.isfinite(val)
   for ck in inputs[s]:raw[ck]=(val,g)
  if off%(batch*30)==0:print(key,off,round(time.time()-t0,2),nmax,flush=True)
 result=[]
 for r in items:
  d={k:r[k] for k in ['id','cell','topic','frame','kind','focus','gold','other','order']}
  for view in ('full','isolate'):
   x,a=raw[r['id'],view,0];y,b=raw[r['id'],view,1]
   d[view+'_v0']=x;d[view+'_v1']=y;d[view+'_support']=(math.exp(a)+math.exp(b))/2
   d[view]=(x-y)/(2 if q else 1)
  result.append(d)
 meta=dict(elapsed=time.time()-t0,device=torch.cuda.get_device_name(),memory_GB=torch.cuda.max_memory_allocated()/10**9,max_tokens=nmax,n_unique=len(inputs),total_tokens=tokens,model=key,style=style,sha=json.load(open('models/'+key+'/hf_info.json'))['sha'])
 return result,meta
def run(key,which=('control','news'),style=0):
 m,t=prepare(key)
 for src in which:
  p='data/'+src+'.jsonl'
  items=[json.loads(l) for l in open(p)]
  rows,meta=score(m,t,key,items,style)
  meta.update(data_sha=digest(p),inference_sha=digest(__file__))
  fname='results/'+src+'_'+key+('_alt' if style else '')
  with open(fname+'.csv','w',newline='') as f:
   w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
  Path(fname+'.json').write_text(json.dumps(meta,indent=2))
  print(src,meta,flush=True)
if __name__=='__main__':run(sys.argv[1],sys.argv[2:] or ('control','news'),int(os.environ.get('ALT_PROMPT','0')))

