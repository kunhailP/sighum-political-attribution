"""Summarize two private readings. No free text leaves the local reader files."""
import json,sys
from forms import docs
from design import load
from collections import Counter
values={'R':['대안으로 구별','의존으로 소수에게 취약'],'H':['감독해도 의존 가능','감독 없는 결정 명시'],'V':['가능','불가능'],'W':['자유로움','자유롭지 않음']}
for options in values.values():options.extend(['명시되지 않음','둘 이상 또는 판정 보류'])
values['compare']=['그렇다','일부만','아니다','보류']
def read(p,who):
 d=json.loads(open(p,encoding='utf-8').read())
 assert d['version'] in ['F-01-'+who,'F-02-'+who] and d['phase']==2
 forms=d['entries']
 expected=docs()[:12] if 'F-01-' in d['version'] else docs()
 assert set(forms)=={r['k'] for r in expected}
 for f in forms.values():
  assert f.get('access') in ('읽음','접근 불가','생략')
  if f.get('access')=='읽음':
   assert all(f.get(k,'').strip() for k in 'where voice what how use why R H V W compare cite limits'.split())
   assert all(f[k] in opts for k,opts in values.items())
 return forms
def score(forms):
 # Recompute the full-appendix comparison only. The 65-token cut was not read separately.
 labels={k:str(values['V'].index(v['V'])) for k,v in forms.items() if v['access']=='읽음' and v['V'] in values['V'][:3]}
 cs=Counter()
 if 'appendix' not in labels:return cs
 for r in load('results/switch_pairs.csv'):
  if r['group']!='long' or r['method']!='mean':continue
  k='body' if r['name']=='Bringsjord' else r['name']
  if k not in labels:continue
  key=(labels[k]+labels['appendix'])[::1 if r['positions']=='0' else -1]
  for scope in ['all','different' if key[0]!=key[1] else 'equal']:
   cs[scope,'n']+=1
   for condition in ['both','selected']:cs[scope,condition]+=int(key==r[condition])
 return cs
def run(a,b):
 x=read(a,'A');y=read(b,'B')
 assert set(x)==set(y),'같은 버전끼리만 비교하세요.'
 shared=[k for k in x if x[k]['access']==y[k]['access']=='읽음']
 print('공동 열람 구간',len(shared),'중복 문헌을 합친 편수',len({'AAAI' if k in ('body','appendix') else k for k in shared}))
 for key in values:
  decisive=[k for k in shared if '보류' not in x[k][key]+y[k][key]]
  print(key,'보류 포함 일치',sum(x[k][key]==y[k][key] for k in shared),'/',len(shared),'양측 보류 제외 후 일치',sum(x[k][key]==y[k][key] for k in decisive),'/',len(decisive))
  for k in shared:
   if x[k][key]!=y[k][key] or k not in decisive:print('  ',k,x[k][key],'/',y[k][key])
 print('공동 열람이 아닌 구간',*sorted(set(x).difference(shared)))
 for who,forms in [('A',x),('B',y)]:
  counts=score(forms)
  if not counts:print(who,'공동 비교에 필요한 부록 또는 해설의 V 판정 없음');continue
  for q in ['all','different','equal']:
   if counts[q,'n']:print(who,'전체 부록 V',q,'쌍 수',counts[q,'n'],'동시 정답',counts[q,'both'],'분리 정답',counts[q,'selected'])
 print('반복 조건의 수입니다. 근거와 대안 해석은 각 원기록에서 확인하세요. 다수결이나 자동 확정은 하지 않습니다.')
if __name__=='__main__':run(*sys.argv[1:])
