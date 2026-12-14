"""Balanced three-way role controls, and bounded reading of documented windows."""
import itertools, csv, re, hashlib, json, unicodedata, collections
from pathlib import Path
ROOT=Path(__file__).resolve().parent
DATA=ROOT.parent/'private'/'sources'
def load(p):
 with open(ROOT/p,encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def write(p,rows):
 rows=list(rows)
 with open(ROOT/p,'w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n');w.writeheader();w.writerows(rows)
def sha(x):return hashlib.sha256(x if isinstance(x,bytes) else x.encode()).hexdigest()
perms=list(itertools.permutations(range(3)))
roles=['author','reviewer','editor']
settings=[('residents','housing','thermostats'),('workers','scheduling','terminals'),('students','enrolment','tablets')]
U='Unspecified in this passage'
def make(a,g):
 p,d,x=settings[g]
 if a=='A':
  common=f'After {p} delegated {d} decisions to a program,'
  return ([common+f' they {s}.' for s in ['can still make those decisions themselves','can no longer make those decisions themselves','receive a monthly activity report']],
  ['According to the {}, can people resume deciding for themselves?', 'What does the {} report about taking back the delegated decisions?'],
  ['People can resume deciding','People cannot resume deciding',U])
 if a=='B':
  common=f'The {p} operate their own {x}, and '
  return ([common+s+f' the central {d} system.' for s in ['the board controls','they also control','the report describes']],
  ['According to the {}, who controls the central system?','Who does the {} identify as running the shared system?'],
  ['The board','The users',U])
 common=f'The {p} are content with the managed {d} service'
 return ([common+s+'.' for s in [', and they remain free',', yet they are no longer free',', and they receive regular updates']],
 ['According to the {}, are these people free?', 'How does the {} explicitly assess the freedom of the people described?'],
 ['They are free','They are not free',U])
def item(group,doc,axis,style,view,passage,q,options,target):
 return dict(group=group,doc=doc,axis=axis,style=style,view=view,passage=passage,question=q,options=options,target=target)
def grid():
 for a,g in itertools.product('ABC',range(3)):
  statements,qs,options=make(a,g)
  for k,perm in enumerate(perms):
   # Fix the sequence of speakers. Every relation occupies every slot equally often.
   lines=[f'The {v} writes, "{statements[z]}"' for v,z in zip(roles,perm)]
   for i,v in enumerate(roles):
    for style,q in enumerate(qs):
     for view,s in [('full',' '.join(lines)),('deleted',' '.join(lines[:i]+lines[i+1:])),('blank',''),('local',lines[i])]:
      yield item('grid',f'{a}{g}{k}.{i}',a,style,view,s,q.format(v),options,perm[i] if view in ('full','local') else 2)
# Half-open, zero-based HTML p-tag intervals.
regions={'Joy':(6,9),'sep_2019':(182,184),'hewitt_2026':(8,9),'safi_2023':(8,9),
'metz':(24,26),'tudum':(18,19),'tinline':(24,26),'levine_2026':(20,23),'persaud':(18,20),'film_2026':(17,25)}
# R separated/linked/unspecified, H despite supervision/expressly absent/unspecified,
# V private permission/prohibition/unspecified, W free/unfree/unspecified with contentment.
readings=dict(Joy='0101',sep_2019='0022',hewitt_2026='1222',film_2026='0222',persaud='2122')
questions={
 'R':(['How are reliance on machine decisions and exposure to a ruling minority related here?',
       'What relationship does the passage itself mark between machine decision dependence and vulnerability to elite power?'],
      ['Distinguished as alternative scenarios','Dependence leaves people vulnerable to a ruling minority',U]),
 'H':(['What does the passage explicitly say about human oversight in the scenario where machines make decisions for people?',
       'What qualification about supervision is explicitly attached to machines deciding for people?'],
      ['Dependence can arise even with human oversight','The machines decide without human oversight',U]),
 'V':(['What does the passage explicitly say about ordinary individuals controlling their own private devices?',
       'Which possibility for personal equipment is specifically stated for ordinary people?'],
      ['They may retain control of their own devices','They cannot control their own devices',U]),
 'W':(['How free does the passage explicitly say people may be when they are happy under managed conditions?',
       'What is the stated judgment about the freedom of people made content by those in charge?'],
      ['They are free','They are not free',U])}
def history():
 import bs4
 docs={}; ps={}
 for r in load('../study/history/results/pages.csv'):
  d=r['doc'];raw=(DATA/(d+'.html')).read_bytes()
  assert sha(raw)==r['sha256'],d
  html=bs4.BeautifulSoup(raw,'html.parser')
  ps[d]=[' '.join(t.get_text(' ',strip=True).split()) for t in html.select('p')]
  docs[d]=unicodedata.normalize('NFKC',html.get_text(' ',strip=True))
  assert len(re.findall('[A-Za-z0-9]+',docs[d]))==int(r['tokens'])
  a,b=regions[d]; s=' '.join(ps[d][a:b])
  for axis,key in zip('RHVW',readings.get(d,'2222')):
   qs,opt=questions[axis]
   for i,q in enumerate(qs):
    for view,txt in [('full',s),('blank','')]:
     yield item('reading',d,axis,i,view,txt,q,opt,int(key) if view=='full' else 2)
 for d,start,end,label in [('Joy',6,8,'2122'),('Joy',8,9,'2201'),('film_2026',17,23,'2222'),('film_2026',23,25,'2222')]:
  # Fragment labels for R are intentionally withheld when antecedents are removed.
  for axis,key in zip('RHVW',label):
   qs,opt=questions[axis]
   for i,q in enumerate(qs):
    yield item('fragment',d+str(start),axis,i,'local',' '.join(ps[d][start:end]),q,opt,'-' if axis=='R' else int(key))
 # Reconstruct the old six questions exactly. Deletion removes a whole indexed interval.
 for r in load('../study/results/windows_manifest.csv'):
  d=r['doc'];t=docs[d];ms=list(re.finditer('[A-Za-z0-9]+',t))
  def cut(u,v):return t[ms[u].start():ms[v-1].end()] if u<v else ''
  a,b,c,h=map(int,[r['begin'],r['end'],r['loc_begin'],r['loc_end']])
  s=cut(a,b);loc=cut(c,h);j=int(r['focus'])
  assert sha(s)==r['sha256'] and sha(loc)==r['local_sha256']
  q=['Whom or what do people let make more of their decisions?','Who or what controls the large systems people rely on?'][j]
  opt=['the machines','a tiny elite',U]
  for v,p,z in [('full',s,j),('local',loc,j),('deleted',(cut(a,c)+' '+cut(h,b)).strip(),2),('blank','',2)]:
   # Deleting a span can leave inferential clues. Targets mean locally explicit support.
   yield item('archive',d,'DS'[j],0,v,p,q,opt,z)
 # Minimal pairs model the two relations in the old questions, with grammatical swaps.
 for swap in [0,1]:
  a,b=['the machines','a tiny elite'][::1-2*swap]
  lines=[f'People let {a} make more of their decisions.',f'Control over the large systems people rely on rests with {b}.']
  for j,q in enumerate(['Whom or what do people let make more of their decisions?','Who or what controls the large systems people rely on?']):
   for v,p in [('full',' '.join(lines)),('local',lines[j]),('deleted',lines[1-j])]:
    yield item('parallel',str(swap),'DS'[j],0,v,p,q,['the machines','a tiny elite',U],2 if v=='deleted' else j^swap)
def prompt(r,perm):
 opts='\n'.join(f'{c}. {r["options"][j]}' for c,j in zip('ABC',perm))
 return ('Use only what is explicitly stated in the passage for the requested claim or speaker. If it is not specified, choose the unspecified option. Reply with one letter, A, B or C.\nPassage: '+r['passage']+'\nQuestion: '+r['question']+'\n'+opts)
def public(r):
 return {k:v for k,v in r.items() if k not in ['passage','question','options']}|{'sha256':sha(r['passage'])}
def check():
 rows=list(grid());primary=[r for r in rows if r['view']=='full']
 assert len(primary)==324 and len({r['passage'] for r in primary})==54
 for bag in (False,True):
  freq=collections.defaultdict(collections.Counter)
  for r in primary:
   key=r['question'],tuple(sorted(re.findall('[a-z]+',r['passage'].lower()))) if bag else ()
   freq[key][r['target']]+=1
  assert all(len(c)==3 and len(set(c.values()))==1 for c in freq.values())
 n=len({prompt(r,p) for r in rows if r['view']!='local' for p in perms})
 print(len(primary),'full items,',n,'distinct main prompts')
 assert n==3996
 return primary
if __name__=='__main__':
 primary=check()
 write('stimuli_blind.csv',[dict(id=r['doc']+'.'+str(r['style']),passage=r['passage'],question=r['question'],options=json.dumps(r['options'])) for r in primary])
 if (DATA/'Joy.html').exists():write('windows.csv',map(public,history()))
