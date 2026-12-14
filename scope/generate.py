"""Factorial controls. No external texts, prompts or labels are required."""
from itertools import product
import json, re, collections
from pathlib import Path
DOMAINS=[
 ('the outcome of a housing application','the rules for future housing applications',('the allocation algorithm','the agency board',"the tenants' assembly")),
 ('the assignment of a work shift','the rules for future work shifts',('the scheduling system','the management committee',"the workers' assembly"))]
def grid():
 for d,p,f in product(range(2),repeat=3):
  items=DOMAINS[d]
  options=list(items[2][p:p+2])
  for vo,oo in product(range(2),repeat=2):
   block=f'{d}{p}{f}{vo}{oo}'
   for assignment in range(16):
    bits=[(assignment>>i)&1 for i in range(4)]
    order=[2*(v^vo)+(j^oo) for v in range(2) for j in range(2)]
    claims=[];qs=[];hyps=[]
    for k,b in enumerate(bits):
     v=['author','commentator'][k//2]; obj=items[k%2]
     x,y=options[b],options[1-b]
     if not f:line=f'The {v} states that {x} determines {obj}, while {y} only advises.'
     else:line=f'According to the {v}, {obj} is determined by {x} after advice from {y}.' if k%2==0 else f'According to the {v}, {obj} are determined by {x} after advice from {y}.'
     claims.append(line)
     qs.append(f'According to the {v}, which actor determines {obj}?')
     hyps.append([f'The {v} says that {a} determines {obj}.' for a in options])
    premise=' '.join(claims[j] for j in order)
    for k in range(4):
     yield dict(id=f'{block}.{assignment:02}.{k}',cell=block,topic=d,kind=['software-board','board-assembly'][p],frame=f,focus=k,gold=bits[k],other=bits[k^2],order=order.index(k),premise=premise,isolate=claims[k],question=qs[k],opt=options,hyp=hyps[k])
def validate(rows):
 assert len(rows)==len({r['id'] for r in rows})==2048
 g=collections.defaultdict(list); bag=collections.defaultdict(set)
 for r in rows:
  g[r['premise']].append(r['focus'])
  bag[r['cell']].add(tuple(sorted(re.findall(r"[a-z']+",r['premise'].lower()))))
  assert all(r['premise'].count(o)==4 for o in r['opt'])
  assert r['isolate'].index(r['opt'][r['gold']]) < r['isolate'].index(r['opt'][1-r['gold']])
  assert r['premise'].split('. ')[r['order']].rstrip('.')==r['isolate'].rstrip('.')
 assert len(g)==512 and all(sorted(x)==list(range(4)) for x in g.values())
 assert len(bag)==32 and all(len(x)==1 for x in bag.values())
if __name__=='__main__':
 rows=list(grid());validate(rows)
 Path('items.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows))
 print('512 contexts / 2048 items')
