"""Exploratory distractor-only deletions after examining the cross-excerpt failures."""
from extra import *
def cut(s,a,b):
 toks=list(re.finditer('[A-Za-z0-9]+',s))
 return s[:toks[a].start()]+'[…]'+s[toks[b-1].end():]
def edits():
 d=extract()
 for a,b,m,n in [('H','entry',(80,88),(61,69)),('V','appendix',(346,367),(306,327))]:
  assert m[1]-m[0]==n[1]-n[0]
  for lab in ['number','target']:
   for tag,other in [('intact',d[b]),('minus',cut(d[b],*m)),('sham',cut(d[b],*n))]:
    for j in (0,1):
     x=[d['body'],other][::1-2*j];p=['Target','Companion'][::1-2*j] if lab=='target' else ['Extract 1','Extract 2']
     s=p[0]+':\n'+x[0]+'\n\n'+p[1]+':\n'+x[1]
     for i,q in enumerate(questions[a][0]):
      yield item('cut',lab+'-'+tag,a,i,['first','last'][j],s,'Answer for '+p[j]+' alone. '+q,questions[a][1],int(codes['body']['RHVW'.index(a)]))
if __name__=='__main__':
 items=list(edits())
 if '--run' not in __import__('sys').argv:write('edits.csv',map(public,items))
 else:
  assert [{k:str(x) for k,x in public(r).items()} for r in items]==load('edits.csv')
  import infer,torch
  for k in ('qwen','phi','olmo'):
   infer.infer(k,items,prefix='edit_')
   torch.cuda.empty_cache()
