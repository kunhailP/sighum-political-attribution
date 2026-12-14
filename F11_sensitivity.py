"""Sensitivity checks for F.11. No new inference or independent observations.
Run at the repository root with Python 3.10+. Pass --write only to regenerate tables.
"""
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
import argparse
import csv
import io
import math

from F6_score_audit import AXES, MODELS, ORDERS, read, replay, require, winner

ROOT = Path(__file__).resolve().parent


def table(rows):
    out = io.StringIO()
    w = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    return out.getvalue()


def readouts(verified):
    # s0 s1 s2 are already in semantic order. For each answer order, normalize
    # over these three choices only, then average the six distributions.
    by_key = defaultdict(dict)
    for batch, model in product(('frames','square'), MODELS):
        for r in read('results/'+batch+'_'+model+'.csv'):
            k = model, r['group'], r['doc'], r['axis'], r['style']
            s = [float(r['s'+str(i)]) for i in range(3)]
            shifted = [math.exp(x-max(s)) for x in s]
            z = math.fsum(shifted)
            require(r['order'] not in by_key[k], k)
            by_key[k][r['order']] = (winner(s), [x/z for x in shifted])
    require(len(by_key)==3*(126+1728),'two batches')
    out = defaultdict(dict)
    for k, scores in by_key.items():
        require(scores.keys()==ORDERS, k)
        for order in sorted(ORDERS):
            out[order][k] = scores[order][0]
        for method in ('mean','four'):
            out[method][k] = verified[k][method]
        probabilities = list(zip(*(v[1] for v in scores.values())))
        out['prob'][k] = winner([math.fsum(v)/6 for v in probabilities])
    return out


def explore(method, d):
    def speech(doc, axis='B'):
        return Counter(d[m,'speech',doc,axis,s] for m,s in product(MODELS,'01'))
    def exclusive(s, doc=None):
        return sum(y=='0' for (m,g,t,a,w),y in d.items()
                   if g=='reading6' and w==s and (doc is None or t==doc))
    q = speech('question')
    report = speech('report')
    row = dict(rule=method, ask=q['0'], say=q['1'], unspecified=q['2'], unresolved=q['?'],
               edited_report=report['1'], A_only=exclusive('0'), B_only=exclusive('1'),
               A117=exclusive('0','117'), B117=exclusive('1','117'))
    if method=='mean':
        require(speech('context')==Counter('002222') and speech('paragraph')==Counter('22222?'),'full HEAL windows')
    if method=='four':
        require(speech('context')==Counter('22????') and q==Counter('222???'),'unresolved HEAL windows')
    # A block keeps actor, record order, stated reason, model and wording fixed.
    # i is the question, j is where we attach the reason. One column is one
    # passage queried four times. One row is one query on four related passages.
    blocks = defaultdict(dict)
    for (m,g,doc,a,s),y in d.items():
        if g!='square' or doc.endswith('--'):
            continue
        actor,order,site = doc.split('_')
        reason,pos = site
        blocks[m,actor,order,reason,s][AXES.index(a),int(pos)] = y
    require(len(blocks)==288 and all(len(b)==16 for b in blocks.values()), 'grid dimensions')
    tp = links = exact = 0
    pairs = {key:Counter() for key in ('fixed_passage','fixed_query')}
    for k,b in blocks.items():
        reason = k[3]
        for p in range(4):
            target = ['2']*4
            target[p] = reason
            y = [b[i,p] for i in range(4)]
            tp += y[p]==reason
            links += sum(v in ('0','1') for v in y)
            exact += y==target
            # XOR 2 switches change while preserving object, XOR 1 the converse.
            pairs['fixed_passage'][b[p^2,p]==reason,b[p^1,p]==reason] += 1
            pairs['fixed_query'][b[p,p^2]==reason,b[p,p^1]==reason] += 1
    row.update(tp=tp, proposed=links, exact=exact)
    both = []
    for unit, count in pairs.items():
        require(sum(count.values())==1152, (unit, method))
        both.append(dict(rule=method, unit=unit, only_object=count[True,False],
                         only_change=count[False,True], both=count[True,True],
                         neither=count[False,False]))
    for col in ('only_object','only_change'):
        require(both[0][col]+both[0]['both']==both[1][col]+both[1]['both'],col)
    return row,both


def compute(verified):
    scores = readouts(verified)
    summary, paired = [], []
    for method in ['mean','four','prob',*sorted(ORDERS)]:
        row, comparisons = explore(method,scores[method])
        summary.append(row)
        paired.extend(comparisons)
    def fields(d,keys):
        return tuple(d[k] for k in keys.split())
    require([fields(r,'only_object only_change both neither') for r in paired[:4]]==
            [(337,126,603,86),(268,57,672,155),(338,116,589,109),(284,62,643,163)],'pair axes')
    require(fields(summary[0],'tp proposed exact A_only B_only ask say unspecified unresolved')==
            (1147,3410,84,6,22,0,0,6,0),'mean')
    require(fields(summary[2],'tp proposed exact A_only B_only A117 B117 ask say unspecified')==
            (1148,3441,83,7,21,0,3,0,0,6),'conditional probabilities')
    fixed = summary[3:]
    require([sum(r[k] for r in fixed) for k in ('ask','say','unspecified','unresolved')]==[8,4,22,2],'HEAL raw')
    require(all(r['edited_report']==6 and r['B_only']>r['A_only'] for r in fixed),'permutation checks')
    require([r['rule'] for r in fixed if r['ask']==5]==['102'],'says first')
    require([r['exact'] for r in fixed]==[90,85,111,117,67,93],'exact by fixed order')
    # Variants in coda cover only three short windows, never the extended ones.
    docs = {doc for m,g,doc,a,s in verified if g=='format'}
    require(docs=={x+'_'+k for x in ('before','question','report') for k in ('00','01','10','11')},docs)
    for doc in docs:
        require(all(verified[m,'format',doc,'B',s]['mean']==('1' if doc.startswith('report') else '2')
                    for m,s in product(MODELS,'01')),doc)
    return {'F11-order.csv':table(summary),'F11-pairs.csv':table(paired)}


def check(verified,write=False):
    for name,text in compute(verified).items():
        if write:
            (ROOT/name).write_bytes(text.encode())
        require((ROOT/name).read_text()==text,name)
    print('Both pairings, six orders, three scoring rules and HEAL prompt coverage verified.')


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write',action='store_true')
    check(replay()[0],p.parse_args().write)
