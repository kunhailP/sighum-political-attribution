"""Post hoc 2x2 role cue manipulation. Original policy microtexts + bridge use the same two color names."""
import re,itertools,json
from data import dump
def tags():
 seq=[]
 for corpus in ['bridge','control']:
  for l in open('data/'+corpus+'.jsonl'):
   r=json.loads(l)
   # Mechanically spaced items (topic 0,4,8), each frame, ME only. Not a holdout.
   if corpus=='control' and (r['topic']%4!=0 or r['kind']!='ME'): continue
   keys=('excerpt','commentary') if corpus=='bridge' else ('author','reviewer')
   for left,right in itertools.product(['amber','indigo'],repeat=2):
    m={keys[0]:left,keys[1]:right}
    s=json.loads(l);s['kind']=corpus+'_'+left+'_'+right
    s['id']=s['kind']+'_'+s['id'];s['cell']=s['kind']+'_'+s['cell']
    def sub(text):
     return re.sub(r'\b('+'|'.join(keys)+r')\b',lambda x:m[x[0]]+' '+x[0],text)
    for key in ['premise','isolate','question']:s[key]=sub(s[key])
    s['hyp']=list(map(sub,s['hyp']))
    assert s['premise']!=r['premise'] and s['question']!=r['question']
    seq.append(s)
 dump('tags',seq)
if __name__=='__main__':tags()

