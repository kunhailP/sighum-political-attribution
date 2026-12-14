"""Secondary probe and collation checks. Numerical replay uses no external inputs."""
from collate import *
from evaluate import evaluate, sign
from itertools import product
def score_probe():
 cases={g['id']:g for g in read('probe-cases.csv')}
 assert len(cases)==len({r['sha256'] for r in cases.values()})==128
 out=[]; detail=[]
 for model in ('qwen','phi','olmo'):
  manifest=json.loads((ROOT/f'probe-{model}.json').read_text())
  assert manifest['inputs']==sha((ROOT/'probe-cases.csv').read_bytes())
  assert manifest['script']==sha((ROOT/'probe.py').read_bytes())
  assert manifest['interface']==sha((ROOT/'infer.py').read_bytes())
  assert manifest['sha']==json.loads((ROOT/(model+'.json')).read_text())['sha']
  values=read(f'probe-{model}.csv')
  assert len(values)==256 and set(x['id'] for x in values)=={k+'.'+str(i) for k in cases for i in [0,1]}
  pred={}
  for row in values:
   x,y,z=map(float,[row[k] for k in ['yes_first','yes_second','margin']])
   assert (x+y)/2==z
   pred[row['id']]=sign(z)
  for j,c in product([0,1],['complex','difficult','numerous','removed']):
   def val(v,s,cue):return pred[f'{v}_{cue}_{s}.{j}']
   pairs=[(int(s[1]),val(v,s,c),val(v,s,'complex'),s[2]) for v in 'LS' for s in (format(b,'04b') for b in range(16))]
   assert len(pairs)==32
   out.append(dict(model=model,prompt=j,condition=c,false_positives=sum((1+x)/2 for y,x,b,_ in pairs if not y),true_positives=sum((1+x)/2 for y,x,b,_ in pairs if y),lost_yes_if_absent=sum(b==1 and x==-1 and not y for y,x,b,_ in pairs),new_yes_if_absent=sum(b==-1 and x==1 and not y for y,x,b,_ in pairs),ties=sum(x==0 for y,x,b,_ in pairs)))
   for z in '01':
    detail.append(dict(model=model,prompt=j,condition=c,effective_control=z,fp=sum((1+x)/2 for y,x,b,h in pairs if h==z and not y),tp=sum((1+x)/2 for y,x,b,h in pairs if h==z and y)))
 save('probe-summary.csv',out);save('probe-detail.csv',detail)
def context():
 texts,pages,manifest,ps=load()
 a=tokens(texts['film_2026']);b=tokens(texts['174'])[254:273];p=tokens(texts['127'])
 joy=tokens(ps['Joy'][8])
 # One change in modal position. Allow only the attested move.
 z=b.copy();z.insert(13,z.pop(15))
 assert find(joy,z)
 rows=[]
 for k in NAMES:
  q=tokens(texts[k]);w=tokens(pages[k])
  rows.append(dict(id=k,choice_tail=int(bool(find(q,a[103:136]))),full_choice=int(bool(find(q,a[97:136]))),welfare_verbatim=int(bool(find(w,b))),welfare_reordered=int(bool(find(w,z))),option_elsewhere=int(bool(find(w,p))),most_tokens_in_order=sum(n for l,r,n in SequenceMatcher(None,a,q,autojunk=False).get_matching_blocks())))
 save('scope-check.csv',rows)
 from probe import create
 assert [(n,sha(s.encode())) for _,n,_,s in create()]==[(r['id'],r['sha256']) for r in read('probe-cases.csv')]
def main():
 import sys
 if '--local' in sys.argv:context()
 evaluate();score_probe()
 rows=read('coverage.csv');runs=read('runs.csv')
 for r in rows:
  matches=[x for x in runs if x['id']==r['id']]
  assert max(int(x['n']) for x in matches)==int(r['longest'])
  blocks=[x for x in read('blocks.csv') if x['id']==r['id']]
  for a in blocks:
   assert bool(a['verbatim_starts'])==bool(int(r[a['block']]))
   u=set()
   for x in matches:
    if int(x['n'])>=8:u.update(range(int(x['source']),int(x['source'])+int(x['n'])))
   assert len(u&set(range(int(a['start']),int(a['end']))))==int(a['aligned_at_8'])
 print('Collation and score checks passed. 6 witnesses, 16 cuts, 128 follow-up extracts. 396 + 768 order-averaged responses.')
if __name__=='__main__':main()
