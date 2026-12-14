"""Reproduce the tables in The Politics of an Ellipsis. No source text is distributed."""
from design import *
import ellipsis as e, ellipsis_history as h, ellipsis_results as z, boundaries_results as br, boundaries as b
def verify(tex,source):
 import contrasts
 paired=contrasts.verify()
 import cue_check
 cue_check.verify(source)
 root=ROOT/'results'
 names=['ellipsis_'+s for s in 'matches references edits rates pages counts policy votes decisions answers changes metrics'.split()]+['boundary_'+s for s in 'votes trials summary repeat'.split()]
 before={k:sha((root/(k+'.csv')).read_bytes()) for k in names}
 def rows(name):return load('results/'+name+'.csv')
 def get(name,**params):
  ds=[r for r in rows(name) if all(r[k]==str(v) for k,v in params.items())]
  assert len(ds)==1,(name,params)
  return ds[0]
 def nums(r,keys):return [int(r[k]) for k in keys.split()]
 if source:
  h.scan()
  for fn,items,prefix in [('ellipsis',list(e.jobs()),'gap_'),('boundaries',list(b.rows()),'boundary_')]:
   assert e.export(items)==load(fn+'.csv')
   expected=[sha(prompt(r,p)) for r in items for p in perms]
   for m in z.models:
    assert [v['input_sha'] for v in rows(prefix+m)]==expected
 public_controls=[{k:str(v) for k,v in r.items()} for r in e.controls()]
 assert len(public_controls)==72 and public_controls==load('fork.csv')
 constructed=list(itertools.islice(e.jobs(),432))
 assert e.export(constructed)==load('ellipsis.csv')[:432]
 prompts=[sha(prompt(r,p)) for r in constructed for p in perms]
 for m in z.models:
  assert [r['input_sha'] for r in rows('gap_'+m)[:len(prompts)]]==prompts
 h.calculate();z.compute();br.compute_bounds()
 for k in names:assert before[k]==sha((root/(k+'.csv')).read_bytes()),k
 assert [nums(r,'start target n') for r in rows('ellipsis_matches')]==[[136,0,96],[233,97,17],[328,114,20],[216,0,14],[230,15,11],[241,28,68],[310,97,17],[405,114,20]]
 for key,name in [('P01_1','OpenLearn'),('P28_1','Treadway'),('P10_2','Thiessen')]:
  values=nums(get('quotation_regions',window=key,min_run=8),'private minority present labor')
  assert name+' &'+'&'.join(map(str,values))+'\\'+'\\' in tex
 assert get('quotation_regions',window='P28_1',min_run=16)['minority']=='0'
 assert '46 extracts from 34 URLs' in tex and 'Thirteen extracts' in tex
 for s in ['Post','Joy']:
  assert nums(get('ellipsis_rates',source=s,min_run=1),'matched quotation source_span')==([133,134,212] if s=='Post' else [130,134,209])
  seq=[r for r in rows('ellipsis_matches') if r['source']==s]
  assert int(seq[-1]['start'])-int(seq[-2]['start'])-int(seq[-2]['n'])==78
 assert get('ellipsis_rates',source='Joy',min_run=12)['matched']=='119'
 for k,expected in [(6,[2,5,3,2,0,0]),(8,[2,5,2,1,0,0]),(10,[2,5,2,1,0,0]),(12,[2,5,2,1,0,0]),(16,[2,4,2,1,0,0])]:
  assert [int(r['pages']) for r in rows('ellipsis_counts') if int(r['min_run'])==k]==expected
 for doc,key in zip(['Joy','sep_2019','safi_2023','hewitt_2026','metz','tinline','tudum','persaud','levine_2026','film_2026'],['Joy','SEP','Safi','Hewitt','Juul','Tinline','DiLillo','Persaud','Levine','Phillipson']):
  line=''.join('&'+get('ellipsis_pages',min_run=8,paragraph=i,doc=doc)['covered'] for i in range(172,176))
  assert '{'+key+'}'+line+'&' in tex
 def ans(d,f,g='course',m='mean'):
  return nums(get('ellipsis_answers',method=m,model='pool',group=g,doc=d,field=f),'option0 option1 unspecified unresolved')
 for d,n in zip('ABCDE',[0,16,16,32,78]):
  assert int(get('ellipsis_edits',group='course',view=d)['n'])==n+134
  ab=[ans(d,f)[0] for f in 'HSVT']+ans(d,'R')[:2]
  assert d+' &'+str(n)+'&'+'&'.join(map(str,ab))+'\\\\' in tex
 for a,c in [('B','C'),('B2','C2')]:
  assert [ans(d,f)[0] for d in (a,c) for f in 'HS']==[6,0,0,6]
 assert ans('E','T',m='majority')[0]==4
 assert ans('C','H')[1]==4 and ans('E','R',m='majority')[1]==6
 assert ans('J','T')[0]==ans('M','S')[0]==ans('citizens','S')[1]==6
 assert ans('denial','V')[1]==4 and ans('E','R','rewrite')[1]==5
 assert len(rows('ellipsis_votes'))==2268 and len(rows('boundary_votes'))==432
 for i,q in enumerate(['Relationship','Link','Two cases','Structure']):
  r=get('boundary_summary',method='mean',model='pool',subset='style'+str(i))
  values=nums(r,'source_alt source_cause source_unspec flip same')
  assert paired[i]['wording']==q
  values.extend([paired[i]['A_causal'],paired[i]['E_causal']])
  assert q+' &'+'&'.join(map(str,values))+'\\\\' in tex
 assert [int(get('boundary_summary',method='mean',model=m,subset='all')['flip']) for m in z.models]==[15,13,2]
 assert nums(get('boundary_summary',method='mean',model='pool',subset='span22'),'source_alt source_cause')==[6,6]
 assert nums(get('boundary_summary',method='majority',model='pool',subset='all'),'flip')==[18]
 reps=rows('boundary_repeat')
 assert len(reps)==30 and [x['doc'] for x in reps if x['changed']=='1']==['B']
 for key,values in [('Joy',[0,5]),('sep_2019',[1,1]),('film_2026',[1,6]),('hewitt_2026',[0,0])]:
  assert [sum(r['pred']=='0' and r['doc']==key and r['style'] in w for r in rows('boundary_votes')) for w in ['01','23']]==values
 for i,q in zip(['gold0','gold1','gold2','all'],['Alternative','Consequence','Unspecified','All']):
  vals=nums(get('ellipsis_metrics',method='mean',model='pool',subset=i),'n R_ok composed_ok')
  assert q+' &'+'&'.join(map(str,vals))+'\\\\' in tex
 assert nums(get('ellipsis_metrics',method='mean',model='pool',subset='all'),'S_ok direct_only composed_only')==[432,14,115]
 assert nums(get('ellipsis_metrics',method='majority',model='pool',subset='all'),'R_ok composed_ok')==[288,373]
 for t,n in [('0',260),('1',251),('all',511)]:
  assert nums(get('ellipsis_policy',model='qwen',form='swapped',truth=t),'direct_only paired_only')==[n,0]
 assert '99.25' in tex and '62.74' in tex and '576 passages' not in tex
 print('Restorations, archived policies, six paragraphs, 72 controls and all five article tables verified.')
