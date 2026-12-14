"""Paired source tests. Original text stays local. Run --record only on a fresh study."""
import collections,sys
from external import windows
from extra import extract
from design import *
objects=('their own private devices','the local work schedule','the municipal budget')
forms=[("Ordinary people may retain control of {}.","Ordinary people cannot control {}.","Ordinary people receive information about {}."),
       ("Control over {} may remain with ordinary people.","Ordinary people have no power to control {}.","A report on {} is sent to ordinary people.")]
def controlled():
 for f,template in enumerate(forms):
  text=[]
  for i,p in enumerate(perms):
   order=(0,1,2) if not f else (2,1,0)
   s='A small elite controls the large systems. '+' '.join(template[j].format(objects[p[j]]) for j in order)
   text.append((s,p.index(0)))
  assert len({tuple(sorted(re.findall('[a-z]+',s.lower()))) for s,z in text})==1
  for i,j in itertools.product(range(6),repeat=2):
   yield 'balanced',str(f)+'-'+str(i)+str(j),[text[i],text[j]]
def archival():
 import pymupdf
 b=(DATA/'Moen.pdf').read_bytes()
 assert sha(b)=='26730a536a47dee98df570951c4df7cc558c083abb05140712856b9653f40b51'
 t=pymupdf.open(stream=b,filetype='pdf')[2].get_text()
 t=' '.join(re.sub('‐\\s*\\n','',unicodedata.normalize('NFKC',t)).split())
 moen=t[t.index('Kaczynski thinks technological progress'):t.index('domestic animals.13')+len('domestic animals.')]
 assert '174' in t and 'not be free' in moen and 'private' not in moen
 w=windows();d=extract()
 a=d['appendix'];s=a[a.index('On the other hand'):a.index('Due to improved')].strip()
 assert 'private machines' in s
 for size,companion in [('long',a),('short',s)]:
  for name,target in [('Bringsjord',d['body']),('Messerly',w['Messerly']),('Marti',w['Marti']),('Moen',moen)]:
   for order in (0,1):
    yield size,name+'-'+str(order),[(target,2),(companion,0)][::1-2*order]
def render(a,b):
 return 'Extract 1:\n'+a+'\n\nExtract 2:\n'+b
def jobs(pairs):
 for group,doc,pair in pairs:
  for style,q in enumerate(questions['V'][0]):
   for focus in (0,1):
    ask=f'Answer for Extract {1+focus} alone. '+q
    for view in ('both','selected'):
     words=[x if j==focus or view=='both' else '' for j,(x,z) in enumerate(pair)]
     yield item(group,doc,'V',style,view+str(focus),render(*words),ask,questions['V'][1],pair[focus][1])
def sanity(rows):
 assert len(rows)==704
 full=[r for r in rows if r['view'].startswith('both') and r['group']=='balanced']
 assert len(full)==288
 for name in ['both0','both1']:
  for style in (0,1):
   subset=[r for r in full if r['view']==name and r['style']==style]
   for f in '01':
    groups=collections.defaultdict(collections.Counter)
    for r in subset:
     if r['doc'][0]==f:
      groups[tuple(sorted(re.findall('[a-z0-9]+',r['passage'].lower())))][r['target']]+=1
    assert len(groups)==1 and list(groups.values())[0]=={0:12,1:12,2:12}
 for i in range(0,len(rows),4):
  r,x,y,z=rows[i:i+4]
  assert r['passage']==y['passage'] and r['question'].replace('Extract 1','Extract 2')==y['question']
  assert x['target']==r['target'] and z['target']==y['target']
  assert x['question']==r['question'] and z['question']==y['question']
def exported(rows):return [{k:str(v) for k,v in public(r).items()} for r in rows]
if __name__=='__main__':
 built=list(jobs(controlled()))
 if '--synthetic' in sys.argv:
  assert exported(built)==load('switch.csv')[:len(built)]
  print('Reproduced all constructed passages.')
  sys.exit()
 rows=built+list(jobs(archival()));sanity(rows)
 if '--record' in sys.argv:
  write('switch.csv',map(public,rows))
  write('constructed.csv',[dict(doc=d,text1=p[0][0],code1=p[0][1],text2=p[1][0],code2=p[1][1]) for g,d,p in controlled()])
 assert exported(rows)==load('switch.csv')
 print('rows',len(rows),'unique prompts',len({prompt(r,p) for r in rows for p in perms}))
 if '--run' in sys.argv:
  import infer,torch
  for k in ('qwen','phi','olmo'):
   infer.infer(k,rows,prefix='switch_')
   torch.cuda.empty_cache()
