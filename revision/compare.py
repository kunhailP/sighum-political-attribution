"""Compare two independently saved final JSON records locally. Output contains no free text."""
import json,sys
from forms import docs
from collections import Counter
def read(p,who):
 d=json.load(open(p))
 assert d['version']=='F-01-'+who and d['phase']==2
 forms=d['entries']
 assert set(forms)=={r['k'] for r in docs()}
 for f in forms.values():
  assert f.get('access') in ('읽음','접근 불가','생략')
  if f.get('access')=='읽음':
   assert all(f.get(k,'').strip() for k in 'where voice what how use why R H V W compare cite limits'.split())
 return forms
def run(a,b):
 x=read(a,'A');y=read(b,'B')
 shared=[k for k in x if x[k]['access']==y[k]['access']=='읽음']
 print('공동 열람 구간',len(shared),'중복 문헌을 합친 편수',len({'AAAI' if k in ('body','appendix') else k for k in shared}))
 for key in 'R H V W compare'.split():
  print(key,'완전 일치',sum(x[k][key]==y[k][key] for k in shared),'/',len(shared))
  for k in shared:
   if x[k][key]!=y[k][key] or '보류' in x[k][key]:print('  ',k,x[k][key],'/',y[k][key])
 print('공동 열람이 아닌 구간',*set(x).difference(shared))
 print('근거와 대안 해석은 각 원기록에서 확인하세요. 다수결이나 자동 확정은 하지 않습니다.')
if __name__=='__main__':run(*sys.argv[1:])
