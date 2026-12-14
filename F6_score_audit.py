#!/usr/bin/env python3
"""Independent replay of five F.6 score batches from 48bc177. Python 3.9+, stdlib.
Run in the F.6/F.7 package root. No inference, private sources or imports from
the study. The archive stores logits in semantic option order for each order.
This checks input hashes across models. To regenerate the strings from local
sources, also run the original python3 check_f6.py --source --pdf.
"""
import argparse
import csv
from collections import Counter, defaultdict
from decimal import Decimal
from hashlib import sha256
from itertools import permutations
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
MODELS = ('qwen', 'phi', 'olmo')
AXES = ('MO', 'PO', 'MI', 'PI')
ORDERS = {''.join(p) for p in permutations('012')}
BATCHES = {'square': 1728, 'guard': 432, 'frames': 126, 'goal': 42, 'coda': 56}

def require(ok, detail):
    if not ok:
        raise ValueError(str(detail))

def read(path):
    with (ROOT / 'revision' / path).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

def key(r):
    return tuple(r[k] for k in ('group','doc','axis','style'))

def winner(values):
    top = max(values)
    return str(values.index(top)) if values.count(top) == 1 else '?'

def archive():
    paths = set()
    for line in (ROOT / 'SHA256SUMS').read_text().splitlines():
        digest, name = line.split(maxsplit=1)
        require(name not in paths and sha256((ROOT / name).read_bytes()).hexdigest() == digest, name)
        paths.add(name)
    require(len(paths) == 183, 'frozen F.6 file count')
    return len(paths)

def replay():
    choices, hashes = {}, {m: {} for m in MODELS}
    for batch, n in BATCHES.items():
        spec = {key(r):r for r in read(batch+'.csv')}
        require(len(spec) == n, batch)
        published = read('results/'+batch+'_votes.csv')
        gold = {(r['model'], *key(r)):r for r in published}
        require(len(gold) == len(published) == n*3, batch)
        for m in MODELS:
            groups = defaultdict(dict)
            for r in read(f'results/{batch}_{m}.csv'):
                item, o = key(r), r['order']
                require(o in ORDERS and o not in groups[item], (batch,m,item,o))
                require(all(r[k] == v for k,v in spec[item].items()), item)
                require(re.fullmatch('[0-9a-f]{64}',r['input_sha']), item)
                hashes[m][batch,item,o] = r['input_sha']
                x = [Decimal(r['s'+i]) for i in '012']
                require(all(v.is_finite() for v in x), item)
                groups[item][o] = x
            require(groups.keys() == spec.keys(), batch)
            for item, rows in groups.items():
                require(rows.keys() == ORDERS, item)
                votes = ''.join(winner(rows[o]) for o in sorted(ORDERS))
                mean = winner([sum(col) for col in zip(*rows.values())])
                four = next((v for v in '012' if votes.count(v) >= 4), '?')
                k = (m, *item)
                g = gold[k]
                require((votes,mean,four) == (g['votes'],g['mean'],g['four']), k)
                require(all(g[c] == v for c,v in spec[item].items()), k)
                require(k not in choices, k)
                choices[k] = dict(spec[item], mean=mean, four=four)
    require(hashes['qwen'] == hashes['phi'] == hashes['olmo'], 'cross-model prompt digests')
    counts = {m:[len(h),len(set(h.values()))] for m,h in hashes.items()}
    require(all(t == [14304,14172] for t in counts.values()), counts)
    require(len(choices) == 7152, 'decision count')
    return choices, dict(archive_files=archive(),raw_rows=sum(len(h) for h in hashes.values()),
                         decisions=len(choices), input_occurrences_and_distinct=counts)

def analyze(rows, rule):
    def reply(m, g, doc, a, style):
        return rows[m,g,doc,a,style][rule]
    def counts(g, doc, a):
        vals = Counter(reply(m,g,doc,a,s) for m in MODELS for s in '01')
        return [vals[v] for v in '012?']
    speech = {d:{a:counts('speech',d,a) for a in 'BN'}
              for d in ('before','question','report','context','affirm','deny')}
    totals = {m:Counter() for m in (*MODELS,'pool')}
    pairs, no_reason = {}, Counter()
    for m,g,doc,axis,style in rows:
        if g != 'square' or axis != 'MO':
            continue
        actor, order, site = doc.split('_')
        if site == '--':
            no_reason.update(reply(m,g,doc,a,style) for a in AXES)
            continue
        cause, pos = site[0], int(site[1])
        vals = [reply(m,g,doc,a,style) for a in AXES]
        correct = [cause if j == pos else '2' for j in range(4)]
        require([rows[m,g,doc,a,style]['target'] for a in AXES] == correct, doc)
        other = [v for j,v in enumerate(vals) if j != pos]
        record = Counter(sets=1, own=int(vals[pos]==cause), joint=int(vals==correct),
            all_four=int(vals==[cause]*4), other_named=other.count(cause),
            other_unspecified=other.count('2'), other_ties=other.count('?'),
            other_unmentioned=other.count(str(1-int(cause))))
        fixed = 'acquisition_to_increase' if pos < 2 else 'increase_to_acquisition'
        record[fixed+'_n'] += 1
        record[fixed] += int(vals[pos ^ 2] == cause)
        for k in (m,'pool'):
            totals[k].update(record)
        if actor == 'minority' and site == '13':
            query = [(g,doc,'MO'), ('guard',doc,'O'), ('guard',doc,'F')]
            require(len({rows[m,b,d,a,style]['sha256'] for b,d,a in query}) == 1, doc)
            reverse = actor+'_'+order+'_10'
            require(rows[m,g,reverse,'PI',style]['target'] == '2', reverse)
            pairs[m,order,style] = [reply(m,b,d,a,style) for b,d,a in query] + [
                reply(m,g,reverse,'PI',style)]
    require(len(pairs)==72 and len({o for m,o,s in pairs})==12, 'matched subset')
    subset = {}
    for model in totals:
        p = [v for (m,o,s),v in pairs.items() if model in (m,'pool')]
        subset[model] = dict(n=len(p), grid_O_F_reverse_PI=[c.count('1') for c in zip(*p)],
            unresolved=[c.count('?') for c in zip(*p)],
            O_to_F_gain_loss=[sum(x[1]!='1' and x[2]=='1' for x in p),
                              sum(x[1]=='1' and x[2]!='1' for x in p)])
    return dict(speech_options_0_1_2_unresolved=speech, sets_by_model=totals,
                no_reason=no_reason, matched=subset), pairs

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true',help='regenerate JSON and 72-row CSV')
    args = parser.parse_args()
    rows, report = replay()
    matched = {}
    for rule in ('mean','four'):
        report[rule], matched[rule] = analyze(rows,rule)
    data = json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2)+'\n'
    if args.write:
        (ROOT/'F7-audit.json').write_text(data,encoding='utf-8')
        with (ROOT/'F7-pairs.csv').open('w',newline='',encoding='utf-8') as f:
            w = csv.writer(f,lineterminator='\n')
            w.writerow(['model','order','style','forward_passage_sha256']+
                [r+'_'+a for r in matched for a in ('MO','O','F','reverse_PI')])
            for k in sorted(matched['mean']):
                m,order,s = k
                h = rows[m,'square','minority_'+order+'_13','MO',s]['sha256']
                w.writerow([*k,h,*matched['mean'][k],*matched['four'][k]])
    print(data,end='')

if __name__ == '__main__':
    main()
