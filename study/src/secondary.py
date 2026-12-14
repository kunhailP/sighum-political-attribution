"""Secondary diagnostic. Private extracts are read in place. No historical text in portable distribution."""
from pathlib import Path
import csv,json,hashlib,re,unicodedata,sys,itertools
from data import dump,TOPICS
from bs4 import BeautifulSoup
def fnv(s):
 h=14695981039346656037
 for c in s:h=((h^ord(c))*1099511628211)&((1<<64)-1)
 return 'fnv64-%016x'%h
def anchors(path):
 b=Path(path).read_bytes()
 t=unicodedata.normalize('NFKC',BeautifulSoup(b,'html.parser').get_text(' ',strip=True)).lower()
 ts=re.findall('[a-z0-9]+',t)
 ref=json.loads(Path('data/fingerprints.json').read_text())
 pieces=[]
 for p,i,j in [(173,213,223),(174,41,56)]:
  tgt=ref[str(p)]['bigram'][i:j-1]
  bg=[fnv(a+' '+b) for a,b in zip(ts,ts[1:])]
  loc=next(n for n,x in enumerate(bg) if x==tgt[0] and bg[n:n+len(tgt)]==tgt)
  pieces.append(' '.join(ts[loc:loc+j-i]))
 return pieces
gloss=[
 'The commentary gives final authority to {x} and an advisory role to {y}.',
 'The commentary says that {y} has influence but that {x} has the last word.',
 'The commentary describes {x} as the ultimate decision maker and {y} as an adviser.',
 'In the commentary, {y} is consulted before {x} makes the final choice.',
 'According to the commentary, control rests with {x} even if {y} offers guidance.',
 'The commentary assigns an advisory role to {y} and full control to {x}.',
 'For the commentary, {x} has the power to overrule any recommendation from {y}.',
 'The commentary argues that the recommendations of {y} are subject to a final ruling by {x}.']
def build(pieces,name='bridge'):
 R=[]
 for f in range(8):
  for a,b,focus,reverse in itertools.product(range(2),repeat=4):
   opt=['the machines','a small elite']
   src='The excerpt reads: "'+pieces[a]+ '."'
   gl=gloss[f].format(x=opt[b],y=opt[1-b])
   for sing,pl in [('has','have'),('is','are'),('makes','make'),('offers','offer')]:gl=gl.replace('the machines '+sing+' ','the machines '+pl+' ')
   texts=[src,gl]
   role=['excerpt','commentary'][focus]
   gold=[a,b][focus]
   R.append(dict(id=f'B{f}.{a}{b}{focus}{reverse}',cell=f'B{f}',kind='bridge',topic=0,frame=f,focus=focus,gold=gold,other=1-gold if a!=b else gold,order=reverse^focus,
    premise=' '.join(texts[::1-2*reverse]),isolate=texts[focus],question=f'According to the {role}, who or what has ultimate control?',opt=opt,hyp=[f"The {role} says that {x} {('have' if x==opt[0] else 'has')} ultimate control." for x in opt]))
 dump(name,R)
def mask():
 rows=[]
 for l in open('data/control.jsonl'):
  x=json.loads(l)
  if x['kind']!='ME':continue
  s=json.dumps(x)
  for orig,new in zip(x['opt'],['the first unit','the second unit']):
   new=new.replace('first','amber').replace('second','indigo')
   s=s.replace(orig,new).replace('T'+orig[1:],'T'+new[1:])
  x=json.loads(s);x['kind']='alias'
  assert all(x['premise'].lower().count(o)==2 for o in x['opt'])
  rows.append(x)
 dump('alias',rows)
if __name__=='__main__':
 mask()
 if len(sys.argv)>1:build(anchors(sys.argv[1]))

