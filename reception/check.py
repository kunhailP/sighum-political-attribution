"""Run from the root. Validate the tables, masks and form builds without raw documents."""
from collate import ROOT,read,sha,NAMES
from pathlib import Path
import subprocess,sys,re,os
os.chdir(ROOT)
if not __debug__:raise SystemExit("Enable Python assertions")
derivatives=['scores.csv','predictions.csv','errors.csv','probe-summary.csv','probe-detail.csv','article/cue.tex','article/cuts.tex','Reader-A.html','Reader-B.html']
prior={p:sha(Path(p).read_bytes()) for p in derivatives}
for name in ['sensitivity','tables','reading']:
 subprocess.run([sys.executable,name+'.py'],check=True)
assert all(sha(Path(p).read_bytes())==v for p,v in prior.items())
w={x['id']:x for x in read('coverage.csv')}
assert len(w)==len(read('sources.csv'))==10
assert w['WIREDcopy']['sha256']==w['Joy']['sha256']
assert [w[k]['reading'] for k in NAMES]==['00','00','00','11','00','11']
assert [int(w[k]['tokens']) for k in NAMES]==[248,150,132,183,128,250]
assert [''.join(w[k][i] for i in 'BCD') for k in NAMES]==['111','111','100','100','010','111']
a=read('scope-check.csv')
assert all(r['full_choice']==w[r['id']]['P'] for r in a)
assert [sum(int(r[k]) for r in a) for k in ('full_choice','choice_tail','welfare_verbatim','welfare_reordered','option_elsewhere')]==[4,5,0,1,1]
assert [int(x['before']) for x in read('context.csv')]==[0,1,0,1,0,1]
assert [int(float(x['correct'])) for x in read('scores.csv')]==[18,48,18,48,18,46,15,45,16,40,17,46]
assert [float(x['false_positives']) for x in read('probe-summary.csv') if x['model']=='olmo']==[16,16,15.5,5,1,0,0,0]
tex=Path('article/paper.tex').read_text()
for name in ['cuts','cue']:assert Path('article/'+name+'.tex').read_text().strip() in tex
bib=Path('article/references.bib').read_text()
keys=re.findall(r'(?im)^@\w+\s*\{\s*([^,\s]+)',bib)
cites={x.strip() for g in re.findall(r'\\cite[pt](?:\[[^]]*\]){0,2}\{([^}]+)\}',tex) for x in g.split(',')}
assert set(keys)==cites and len(keys)==len(cites)==30,(set(keys)^cites)
assert set(re.findall(r'\\ref\{(.+?)\}',tex))<=set(re.findall(r'\\label\{(.+?)\}',tex))
assert not re.search(r'kunhail|/workspace/',tex) and r'\author{Anonymous}' in tex
for who in 'AB':
 form=Path('Reader-'+who+'.html').read_text()
 assert all(r['url'] in form for r in read('sources.csv') if r['id'] in NAMES)
 assert 'DOCS_HERE' not in form and 'WHO_HERE' not in form
if '--pdf' in sys.argv:
 import pymupdf
 doc=pymupdf.open('article/paper.pdf')
 assert not doc.metadata.get('author') and len(doc)==10
 text=[p.get_text() for p in doc]
 assert text[8].lstrip().startswith('References') and 'Codex' in text[7]
 assert all('??' not in t and 'kunhail' not in t for t in text)
 print('Eight pages of content and two pages of references. Author metadata empty.')
print('30 citation keys, 10 witnesses and checks, 2 forms, and regenerated outputs verified.')
