"""Use local study checkpoints only. Extracts stay in the ignored private directory."""
import sys,os,json
from pathlib import Path
from collate import ROOT,save,read,sha
sys.path.insert(0,str(ROOT.parent/'study/src'))
from generative import prepare,score
import torch, transformers
QUESTIONS=[
 ['Does the excerpt explicitly give better results than human decisions as a reason to let machines decide more often?',
  'Does the excerpt explicitly say decisions could become too complex for people to make intelligently?',
  'Does the excerpt explicitly say that dependence would make it impracticable to turn the machines off?'],
 ['Is the following specific point stated in the supplied words? People defer because machines will perform better than people. Do not supply missing content.',
  'Is the following specific point stated in the supplied words? Necessary decisions would exceed human intellectual capacity due to their complexity. Do not supply missing content.',
  'Is the following specific point stated in the supplied words? Dependence makes shutting the machines down practically impossible. Do not supply missing content.']]
def build(cases):
 out=[]
 for j,qs in enumerate(QUESTIONS):
  for kind,name,bits,s in cases:
   for i,q in enumerate(qs):
    out.append(dict(id=f'{name}.{j}.{i}',premise=s,isolate=s,question=q,opt=['Yes','No'],gold=1-int(bits[i]),kind=kind,cell=name,topic=j,frame=bits,focus=i,other=0,order=0))
 return out
def run():
 os.chdir(os.environ.get('CHECKPOINT_PARENT',ROOT.parent/'study'))
 cases=json.loads((ROOT.parent/'private/evidence.json').read_text())
 assert [sha(s.encode()) for _,_,_,s in cases]==[r['sha256'] for r in read('cases.csv')]
 items=build(cases)
 for name in ('qwen','phi','olmo'):
  m,t=prepare(name)
  raw,meta=score(m,t,name,items)
  rows=[dict(id=r['id'],yes_first=r['full_v0'],yes_second=-r['full_v1'],margin=r['full']) for r in raw]
  assert len(raw)==132 and meta['n_unique']==264
  meta.update(torch_version=str(torch.__version__),transformers_version=transformers.__version__,script=sha(Path(__file__).read_bytes()),inference=sha((ROOT.parent/'study/src/generative.py').read_bytes()),inputs=sha((ROOT/'cases.csv').read_bytes()))
  save(name+'.csv',rows)
  (ROOT/(name+'.json')).write_text(json.dumps(meta,indent=2)+chr(10))
  print(name,meta['elapsed'],flush=True)
  del m,t
  torch.cuda.empty_cache()
if __name__=='__main__':run()
