"""Offline consistency tests for the historical and controlled comparisons."""
from design import *
from collections import Counter
import audit,evaluate,sys,sensitivity,switch,switch_results,locations,alternatives
targets='pairs interfaces authority authority_pairs chains predictions summary context transfer cross redactions external_predictions paired_changes paired_summary paired_strata switch_votes switch_pairs switch_summary switch_repeat locations locations_meta locations_counts switch_lexical switch_readings'.split()
before={k:sha((ROOT/f'results/{k}.csv').read_bytes()) for k in targets}
check();audit.prior();audit.scope();audit.chains();evaluate.calculate();sensitivity.calculate()
built=list(switch.jobs(switch.controlled()))
assert len(built)==576 and switch.exported(built)==load('switch.csv')[:len(built)]
assert [dict(doc=d,text1=p[0][0],code1=str(p[0][1]),text2=p[1][0],code2=str(p[1][1])) for g,d,p in switch.controlled()]==load('constructed.csv')
locations.counts()
switch_results.main()
alternatives.calculate()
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
assert len(list(csv.DictReader((ROOT/'readings.psv').open(),delimiter='|')))==24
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
assert len(refs)==38 and refs==set(re.findall(r'^@\w+\{([^,]+),',bib,re.M))
assert 'AI assistance' in tex and r'\author{Anonymous}' in tex
assert not re.search(r'noreply\.github|github\.com/|/home/|/root/',tex,re.I)
assert len(load('sources.csv'))==14
assert len(rows('external_predictions'))==84
assert len(rows('paired_changes'))==144
assert len(load('external_sources.csv'))==3
def find_cell(case,view,method='mean'):
 hits=[x for x in rows('paired_summary') if x['case']==case and x['axis']=='V' and x['condition']==view and x['model']=='all' and x['method']==method and x['label']=='number']
 assert len(hits)==1
 return hits[0]
for case,expected in [('Bringsjord',[0,10,0,10]),('Messerly',[2,10,0,10]),('Marti',[0,10,0,9])]:
 cells=[find_cell(case,x) for x in ('alone','intact','minus','sham')]
 assert [int(x['import']) for x in cells]==expected
 assert [int(x['n']) for x in cells]==[6,12,12,12]
assert [int(find_cell('Messerly',x,'majority')['import']) for x in ['intact','minus','sham']]==[9,0,10]
m=[r for r in rows('paired_changes') if r['method']=='mean' and r['case']=='Messerly']
assert len(m)==12 and sum(r['alone']=='2' for r in m)==8
assert sum(r['alone']=='2' and r['intact']=='0' for r in m)==6
assert sum(r['intact']=='0' and r['targeted']=='2' for r in m)==8
assert sum(r['intact']=='0' and r['targeted']=='1' for r in m)==2
assert all((r['model']=='phi')==(r['alone']=='0') for r in m)
assert len(rows('switch_pairs'))==1056 and len(rows('switch_votes'))==2112
assert len(rows('switch_repeat'))==60 and not any(int(r['changed']) for r in rows('switch_repeat'))
assert len(set(r['prompt'] for r in rows('switch_repeat')))==16
assert len(load('additional_sources.csv'))==2
for r in load('additional_sources.csv'):
 if r['id']=='Moen':assert [x['sha256'] for x in rows('locations_meta') if x['doc']=='Moen']==[r['window']]
assert len(rows('locations_meta'))==15 and len(rows('locations_counts'))==105
matches=rows('locations')
for t in range(6,21):
 def pos(doc):
  return {i for r in matches if r['doc']==doc and int(r['n'])>=t for i in range(int(r['source']),int(r['source'])+int(r['n']))}
 assert pos('Bringsjord')==set(range(46,98)) and pos('Moen')==set(range(177,284))
 assert pos('film_2026')==set(range(41,98))
 assert pos('Joy')==pos('Appendix') and set(range(19,40))<=pos('Joy')
assert [r['exact'] for r in rows('switch_lexical')]==['8','8','8','8','8','0']
for p in load('switch_words.csv'):
 assert {r['target'] for r in load('switch.csv') if r['doc']==p['doc'] and r['group']==p['group']}==set(p['answers'])
def stats(g,sub,model='pool',method='mean'):
 hit=[r for r in rows('switch_summary') if (r['method'],r['model'],r['group'],r['subset'])==(method,model,g,sub)]
 assert len(hit)==1
 return hit[0]
def tab(r,keys='n both_exact selected_exact selected_only joint_only'):
 return [int(r[k]) for k in keys.split()]
for name,numbers in [('Bringsjord',[2,12,10,0]),('Messerly',[2,9,7,0]),('Marti',[2,12,10,0]),('Moen',[5,9,5,1])]:
 assert tab(stats('long','text_'+name))==[12]+numbers
assert tab(stats('long','different'))==[48,11,42,32,1]
assert tab(stats('short','different'))==[48,8,42,34,0]
assert [int(stats(s,'different')['yes_twice']) for s in ['long','short']]==[37,40]
assert tab(stats('balanced','different'))==[288,68,132,68,4]
assert tab(stats('balanced','different'),'same reversed other tie')==[215,1,2,2]
for sub,expected in [('opposed',[96,55,96,41,0]),('omission',[192,13,36,27,4]),('equal',[144,121,102,0,19])]:
 assert tab(stats('balanced',sub))==expected
assert [int(stats(g,s,method='majority')['both_exact']) for g,s in [('long','different'),('short','different'),('balanced','opposed'),('balanced','omission')]]==[9,6,42,6]
for m in evaluate.models:
 assert len({r['input_sha'] for r in rows('switch_'+m)})==2544
 assert [sha(prompt(r,p)) for r in built for p in perms]==[r['input_sha'] for r in rows('switch_'+m)[:6*len(built)]]
for op,expected in [('exclude',[6,9,30,33]),('affirm',[13,19,30,36])]:
 ws=[x for x in rows('switch_readings') if x['group']=='long' and x['action']==op]
 assert [f(int(x[k]) for x in ws) for k in ['both','selected'] for f in [min,max]]==expected
eq=[r for r in rows('switch_pairs') if r['group']=='balanced' and r['case']=='equal' and r['method']=='mean' and len(set(r['positions']))==2]
assert len(eq)==72 and [sum(int(r[k]) for r in eq) for k in ['both_exact','selected_exact']]==[59,50]
assert [int(stats(g,'question_'+q)['both_exact']) for g in ['long','short'] for q in ['0','1']]==[5,6,7,1]
import ellipsis_check
ellipsis_check.verify(tex,'--source' in sys.argv)
import author
with (ROOT/'author-check.csv').open(encoding='utf-8-sig') as f:
 assert list(csv.reader(f))[1:]==list(author.tasks())
scope_log=load('source-audit.csv')
assert len(scope_log)==len(refs) and {r['key'] for r in scope_log}==refs
assert all(r['locator_and_limit'] and r['review_scope'] for r in scope_log)
assert next(r for r in scope_log if r['key']=='Fleming26')['review_scope']=='contents only'
source_links={row[1].split(' · ')[0]:row[4] for row in author.tasks()}
assert all(r['url']==source_links[r['key']] for r in scope_log)
import compare
assert len(compare.docs())==15
# Exercise the reader scorer in memory with the provisional text codes only.
w={k:dict(access='읽음',V='가능' if k=='appendix' else '명시되지 않음') for k in ['body','appendix','Messerly','Moen','Marti']}
assert [compare.score(w)['different',k] for k in ('n','both','selected')]==[48,11,42]
w['Moen']['V']='둘 이상 또는 판정 보류'
assert [compare.score(w)['different',k] for k in ('n','both','selected')]==[36,6,33]
w['appendix']['access']='생략'
assert not compare.score(w)
if '--source' in sys.argv:
 import extra,factor,cut,external
 new_windows=external.windows()
 locations.align()
 for k in ('locations','locations_meta'):assert before[k]==sha((ROOT/f'results/{k}.csv').read_bytes()),k
 for a in load('additional_sources.csv'):assert a['snapshot']==sha((DATA/(a['id']+'.pdf')).read_bytes())
 assert [{k:str(v) for k,v in r.items()} for r in alternatives.record()]==load('switch_words.csv')
 complete=built+list(switch.jobs(switch.archival()))
 switch.sanity(complete)
 assert external.spec(new_windows)==load('external_sources.csv')
 old=sha((ROOT/'results/transmission.csv').read_bytes())
 extra.compare(extra.extract())
 assert sha((ROOT/'results/transmission.csv').read_bytes())==old
 for path,items,prefix in [('switch.csv',complete,'switch_'),('windows.csv',history(),''),('extra.csv',extra.records(extra.extract()),'extra_'),('factors.csv',factor.cases(),'factor_'),('edits.csv',cut.edits(),'edit_'),('external.csv',external.probes(new_windows),'external_')]:
  items=list(items)
  assert [{k:str(x) for k,x in public(r).items()} for r in items]==load(path)
  if not prefix:items=list(grid())+items
  actual=[sha(prompt(r,p)) for r in items for p in perms]
  for model in evaluate.models:assert actual==[r['input_sha'] for r in rows(prefix+model)]
 print('Snapshots and all rendered prompt hashes verified.')
if '--pdf' in sys.argv:
 import pymupdf
 doc=pymupdf.open(ROOT/'article/paper.pdf')
 assert len(doc)==10 and not doc.metadata.get('author')
 assert not any('github.com/' in l.get('uri','').lower() for p in doc for l in p.get_links())
 assert all(chr(65533) not in p.get_text() for p in doc)
 assert 'References' in doc[8].get_text() and 'Conclusion' in doc[7].get_text()
 assert 'AI assistance' in doc[7].get_text()
 assert all('??' not in p.get_text() and 'github.com/' not in p.get_text().lower() for p in doc)
 print('8 body pages, 2 reference pages. 38 keys.')
print('Checks passed for 10,260 aggregate choices including repeats, 528 earlier switch tests and 8,640 earlier paired comparisons.')
