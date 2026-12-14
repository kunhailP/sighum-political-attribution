#!/usr/bin/env python3
"""F.8 descriptive reanalysis of frozen logits. No inference or estimated parameters.
Run with --write to create the two tables and JSON. The default checks them.
"""
import argparse
import csv
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction
import io
import json
from pathlib import Path
import F6_score_audit as audit

ROOT = Path(__file__).resolve().parent
MODELS = audit.MODELS
EVENTS = ('MO','PO','MI','PI')
require = audit.require

def capped(scores):
    """At most one event. Inputs are sums over six orders in semantic order.
    Taking the unique positive maximum among all event/reason pairs gives
    the same answer as comparing per-event margins and requiring a unique
    reason on the winning event. Gold labels and event counts are not inputs.
    """
    edges = {(e,str(c)):s[c]-s[2] for e,s in scores.items() for c in (0,1)}
    high = max(edges.values())
    if high <= 0:
        return '-', '-', 'nonpositive'
    winners = [k for k,v in edges.items() if v == high]
    if len(winners) != 1:
        return '-', '-', 'tie'
    return winners[0][0], winners[0][1], 'selected'

def read_scores(batch, group, axes, verified):
    out=defaultdict(dict)
    for m in MODELS:
        sums=defaultdict(lambda: [Decimal(0)]*3)
        orders=defaultdict(set)
        for r in audit.read(f'results/{batch}_{m}.csv'):
            if r['group']!=group or r['axis'] not in axes:
                continue
            k=(m,group,r['doc'],r['axis'],r['style'])
            require(r['order'] not in orders[k], k)
            orders[k].add(r['order'])
            for i in range(3):
                sums[k][i]+=Decimal(r['s'+str(i)])
        for k,v in sums.items():
            require(orders[k]==audit.ORDERS and audit.winner(v)==verified[k]['mean'],k)
            model,_,doc,axis,style=k
            out[model,doc,style][axis]=v
    require(all(set(v)==set(axes) for v in out.values()),group)
    return out

def audit_grid(verified):
    groups=read_scores('square','square',EVENTS,verified)
    require(len(groups)==1296,'216 x 6')
    summary=defaultdict(Counter)
    cases=[]
    for (m,doc,style),scores in sorted(groups.items()):
        actor, order, site=doc.split('_')
        reason, location=site
        supplied=site!='--'
        gold = EVENTS[int(location)] if supplied else '-'
        key = {a:reason if a==gold else '2' for a in EVENTS}
        stats=Counter(sets=1,gold=int(supplied))
        row=dict(model=m,doc=doc,style=style,event=gold,reason=reason)
        for rule in ('mean','four'):
            y={a:verified[m,'square',doc,a,style][rule] for a in EVENTS}
            for a in EVENTS:
                require(key[a]==verified[m,'square',doc,a,style]['target'],(doc,a))
                row[rule+'_'+a]=y[a]
            positive={k for k,v in y.items() if v in ('0','1')}
            stats[rule+'_selected']=len(positive)
            stats[rule+'_tp']=sum(y[a]==key[a] for a in positive)
            stats[rule+'_unresolved']=sum(v=='?' for v in y.values())
            stats[rule+'_exact']=int(y==key)
            stats[rule+'_copied']=int(supplied and all(v==reason for v in y.values()))
        # Expected exact sets under uniform retention of one proposed link.
        k=stats['mean_selected']
        stats['uniform_exact_twelfths']=(12//k)*stats['mean_tp'] if k else 12*int(not supplied)
        stats['calls_'+str(k)]=1
        row['independent_calls']=k
        row['uniform_p_exact']=str(Fraction(stats['uniform_exact_twelfths'],12))
        e,c,state=capped(scores)
        require(e=='-' or row['mean_'+e]==c, 'constraint must only remove proposals')
        row.update(cap_event=e,cap_reason=c,cap_status=state)
        for a in EVENTS:
            row['margin_sum_'+a]=str(max(scores[a][:2])-scores[a][2])
        stats['cap_'+state]=1
        stats['cap_tp']=int(e==gold and c==reason and supplied)
        stats['cap_exact']=int((e,c)==(gold,reason))
        stats['cap_correct_if_copied']=stats['cap_tp']*stats['mean_copied']
        stats['cap_lost']=int(stats['mean_exact'] and not stats['cap_exact'])
        stats['cap_gained']=int(not stats['mean_exact'] and stats['cap_exact'])
        # Copy the stated reason to all events. For blank passages make no links.
        stats['copy_selected']=4*int(supplied)
        stats['copy_tp']=int(supplied)
        stats['copy_exact']=int(not supplied)
        group='one' if supplied else 'none'
        for model in (m,'pool'):
            for part in (group,'all'):
                summary[part+'/'+model].update(stats)
        cases.append(row)
    return dict(summary),cases

def two_way(verified):
    """Only the two historical questions O and I enter this separate comparison.
    The outcome on edited text is a sensitivity check. No historical accuracy key.
    """
    groups=read_scores('frames','versions',('O','I'),verified)
    require(len(groups)==72, 'three witnesses x four versions x six combinations')
    cases=[]
    hist=defaultdict(Counter)
    for (m,doc,style),scores in sorted(groups.items()):
        e,c,status=capped(scores)
        x=dict(model=m,doc=doc,style=style)
        for a,s in scores.items():
            x[a]=audit.winner(s)
            x['margin_sum_'+a]=str(max(s[:2])-s[2])
        x.update(cap_event=e,cap_reason=c,cap_status=status)
        hist[doc][e+c]+=1
        cases.append(x)
    return dict(hist),cases

def tab(rows):
    f=io.StringIO(newline='')
    writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return f.getvalue()

def compute():
    rows,stats=audit.replay()
    totals,grid=audit_grid(rows)
    prose,pairs=two_way(rows)
    one=totals['one/pool']
    require([one[k] for k in ('sets','mean_tp','mean_selected','mean_exact','mean_copied')]==
            [1152,1147,3410,84,521],'unconstrained counts')
    require([one[k] for k in ('cap_tp','cap_selected','cap_tie','cap_nonpositive')]==
            [794,1143,7,2],'at most one link')
    require(one['uniform_exact_twelfths']==5515 and one['cap_correct_if_copied']==309,'uniform baseline')
    require(totals['none/pool']['cap_selected']==2,'no-reason controls')
    for case, expected in {'174_kept':{'I1':5,'O1':1},'Joy_kept':{'I1':6},
            'Thiessen_kept':{'I1':5,'O1':1},'Joy_neutral':{'I0':5,'O0':1}}.items():
        require(prose[case]==expected,case)
    report=dict(archive=stats,constructed=totals,passages=prose)
    return {'F8-metrics.json':json.dumps(report,indent=2,sort_keys=True)+'\n',
            'F8-records.csv':tab(grid),'F8-passages.csv':tab(pairs)}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    data=compute()
    for name,txt in data.items():
        path=ROOT/name
        if args.write:
            path.write_bytes(txt.encode())
        require(path.read_bytes()==txt.encode(),name)
    z=json.loads(data['F8-metrics.json'])
    for m in (*MODELS,'pool'):
        b=z['constructed']['one/'+m]
        tp=b['mean_tp']
        print(f"{m:6}  recall {tp}/{b['sets']}  precision {tp}/{b['mean_selected']}  "
              f"exact {b['mean_exact']}/{b['sets']}  constrained {b['cap_exact']}/{b['sets']}")
    print('Two-question descriptive counts:',z['passages'])

if __name__=='__main__':
    main()
