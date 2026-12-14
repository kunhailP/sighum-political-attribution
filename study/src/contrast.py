"""Additional controlled contrasts, defined before scoring on the revised manuscript."""
import json,re
from data import dump,FRAMES
def main():
 mixed=[];direct=[]
 for l in open('data/control.jsonl'):
  r=json.loads(l)
  if r['topic']%4:continue
  new=json.loads(l)
  a,b=r['opt']
  k=r['gold'] if r['focus']==1 else r['other']
  t=r['order']^r['focus']^1
  from data import TOPICS
  z=TOPICS[r['topic']][0]
  line=FRAMES[r['frame']^4].format(v='reviewer',x=r['opt'][k][4:],y=r['opt'][1-k][4:],z=z)
  parts=re.split(r'(?<=\.) ',r['premise'])
  assert len(parts)==2 and 'reviewer' in parts[t]
  parts[t]=line
  new['premise']=' '.join(parts)
  if r['focus']==1:new['isolate']=line
  assert new['isolate']==parts[r['order']]
  mixed.append(new)
  if r['focus']==0:
   for code,v in [('matched',r),('mixed',new)]:
    q=dict(v)
    q['id']=code+'_'+r['id'];q['cell']=code+'_'+r['cell'];q['kind']=code
    q['gold']=int(r['other']!=r['gold']);q['other']=q['gold']
    q['question']='Do the author and the reviewer give final decision-making authority to the same actor or to different actors?'
    q['opt']=['the same actor','different actors']
    q['hyp']=['The author and the reviewer give final decision-making authority to '+x+'.' for x in q['opt']]
    q['isolate']=q['premise']
    direct.append(q)
 assert len(mixed)==len(direct)==1152 and len(set(r['premise'] for r in mixed))==576
 assert all(sum(r['gold'] for r in direct if r['kind']==k)==288 for k in ['matched','mixed'])
 dump('mixed',mixed);dump('direct',direct)
if __name__=='__main__':main()
