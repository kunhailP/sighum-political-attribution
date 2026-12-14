"""Audit the retrospective lexical shortcut and dependence on each historical reading."""
from design import *
import switch
def record():
 # Derived from local text. No text saved. Count one lexical feature per displayed extract.
 rows=[]
 for g,d,p in itertools.chain(switch.controlled(),switch.archival()):
  rows.append(dict(group=g,doc=d,word1=len(re.findall(r'\bprivate\b',p[0][0],re.I)),word2=len(re.findall(r'\bprivate\b',p[1][0],re.I)),answers=''.join(str(t) for s,t in p)))
 return rows
def calculate():
 lookup=load('switch_words.csv')
 assert len(lookup)==88
 out=[]
 for g in ('long','short','balanced'):
  rs=[r for r in lookup if r['group']==g]
  assert len(rs)==(72 if g=='balanced' else 8)
  for r in rs:
   z=''.join('0' if int(r['word'+k]) else '2' for k in '12')
   r['rule']=z
   assert (g=='balanced' and z=='00') or (g!='balanced' and z==r['answers'])
  for label,sub in [('all',rs),('different',[r for r in rs if len(set(r['answers']))==2])]:
   out.append(dict(group=g,subset=label,displays=len(sub),exact=sum(r['rule']==r['answers'] for r in sub),individual=sum(x==y for r in sub for x,y in zip(r['rule'],r['answers'])),questions=2*len(sub)))
 write('results/switch_lexical.csv',out)
 out=[]
 for size in ('long','short'):
  rs=[r for r in load('results/switch_pairs.csv') if r['group']==size and r['method']=='mean']
  assert len(rs)==48
  for name in sorted({r['name'] for r in rs}):
   for action in ['exclude','affirm','deny']:
    subset=[r for r in rs if action!='exclude' or r['name']!=name]
    def gold(r):
     return r['labels'].replace('2','0' if action=='affirm' else '1') if name==r['name'] else r['labels']
    out.append(dict(group=size,window=name,action=action,n=len(subset),different=sum(len(set(gold(r)))==2 for r in subset),
      both=sum(r['both']==gold(r) for r in subset),selected=sum(r['selected']==gold(r) for r in subset),affirmative_twice=sum(r['both']=='00' for r in subset)))
 write('results/switch_readings.csv',out)
if __name__=='__main__':
 import sys
 if '--source' in sys.argv:write('switch_words.csv',record())
 calculate()
