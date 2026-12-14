"""Exploratory tests for the common clause and paired restorations in F.4.

Run after ellipsis_results and boundaries_results. Default mode checks the archived
tables. --write regenerates the four result files. --quotes checks four local
extracts against the reference edition as well. No article text is exported.
"""
import csv
import io
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from itertools import product

from design import DATA, ROOT, load, sha
from locations import tok
from sensitivity import agreement

SITES = ('P01_1', 'P10_2', 'P28_1', 'P29_1')
WORDS = ('Relationship', 'Link', 'Two cases', 'Structure')
CODES = {'0': 'alternative', '1': 'cause', '2': 'unspecified', '?': 'unresolved'}
MODELS = ('qwen', 'phi', 'olmo')
REGIONS = {'private': (19, 32), 'examples': (32, 40), 'minority': (41, 56),
           'present': (56, 61), 'labor': (79, 98)}


def emit(name, rows, write):
    stream = io.StringIO(newline='')
    w = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    target = ROOT / 'results' / (name + '.csv')
    encoded = stream.getvalue().encode()
    if write:
        target.write_bytes(encoded)
    else:
        assert target.read_bytes() == encoded, name


def find_runs(reference, query, threshold=4):
    """Enumerate maximal exact matches, including secondary matches."""
    for i, x in enumerate(reference):
        for j, y in enumerate(query):
            if x != y or (i and j and reference[i-1] == query[j-1]):
                continue
            n = 1
            while i+n < len(reference) and j+n < len(query) and reference[i+n] == query[j+n]:
                n += 1
            if n >= threshold:
                yield i, i+n, j, j+n


def check_local(register, runs, markers):
    from ellipsis import original, quotation
    edition = {n: tok(text) for n, text in original().items()}
    local = {}
    for k in SITES:
        text = (DATA / 'quotations' / (k + '.txt')).read_text(encoding='utf-8-sig')
        text = unicodedata.normalize('NFKC', text)
        q = local[k] = tok(text)
        assert len(q) == int(register[k]['ntokens'])
        assert sha(' '.join(q)) == register[k]['sha256_of_normalized_space_join'], k
        cues = [len(tok(text[:m.start()])) for m in re.finditer(r'\.(?:\s*\.){2,3}', text)]
        assert cues == markers[k], k
        computed = {(p, *t) for p, ref in edition.items() for t in find_runs(ref, q)}
        assert computed == set(runs[k]), k
    assert local['P01_1'] == tok(quotation())
    assert local['P28_1'] == local['P29_1']
    assert local['P01_1'][-19:] == local['P28_1'][-19:] == edition[174][79:98]
    assert local['P01_1'][-20] != local['P28_1'][-20]
    print('Three focal quotations and one duplicate verified against local documents.')


def screening(write, quotes):
    leads = load('screen/new_leads.csv')
    families = {r['id']: r['provisional_family'] for r in leads}
    reg = {r['window']: r for r in load('screen/window_register.csv')}
    assert len({r['url'] for r in leads}) == len(families) == 34
    assert len(reg) == 46 and set(families) == {k.split('_')[0] for k in reg}
    runs, markers = defaultdict(list), defaultdict(list)
    for r in load('screen/window_runs.csv'):
        p, a, b, i, j, n = [int(r[k]) for k in
                            ('para','source_start','source_end','excerpt_start','excerpt_end','ntokens')]
        k = r['window']
        assert b-a == j-i == n and n >= 4
        assert 0 <= a < b <= dict(enumerate([79,250,284,325,159,250], 172))[p]
        assert 0 <= i < j <= int(reg[k]['ntokens'])
        runs[k].append((p, a, b, i, j))
    for r in load('screen/marker_edges.csv'):
        markers[r['window']].append(int(r['before_token']))
    assert sum(map(len, markers.values())) == 17 and len(markers) == 9
    if quotes:
        check_local(reg, runs, markers)
    out = []
    for k, window in reg.items():
        pid = k.split('_')[0]
        assert len(markers[k]) == int(window['ellipsis_cues'])
        hit = any(b-a >= 8 for p,a,b,i,j in runs[k])
        # One continuous match must include the whole labor clause.
        tail = any(p == 174 and a <= 79 and b >= 98 for p,a,b,i,j in runs[k])
        selected = tail and bool(markers[k])
        out.append(dict(window=k, url_id=pid, family=families[pid], hit8=int(hit),
                        labor_clause=int(tail), markers=len(markers[k]), selected=int(selected)))
    assert len({r['url_id'] for r in out if r['hit8']}) == 31
    assert sum(r['labor_clause'] for r in out) == 13
    assert tuple(r['window'] for r in out if r['selected']) == SITES
    assert len({r['family'] for r in out if r['selected']}) == 3
    assert reg['P28_1']['sha256_of_normalized_space_join'] == reg['P29_1']['sha256_of_normalized_space_join']
    coverage = []
    for k in SITES:
        for threshold in (6, 8, 10, 12, 16):
            matched = {i for p,a,b,_,_ in runs[k] if p == 174 and b-a >= threshold for i in range(a,b)}
            coverage.append(dict(window=k, min_run=threshold,
                                 **{role:len(matched.intersection(range(a,b))) for role,(a,b) in REGIONS.items()}))
    for limit in (6,8,10,12):
        assert [tuple(r[key] for key in REGIONS) for r in coverage if r['min_run']==limit] == [
            (0,0,0,0,19), (13,0,15,5,19), (0,0,15,0,19), (0,0,15,0,19)]
    emit('quotation_screen', out, write)
    emit('quotation_regions', coverage, write)


def transitions(write):
    rows = [r for r in load('results/boundary_votes.csv')
            if r['group']=='baseline' and r['doc'] in ('A','E')]
    bykey = {(r['model'], int(r['style']), r['doc']): r for r in rows}
    assert len(rows) == len(bykey) == 24
    assert all(r['axis']=='R' and r['view']=='full' and len(r['votes'])==6 for r in rows)
    for doc in 'AE':
        assert len({r['sha256'] for r in rows if r['doc']==doc}) == 1
    pairs, totals = [], []
    rules = ('mean','majority','012','021','102','120','201','210')
    for idx, rule in enumerate(rules):
        def choose(r):
            return agreement(r, rule) if idx < 2 else r['votes'][idx-2]
        group = []
        for model, q in product(MODELS, range(4)):
            a, e = (choose(bykey[model,q,d]) for d in 'AE')
            group.append(dict(rule=rule, model=model, wording=WORDS[q],
                              A=CODES[a], E=CODES[e], change=int(a!=e),
                              cause_delta=int(e=='1')-int(a=='1')))
        pairs.extend(group)
        counts = []
        for word in WORDS:
            sub = [r for r in group if r['wording']==word]
            a, e = (sum(r[k]=='cause' for r in sub) for k in 'AE')
            counts.append((a,e))
            totals.append(dict(rule=rule, wording=word, A_causal=a, E_causal=e,
                               entries=sum(r['cause_delta']==1 for r in sub),
                               exits=sum(r['cause_delta']==-1 for r in sub),
                               changes=sum(r['change'] for r in sub)))
        assert sum(e-a for a,e in counts[:2]) > 0 and sum(e-a for a,e in counts[2:]) < 0
        if idx < 2:
            assert counts == [(0,3),(3,3),(2,0),(2,1)]
            assert Counter(r['cause_delta'] for r in group) == {-1:3,0:6,1:3}
            assert {(r['model'],r['wording']) for r in group if r['E']=='alternative' and r['A']=='cause'} == {
                ('qwen','Two cases'), ('olmo','Two cases'), ('qwen','Structure')}
            assert sum(r['A']=='unspecified' and r['E']=='cause' for r in group)==3
        if rule=='mean':
            assert sum(r['change'] for r in group)==8
    emit('restoration_pairs', pairs, write)
    emit('restoration_summary', totals, write)
    return totals[:4]


def citizens():
    # The original batch alone contains the edited holder.
    d = load('results/ellipsis_decisions.csv')
    def count(axis, rule='mean', group='course'):
        xs = [r[axis] for r in d if r['doc']=='citizens' and r['method']==rule and r['group']==group]
        assert len(xs)==6
        return Counter(xs)
    assert count('S')=={'1':6} and count('R')=={'1':5,'?':1}
    assert count('L')=={'1':6} and count('composed')=={'2':6}
    assert count('R','majority')=={'1':5,'2':1}
    assert count('R',group='rewrite')['1']==3 and count('S',group='rewrite')['1']==5


def verify(write=False, quotes=False):
    screening(write, quotes)
    citizens()
    summary = transitions(write)
    print('46 windows, three quotation families, citizen edit and matched A/E transitions verified.')
    return summary


if __name__ == '__main__':
    verify('--write' in sys.argv, '--quotes' in sys.argv)
