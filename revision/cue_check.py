"""Deliberately retrospective lexical rule. It has access to the template vocabulary."""
from ellipsis import *
import boundaries
def cues(s):
 text=' '.join(tok(s))
 elite=int('elite' in text.split())
 alt=int('alternative' in text.split() or 'on the other hand' in text)
 cause=int(any(c in text for c in ('as a direct result','direct consequence','reliance causes')))
 pred='2' if not elite or alt==cause else '0' if alt else '1'
 return dict(elite=elite,alt=alt,cause=cause,pred=pred)
def records():
 for k,s,g in constructed():
  yield dict(group='fork',id=k,sha256=sha(s),**cues(s),reference=str(g['R']))
 for group,k,s in boundaries.variations():
  yield dict(group=group,id=k,sha256=sha(s),**cues(s),reference={'alternative':'0','consequence':'1'}.get(group,'-'))
 for group,k,s in restorations():
  if group=='course' and k in ['citizens','M']:
   yield dict(group=group,id=k,sha256=sha(s),**cues(s),reference='-')
def verify(source):
 r=load('results/ellipsis_cues.csv')
 if source:
  assert r==[{k:str(v) for k,v in x.items()} for x in records()]
 public={k:cues(s) for k,s,g in constructed()}
 hashes={(a['group'],a['doc']):a['sha256'] for a in load('ellipsis.csv')+load('boundaries.csv')}
 assert len(r)==110
 for x in r:
  assert hashes[x['group'],x['id']]==x['sha256']
  if x['group']=='fork':assert all(x[k]==str(v) for k,v in public[x['id']].items())
  assert x['reference']=='-' or x['reference']==x['pred']
 assert len([x for x in r if x['reference']!='-'])==90
 assert {x['id']:x['pred'] for x in r if x['group']=='course'}=={'citizens':'0','M':'0'}
if __name__=='__main__':
 if '--source' in sys.argv:write('results/ellipsis_cues.csv',records())
 verify('--source' in sys.argv)
