"""Finite factorial diagnostic. Stable item ids. No text from the manifesto is used to generate stimuli."""
import json, csv, re, itertools, hashlib, random
from pathlib import Path
from collections import Counter
from itertools import product
TOPICS=[
 ("housing applications","allocation algorithm","agency board","tenants' assembly"),
 ("work schedules","scheduling system","management committee","workers' assembly"),
 ("school placements","placement engine","executive council","parents' assembly"),
 ("water allocations","automation system","utility board","residents' assembly"),
 ("scholarship awards","ranking algorithm","foundation board","students' assembly"),
 ("bus routes","routing system","transit board","riders' assembly"),
 ("platform rules","moderation algorithm","corporate board","users' assembly"),
 ("farm grants","scoring system","ministry panel","farmers' assembly"),
 ("library acquisitions","selection algorithm","trustee board","readers' assembly"),
 ("street repairs","planning system","city executive","neighborhood assembly"),
 ("park improvements","budget algorithm","planning board","local assembly"),
 ("course assignments","matching algorithm","executive board","instructors' assembly")]
# Each realization uses exactly one occurrence of each candidate, one controls, one advises.
FRAMES=[
 'The {v} writes that the {x} makes the final decision on {z}, while the {y} only advises.',
 'The {v} notes that the {y} can advise on {z}, but the {x} has the final say.',
 'According to the {v}, the final decision on {z} is made by the {x} after advice from the {y}.',
 'In the account of the {v}, advice on {z} comes from the {y} and the binding decision comes from the {x}.',
 '"The {x} settles the issue of {z} after consulting the {y}," the {v} states.',
 '"The {y} can recommend changes to {z}, but the {x} alone can decide," says the {v}.',
 'The {v} assigns the last word on {z} to the {x} and an advisory role to the {y}.',
 'The {v} describes the {y} as an adviser on {z} and the {x} as the sole decision maker.']
V=['author','reviewer']
PAR={'ME':(0,1),'MP':(0,2),'EP':(1,2)}
def dump(name,rows):
 with Path(f'data/{name}.jsonl').open('w') as f:
  for r in rows:f.write(json.dumps(r,ensure_ascii=False)+'\n')
 print(name,len(rows))
def make():
 R=[]
 for t,(z,*actors) in enumerate(TOPICS):
  for frame,kind in product(range(len(FRAMES)),PAR):
   opt=['the '+actors[i] for i in PAR[kind]]
   cell=f'{t:02}.{frame}.{kind}'
   for focus in [0,1]:
    voice=V[focus]
    ask=f"According to the {voice}, which body or system makes the final decision on {z}?"
    hyp=[f'The {voice} says that {o} has final authority over {z}.' for o in opt]
    tokens=set()
    for gold,other,order in product(range(2),repeat=3):
     lines=[FRAMES[frame].format(x=opt[a][4:],y=opt[1-a][4:],v=v,z=z) for a,v in zip([gold,other],[voice,V[1-focus]])]
     full=' '.join(lines[::1-2*order])
     tokens.add(tuple(sorted(re.findall(r"[\w']+",full.lower()))))
     assert full.lower().count(opt[0])==full.lower().count(opt[1])==2
     assert all(line.count(voice)==(1-i) for i,line in enumerate(lines))
     r={'id':f'{cell}.{focus}{gold}{other}{order}','cell':cell,'topic':t,'frame':frame,'kind':kind,'focus':focus,'gold':gold,'other':other,'order':order,'premise':full,'isolate':lines[0],'question':ask,'opt':opt,'hyp':hyp}
     R.append(r)
    assert len(tokens)==1
 assert len(R)==len({r['id'] for r in R})==4608
 dump('control',R)
def quote():
 s=Path('data/truecased.txt').read_bytes()
 assert hashlib.sha1(b'blob '+str(len(s)).encode()+b'\0'+s).hexdigest()=='1a025a4b01383feca99853be108ab27351dfdbc1'
 rows=[];seen=set();exclusions=Counter()
 for idx,para in enumerate(re.split(r'\n\s*\n',s.decode().strip())):
  ts,tags=zip(*(l.split() for l in para.splitlines() if l.strip()))
  S=[i for i,k in enumerate(tags) if k=='B-Speaker'];Q=[i for i,k in enumerate(tags) if k in ['B-LeftSpeaker','B-RightSpeaker']]
  if len(S)!=1 or len(Q)!=1 or 'B-Unknown' in tags:continue
  i,j=S[0],Q[0];a=i+1;b=j+1
  while a<len(tags) and tags[a]=='I-Speaker':a+=1
  while b<len(tags) and tags[b]=='I-'+tags[j][2:]:b+=1
  if len(ts)>70 or len(ts)<15 or not (8<=b-j<=30):continue
  span=' '.join(ts[i:a]);q=' '.join(ts[j:b]); raw=' '.join(ts)
  if not re.fullmatch(r'[A-Z][a-z]+(?: [A-Z][a-z]+){1,2}',span):continue
  if not ((i<j)==(tags[j]=='B-LeftSpeaker')):continue
  if q.lower() in seen or span.lower() in seen:continue
  if any(raw.lower().split().count(h.lower())>1 for h in ts[i:a]):continue
  if re.search(r'\b(arden|blair|rifle|gun|bomb|weapon|missile|shoot|kill|attack|rape|suicide|murder)\w*\b',raw.lower()):continue
  seen.update([q.lower(),span.lower()])
  rows.append((idx,' '.join(ts[:i])+' @S@ '+' '.join(ts[a:]),q,'L' if i<j else 'R'))
 print('eligible named speakers',len(rows))
 random.Random(20261214).shuffle(rows)
 R=[];units=[]
 for pair in range(min(256,len(rows)//2)):
  A,B=rows[2*pair:2*pair+2]
  names=['Arden','Blair']
  P=[x[1].replace('@S@',v).strip() for x,v in zip([A,B],names)]
  units.append({'pair':pair,'block_a':A[0],'block_b':B[0],'orient_a':A[3],'orient_b':B[3]})
  for focus,order in product(range(2),repeat=2):
   q=[A,B][focus][2]
   r=dict(id=f'q{pair:03}.{focus}{order}',cell=f'q{pair:03}',topic=pair,frame=[A,B][focus][3],kind='DQ',focus=focus,gold=focus,other=1-focus,order=order,premise=' '.join([P[focus],P[1-focus]][::1-2*order]),isolate=P[focus],question='Who is quoted as saying "'+q+'"?',opt=names,hyp=[v+' said "'+q+'".' for v in names])
   R.append(r)
 dump('news',R)
 with open('data/blocks.csv','w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(units[0]));w.writeheader();w.writerows(units)
if __name__=='__main__':make();quote()

