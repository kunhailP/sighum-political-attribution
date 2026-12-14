"""Exploratory check prompted by the first model's answers. Rebuild only from private files."""
from ellipsis import *
def variations():
 p=original()
 tail=re.search(r'\bAs society',p[173]).start()
 parts=[p[173][tail:],p[173],p[172]+' '+p[173]]
 assert [len(tok(s)) for s in parts]==[114,250,329]
 for i,left in enumerate(parts):
  for j,right in enumerate([gap()(0,65),gap()(0,98),p[174]]):
   assert right.startswith('On the other hand it is possible')
   for kind,marker in [('source','On the other hand'),('alternative','In an alternative scenario'),('consequence','As a direct result')]:
    new=right.replace('On the other hand',marker,1)
    assert len(tok(right))==len(tok(new))
    yield kind,str(i)+str(j),left+' '+new
 # Hold the lettered answers fixed and change only the wording of the question.
 for g,n,x in restorations():
  if g=='course' and n in 'ABCDE':yield 'baseline',n,x
 seen=set()
 for r in history():
  if r['group']=='reading' and r['doc'] in ('Joy','film_2026','hewitt_2026','sep_2019') and r['view']=='full' and r['doc'] not in seen:
   seen.add(r['doc'])
   yield 'witness',r['doc'],r['passage']
def rows():
 qs,opts=queries['R']
 for g,n,x in variations():
  for j,q in enumerate(qs+['Which description fits the two cases of machine dependence and minority control over large systems?', 'What is the structure of the discussion of dependence on machines and minority rule over large systems?']):
   yield item(g,n,'R',j,'full',x,q,opts,'-')
if __name__=='__main__':
 data=list(rows())
 assert len(data)==144
 if '--record' in sys.argv:write('boundaries.csv',map(public,data))
 assert export(data)==load('boundaries.csv')
 if '--run' in sys.argv:
  import infer,torch
  for model in ['qwen','phi','olmo']:
   infer.infer(model,data,prefix='boundary_')
   torch.cuda.empty_cache()
