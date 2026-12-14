"""Build the D bibliography audit and the separate, offline author worksheet."""
from pathlib import Path
import csv, re, json
root=Path(__file__).resolve().parents[1]
out=root/'review'
bib=(root/'paper/references.bib').read_text()
audit=list(csv.DictReader((root/'study/audit/Sources.csv').open(encoding='utf-8-sig')))
for k,label,title,note in [
 ('K42','Washington Post 1995.09.19','Industrial society and its future: Part 2 of 10','§§42–44 원문 대조. 심리학적 일반화는 검증하지 않았다.'),
 ('Pettit','Cambridge University Press 초록·서지','Freedom as non-domination','비교 관점. 장 전체 또는 사상적 계보의 검증이 아니다.'),
 ('Lovett','Stanford Encyclopedia of Philosophy','Republicanism','2026 여름 보존판. 재량적 권력과 간섭의 구별을 확인했다.')]:
 block=bib.split('{'+k+',',1)[1]
 url=re.search(r'url=\{([^}]+)\}',block)[1]
 audit.append(dict(key=k,title=title,source=url,verification=label,note=note))
with (out/'Sources.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(audit[0]));w.writeheader();w.writerows(audit)
urls={r['key']:r['source'] for r in audit}
jobs=[
 ('H1','두 갈래와 혼합','§§172–176의 조건을 각각 한 줄로 쓰세요. §176의 예가 두 갈래 사이의 인과관계까지 허용하는 근거가 있나요?',['K']),
 ('H2','가장 중요한 반례','Hewitt의 leaving 앞뒤에서 생기는 변화를 적으세요. 의존이 커진다는 주장과 지배 집단이 새로 생긴다는 주장을 어느 단어가 각각 지지하나요?',['Hewitt','K']),
 ('H3','자유와 선의','§94와 §174 마지막에서 행복과 자유가 어떻게 대비되나요? §42의 집단적 활동과 §43의 예외를 고려해 해석의 한계를 정하세요.',['K42','K94','K']),
 ('H4','이해관계가 걸린 발화','§96의 논리와 당시 게재 결정의 이유를 따로 기록하세요. 매체 접근이라는 예에서 보편적 결론을 낼 수 있나요?',['K94','Kurtz']),
 ('H5','인용과 요약의 범위','Phillipson의 마지막 요약이 받는 문장을 찾으세요. Joy에서 두 분기의 직접 인용 범위와 인용자 자신의 평가를 구분하세요.',['Phillipson','Joy','K']),
 ('H6','발화의 계보','Persaud와 Safi가 공유하는 구절에서 생존자·연구자·기자 중 누구의 말인지, 인용과 승인을 구분할 수 있는지 점검하세요.',['Persaud','Safi']),
 ('H7','비교 틀의 한계','자의적 권력의 가능성과 기술적 의존이 분리되는 사례가 있나요? 계보 주장으로 읽힐 만한 문장은 표시하세요.',['Pettit','Lovett','K94']),
 ('H8','플레밍의 표현과 연구 범위','인터뷰 약 8분 10초에서 9분 15초를 직접 듣고 자동 전사 해석을 대조하세요. 2024년 논문이 제공하는 근거와 구분하세요.',['KPCW','Fleming24'])]
for row in csv.DictReader((root/'theory/Fleming-check.csv').open()):
 key='Ch'+row['chapter'];urls[key]=row['chapter_link']
 jobs.append((key,row['title'],row['question']+'? 장 본문과 주석을 확인한 경우에만 판본과 쪽수를 적으세요. 접근이 막히면 미열람으로 두세요.',[key,'Fleming26']))
manifest=[dict(id=i,title=t,q=q,links={k:urls[k] for k in keys}) for i,t,q,keys in jobs]
(out/'Author.html').write_text((out/'Author.in').read_text().replace('TASKS_HERE',json.dumps(manifest,ensure_ascii=False)))
