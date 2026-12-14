"""Validate the entire tracked experiment and rebuild derived files without model access."""
import csv,json,hashlib,re,subprocess,sys,os
from pathlib import Path
from collections import Counter
root=Path(__file__).resolve().parents[1]
os.chdir(root)
if not __debug__:raise SystemExit("Run with assertions enabled.")
def run(script,cwd=root):
 subprocess.run([sys.executable,script],cwd=cwd,check=True)
def rows(path):
 with open(path,encoding="utf-8-sig") as f:return list(csv.DictReader(f))
def digest(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
paths='docs/authority.svg scope/metrics.csv scope/summary.csv scope/front.csv reading/reader-A.html reading/reader-B.html review/Author.html review/Sources.csv paper/paper.tex'.split()
initial={p:digest(p) for p in paths}
subprocess.run(['sha256sum','--check','--quiet','CHECKSUMS.sha256'],cwd='study',check=True)
run('verify.py','study')
subprocess.run([sys.executable,'scripts/external.py','test'],check=True)
for script in ['scope/analyze.py','scope/front.py','reading/build.py','scripts/assemble.py','scripts/author.py','scripts/figure.py']:run(script)
assert all(initial[p]==digest(p) for p in paths),'Derived outputs changed'
tex=Path('paper/paper.tex').read_text()
bib=Path('paper/references.bib').read_text()
keys=re.findall(r'(?im)^@\w+\s*\{\s*([^,\s]+)',bib)
cites={x.strip() for g in re.findall(r'\\cite[pt](?:\[[^]]*\]){0,2}\{([^}]+)\}',tex) for x in g.split(',')}
sources=rows('review/Sources.csv')
assert len(sources)==len(keys)==len(set(keys))==35
assert set(keys)==cites=={x['key'] for x in sources},(set(keys)^cites)
assert all(x['source'].startswith('https://') for x in sources)
bbl=Path('paper/paper.bbl')
if bbl.exists():
 assert set(re.findall(r'\\bibitem\[.*?\]\{([^}]+)\}',bbl.read_text(),re.S))==cites
assert not re.search(r'\\input\{t_|/workspace/',tex)
assert r'\author{Anonymous}' in tex and r'\usepackage[review]{acl}' in tex
assert set(re.findall(r'\\ref\{(.+?)\}',tex))<=set(re.findall(r'\\label\{(.+?)\}',tex))
meta=rows('reading/sampling.csv')
assert len(meta)==11 and sum(r['candidate']=='1' for r in meta)==7
assert len({r['url'] for r in meta})==11
count=0
for summary in rows('scope/summary.csv'):
 model=summary['model']
 for prefix,n in [('',2048),('front_',512)]:
  table=rows(f'scope/results/{prefix}{model}.csv')
  count+=len(table)
  assert len(table)==len({r['id'] for r in table})==n
  assert all(abs(float(r['full']))<1e6 for r in table)
  if prefix:continue
  # Match by cell, query and all assignments except the intervened fact.
  for delta,axis in enumerate(['target','object','voice','both']):
   pairs={}
   for r in table:
    cell,a,k=r['id'].split('.')
    fixed=list(f'{int(a):04b}'[::-1])
    fixed[int(k)^delta]='_'
    pairs.setdefault((cell,k,''.join(fixed)),[]).append(float(r['full']))
   assert len(pairs)==1024 and all(len(v)==2 for v in pairs.values())
   assert sum(a*b<0 for a,b in pairs.values())==int(summary[axis+'_flips'])
assert count==12800
if '--pdf' in sys.argv:
 import pymupdf
 pdf=pymupdf.open('paper/paper.pdf')
 assert not pdf.metadata.get('author') and len(pdf)==10
 text=[p.get_text() for p in pdf]
 assert text[8].lstrip().startswith('References')
 assert not any('??' in t or 'kunhail' in t for t in text)
 assert 'Use of AI' in text[7] and 'Codex' in text[7]
 print('D | 8 content pages + 2 references. No author in metadata.')
print('D | 35 citation keys and audit entries. 12,800 additional rows. Derived outputs match.')
