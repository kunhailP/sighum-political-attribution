"""Check where a match lands in paragraph 174. No passages in the outputs."""
from design import *
import switch
def hash64(s):
 h=14695981039346656037
 for c in s:h=((h^ord(c))*1099511628211)&((1<<64)-1)
 return 'fnv64-%016x'%h
def tok(text):return re.findall('[a-z0-9]+',unicodedata.normalize('NFKC',text).lower())
def source():
 import pymupdf
 data=(DATA/'UCD.pdf').read_bytes()
 assert sha(data)=='0162a54ecfc1a1eeb2b4d56d66023837fb779ca78af3684c746b680b2f4a8d4d'
 d=pymupdf.open(stream=data,filetype='pdf')
 s=' '.join(' '.join(d[i].get_text().split()[1:]) for i in [37,38])
 w=tok(s.split('174. On the')[1].split('175. But')[0]);w=['on','the']+w
 ref=json.loads((ROOT/'../study/history/fingerprints.json').read_text())['174']
 assert len(w)==ref['n']==284 and [hash64(a+' '+b) for a,b in zip(w,w[1:])]==ref['bigram']
 return w
def align():
 ref=source()
 extracts={r['doc']:r['passage'] for r in history() if r['view']=='full' and r['group']=='reading'}
 for size,name,pair in switch.archival():
  if size=='long' and name.endswith('0'):extracts[name[:-2]]=pair[0][0];extracts['Appendix']=pair[1][0]
 matches=[];meta=[]
 for k,text in extracts.items():
  w=tok(text);meta.append(dict(doc=k,length=len(w),sha256=sha(text)))
  for i,a in enumerate(ref):
   for j,b in enumerate(w):
    if a!=b or (i and j and ref[i-1]==w[j-1]):continue
    n=1
    while i+n<len(ref) and j+n<len(w) and ref[i+n]==w[j+n]:n+=1
    if n>=3:matches.append(dict(doc=k,source=i,window=j,n=n))
 write('results/locations.csv',matches)
 write('results/locations_meta.csv',meta)
def counts():
 meta=load('results/locations_meta.csv');match=load('results/locations.csv');out=[]
 for k in meta:
  runs=[tuple(int(r[x]) for x in ['source','window','n']) for r in match if r['doc']==k['doc']]
  assert all(0<=i<=284-n and 0<=j<=int(k['length'])-n for i,j,n in runs)
  for cutoff in (4,6,8,10,12,16,20):
   c={pos for i,j,n in runs if n>=cutoff for pos in range(i,i+n)}
   row=dict(doc=k['doc'],threshold=cutoff,covered=len(c),longest=max([n for i,j,n in runs]+[0]),permission=len(c & set(range(19,40))),systems=len(c & set(range(41,56))),welfare=len(c & set(range(254,273))))
   out.append(row)
   if cutoff==8:print(*row.values())
 write('results/locations_counts.csv',out)
 return out
if __name__=='__main__':
 import sys
 if '--source' in sys.argv:align()
 counts()
