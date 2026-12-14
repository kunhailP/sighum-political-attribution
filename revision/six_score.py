"""F.6 archive verification and aggregation. No site or GPU access for public checks."""
from design import ROOT,load,sha,public,write,prompt,perms
from evaluate import best,models
from sensitivity import agreement
from collections import Counter,defaultdict
from itertools import product
import square,frames,guard,goal,coda,sys,math,json
fields=['mean','four']

def verify(key,source=False):
    for entry in (ROOT/(key+'-lock.sha256')).read_text().splitlines():
        h,file=entry.split()
        assert sha((ROOT.parent/file).read_bytes())==h
    spec=load(key+'.csv')
    assert len(spec)=={'coda':56,'goal':42,'frames':126,'square':1728,'guard':432}[key]
    assert len(spec)==len({(r['group'],r['doc'],r['style'],r['axis']) for r in spec})
    if key not in ('frames','goal','coda') or source:
        items=list({'coda':coda,'goal':goal,'frames':frames,'square':square,'guard':guard}[key].jobs())
        assert spec==[{k:str(v) for k,v in public(j).items()} for j in items]
        ids=[sha(prompt(r,p)) for r in items for p in perms]
    else:ids=[]
    rows=[]
    for m in models:
        meta=json.loads((ROOT/f'results/{key}_{m}.json').read_text())
        prior=json.loads((ROOT/f'results/focus_{m}.json').read_text())
        for col in ['model','revision','design','inference','transformers','torch','gpu']:assert meta[col]==prior[col]
        assert meta['inference']==sha((ROOT/'infer.py').read_bytes()) and meta['design']==sha((ROOT/'design.py').read_bytes())
        scores=load('results/'+key+'_'+m+'.csv')
        assert len(spec)*6==len(scores)==meta['inputs']==len({r['input_sha'] for r in scores})
        if ids:assert ids==[r['input_sha'] for r in scores]
        if m==models[0]:first=[r['input_sha'] for r in scores]
        else:assert first==[r['input_sha'] for r in scores]
        for i,r in enumerate(spec):
            six=scores[i*6:i*6+6]
            assert [x['order'] for x in six]==[''.join(map(str,p)) for p in perms]
            assert all(all(x[k]==v for k,v in r.items()) for x in six)
            scores3=[[float(x['s'+str(k)]) for k in range(3)] for x in six]
            assert all(math.isfinite(v) for tri in scores3 for v in tri)
            row=dict(model=m,**r,votes=''.join(map(best,scores3)),mean=best([sum(t) for t in zip(*scores3)]))
            row['four']=agreement(row,'majority')
            if key not in ('frames','goal','coda'):
                actor,order,site=r['doc'].split('_')
                reason,pos=site
                q=square.axes.index(r['axis']) if key=='square' else 0
                loc='none' if pos=='-' else ['self','object','event','both'][int(pos)^q]
                row.update(actor=actor,order=order,reason=reason,pos=pos,loc=loc,q=q)
                assert r['target']==(reason if loc=='self' else '2')
            rows.append(row)
    return rows

def count(x,rule):
    v=Counter(r[rule] for r in x)
    return dict(n=len(x),option0=v['0'],option1=v['1'],unspecified=v['2'],tied=v['?'])

def cells(rows,cols):
    d=defaultdict(list)
    for r in rows:d[tuple(r[k] for k in cols)].append(r)
    return d.items()

def select(rows,**where):
    return [r for r in rows if all(str(r[k])==str(v) for k,v in where.items())]

def data(key,source=False):
    rows=verify(key,source)
    tables={'votes':rows}
    if key in ('frames','goal','coda'):
        tables['summary']=[dict(rule=f,group=g,doc=d,axis=a,**count(x,f)) for f in fields
                 for (g,d,a),x in cells(rows,['group','doc','axis'])]
        if key in ('goal','coda'):return tables
        versions=[]
        for (model,w),grp in cells(select(rows,group='versions'),['model','style']):
            for f,d in product(fields,['174','Joy','Thiessen']):
                items={r['doc'].split('_')[1]+'_'+r['axis']:r[f] for r in grp if r['doc'].startswith(d+'_')}
                assert len(items)==12
                versions.append(dict(rule=f,doc=d,model=model,style=w,**items))
        tables['pairs']=versions
        orig=load('results/focus_votes.csv')
        repeat=[]
        for d,k in [('174','paragraph'),('Thiessen','Thiessen')]:
            for r in select(rows,group='versions',doc=d+'_kept'):
                if r['axis']=='F':continue
                baseline,=select(orig,doc=k,group='published',axis=r['axis'],model=r['model'],style=r['style'])
                assert r['sha256']==baseline['sha256']
                repeat.append(dict(doc=d,axis=r['axis'],model=r['model'],style=r['style'],pilot=baseline['pred'],repeat=r['mean'],pilot_votes=baseline['votes'],repeat_votes=r['votes']))
        assert len(repeat)==24
        tables['repeat']=repeat
        earlier=[]
        for (m,w,a),g in cells([r for r in orig if r['group']=='published' and r['doc'] in ('Treadway','Thiessen') and r['axis'] in 'OIT'],['model','style','axis']):
            for f,method in zip(fields,['pred','majority']):
                earlier.append(dict(model=m,style=w,axis=a,rule=f,**{r['doc']:r[method] for r in g}))
        tables['columns']=earlier
        return tables
    summary=[]
    for f in fields:
        for split in ['all','model','actor','reason','style','axis','order','pos','target_model','target_pos']:
            cols=['loc']+(['axis'] if key=='guard' else [])
            cols+=dict(all=[],target_model=['axis','model'],target_pos=['axis','pos']).get(split,[split])
            if key=='guard' and split in ('axis','target_model','target_pos'):continue
            for tup,x in cells(rows,cols):
                loc=tup[0]
                summary.append(dict(rule=f,split=split,level='/'.join(map(str,tup[1:] or ['all'])),loc=loc,**count(x,f),
                    uses=sum(r[f]==r['reason'] for r in x),correct=sum(r[f]==r['target'] for r in x)))
    tables['summary']=summary
    pairs=[];profiles=[]
    if key=='square':
        for f in fields:
            for (m,d,w),x in cells(rows,['model','doc','style']):
                assert len(x)==4
                profiles.append(dict(rule=f,model=m,doc=d,style=w,reason=x[0]['reason'],actor=x[0]['actor'],
                    complete=int(all(r[f]==r['target'] for r in x)),correct=sum(r[f]==r['target'] for r in x)))
            for (m,a,o,b,w,q),x in cells([r for r in rows if r['loc']!='none'],['model','actor','order','reason','style','axis']):
                assert len(x)==4
                pairs.append(dict(rule=f,model=m,actor=a,order=o,reason=b,style=w,axis=q,**{r['loc']:r[f] for r in x}))
        tables['profiles']=profiles
        assert len(pairs)==2304 and len(profiles)==2592
        for _,x in cells([r for r in rows if r['loc'] not in ('none','self')],['loc']):
            assert len(x)==1152
            assert Counter((r['order'].index(str(r['q'])),r['order'].index(r['pos'])) for r in x)==Counter({t:96 for t in product(range(4),repeat=2) if t[0]!=t[1]})
    else:
        for f in fields:
            for (m,d,w),x in cells(rows,['model','doc','style']):
                assert len(x)==2 and x[0]['target']==x[1]['target']
                pairs.append(dict(rule=f,model=m,doc=d,style=w,loc=x[0]['loc'],target=x[0]['target'],**{r['axis']:r[f] for r in x}))
        assert len(pairs)==1296
    tables['pairs']=pairs
    return tables

def audit(key,source=False,save=False):
    tables=data(key,source)
    for label,tab in tables.items():
        file='results/'+key+'_'+label+'.csv'
        if save:write(file,tab)
        assert load(file)==[{k:str(v) for k,v in r.items()} for r in tab],file
    print(key,len(tables['votes']),'decisions checked')
    return tables

if __name__=='__main__':
    for key in (sys.argv[1:2] if len(sys.argv)>1 and not sys.argv[1].startswith('-') else ['square','frames','guard','goal','coda']):
        audit(key,'--source' in sys.argv,'--write' in sys.argv)

