"""Verify the 42 post hoc controls from raw model logits."""
from design import ROOT,load,write,public,perms,sha,prompt
from placement import placements
from evaluate import best,models
from sensitivity import agreement
from collections import defaultdict,Counter
import sys,json,math

def run(save=False):
    for line in (ROOT/'position-lock.sha256').read_text().splitlines():
        h,name=line.split()
        assert sha((ROOT.parent/name).read_bytes())==h
    jobs=list(placements())
    assert load('placement.csv')==[{k:str(v) for k,v in public(r).items()} for r in jobs]
    rows=[]
    for m in models:
        allscores=load(f'results/position_{m}.csv')
        meta=json.loads((ROOT/f'results/position_{m}.json').read_text())
        assert meta['inputs']==len(allscores)==1008 and meta['revision']==json.loads((ROOT/f'results/gap_{m}.json').read_text())['revision']
        assert meta['inference']==sha((ROOT/'infer.py').read_bytes()) and meta['design']==sha((ROOT/'design.py').read_bytes())
        for i,j in enumerate(jobs):
            six=allscores[i*6:i*6+6]
            for r,p in zip(six,perms):
                assert all(r[k]==str(x) for k,x in public(j).items())
                assert r['input_sha']==sha(prompt(j,p)) and r['order']==''.join(map(str,p))
            xx=[[float(r['s'+str(k)]) for k in range(3)] for r in six]
            assert all(math.isfinite(v) for tri in xx for v in tri)
            v=dict(votes=''.join(map(best,xx)),pred=best([sum(v) for v in zip(*xx)]))
            doc=j['doc'];order=doc[:3];kind=doc[-2];where=doc[-1];idx='OI'.index(j['axis'])
            pos='none' if where=='-' else 'invoice' if where=='2' else 'self' if int(where)==idx else 'other'
            for method in ['mean','majority']:
                answer=agreement(v,method)
                rows.append(dict(method=method,model=m,axis=j['axis'],style=j['style'],order=order,reason=kind,
                                 site=pos,site_index=-1 if where=='-' else order.index(where),target=j['target'],
                                 answer=answer,votes=v['votes'],uses_reason=int(answer==kind)))
    report=[]
    for method in ['mean','majority']:
        for m in ['pool']+models:
            for a in 'OI':
                for site in ['none','invoice','other','self']:
                    s=[r for r in rows if r['method']==method and r['axis']==a and r['site']==site and (m=='pool' or m==r['model'])]
                    assert len(s)==(36 if site=='none' else 72)//(1 if m=='pool' else 3)
                    report.append(dict(method=method,model=m,axis=a,site=site,n=len(s),unspecified=sum(r['answer']=='2' for r in s),
                                       uses_reason=sum(r['uses_reason'] for r in s),unresolved=sum(r['answer']=='?' for r in s)))
    paired=[]
    for k in ('mean','majority'):
        d=defaultdict(dict)
        for r in rows:
            if r['method']==k and r['site']!='none':
                d[tuple(r[x] for x in ['model','axis','style','order','reason'])][r['site']]=r['answer']
        for (model,axis,style,order,reason),h in d.items():
            assert len(h)==3
            paired.append(dict(method=k,model=model,axis=axis,style=style,order=order,reason=reason,**h))
    for key,tab in [('votes',rows),('summary',report),('pairs',paired)]:
        f='results/position_'+key+'.csv'
        if save:write(f,tab)
        assert load(f)==[{k:str(v) for k,v in r.items()} for r in tab]
    print('504 decisions reconstructed from 3,024 prompts.')
    for r in report:
        if r['model']=='pool':print(*r.values())
    for k in ['mean','majority']:
        for a in 'OI':
            print(k,a,'named reason at other,invoice',Counter((r['other']==r['reason'],r['invoice']==r['reason']) for r in paired if r['method']==k and r['axis']==a))

if __name__=='__main__':run('--write' in sys.argv)

