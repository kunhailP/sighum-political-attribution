"""Run from this directory. No network. All token positions are zero-based.
Without --scan replays the analysis from cached match coordinates, no raw text required.
With --scan validates local HTML snapshots and recomputes all matches from scratch.
"""
import json,sys,csv,hashlib,re,unicodedata
from pathlib import Path
from collections import defaultdict
base=Path(__file__).resolve().parent
out=base/'results'
out.mkdir(exist_ok=True)
links={
 "persaud": "https://wifihifi.com/unabomber-review-the-movie-isnt-great-but-the-tech-warnings-hit-hard/",
 "metz": "https://www.bostonglobe.com/2026/09/24/arts/netflix-unabomber-ted-kaczynski-harvard/",
 "tinline": "https://www.thenewworld.co.uk/phil-tinline-the-unabomber-was-a-monster-so-why-are-so-many-fascinated-by-his-manifesto/",
 "interim": "https://theinterim.com/columnist/rick-mcginnis/why-the-unabomber-apparently-still-matters/",
 "tudum": "https://www.netflix.com/tudum/articles/unabomber-ending-explained",
 "kr": "https://www.netflix.com/kr/title/82010386",
 "scope": "https://sighum.wordpress.com/sighum-2027/call-for-papers/",
 "ethics": "https://www.aclweb.org/adminwiki/index.php/ACL_Policy_on_Publication_Ethics",
 "film_2026": "https://thetab.com/filmshrine/2026/09/28/unabomber-director-reveals-the-eerie-ai-prediction-ted-kaczynskis-manifesto-made-30-years-ago/",
 "safi_2023": "https://www.theguardian.com/us-news/2023/jun/19/unabomber-ted-kaczynski-dangerous-anti-tech-manifesto-lives-on",
 "levine_2026": "https://www.theguardian.com/commentisfree/2026/sep/28/ai-extinction-threats",
 "hewitt_2026": "https://www.bostonglobe.com/2026/05/10/opinion/unabomber-ted-kaczynski-cult-hero/",
 "sep_2019": "https://plato.stanford.edu/archives/sum2019/entries/artificial-intelligence/",
 "Joy": "https://www.wired.com/2000/04/joy-2/"
}
order=['Joy','sep_2019','hewitt_2026','safi_2023','metz','tudum','tinline','levine_2026','persaud','film_2026']
paras=list(range(171,178))
ref=json.loads((base/'fingerprints.json').read_text())
def save(name,rows):
 with (out/name).open('w',newline='',encoding='utf-8-sig') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def load(name):
 with (out/name).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def words(s):return re.findall('[a-z0-9]+',unicodedata.normalize('NFKC',s).lower())
def fnv(s):
 h=14695981039346656037
 for c in s:h=((h^ord(c))*1099511628211)&((1<<64)-1)
 return 'fnv64-%016x'%h
def bigrams(w):return [fnv(i+' '+j) for i,j in zip(w,w[1:])]
def runs(A,B):
 # Maximal shared runs of >=2 consecutive bigrams, i.e., >=3 tokens.
 loc=defaultdict(list)
 for j,g in enumerate(B):loc[g].append(j)
 for i,g in enumerate(A):
  for j in loc[g]:
   if i and j and A[i-1]==B[j-1]:continue
   k=1
   while i+k<len(A) and j+k<len(B) and A[i+k]==B[j+k]:k+=1
   if k>=2:yield i,j,k+1
pairs=[('safi_2023','persaud'),('metz','film_2026'),('safi_2023','film_2026'),('metz','persaud')]
def scan():
 import bs4
 docs={};meta=[];matches=[];connections=[];raw={}
 for name in order:
  f=base/'cache'/(name+'.html')
  if not f.exists():f=base.parent/'argument_history'/'cache'/f.name
  if not f.exists() and name=='Joy':f=base.parents[1]/'sources/Joy.html'
  b=f.read_bytes();d=bs4.BeautifulSoup(b,'html.parser');raw[name]=d
  w=words(d.get_text(' ',strip=True));docs[name]=bigrams(w)
  meta.append(dict(doc=name,source=links[name],tokens=len(w),sha256=hashlib.sha256(b).hexdigest(),parser=bs4.__version__))
  for p in paras:
   for i,j,n in runs(ref[str(p)]['bigram'],docs[name]):
    matches.append(dict(doc=name,p=p,source_start=i,page_start=j,length=n))
 for source,target in pairs:
  anchors=[x.get('href','').split('?')[0].rstrip('/') for x in raw[target].select('a[href]')]
  a,b,n=max(runs(docs[source],docs[target]),key=lambda x:x[2],default=(-1,-1,0))
  connections.append(dict(source=source,target=target,link=int(links[source].rstrip('/') in anchors),source_start=a,target_start=b,longest_tokens=n))
  if n>6:
   v=words(raw[target].get_text(' ',strip=True))[b:b+n]
   print('match boundary',source,target,n,v[:2],v[-2:])
 if (out/'pages.csv').exists() and load('pages.csv')!=[{k:str(v) for k,v in r.items()} for r in meta]:
  raise ValueError('Snapshots or parser changed. Use a fresh directory for new observations.')
 save('pages.csv',meta);save('runs.csv',matches);save('links.csv',connections)
def compute():
 rows=load('runs.csv');pages={r['doc']:int(r['tokens']) for r in load('pages.csv')}
 summary=[];grid=[];seen=defaultdict(list)
 for row in rows:
  k=row['doc'];p=int(row['p']);i=int(row['source_start']);j=int(row['page_start']);n=int(row['length'])
  assert 0<=i<=ref[str(p)]['n']-n and 0<=j<=pages[k]-n and n>=3
  seen[k,p].append((i,j,n))
 for k in order:
  v={'doc':k}
  for p in paras:
   a=seen[k,p]
   v[str(p)]=max((n for i,j,n in a),default=0)
   for m in (4,6,8,10,12,16,20):
    cover=set()
    for i,j,n in a:
     if n>=m:cover.update(range(i,i+n))
    grid.append(dict(doc=k,para=p,min_run=m,covered_tokens=len(cover),total=ref[str(p)]['n'],any_hit=int(bool(cover))))
  summary.append(v);print(*v.values())
 save('longest.csv',summary);save('sweep.csv',grid)
 for r in load('links.csv'):
  assert 0<=int(r['longest_tokens'])<=min(pages[r['source']],pages[r['target']])
 print(len(rows),'raw matches |',len(grid),'threshold cells')
if __name__=='__main__':
 if '--scan' in sys.argv:scan()
 compute()

