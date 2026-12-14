"""Run from anywhere with Python 3.10+ and assertions enabled."""
from pathlib import Path
import sys, re, itertools, json, hashlib
from collections import Counter,defaultdict
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base/'revision'))
from design import load,sha,ROOT
import focus_score,position_score,scope_audit,contrasts,focus,placement

def rd(k):return load('results/'+k+'.csv')
def pick(rows,**kw):return [r for r in rows if all(r[k]==v for k,v in kw.items())]
def one(rows,**kw):
    vs=pick(rows,**kw)
    assert len(vs)==1,kw
    return vs[0]

source='--source' in sys.argv
contrasts.verify(quotes=source)
scope_audit.check(source)
fresh=focus_score.tables(focus_score.aggregate(source))
for label,data in fresh.items():
    assert rd('focus_'+label)==[{k:str(v) for k,v in r.items()} for r in data]
position_score.run()
if source:
    from ellipsis import original,history,tok
    cited=next(r['passage'] for r in history() if r['group']=='reading' and r['doc']=='Joy' and r['view']=='full')
    assert tok(original()[174])[:98]==tok(cited)[327:425]

# A deliberately simple post hoc sentence localizer for the closed vocabulary.
def localize(s,axis):
    keyword={'O':'first','I':'greater|increased'}[axis]
    sentences=[c for c in s.lower().split('.') if re.search(r'\b('+keyword+r')\b',c)]
    assert len(sentences)==1
    sentence=sentences[0]
    return '0' if 'reliance' in sentence else '1' if 'improved techniques' in sentence else '2'
jobs=[x for x in itertools.chain(focus.made(),placement.placements()) if x['style']==0]
assert len(jobs)==132 and all(localize(j['passage'],j['axis'])==j['target'] for j in jobs)

tex=(base/'f5/paper.tex').read_text()
def row(label,values):
    assert label+' &'+'&'.join(map(str,values))+r'\\' in tex,(label,values)
for win,name in [('P01_1','OpenLearn'),('P10_2','Thiessen'),('P28_1','Treadway')]:
    x=one(rd('quotation_regions'),window=win,min_run='8')
    row(name,[x[k] for k in ['private','minority','present','labor']])
for win,label,text in [('first','First','In quotation'),('second','Second','In commentary')]:
    r=one(rd('focus_witness'),doc=win)
    nums=[int(r['left_run']),int(r['right_run'])]
    assert (label+' & '+' & '.join(map(str,nums+[sum(n for n in nums if n>=8),text]))+r'\\') in tex
stats=rd('focus_summary')
def counts(group,doc,axis,rule='mean'):
    r=one(stats,group=group,doc=doc,axis=axis,rule=rule)
    return [int(r[k]) for k in ['option0','option1','unspecified','unresolved']]
for doc,n in zip('ADNJE',[0,32,37,37,78]):
    row(doc,[n]+counts('course',doc,'T')[:2]+[counts('course',doc,'R')[1]])
for d,label in [('paragraph','Newspaper 174'),('newspaper','Newspaper 172--174'),('A','Course A'),('E','Restoration E'),('Treadway','Treadway'),('Thiessen','Thiessen')]:
    g='course' if d in ('A','E') else 'published'
    row(label,counts(g,d,'O')[:3]+[counts(g,d,k)[1] for k in 'IW'])
assert len(pick(rd('focus_repeats'),rule='mean'))==48
assert all(x['first']==x['repeat'] for x in pick(rd('focus_repeats'),rule='mean'))
assert counts('course','J','R','majority')==[0,5,0,1]
assert counts('witness','second','Q')==[0,6,0,0] and counts('witness','second_alone','Q')==[0,3,3,0]
v=pick(rd('focus_votes'),axis='Q')
p=[(one(v,model=m,doc='first',style=w),one(v,model=m,doc='moved',style=w)) for m in ('phi','qwen','olmo') for w in '01']
assert all(a['pred']==b['pred'] and a['majority']==b['majority'] for a,b in p)
assert sum(x!=y for a,b in p for x,y in zip(a['votes'],b['votes']))==3

control=pick(rd('focus_control'),rule='mean')
for label,cut in [('Both events','neither'),('Acquisition only','I'),('Increase only','O'),('All','all')]:
    part=[r for r in control if cut=='all' or (cut=='neither' and '2' not in (r['target_O'],r['target_I'])) or (cut in ('O','I') and r['target_'+cut]=='2')]
    row(label,[len(part)]+[sum(int(r[k]) for r in part) for k in ('O_hit','I_hit','joint')])
assert [sum(int(r['joint']) for r in pick(control,model=k)) for k in ('qwen','phi','olmo')]==[22,14,11]
assert sum(int(r['joint']) for r in pick(rd('focus_control'),rule='majority'))==39
assert len(pick(control,target_O='2',target_I='1',O='1',I='1'))==22

for label,site in [('No event ($n=36$)','none'),('Invoice costs','invoice'),('Other political event','other'),('Requested event','self')]:
    values=[]
    for a in 'OI':
        r=one(rd('position_summary'),method='mean',model='pool',axis=a,site=site)
        values.extend([r['uses_reason'] if site!='none' else '--',r['unspecified']])
    row(label,values)
for a,expected,risk in [('O',[30,25,29,6],[29,1]),('I',[36,35,34,16],[19,0])]:
    items=pick(rd('position_pairs'),method='mean',axis=a)
    assert [sum(r[k]==code for r in items if r['reason']==code) for code in '01' for k in ('other','invoice')]==expected
    d=Counter((r['other']==r['reason'])-(r['invoice']==r['reason']) for r in items)
    assert [d[1],d[-1]]==risk
refs={k for parts in re.findall(r'\\cite[tp](?:\[.*?\])?\{([^}]+)\}',tex) for k in parts.split(',')}
bib=(base/'f5/references.bib').read_text()
assert len(refs)==23 and refs==set(re.findall(r'(?m)^@\w+\{([^,]+),',bib))
assert r'\author{Anonymous}' in tex and tex.count(r'\begin{table}')==6
if '--pdf' in sys.argv:
    import pymupdf
    f=pymupdf.open(base/'f5/paper.pdf')
    assert len(f)==9 and not f.metadata['author'] and 'Conclusion' in f[7].get_text() and 'References' in f[8].get_text()
    assert not re.search('github.com|/workspace|\\?\\?|\\ufffd',' '.join(p.get_text()+str(p.get_links()) for p in f),re.I)
    assert all('Table '+str(i)+':' in ''.join(page.get_text() for page in f) for i in range(1,7))
    print('PDF 8 + 1, anonymous metadata, tables and hyperlinks checked.')
print('F.5 passed: 6 tables, 23 bibliography keys and 1,332 decisions based on 7,992 new scored prompts.')

