"""Run offline. Exports logits in semantic order for every answer permutation."""
from design import *
import sys,os,time,torch,transformers
sys.path.insert(0,str(ROOT.parent/'study'/'src'))
from generative import prepare
@torch.inference_mode()
def infer(key,rows,prefix=""):
 os.chdir(Path(os.environ['CHECKPOINT_PARENT']).resolve())
 m,t=prepare(key)
 assert [t.encode(x,add_special_tokens=False) for x in 'ABC']==[[32],[33],[34]]
 info=json.loads(Path(f'models/{key}/hf_info.json').read_text())
 work=sorted({prompt(r,p) for r in rows for p in perms},key=lambda s:(len(s),s))
 out={};n=0;peak=0;start=time.time()
 print(key,len(work),flush=True)
 for i in range(0,len(work),24):
  seq=work[i:i+24]
  text=[t.apply_chat_template([dict(role='user',content=x)],tokenize=False,add_generation_prompt=True) for x in seq]
  x=t(text,padding=True,return_tensors='pt',add_special_tokens=False)
  peak=max(peak,x.input_ids.shape[1]);n+=int(x.attention_mask.sum())
  z=m(**x.to('cuda:0'),logits_to_keep=1,use_cache=False).logits[:,-1,32:35].float()
  assert torch.isfinite(z).all()
  out.update(zip(seq,z.tolist()))
  if i%1200==0:print(i,round(time.time()-start,1),peak,flush=True)
 def records():
  for r in rows:
   for p in perms:
    x=prompt(r,p);v=out[x]
    yield public(r)|dict(order=''.join(map(str,p)),input_sha=sha(x),**{f's{j}':v[p.index(j)] for j in range(3)})
 write('results/'+prefix+key+'.csv',records())
 meta=dict(model=info['id'],revision=info['sha'],gpu=torch.cuda.get_device_name(),torch=torch.__version__,transformers=transformers.__version__,tokens=n,peak=peak,inputs=len(work),seconds=round(time.time()-start,1),design=sha((ROOT/'design.py').read_bytes()),inference=sha(Path(__file__).read_bytes()))
 (ROOT/'results'/f'{prefix}{key}.json').write_text(json.dumps(meta,indent=2)+'\n')
 print(meta,flush=True)
if __name__=='__main__':
 check()
 rows=list(grid())+list(history())
 assert list(map(public,rows[len(list(grid())):])) and [{k:str(v) for k,v in public(r).items()} for r in rows if r['group']!='grid']==load('windows.csv')
 for key in sys.argv[1:] or ['qwen','phi','olmo']:
  infer(key,rows)
  torch.cuda.empty_cache()
