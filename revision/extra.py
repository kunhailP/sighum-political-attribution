"""An additional, related witness with a within-document comparison. No raw extracts written to git."""
from design import *
from difflib import SequenceMatcher
def extract():
 import bs4,pymupdf
 pdf=(DATA/'Bringsjord05.pdf').read_bytes()
 note=(DATA/'sep_2019_notes.html').read_bytes()
 assert sha(pdf)=='6a3f72ac7255cb2e949017ec8f06a51db4f3113e4585c08b985a79913aa877d2'
 assert sha(note)=='00c393c818f0974debab9736befcdb47f1244ff0c36a472ce8c51f45e7deb111'
 def norm(x):return ' '.join(unicodedata.normalize('NFKC',x).replace('-\n','').split())
 p=[norm(page.get_text()) for page in pymupdf.open(stream=pdf,filetype='pdf')]
 body=p[0][p[0].index('We — to use'):];app=p[4][p[4].index('First let us postulate'):]+' '+p[5].split(' References ')[0]
 rule=p[1][p[1].index('If science policy'):].split('must be banned.')[0]+'must be banned.'
 foot=norm(bs4.BeautifulSoup(note,'html.parser').select_one('#note-44').get_text(' ',strip=True))
 foot=foot[foot.index('If science policy'):]
 main={r['doc']:r['passage'] for r in history() if r['group']=='reading' and r['view']=='full'}
 return dict(body=body,appendix=app,entry=main['sep_2019'],critique=rule,footnote=foot,Joy=main['Joy'])
codes={'body':'0122','appendix':'0101','entry':'0022'}
def compare(d):
 from difflib import SequenceMatcher
 def words(s):return re.findall('[a-z0-9]+',s.lower())
 def pairs():
  for a,b in [('critique','footnote'),('body','entry'),('appendix','entry'),('appendix','Joy'),('body','appendix'),('Joy','entry'),('critique','entry'),('body','footnote')]:
   u,v=words(d[a]),words(d[b])
   runs=SequenceMatcher(None,u,v,autojunk=False).get_matching_blocks()[:-1]
   # Longest exact run by exhaustive diagonal dynamic programming.
   x=[0]*(len(v)+1);best=(0,0,0)
   for i,word in enumerate(u):
    x=[0]+[x[j]+1 if w==word else 0 for j,w in enumerate(v)]
    for j,n in enumerate(x[1:]):
     if n>best[0]:best=(n,i-n+1,j-n+1)
   yield dict(left=a,right=b,n=len(u),m=len(v),longest=best[0],a=best[1],b=best[2],blocks8=' '.join(f'{i}.{j}.{n}' for i,j,n in runs if n>=8),left_sha=sha(d[a]),right_sha=sha(d[b]))
 rows=list(pairs());write('results/transmission.csv',rows)
 for r in rows:print(*list(r.values())[:8])
def records(d):
 for a,code in codes.items():
  for axis,z in zip('RHVW',code):
   qs,opt=questions[axis]
   for i,q in enumerate(qs):
    yield item('single',a,axis,i,'full',d[a],q,opt,int(z))
    # Additional exploratory stress test. The companion text is visible but outside the requested extract.
    for b in codes:
     if a==b:continue
     for j in range(2):
      pieces=[d[a],d[b]][::1-2*j]
      s='Extract 1:\n'+pieces[0]+'\n\nExtract 2:\n'+pieces[1]
      ask=f'Answer for Extract {1+j} alone. '+q
      yield item('context',a+'-'+b,axis,i,['first','last'][j],s,ask,opt,int(z))
if __name__=='__main__':
 d=extract();compare(d);items=list(records(d))
 if '--run' not in __import__('sys').argv:
  write('extra.csv',map(public,items))
 else:
  assert [{k:str(x) for k,x in public(r).items()} for r in items]==load('extra.csv')
  import infer,torch
  for k in ('qwen','phi','olmo'):
   infer.infer(k,items,prefix='extra_')
   torch.cuda.empty_cache()
