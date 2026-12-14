"""Two blank reading packets. Full text stays at the cited sites."""
from design import *
from pathlib import Path
labels=['Bill Joy · Wired · 2000','Bringsjord & Govindarajulu · SEP · Summer 2019','Jeff Hewitt · Boston Globe · 2026','Michael Safi · Guardian · 2023','Matt Juul · Boston Globe · 2026','John DiLillo · Netflix Tudum · 2026','Phil Tinline · The New World · 2026','Christine Persaud · WiFi HiFi · 2026','Judith Levine · Guardian · 2026','Daisy Phillipson · Film Shrine · 2026']
order=['Joy','sep_2019','hewitt_2026','safi_2023','metz','tudum','tinline','persaud','levine_2026','film_2026']
hints=[
 '책 속에서 발견한 글을 옮긴 세 문단. First let us postulate로 시작하는 부분부터 읽고 이후 해설도 확인합니다.',
 'Joy를 거론하며 Philosophers would로 시작하는 문단과 그 다음 문단. 각주 44는 별도 근거로 다룹니다.',
 'Kaczynski’s main argument로 시작하는 문단 전체. 그 다음 문단도 대조합니다.',
 'Entitled로 시작하며 선언문을 소개하는 문단. 뒤의 플레밍 인터뷰는 따로 적습니다.',
 'Looking back으로 시작하는 두 문단. 인용 발언의 주체를 확인합니다.',
 'Ted prepares로 시작하는 토론 준비 문단. 뒤의 출판 대목도 확인합니다.',
 'The Unabomber himself로 시작하는 문단과 다음 In 1995 문단. 서술 주체에 유의합니다.',
 'First let us postulate로 시작하는 인용 두 문단. 앞뒤에서 이동한 대목은 따로 적습니다.',
 'In that book으로 시작하는 문단부터 The author로 시작하는 문단까지 세 문단.',
 'Here’s the full passage가 든 문단에서 useless burden이 든 문단까지. 뒤의 해설은 따로 적습니다.']
aurl='https://cdn.aaai.org/Symposia/Fall/2005/FS-05-06/FS05-06-004.pdf'
def docs():
 pages={r['doc']:r for r in load('../study/history/results/pages.csv')}
 d=[dict(k=k,url=pages[k]['source'],label=l,hint=h) for k,l,h in zip(order,labels,hints)]
 d.extend([dict(k='body',url=aurl+'#page=1',label='Selmer Bringsjord · AAAI · 2005 · I',hint='PDF 1쪽 Argument #1에서 We로 시작해 마지막 정책 판단으로 끝나는 단락. 2쪽의 도식과 비판은 별도로 대조합니다.'),
           dict(k='appendix',url=aurl+'#page=5',label='Selmer Bringsjord · AAAI · 2005 · II',hint='PDF 5쪽 First let us postulate에서 6쪽 참고문헌 바로 앞까지. 같은 문헌의 첫 쪽과 분리하여 기록합니다.')])
 details={r['id']:r['url'] for r in load('external_sources.csv')+load('additional_sources.csv')}
 d.extend([dict(k='Messerly',url=details['Messerly'],label='John Messerly · Reason and Meaning · 2016',hint='Joy traces로 시작하는 문단과 다음 If we choose 문단까지 읽습니다. 앞뒤 논평은 구분합니다.'),
           dict(k='Marti',url=details['Marti']+'#page=43',label='Stefan Marti · 2001',hint='PDF 43쪽 조이 독서노트에서 [Theodore로 시작하는 항목 전체. 다음 [Hans 항목 전까지 읽습니다.'),
           dict(k='Moen',url=details['Moen']+'#page=3',label='Ole Martin Moen · Bioethics · 2019',hint='저자 공개본 PDF 3쪽 Kaczynski thinks technological progress로 시작하는 문단부터 각주 13을 단 인용문 끝까지. 인용 전후의 문장을 구별해 기록합니다.')])
 return d
def build():
 import embed
 s=(ROOT.parent/'reception/reader.in').read_text().replace('E ·','F.2 ·').replace('E-02-','F-02-').replace("+'/6'","+'/'+docs.length").replace('n!==6','n!==docs.length')
 s=s.replace('인용문의 경계와 필자의 주장','발화자와 권한의 범위').replace('먼저 글의 인용 범위와 필자 자신의 설명을 구분해 읽으세요.', '문헌 14편의 지정 구간 15곳을 판독합니다. 먼저 구간 안의 문장과 주위 해설을 구분하세요. 원문을 옮기지 않아도 됩니다.')
 s=s[:s.index('const fields')]+"""const fields=[['where','열람일과 판본, 증거 문단과 문장 위치'],['voice','누구의 견해인가요? 인용·재서술·필자의 평가를 분리하세요.'],['what','누가 무엇을 결정하고 누구에게 무엇이 남나요? 명시되지 않으면 그렇게 적으세요.'],['how','조건, 가능성, 예측, 의무를 구분하고 진술 사이의 관계를 서술하세요.'],['use','이 대목의 기능',uses],['why','가장 강한 다른 해석과 근거 위치']]
const opt=['','명시되지 않음','둘 이상 또는 판정 보류']
const second=[
 ['R','기계에 대한 의존과 소수 지배의 관계',opt.concat(['대안으로 구별','의존으로 소수에게 취약'])],
 ['H','기계가 결정할 때의 인간 감독',opt.concat(['감독해도 의존 가능','감독 없는 결정 명시'])],
 ['V','일반인의 개인 장치 통제',opt.concat(['가능','불가능'])],
 ['W','만족스러운 관리 아래 자유에 대한 명시적 평가',opt.concat(['자유로움','자유롭지 않음'])],
 ['compare','원문과 비교할 수 있는 단위인가요?',['','그렇다','일부만','아니다','보류']],
 ['cite','각 판단의 근거 위치와 원문 절 번호. 진술이 없으면 검토 범위를 적으세요.'],
 ['limits','표현·적용 범위·조건이 달라졌나요? 구간 밖의 근거나 반례와 확신하기 어려운 점을 기록하세요.']]
"""+s[s.index('function ok'):]
 s=s.replace('원문의 §§127–129, 172–177과 대조하세요. 아래 네 진술은 수용문이 제173절에서 인용한 부분 안에서만 판단하세요. 밖에서 되살아나는 내용은 별도 근거란에 적으세요.', '원문 §§42, 94, 172–176과 대조합니다. 네 선택 문항은 지정된 구간 안의 명시적 근거만 판단합니다. 선후 관계와 인과를 구별하세요. 구간 밖의 단서는 마지막 칸에 적습니다.').replace('PDF 27–28, 38–40쪽','PDF에서 절 번호로 검색')
 for who in 'AB':
  dd=docs()
  if who=='B':dd.reverse()
  t=s.replace('DOCS_HERE',json.dumps(dd,ensure_ascii=False)).replace('WHO_HERE',who)
  (ROOT/f'Reader-{who}.html').write_text(embed.embed(t))
if __name__=='__main__':build()
