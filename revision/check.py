"""Offline consistency tests for the historical and controlled comparisons."""
from design import *
from collections import Counter
import audit,evaluate,sys
targets='pairs interfaces authority authority_pairs chains predictions summary context transfer cross redactions'.split()
before={k:sha((ROOT/f'results/{k}.csv').read_bytes()) for k in targets}
check();audit.prior();audit.scope();audit.chains();evaluate.calculate()
for k in before:assert before[k]==sha((ROOT/f'results/{k}.csv').read_bytes()),k
def rows(k):return load('results/'+k+'.csv')
assert len(rows('pairs'))==8640
assert len(rows('predictions'))==5364
q=next(r for r in rows('interfaces') if r['form']=='swapped' and r['model']=='qwen')
assert [q[k] for k in ('author_flip','hard_discord','tied','paired','direct','paired_correct','iso_correct')]==['122','511','1','5.208','94.01','55.208','93.056']
assert [int(r['board'])+int(r['assembly']) for r in rows('authority') if r['view']=='full']==[153,126,44,35,137]
paths=[r for r in rows('chains') if r['source_gap']=='100' and r['page_gap']=='16']
assert [r['path174'] for r in paths if r['doc'] in ('hewitt_2026','tinline')]==['9+5+4','7+4+5']
assert [r['longest'] for r in rows('transmission')][:5]==['44','2','3','610','52']
assert rows('transmission')[0]['blocks8']=='0.0.42 66.55.44 110.100.29'
assert len(list(csv.DictReader((ROOT/'readings.psv').open(),delimiter='|')))==21
assert [r['correct'] for r in rows('summary') if r['group']=='grid' and r['view']=='full' and r['axis']=='all']==['281','267','232']
assert [r['correct'] for r in rows('summary') if r['group']=='archive' and r['view']=='deleted' and r['axis']=='all']==['0','0','1']
pred=rows('predictions')
a=[r for r in pred if r['group']=='reading' and r['axis']=='R' and r['view']=='full' and r['doc'] in ('Joy','film_2026','sep_2019')]
assert Counter(x['pred'] for x in a)=={'1':17,'2':1}
assert [r['alt'] for r in rows('cross') if r['model']=='total' and r['axis']=='R']==['0','1','5','0']
for a,body,rev in [('V','appendix',2),('H','entry',0)]:
 for x,y,n in [('body',body,rev),(body,'body',12)]:
  s=[r for r in rows('transfer') if r['focus']==x and r['other']==y and r['axis']==a]
  assert len(s)==12 and sum(int(r['correct']) for r in s)==n and all(r['alone']==r['gold'] for r in s)
assert [int(r['correct']) for r in rows('redactions') if r['model']=='total']==[0,9,0,0,9,0,2,9,2,0,10,0]
assert [int(r['imported']) for r in rows('redactions') if r['model']=='total' and r['label']=='number' and r['axis']=='V']==[10,0,10]
tex=(ROOT/'article/paper.tex').read_text()
bib=(ROOT/'article/references.bib').read_text()
refs=set(x for z in re.findall(r'\\cite[tp](?:\[.*?\])?\{(.*?)\}',tex) for x in z.split(','))
assert len(refs)==27 and refs==set(re.findall(r'^@\w+\{([^,]+),',bib,re.M))
assert 'AI assistance' in tex and r'\author{Anonymous}' in tex
assert not re.search(r'noreply\.github|github\.com/|/home/|/root/',tex,re.I)
assert len(load('sources.csv'))==14
if '--source' in sys.argv:
 import extra,factor,cut
 old=sha((ROOT/'results/transmission.csv').read_bytes())
 extra.compare(extra.extract())
 assert sha((ROOT/'results/transmission.csv').read_bytes())==old
 for path,items,prefix in [('windows.csv',history(),''),('extra.csv',extra.records(extra.extract()),'extra_'),('factors.csv',factor.cases(),'factor_'),('edits.csv',cut.edits(),'edit_')]:
  items=list(items)
  assert [{k:str(x) for k,x in public(r).items()} for r in items]==load(path)
  if not prefix:items=list(grid())+items
  actual=[sha(prompt(r,p)) for r in items for p in perms]
  for model in evaluate.models:assert actual==[r['input_sha'] for r in rows(prefix+model)]
 print('Snapshots and all rendered prompt hashes verified.')
if '--pdf' in sys.argv:
 import pymupdf
 doc=pymupdf.open(ROOT/'article/paper.pdf')
 assert len(doc)==9 and not doc.metadata.get('author')
 assert 'References' in doc[8].get_text() and 'Conclusion' in doc[7].get_text()
 assert 'AI assistance' in doc[7].get_text()
 assert all('??' not in p.get_text() and 'github.com/' not in p.get_text().lower() for p in doc)
 print('8 body pages, 1 reference page. 27 keys.')
print('Checks passed for 5,364 new aggregate choices and 8,640 previous paired comparisons.')
