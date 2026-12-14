"""Use the original local scoring code unchanged. Run from scope/ with the installed checkpoints."""
from pathlib import Path
import os,sys,json,csv,hashlib
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent/'study/src'))
from generative import prepare,score,digest
os.chdir(os.environ.get('CHECKPOINT_PARENT',str(root.parent/'study')))
p=root/'items.jsonl'
for key in sys.argv[1:]:
 m,t=prepare(key)
 rows,meta=score(m,t,key,[json.loads(r) for r in p.read_text().splitlines()])
 meta.update(data_sha=digest(p),runner_sha=digest(__file__),model_code_sha=digest(root.parent/'study/src/generative.py'))
 with (root/'results'/f'{key}.csv').open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
 (root/'results'/f'{key}.json').write_text(json.dumps(meta,indent=2)+'\n')
 print(key,meta['elapsed'],flush=True)
 del m,t
 import torch
 torch.cuda.empty_cache()
