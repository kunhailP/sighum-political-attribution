"""Make the current anonymous draft from C and scope tables."""
from pathlib import Path
import csv,re
root=Path(__file__).resolve().parents[1]
rows=list(csv.DictReader((root/'scope/summary.csv').open()))
assert [r['model'] for r in rows]==['roberta','deberta','phi','qwen','olmo']
body=[]
for name,r in zip(['RoBERTa','DeBERTa','Phi-4','Qwen3','OLMo 3'],rows):
 body.append(' & '.join([name]+['%.1f'%(100*float(r[k])) for k in ['target_rate','object_rate','voice_rate','both_rate','within_voice_estimated']])+r' \\')
def supply(m):
 if m[1]=='t_scope':return '\n'.join(body)
 return (root/'study/paper'/(m[1]+'.tex')).read_text().strip()
p=root/'paper'
s=re.sub(r'\\input\{(t_\w+)\}',supply,(p/'template.in').read_text())
(p/'paper.tex').write_text(s)
