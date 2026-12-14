"""Offline controls for the Korean author guide. No text or reader data."""
from design import *
from ellipsis import intervals
def html():
 blocks=load('results/ellipsis_matches.csv')
 ans=load('results/ellipsis_answers.csv')
 draws=load('results/boundary_summary.csv')
 out=dict(blocks={s:[int(r['n']) for r in blocks if r['source']==s] for s in ['Post','Joy']},parts={},answers={},questions=[])
 for m in ('mean','majority'):
  out['answers'][m]={}
  for k,spans in intervals.items():
   visible={i for start,end in spans for i in range(start,end)}
   out['parts'][k]=[len(visible&set(range(i,j))) for i,j in [(0,16),(16,40),(40,56),(56,78)]]
   vals={r['field']:r for r in ans if r['model']=='pool' and r['method']==m and r['group']=='course' and r['doc']==k}
   out['answers'][m][k]=[int(vals[f]['option0']) for f in 'HSVT']+[int(vals['R'][a]) for a in ['option0','option1','unspecified','unresolved']]
 for i in range(4):
  row=next(r for r in draws if r['model']=='pool' and r['method']=='mean' and r['subset']=='style'+str(i))
  out['questions'].append([int(row[k]) for k in ('source_alt','source_cause','source_unspec','flip','consequence_alt')])
 out['pairs']=[{k:r[k] for k in ('model','wording','A','E','rule')} for r in load('results/restoration_pairs.csv') if r['rule'] in ('mean','majority')]
 return (ROOT/'explorer.in').read_text().replace('EXPERIMENT_DATA',json.dumps(out))
