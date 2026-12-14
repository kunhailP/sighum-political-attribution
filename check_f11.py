#!/usr/bin/env python3
"""Check manuscript tables and Figure 3 from frozen logits and inspect the F.11 manuscript.
Use Python 3.10+ with no dependencies, or add PyMuPDF for --pdf.
"""
import argparse
import csv
import io
import re
import json
from collections import Counter
from pathlib import Path
from F6_score_audit import replay, MODELS, AXES, require
ROOT = Path(__file__).resolve().parent
DOCS = {'117':'117','163':'163','174':'174','172-177':'172--177',
        'course':'OpenLearn','framed':'With lead-in','Treadway':'Treadway',
        'Thiessen':'Thiessen','ThiessenProse':'With context'}
ANS = {'0':'E','1':'Alt','2':'U','?':'?'}
def paired(rows, tex):
    selected = {k:r for k,r in rows.items() if k[1]=='reading6' and k[3]=='N'}
    require(len(selected)==54,'unexpected passage count')
    result = io.StringIO()
    writer = csv.writer(result,lineterminator='\n')
    writer.writerow(('doc','model','passage_sha256','A_mean','B_mean','A_four','B_four'))
    totals = [Counter(),Counter()]
    distinct = set()
    for doc, label in DOCS.items():
        labels = [[],[]]
        digests = set()
        for m in MODELS:
            a,b = (selected[m,'reading6',doc,'N',s] for s in '01')
            digests.update([a['sha256'],b['sha256']])
            pairs = []
            for i,rule in enumerate(('mean','four')):
                pair = ANS[a[rule]],ANS[b[rule]]
                totals[i][pair] += 1
                pairs.extend(pair)
                if doc=='117':
                    require(pair==('U','E'),('117',m,rule))
            for j in (0,1):
                labels[j].append(pairs[j])
            writer.writerow([doc,m,a['sha256'],*pairs])
        require(len(digests)==1,doc)
        distinct.update(digests)
        line = ' & '.join([label]+labels[0]+labels[1])+r'\\'
        require(line in tex,'Table 3 row '+line)
    require(len(distinct)==9,'passage digests')
    require(totals[0]==Counter({('E','E'):6, ('Alt','E'):8, ('U','E'):8,
                                ('U','U'):4, ('Alt','Alt'):1}),totals)
    eligible = {k:v for k,v in totals[1].items() if '?' not in k}
    require(eligible=={('E','E'):4, ('Alt','E'):4, ('U','E'):5, ('U','U'):4},eligible)
    for line in (ROOT/'revision/frames.py').read_text().splitlines():
        if 'Does the writer personally assert' in line or 'Which view, if either' in line:
            require(line.split('"')[1] in tex,'prompt changed')
    print('Table 3. 27 matched pairs with identical passage hashes. E choices 6 and 22.')
    print('Four-vote rule. 17 jointly resolved, 9 towards E and none away.')
    return result.getvalue()

def matrix(rows):
    n = Counter()
    cells = Counter()
    for (m,g,doc,axis,style),r in rows.items():
        if g!='square':
            continue
        assignment = doc.split('_')[-1]
        if assignment=='--':
            continue
        reason, pos = assignment
        k = AXES.index(axis),int(pos)
        n[k] += 1
        cells[k] += int(r['mean']==reason)
    expected = [[287,210,212,124],[118,288,80,152],[288,226,288,224],[164,288,177,284]]
    require(len(n)==16 and set(n.values())=={288},n)
    require([[cells[i,j] for j in range(4)] for i in range(4)]==expected,cells)
    grand=[sum(cells[i,i^j] for i in range(4)) for j in (0,2,1,3)]
    require(grand==[1147,940,729,594],grand)
    print('Figure 3. 16 cells and the four pooled totals verified.')
    return expected


def extra_checks(rows,tex):
    """Check table cells, not just the existence of table captions."""
    import F8_analysis
    import F11_sensitivity
    from F6_score_audit import read, analyze
    F11_sensitivity.check(rows)
    for name,data in F8_analysis.compute().items():
        require((ROOT/name).read_bytes()==data.encode(),name)
    for needle in ['337 pairs','in 126 only','268 and 57','67 to 117',
                   'probabilities gives 83','7 versus 21', 'only on local windows',
                   'eight of 36','22 unspecified','two tie']:
        require(needle in tex,needle)
    require('local and extended counts' not in tex,'old coda scope')
    def check_row(line):
        require(re.sub(r'\s+','',line)+r'\\' in re.sub(r'\s+','',tex),line)
    register = {r['window']:r for r in read('screen/window_register.csv')}
    leads = {r['id']:r['url'] for r in read('screen/new_leads.csv')}
    spans = read('screen/window_runs.csv')
    require((len(register),len(set(leads.values())),len(spans))==(46,34,581),'screen')
    covered = {r['window'] for r in spans if r['para']=='174' and
               int(r['source_start'])<=79 and int(r['source_end'])>=98}
    marked = {k for k in covered if int(register[k]['ellipsis_cues'])}
    require(len(covered)==13 and marked=={'P01_1','P28_1','P29_1','P10_2'},'screen cases')
    require(len({r['window'][:3] for r in spans if int(r['ntokens'])>=8})==31,'screen coverage')
    require('P32_1' not in covered and '2020718055' in leads['P32'],'Spariosu')
    require(any(r['window']=='P32_1' and r['para']=='174' and
                (r['source_start'],r['source_end'])==('41','63') for r in spans),'P32 text reuse')
    require('Spariosu' in tex and '10.3167/9781845450816' in (ROOT/'f11/references.bib').read_text(),'reference')
    require(sum(1 for _ in (ROOT/'F9-witnesses.csv').read_text().splitlines())==13,'source witnesses')
    for r in read('results/quotation_regions.csv'):
        if r['window']=='P29_1' or int(r['min_run']) not in {6,8,10,12}:
            continue
        label={'P01_1':'OpenLearn','P28_1':'Treadway','P10_2':'Thiessen'}[r['window']]
        check_row(label+'&'+'&'.join(r[k] for k in ('private','minority','present','labor')))
    def counts(g,d,a):
        c=Counter(rows[m,g,d,a,s]['mean'] for m in MODELS for s in '01')
        require(not c['?'],(g,d,a))
        return [str(c[str(i)]) for i in range(3)]
    for doc in ('before','question','report','affirm','deny'):
        check_row('&'.join([doc.title()]+counts('speech',doc,'B')+counts('speech',doc,'N')))
    for src in ('174','Joy','Thiessen'):
        for name,suffix in [('Original','kept'),('Neutral','neutral'),('Swapped','swapped')]:
            doc=src+'_'+suffix
            vals=counts('versions',doc,'O')+counts('versions',doc,'I')
            check_row('&'.join([src if suffix=='kept' else '',name]+vals))
            if suffix=='neutral':
                require(vals==counts('versions',src+'_absent','O')+counts('versions',src+'_absent','I'),src)
    for prefix in ('Post','Joy'):
        for d,counts_o in [('full_neutral','600'),('short_neutral','006'),('full_kept','150'),('short_kept','060')]:
            require(''.join(counts('prefix',prefix+'_'+d,'O'))==counts_o,prefix+d)
    mean=analyze(rows,'mean')[0]
    require(mean['matched']['pool']['grid_O_F_reverse_PI']==[32,45,50,37],'matched minority cases')
    require([mean['sets_by_model'][m]['all_four'] for m in MODELS]==[83,85,353],'uniform sets')
    require(mean['sets_by_model']['pool']['other_named']==2263,'unexplained events')
    print('Tables 1, 2 and 4 and the additional experimental comparisons verified.')

def manuscript(tex):
    bib=(ROOT/'f11/references.bib').read_text()
    refs={k for t in re.findall(r'\\cite[tp](?:\[.*?\])?\{([^}]+)\}',tex) for k in t.split(',')}
    keys=re.findall(r'(?m)^@\w+\{([^,]+),',bib)
    require(len(keys)==len(refs)==34 and set(keys)==refs,'cited references')
    require({'Stymne','Michel','Hill','WS117'} <= refs,'citations')
    require(tex.count(r'\begin{table}')==5 and tex.count(r'\begin{figure*}')==3,'floats')
    for txt in [r'\author{Anonymous}',r'\usepackage[review]{acl}','28 of 29',
                'no independent reader judgments','6 of 27','22 under B','17 pairs',
                '7.3','99.6','33.6','68.9','39.9','post hoc']:
        require(txt in tex,txt)
    data=json.loads((ROOT/'F8-metrics.json').read_text())['constructed']
    for m,title in zip((*MODELS,'pool'),('Qwen','Phi','OLMo','Pooled')):
        r=data['one/'+m]
        x,y=r['mean_tp'],r['mean_selected']
        line=f"{title} & {x:,}/{y:,} & {100*x/y:.1f}\\% & {r['mean_exact']} & {r['cap_exact']}"
        require(line in tex,'Table 5 '+line)
    print('34 unique citation keys, 5 tables, 3 figures. Table 5 checked against F.8.')

def document(expected):
    import pymupdf as fitz
    doc=fitz.open(ROOT/'f11/paper.pdf')
    require(len(doc)==10 and 'Conclusion' in doc[7].get_text() and
            doc[8].get_text().strip().startswith('References'),'page budget')
    visible='\n'.join(p.get_text() for p in doc)
    text=visible+str(doc.metadata)+str([p.get_links() for p in doc])
    require('Anonymous ACL submission' in visible and not doc.metadata.get('author'),'anonymous author')
    require(not re.search(r'github\.com|/workspace|/tmp/|\?\?|\ufffd|placeholder|localhost|kunhail',text,re.I),'PDF identity or typesetting indicators')
    links={x.get('uri') for p in list(doc)[8:] for x in p.get_links() if x.get('uri')}
    require(len(links)==34,'bibliographic links')
    for label in ['Table '+str(i)+':' for i in range(1,6)]+['Figure '+str(i)+':' for i in range(1,4)]:
        require(visible.count(label)==1,label)
    for i,name in enumerate(('quotation','gap','events')):
        fig=fitz.open(ROOT/'f11'/(name+'.pdf'))
        pg=doc[(1,2,6)[i]]
        require(len(fig)==1 and not fig[0].get_images(),'vector asset')
        require('Figure '+str(i+1)+':' in pg.get_text(),'placement')
        def words(p):
            return Counter(t[4] for t in p.get_text('words'))
        require(not words(fig[0])-words(pg),name+' missing words')
        if name=='events':
            require(not Counter(str(k) for row in expected for k in row)-words(fig[0]),name)
    xrefs={f[0] for p in doc for f in p.get_fonts(full=True)}
    require(all(doc.extract_font(x)[3] for x in xrefs),'embedded fonts')
    print('8 + 2 pages, 34 distinct bibliography links, embedded fonts, vector figures and PDF identity indicators checked.')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--pdf',action='store_true')
    p.add_argument('--export',action='store_true',help='Regenerate F10-wording.csv')
    args=p.parse_args()
    tex=(ROOT/'f11/paper.tex').read_text()
    rows,report=replay()
    print(report['raw_rows'],'order scores and',len(rows),'decisions replayed.')
    contents=paired(rows,tex)
    dest=ROOT/'F10-wording.csv'
    if args.export:
        dest.write_bytes(contents.encode())
    require(contents==dest.read_text(),'CSV replay')
    extra_checks(rows,tex)
    cells=matrix(rows)
    manuscript(tex)
    if args.pdf:
        document(cells)
