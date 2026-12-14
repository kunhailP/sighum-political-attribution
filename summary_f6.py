from pathlib import Path
import sys,subprocess
sys.path.insert(0,'revision')
from six_score import *
def read(k):return load('results/'+k+'.csv')
def cc(v,**kw):return select(read(v),**kw)
def fmt(data,method='mean'):
    return ' '.join(k+' '+str(sum(x[method]==x['reason'] for x in a))+'/'+str(len(a)) for (k,),a in cells(data,['loc']))
def describe():
    rows=read('square_votes')
    for field in fields:
        print('square',field,fmt(rows,field))
        for k in ['model','actor','reason','style','axis']:
            for (v,),a in cells(rows,[k]):
                if v!='-':print(k,v,fmt([r for r in a if r['loc']!='none'],field))
        b=cc('square_pairs',rule=field)
        print('event only x object only',Counter((r['event']==r['reason'],r['object']==r['reason']) for r in b))
        print('matrix',[[sum(j[field]==j['reason'] for j in select(rows,pos=i,q=q)) for i in range(4)] for q in range(4)])
        for (m,),a in cells(b,['model']):print(m,Counter((r['event']==r['reason'],r['object']==r['reason']) for r in a))
        print('joint correct',Counter((r['reason']=='-',r['complete']) for r in cc('square_profiles',rule=field)))
        print('none',count(select(rows,loc='none'),field))
        for t,a in cells(read('guard_votes'),['axis']):
            for st,z in [('self',select(a,loc='self')),('none',select(a,loc='none')),('wrong',[r for r in a if r['loc'] not in ('self','none')])]:
                print('guard',t,st,len(z),sum(r[field]==r['target'] for r in z))
        print('guard matched',Counter((r['O']=='2',r['F']=='2') for r in cc('guard_pairs',rule=field) if r['loc'] not in ('none','self')))
        for t,a in cells(cc('coda_votes',group='format'),['style']):
            pass
        grp=cc('coda_votes',group='format')
        for suffix in ('00','01','10','11'):
            z=[r for r in grp if r['doc'].endswith(suffix)]
            print('format',suffix,[count(select(z,doc=d+'_'+suffix),field) for d in ('before','question','report')], sum(all(r[field]==dict(before='2',question='0',report='1')[r['doc'].split('_')[0]] for r in l) for _,l in cells(z,['model','style'])))
    print('repeat',Counter((r['pilot']==r['repeat'],r['pilot_votes']==r['repeat_votes']) for r in read('frames_repeat')))
    print('N summaries',[(r['doc'],r['option0']) for r in cc('frames_summary',group='reading6',rule='mean')])
    print('new model-specific inputs')
    for k in ['qwen','phi','olmo']:
        old=set(r['input_sha'] for t in ['gap','focus','position','boundary'] for r in read(t+'_'+k))
        scores=[r['input_sha'] for f in ['square','guard','frames','goal','coda'] for r in read(f+'_'+k)]
        print(k,len(scores),len(set(scores)),len(set(scores)-old))
if __name__=='__main__':describe()

