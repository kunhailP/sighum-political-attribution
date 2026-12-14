"""Local collation, using authorized snapshots only. Outputs positions and hashes, never passages."""
import csv, hashlib, json, re, unicodedata
from pathlib import Path
from difflib import SequenceMatcher
ROOT=Path(__file__).resolve().parent
CACHE=ROOT.parent/'private'/'sources'
BOOK='https://static1.squarespace.com/static/56b8dbd62eeb817f29aa3265/t/5cf165ae652f9700013519f9/1559324078976/Delegation%2C%2Brelinquishment%2C%2Band%2Bresponsibility.pdf'
PDF={'UCD':('https://web.cs.ucdavis.edu/~rogaway/classes/188/materials/Industrial%20Society%20and%20Its%20Future.pdf','pp. 27, 38–39'),
'hex':('https://www2.cs.siu.edu/~hexmoor/CV/PUBLICATIONS/BOOKS/AUTONOMY/Chapter1.pdf','PDF p. 7'),
'MK':(BOOK,'printed p. 103, PDF p. 2'),
'WIREDcopy':('https://www.site.uottawa.ca/~stan/csi2911/BillJoyWired2000.pdf','PDF p. 2')}
HTML={'Joy':(7,7),'persaud':(19,19),'film_2026':(17,22),'levine_2026':(20,21),'hewitt_2026':(8,8),'sep_2019':(182,182)}
NAMES=('Joy','hex','MK','persaud','levine_2026','film_2026')
SPANS={'P':(97,136),'A':(136,170),'B':(170,183),'C':(183,223),'D':(223,250)}
def norm(s):
 return ' '.join(unicodedata.normalize('NFKC',s).replace('\xad','').replace('’',"'").split())
def tokens(s):return re.findall('[a-z0-9]+',norm(s).lower())
def sha(data):return hashlib.sha256(data).hexdigest()
def save(name,rows):
 with (ROOT/name).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n');w.writeheader();w.writerows(rows)
def read(name):
 with (ROOT/name).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def find(t,part):
 return [i for i in range(len(t)-len(part)+1) if t[i:i+len(part)]==part]
def fnv(s):
 n=14695981039346656037
 for c in s:n=((n^ord(c))*1099511628211)%(2**64)
 return 'fnv64-%016x'%n
def words(s,i,j):
 ms=list(re.finditer('[A-Za-z0-9]+',s))
 return s[ms[i].start():ms[j-1].end()]
def load():
 import bs4,pymupdf
 texts={};pages={};manifest=[];paragraphs={}
 sources={r['doc']:r for r in read('../study/history/results/pages.csv')}
 for doc,(a,b) in HTML.items():
  data=(CACHE/(doc+'.html')).read_bytes()
  assert sha(data)==sources[doc]['sha256']
  bs=bs4.BeautifulSoup(data,'html.parser')
  pages[doc]=norm(bs.get_text(' ',strip=True))
  ps=[norm(p.get_text(' ',strip=True)) for p in bs.select('p')]
  paragraphs[doc]=ps
  text=' '.join(ps[a:b+1])
  if doc in NAMES:text=text[text.index('If the machines'):].rstrip('”')
  if doc=='levine_2026':
   assert ',” it read.' in text
   text=text.replace(',” it read. “',' … ').replace('[W]e','We')
  texts[doc]=text.replace(' “',' ')
  manifest.append(dict(id=doc,url=sources[doc]['source'],where=f'p tags {a}–{b} (0-based)',sha256=sha(data)))
 for doc,(url,loc) in PDF.items():
  data=(CACHE/(doc+'.pdf')).read_bytes()
  manifest.append(dict(id=doc,url=url,where=loc,sha256=sha(data)))
  pdf=pymupdf.open(stream=data,filetype='pdf')
  if doc=='UCD':
   s=' '.join(norm(' '.join(pdf[i].get_text().split()[1:])) for i in (26,37,38))
   texts['UCD']=s[s.index('173. If the')+5:s.index('174. On the')].strip().replace('machine- made','machine-made')
   texts['174']=s[s.index('174. On the')+5:s.index('175. But')].strip()
   texts['127']=s[s.index('When a new item'):s.index('128. While')].strip().strip(')')
   continue
  s=norm(pdf[6 if doc=='hex' else 1].get_text())
  a=s.index('What we do suggest' if doc=='hex' else 'If the machines')
  end='man-made ones.' if doc=='MK' else 'amount to suicide.'
  texts[doc]=s[a:s.index(end,a)+len(end)]
  pages[doc]=s
 return texts,pages,manifest,paragraphs
def build():
 texts,pages,manifest,paragraphs=load()
 # The linked Davis edition has singular at index 232. The newspaper, Joy
 # and Phillipson have plural. Preserve the former as a separate witness.
 assert tokens(texts['UCD'])[232]=='machine'
 ref=tokens(texts['film_2026'])
 old=json.loads((ROOT.parent/'study/history/fingerprints.json').read_text())
 for p,name in [('173','film_2026'),('174','174')]:
  w=tokens(texts[name]);pairs=[fnv(x+' '+y) for x,y in zip(w,w[1:])]
  print('correspondences',p,len(w),sum(a==b for a,b in zip(pairs,old[p]['bigram'])),len(pairs))
  if p=='173':assert pairs==old[p]['bigram']
  else:assert pairs[254:272]==old[p]['bigram'][254:272]
 assert len(ref)==250
 variants={}
 for x in range(2):
  for y in range(2):
   variants[str(x)+str(y)]=[ref[i] for i in range(136,170) if (i!=150 or x) and (i not in (163,164) or y)]
 main=[];coordinates=[];masks={};spans=[];exposures=[]
 for doc in (*NAMES,'UCD','WIREDcopy','hewitt_2026','sep_2019'):
  s=texts[doc];w=tokens(s)
  hits=[(v,i) for v,pattern in variants.items() for i in find(w,pattern)]
  assert len(hits)==int(doc not in ('hewitt_2026','sep_2019')),(doc,hits)
  v,pos=hits[0] if hits else ('-',-1)
  key={};m=SequenceMatcher(None,ref,w,autojunk=False)
  for l,r,n in m.get_matching_blocks():
   if n:coordinates.append(dict(id=doc,source=l,witness=r,n=n))
  covered={i for l,r,n in m.get_matching_blocks() if n>=8 for i in range(l,l+n)}
  for name,(a,b) in SPANS.items():
   f=find(w,ref[a:b]);key[name]=int(bool(f))
   spans.append(dict(id=doc,block=name,start=a,end=b,verbatim_starts='|'.join(map(str,f)),aligned_at_8=len(set(range(a,b))&covered)))
  if doc in NAMES:
   masks[doc]=''.join(str(key[x]) for x in 'BCD')
   t=pages[doc];allwords=tokens(t)
   pivot=find(allwords,variants[v]);assert len(pivot)==1
   identity=next(i for i,u in enumerate(allwords) if u in ('unabomber','kaczynski'))
   exposures.append(dict(id=doc,window='PDF page' if doc in PDF else 'HTML flattened',first_name=identity,shared_clause=pivot[0],before=int(identity<pivot[0]),option_127=int(bool(find(allwords,tokens(texts['127'])))),welfare_174=int(bool(find(allwords,tokens(texts['174'])[254:273])))))
  main.append(dict(id=doc,role='excerpt' if doc in NAMES else 'control',tokens=len(w),reading=v,anchor_position=pos,**key,longest=max(t.size for t in m.get_matching_blocks()),sha256=sha(s.encode())))
  print(doc,len(w),v,key)
 assert find(tokens(paragraphs['persaud'][16]),tokens(texts['127']))
 assert masks['MK']==masks['persaud']=='100'
 cases=[('witness',d,masks[d],texts[d]) for d in NAMES]
 passage=texts['film_2026']
 for version,doc in [('L','UCD'),('S','Joy')]:
  t=texts[doc]
  lead=t[t.index('As society'):t.index(', simply because')]
  assert tokens(lead)==variants['11' if version=='L' else '00']
  for i in range(8):
   bits=f'{i:03b}'
   s=lead+(', '+words(passage,170,183) if bits[0]=='1' else '')+'.'
   if bits[1]=='1':s+=' '+words(passage,183,223)+'.'
   if bits[2]=='1':s+=' '+words(passage,223,250)+'.'
   cases.append(('diagnostic',version+bits,bits,s))
 assert len({s for _,_,_,s in cases})==22
 assert all(bits==''.join(str(int(bool(find(tokens(s),ref[a:b])))) for a,b in list(SPANS.values())[2:]) for _,_,bits,s in cases)
 save('sources.csv',manifest);save('coverage.csv',main);save('runs.csv',coordinates);save('blocks.csv',spans);save('context.csv',exposures)
 save('cases.csv',[dict(kind=k,id=d,BCD=b,sha256=sha(s.encode())) for k,d,b,s in cases])
 (ROOT.parent/'private'/'evidence.json').write_text(json.dumps(cases))
if __name__=='__main__':build()
