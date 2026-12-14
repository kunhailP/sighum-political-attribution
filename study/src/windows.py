"""Documentary probe. Derive contiguous token windows from the three snapshots in history/results/pages.csv.
Input is not released. Supply local paths for Joy, Hewitt, Phillipson in that order.
"""
from pathlib import Path
import hashlib,bs4,re,unicodedata,sys,csv
from data import dump
spans=[('Joy',771,815,882,943),('hewitt_2026',751,769,769,803),('film_2026',732,779,846,901)]
def main(paths):
 specs={r['doc']:r for r in csv.DictReader(open('history/results/pages.csv',encoding='utf-8-sig'))}
 assert len(paths)==3
 rows=[];ledger=[]
 for i,((doc,a,b,c,d),p) in enumerate(zip(spans,paths)):
  raw=Path(p).read_bytes()
  t=unicodedata.normalize('NFKC',bs4.BeautifulSoup(raw,'html.parser').get_text(' ',strip=True))
  toks=list(re.finditer('[a-zA-Z0-9]+',t))
  assert len(toks)==int(specs[doc]['tokens'])
  def cut(u,v):return t[toks[u].start():toks[v-1].end()]
  full=cut(a,d)
  assert 'elite' in full and 'machines' in full
  for j,(l,r) in enumerate([(a,b),(c,d)]):
   q=['Whom or what do people let make more of their decisions?','Who or what controls the large systems people rely on?'][j]
   opt=['the machines','a tiny elite']
   hyp=[['People let '+o+' make more of their decisions.' for o in opt],['Control over large systems rests with '+o+'.' for o in opt]][j]
   rows.append(dict(id=doc+str(j),cell=doc,topic=i,frame=0,kind='documentary',focus=j,gold=j,other=1-j,order=j,premise=full,isolate=cut(l,r),question=q,opt=opt,hyp=hyp))
   ledger.append(dict(doc=doc,matched_snapshot=int(hashlib.sha256(raw).hexdigest()==specs[doc]['sha256']),begin=a,end=d,focus=j,loc_begin=l,loc_end=r,expected=j,sha256=hashlib.sha256(full.encode()).hexdigest(),local_sha256=hashlib.sha256(cut(l,r).encode()).hexdigest()))
 dump('windows',rows)
 target=Path('results/windows_manifest.csv')
 if target.exists():
  assert [(r['sha256'],r['local_sha256']) for r in csv.DictReader(target.open())]==[(r['sha256'],r['local_sha256']) for r in ledger]
 else:
  with target.open('w') as f:
   w=csv.DictWriter(f,fieldnames=ledger[0].keys());w.writeheader();w.writerows(ledger)
if __name__=='__main__':main(sys.argv[1:])
