"""Optional local verification of the two uses in the HEAL page. No quoted material released."""
from design import DATA,ROOT,sha,load,write,re
from locations import tok
from focus import witness
from ellipsis import original
from contrasts import find_runs
import sys

def check(source=False, save=False):
    raw=load('results/quotation_screen.csv')
    runs=load('screen/window_runs.csv')
    screening=[]
    assert len(raw)==46
    for r in raw:
        if r['labor_clause']!='1':continue
        blocks=[(int(v['source_start']),int(v['source_end'])) for v in runs if v['window']==r['window'] and v['para']=='174' and int(v['ntokens'])>=8]
        m={i for a,b in blocks for i in range(a,b)}
        assert set(range(79,98))<=m
        screening.append(dict(window=r['window'],marked=int(r['markers'])>0,
               private=len(set(range(19,32))&m),minority=len(set(range(41,56))&m),
               time=len(set(range(56,61))&m),power=len(set(range(65,78))&m)))
    assert len(screening)==13
    if save:write('results/focus_screen.csv',screening)
    assert load('results/focus_screen.csv')==[{k:str(v) for k,v in x.items()} for x in screening]
    if source:
        p=tok(original()[174])
        article=list(witness())
        raw=[]
        for name in ['first','second']:
            block=next(x['passage'] for x in article if x['doc']==name)
            quote=next(x['passage'] for x in article if x['doc']==name+'_alone')
            assert block.count(quote)==1
            q=tok(quote)
            n=len(tok(block.split(quote)[0]))
            today=tok(block).index('today')
            best=[x for x in find_runs(p,q) if x[1]-x[0]>=6]
            assert sorted(best)==[(41,47,0,6),(49,61 if name=='first' else 56,6,len(q))]
            raw.append(dict(doc=name,paragraph_index=10 if name=='first' else 17,
                  block_tokens=len(tok(block)),quote_start=n,quote_end=n+len(q),
                  today=today,left_run=6,right_run=len(q)-6,
                  source_left='41:47',source_right='49:61' if name=='first' else '49:56',
                  block_sha=sha(block),quote_sha=sha(quote)))
        if save:write('results/focus_witness.csv',raw)
        assert load('results/focus_witness.csv')==[{k:str(v) for k,v in x.items()} for x in raw]
    data=load('results/focus_witness.csv')
    jobs=load('focus.csv')
    for r in data:
        for tag,col in [('','block_sha'),('_alone','quote_sha')]:
            assert {a['sha256'] for a in jobs if a['doc']==r['doc']+tag}=={r[col]}
        assert (int(r['quote_start'])<=int(r['today'])<int(r['quote_end']))==(r['doc']=='first')
    print('13 shared-clause blocks checked. Two contextual uses linked to model inputs.')

if __name__=='__main__':check('--source' in sys.argv,'--write' in sys.argv)

