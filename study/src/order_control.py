"""Post hoc alternative form pairing. Preserve the existing matched and mixed controls."""
from data import TOPICS,FRAMES,dump
import json,re
def make():
 rows=[];qrows=[]
 qs={x['id']:x for x in map(json.loads,open('data/direct.jsonl'))}
 for r in map(json.loads,open('data/control.jsonl')):
  if r['topic']%4:continue
  x=r['gold'] if r['focus']==1 else r['other']
  s=FRAMES[r['frame']^5].format(v='reviewer',x=r['opt'][x][4:],y=r['opt'][1-x][4:],z=TOPICS[r['topic']][0])
  parts=re.split(r'(?<=\.) ',r['premise'])
  i=r['order']^r['focus']^1
  assert 'reviewer' in parts[i]
  parts[i]=s
  r['premise']=' '.join(parts);r['isolate']=parts[r['order']]
  rows.append(r)
  if not r['focus']:
   q=qs['mixed_'+r['id']]
   q.update(kind='swapped',premise=r['premise'],isolate=r['premise'],id='swapped_'+r['id'],cell='swapped_'+r['cell'])
   qrows.append(q)
 assert len(qrows)==576 and len(rows)==1152
 dump('swapped',rows);dump('compare',qrows)
if __name__=='__main__':make()
