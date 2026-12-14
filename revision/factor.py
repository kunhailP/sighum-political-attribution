"""Exploratory wording audit after inspecting the first Qwen and Phi summaries."""
from extra import *
def cases():
 d=extract()
 texts={r['doc']:r['passage'] for r in history() if r['group']=='reading' and r['view']=='full'}
 texts.update({k:d[k] for k in ['body','appendix']})
 for doc,s in texts.items():
  code=(readings|codes).get(doc,'2222')
  for a,y in zip('RH',code):
   q0,op0=questions[a]
   q1,op1={
      'R':('How does the writer connect the two cases, if both are discussed?',
           ['The writer sets the elite case apart from the machine case','The writer says the machine case leaves people at the mercy of an elite',U]),
      'H':('Which description of supervision is stated in the account of decisions by machines?',
           ['Even supervised machines can make people dependent','The text specifies decisions with no human supervision',U])}[a]
   for q,op in itertools.product(range(2),repeat=2):
    yield item('factor',doc,a,q,['original','recast'][op],s,[q0[0],q1][q],[op0,op1][op],int(y))
def cues():
 data=[]
 for r in cases():
  if r['style'] or r['view']=='recast':continue
  s=r['passage'].lower()
  if r['axis']=='R':
   y=0 if 'elite' in s and any(k in s for k in ('on the other hand','alternate scenario','but even if')) else 1 if 'elite' in s and 'leaving' in s else 2
  else:
   y=0 if 'even if we retain oversight' in s else 1 if 'without human oversight' in s else 2
  data.append(dict(doc=r['doc'],axis=r['axis'],target=r['target'],pred=y,correct=int(y==r['target'])))
 write('results/cues.csv',data)
if __name__=='__main__':
 items=list(cases())
 if '--run' not in __import__('sys').argv:
  write('factors.csv',map(public,items));cues()
 else:
  assert [{k:str(x) for k,x in public(r).items()} for r in items]==load('factors.csv')
  import infer,torch
  for k in ('qwen','phi','olmo'):
   infer.infer(k,items,prefix='factor_')
   torch.cuda.empty_cache()
