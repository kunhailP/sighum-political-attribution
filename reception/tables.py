from collate import ROOT,read
s=read('scores.csv');p=read('probe-summary.csv')
out=[];s2=[]
for id,name in [('qwen','Qwen3'),('phi','Phi-4'),('olmo','OLMo 3')]:
 for j in ['0','1']:
  w,d=[r for r in s if r['model']==id and r['prompt']==j]
  fp=[float(x['false_positives']) for x in p if x['model']==id and x['prompt']==j]
  assert all(float(r['true_positives'])==16 for r in p)
  out.append(' & '.join([name,'I' if j=='0' else 'II',str(int(float(w['correct']))),str(int(float(d['correct']))),d['target'],d['other'],d['variant']])+r' \\')
  s2.append(' & '.join([name,'I' if j=='0' else 'II']+[f'{v:g}' for v in fp])+r' \\')
for name,lines in [('cuts',out),('cue',s2)]:
 (ROOT/'article'/(name+'.tex')).write_text('\n'.join(lines)+'\n')
