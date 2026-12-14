"""Compare final E exports offline. Never score historical interpretations as model errors."""
from pathlib import Path
import json,sys
from collections import Counter
from collate import NAMES
def validate(path,who):
 data=json.loads(Path(path).read_text())
 if data.get('phase')!=2 or data.get('version')!='E-02-'+who or set(data['entries'])!=set(NAMES):raise ValueError('Check the stage, version and reader')
 for a in data['entries'].values():
  if a.get('access') not in ['읽음','접근 불가','생략']:raise ValueError('Missing access decision')
  if a['access']=='읽음':
   for k in 'where end voice use why p b c d link cite limits'.split():
    if not a.get(k,'').strip():raise ValueError('Missing evidence / judgment')
   if any(a[k] not in ['명시','추론 가능','근거 없음','반대','불명'] for k in 'pbcd'):raise ValueError('Invalid judgment')
 return data['entries']
def compare(a,b):
 ids=[k for k in NAMES if a[k]['access']==b[k]['access']=='읽음']
 print('Read by both',len(ids),'of',len(NAMES))
 print('Excluded',[(k,a[k]['access'],b[k]['access']) for k in NAMES if k not in ids])
 for label in 'p b c d link use'.split():
  pairs=Counter((a[k][label],b[k][label]) for k in ids)
  print(label,sum(n for (x,y),n in pairs.items() if x==y),'/',len(ids),dict(pairs),'disagreements',[k for k in ids if a[k][label]!=b[k][label]])
 print('Compare endpoint and surrounding evidence locations by hand before adjudication.')
if __name__=='__main__':
 if len(sys.argv)!=3:raise SystemExit('python reception/compare.py private/A.json private/B.json')
 compare(validate(sys.argv[1],'A'),validate(sys.argv[2],'B'))
