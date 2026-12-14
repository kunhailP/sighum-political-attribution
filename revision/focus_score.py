"""Rebuild the exploratory F.5 results from public scores and hashes."""
from design import ROOT, load, write, sha, prompt, perms, public
from evaluate import best,models
from sensitivity import agreement
from focus import made,all_rows
from collections import Counter,defaultdict
import sys,json,math

def aggregate(source=False):
    spec=load('focus.csv')
    assert len(spec)==len({(r['group'],r['doc'],r['style'],r['axis']) for r in spec})==276
    for line in (ROOT/'focus-lock.sha256').read_text().splitlines():
        digest,path=line.split()
        assert sha((ROOT.parent/path).read_bytes())==digest
    items=list(all_rows() if source else made())
    assert len(items)==(276 if source else 96)
    assert [{k:str(v) for k,v in public(r).items()} for r in items]==spec[:len(items)]
    hashes=[sha(prompt(r,p)) for r in items for p in perms]
    out=[]
    for model in models:
        meta=json.loads((ROOT/f'results/focus_{model}.json').read_text())
        baseline=json.loads((ROOT/f'results/gap_{model}.json').read_text())
        assert meta['revision']==baseline['revision']
        assert meta['inference']==sha((ROOT/'infer.py').read_bytes())
        assert meta['design']==sha((ROOT/'design.py').read_bytes())
        scores=load(f'results/focus_{model}.csv')
        assert [r['input_sha'] for r in scores[:len(hashes)]]==hashes
        assert len(scores)==meta['inputs']==len({r['input_sha'] for r in scores})==1656
        for i,item in enumerate(spec):
            part=scores[i*6:i*6+6]
            assert all(all(v[k]==x for k,x in item.items()) for v in part)
            assert [v['order'] for v in part]==[''.join(map(str,p)) for p in perms]
            xs=[[float(r['s'+str(j)]) for j in range(3)] for r in part]
            assert all(math.isfinite(x) for a in xs for x in a)
            votes=''.join(map(best,xs))
            s=[sum(v)/6 for v in zip(*xs)]
            r=dict(model=model,**item,votes=votes,pred=best(s))
            out.append(dict(**r,majority=agreement(r,'majority'),margin=s[1]-max(s[0],s[2])))
    return out

def tables(rows):
    summaries=[];controls=[]; comparisons=[]; matched=[];direct=[]
    first={(r['model'],r['group'],r['doc'],r['style'],r['axis']):r for r in load('results/ellipsis_votes.csv')}
    for method,field in [('mean','pred'),('majority','majority')]:
        a=defaultdict(dict); gold=defaultdict(dict); by=defaultdict(list)
        for r in rows:
            m,g,d,w,axis=(r[k] for k in ('model','group','doc','style','axis'))
            a[m,g,d,w][axis]=r[field]
            gold[m,g,d,w][axis]=r['target']
            by[g,d,axis].append(r[field])
            if d in ('D','J') and g in ('course','rewrite') and axis in 'TR':
                old=first[m,g,d,w,axis]
                assert old['sha256']==r['sha256']
                comparisons.append(dict(rule=method,model=m,group=g,doc=d,style=w,axis=axis,first=agreement(old,method),repeat=r[field]))
        for (g,d,axis),v in by.items():
            assert len(v)==6
            summaries.append(dict(rule=method,group=g,doc=d,axis=axis,option0=v.count('0'),option1=v.count('1'),unspecified=v.count('2'),unresolved=v.count('?')))
        for (m,g,d,w),x in a.items():
            k=(m,g,d,w)
            if g=='control':
                y=gold[k]
                controls.append(dict(rule=method,model=m,doc=d,style=w,O=x['O'],I=x['I'],target_O=y['O'],target_I=y['I'],
                  joint=int(x==y),O_hit=int(x['O']==y['O']),I_hit=int(x['I']==y['I'])))
            elif g!='witness':
                direct.append(dict(rule=method,model=m,group=g,doc=d,style=w,**x,
                    pair=int(x['O']=='2' and x['I']=='1'),triple=int(x['O']=='2' and x['I']=='1' and x['W']=='1')))
            if g in ('course','rewrite') and d=='J':
                for frm in ('D','N'):
                    u=a[m,g,frm,w]
                    matched.append(dict(rule=method,model=m,group=g,style=w,before=frm,
                                     T_before=u['T'],T_J=x['T'],R_before=u['R'],R_J=x['R'],
                                     O_before=u['O'],O_J=x['O'],I_before=u['I'],I_J=x['I']))
    return dict(votes=rows,summary=summaries,control=controls,endpoints=direct,repeats=comparisons,paired=matched)

if __name__=='__main__':
    data=tables(aggregate('--source' in sys.argv))
    for key,rows in data.items():
        name='results/focus_'+key+'.csv'
        if '--write' in sys.argv:write(name,rows)
        assert load(name)==[{k:str(v) for k,v in r.items()} for r in rows]
    print('828 decisions from 4,968 model prompts checked.')
    for method in ('mean','majority'):
        print(method)
        def get(key,**kw):return [r for r in data[key] if r['rule']==method and all(r[k]==v for k,v in kw.items())]
        for g in ('course','rewrite','published','witness'):
            s=defaultdict(dict)
            for r in get('summary',group=g):
                s[r['doc']][r['axis']]=''.join(str(r[z]) for z in ('option0','option1','unspecified','unresolved'))
            for d,t in s.items():
                print(g,d,' '.join(a+v for a,v in t.items()),*(sum(x[k] for x in get('endpoints',group=g,doc=d)) for k in ('pair','triple')))
        for m in ['all']+models:
            c=get('control',**({} if m=='all' else {'model':m}))
            print(m,len(c),*[sum(x[k] for x in c) for k in ('O_hit','I_hit','joint')])
        print('changed from previous',Counter((r['group'],r['axis']) for r in get('repeats') if r['first']!=r['repeat']))

