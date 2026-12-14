"""Coordinate-only audit of the ellipsis and the two earlier policy interfaces."""
from ellipsis import *
from collections import Counter
import difflib,sys
def lcs(a,b):
 prev=[0]*(len(b)+1)
 for x in a:
  row=[0]
  for j,y in enumerate(b):
   row.append(prev[j]+1 if x==y else max(prev[j+1],row[-1]))
  prev=row
 return prev[-1]
def scan():
 import bs4
 p=original();q=quotation();v=tok(q)
 a=tok(p[173]+' '+p[174])
 joy=next(r['passage'] for r in history() if r['group']=='reading' and r['doc']=='Joy' and r['view']=='full')
 b=tok(joy)
 results=[];meta=[]
 for name,words in [('Post',a),('Joy',b)]:
  m=difflib.SequenceMatcher(None,words,v,autojunk=False)
  blocks=m.get_matching_blocks()[:-1]
  assert sum(t.size for t in blocks)==lcs(words,v)
  for i,j,n in blocks:
   results.append(dict(source=name,start=i,target=j,n=n))
  meta.append(dict(source=name,tokens=len(words),word_sha=sha(' '.join(words)),target_sha=sha(q),lcs=lcs(words,v),start=blocks[0].a,end=blocks[-1].a+blocks[-1].size))
 assert a[232]=='machines' and v[96]=='machine'
 assert a[250:328]==b[327:405]==tok(gap()(0,78))
 assert a[328:348]==b[405:425]==v[114:]
 assert a[222:232]==v[86:96]
 doc=bs4.BeautifulSoup((DATA/'Joy.html').read_bytes(),'html.parser')
 assert any('I started showing friends' in x.text for x in doc.select('p'))
 assert any('The passage Kurzweil quotes' in x.text and 'Kaczynski' in x.text for x in doc.select('ol > li:first-child'))
 write('results/ellipsis_matches.csv',results)
 write('results/ellipsis_references.csv',meta)
 write('results/ellipsis_edits.csv',[dict(group=g,view=k,n=len(tok(s)),markers=s.count('…'),sha256=sha(s)) for g,k,s in restorations()])
def calculate():
 matches=load('results/ellipsis_matches.csv')
 meta=load('results/ellipsis_references.csv')
 rates=[]
 for q in meta:
  blocks=[r for r in matches if r['source']==q['source']]
  assert sum(int(r['n']) for r in blocks)==int(q['lcs'])
  for k in [1,4,6,8,10,12,16,18,20,21,24,32,64,72,96]:
   x=sum(int(r['n']) for r in blocks if int(r['n'])>=k)
   span=int(q['end'])-int(q['start'])
   rates.append(dict(source=q['source'],min_run=k,matched=x,quotation=134,source_span=span,quotation_pct=round(100*x/134,3),span_pct=round(100*x/span,3)))
 write('results/ellipsis_rates.csv',rates)
 docs=load('../study/history/results/pages.csv')
 runs=load('../study/history/results/runs.csv')
 lens=json.loads((ROOT/'../study/history/fingerprints.json').read_text())
 report=[];pages=[]
 for k in [4,6,8,10,12,16,20,24,32,48,64]:
  for p in range(172,178):
   values=[]
   for d in docs:
    inds=set()
    for r in runs:
     if r['doc']==d['doc'] and int(r['p'])==p and int(r['length'])>=k:
      start=int(r['source_start']);inds.update(range(start,start+int(r['length'])))
    n=len(inds);values.append(n)
    pages.append(dict(min_run=k,paragraph=p,doc=d['doc'],covered=n,total=lens[str(p)]['n'],present=int(bool(n))))
   report.append(dict(min_run=k,paragraph=p,pages=sum(x>0 for x in values),positions=sum(values),possible=10*lens[str(p)]['n']))
 write('results/ellipsis_pages.csv',pages)
 write('results/ellipsis_counts.csv',report)
 audit=[]
 old=load('results/pairs.csv')
 for model in ('roberta','deberta','phi','qwen','olmo'):
  for form in ('matched','mixed','swapped'):
   for truth in ['0','1','all']:
    rs=[r for r in old if r['model']==model and r['form']==form and truth in (r['truth'],'all')]
    cells=Counter((r['paired'],r['direct']) for r in rs)
    nt=[r for r in rs if r['tied']=='0']
    audit.append(dict(model=model,form=form,truth=truth,n=len(rs),kept=len(nt),
     paired_fair=sum(float(r['paired']) for r in rs),direct_fair=sum(float(r['direct']) for r in rs),
     neither=cells['0','0'],direct_only=cells['0','1'],paired_only=cells['1','0'],both=cells['1','1'],
     paired_rate=round(100*sum(float(r['paired']) for r in nt)/len(nt),3),
     direct_rate=round(100*sum(float(r['direct']) for r in nt)/len(nt),3)))
 write('results/ellipsis_policy.csv',audit)
if __name__=='__main__':
 if '--source' in sys.argv:scan()
 calculate()
