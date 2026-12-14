"""Post-observation stress tests. Do not present these as preregistered."""
from data import dump
from secondary import anchors
import json,sys
def main(fn):
 pieces=anchors(fn)
 rows=[];orig=[json.loads(l) for l in open('data/bridge.jsonl')]
 for mode in ['literal','neutral_roles','parallel','parallel_bare']:
  for r in orig:
   a,b=(r['gold'],r['other']) if not r['focus'] else (r['other'],r['gold'])
   j=json.loads(json.dumps(r));j['kind']=mode;j['cell']=mode+r['cell'];j['id']=mode+r['id']
   if mode=='literal':
    j['opt'][1]='a tiny elite'
    j['hyp'][1]=j['hyp'][1].replace('a small elite','a tiny elite')
   elif mode=='neutral_roles':
    for k in ['premise','question','isolate']:
     j[k]=j[k].replace('excerpt','amber account').replace('commentary','indigo account')
    j['hyp']=[v.replace('excerpt','amber account').replace('commentary','indigo account') for v in j['hyp']]
   else:
    labels=['excerpt','commentary']
    opt=j['opt']
    if mode=='parallel':
     verb=['assigns final authority to','grants control to','gives the last word to','ascribes control to','attributes final authority to','gives sole control to','leaves the final say to','places control in the hands of'][r['frame']]
     lines=[f'The {v} {verb} {opt[chosen]}.' for v,chosen in zip(labels,[a,b])]
    else:
     if r['frame']>0:continue
     # Both passages are alternative clauses in the original. Anonymous accounts are test labels.
     lines=[f'The {v} account reads: "{pieces[chosen]}."' for v,chosen in zip(['amber','indigo'],[a,b])]
     j['question']=j['question'].replace('excerpt','amber account').replace('commentary','indigo account')
     j['hyp']=[v.replace('excerpt','amber account').replace('commentary','indigo account') for v in j['hyp']]
    rev=j['focus']^j['order']
    j['premise']=' '.join(lines[::1-2*rev]);j['isolate']=lines[r['focus']]
   rows.append(j)
 dump('stress',rows)
if __name__=='__main__':main(sys.argv[1])

