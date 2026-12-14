"""A blank verification worksheet for the responsible author. Do not store answers here."""
from design import *
def tasks():
 text=(ROOT/'article/paper.tex').read_text()
 bib=(ROOT/'article/references.bib').read_text()
 items=re.split(r'(?m)^@\w+\{',bib)[1:]
 refs={r.split(',',1)[0]:r for r in items}
 assert len(refs)==35
 def source(r):
  return re.search(r'\burl\s*=\s*[\{"](https?://[^}"]+)',r,re.I)[1]
 def row(kind,subj,where,check,link):
  return [kind,subj,where,check,link,'미검토','','','','']
 for chapter in (6,7,8):
  for loc,q in [
    ('§2.1, §4.1','조이와 커즈와일의 수용 경로를 다루는가? 저자 발견 순서와 정확한 문구 비교를 구분한다.'),
    ('§4.1, 그림 1','2005년 브링스요르드 본문과 부록을 직접 대조하는가? 개인 장치와 대규모 체계의 구별까지 확인한다.'),
    ('§4.2','모엔과 브링스요르드를 다루는가? 소수가 지배하는 경우와 관리의 예외일 수 있는 경우를 구분하는지 확인한다.'),
    ('§4.3–4.4','백과 본문과 각주 44를 구별하는가? 감독 조건과 추론 비판의 연속성을 따로 기록한다.'),
    ('§6, §7','특정 구절의 누락과 원문을 다시 제시했을 때 생기는 귀속 문제를 다루는가? 중복되는 주장은 쪽수와 함께 인용한다.')]:
   yield row('수용사','Fleming · Anti-Tech · '+str(chapter)+'장',loc,q,source(refs['Fleming26']))
 checks={
 'K42':'§42. 소집단에서의 참여와 자율성의 정도에 관한 단서를 함께 확인한다.',
 'K94':'§94. 선의의 권력 행사와 자유의 관계가 §174의 해석을 어디까지 뒷받침하는가?',
 'K':'§172–176. 예외의 문법적 범위와 시점, 전제 실패, 혼합 시나리오를 대조한다.',
 'Fleming24':'개념의 형태와 계보를 구분하는 방법을 수용사에 적용한 것이 타당한가?',
 'Fleming26':'판본과 목차를 대조한다. 본문 검토를 마치기 전에는 선취권을 주장하지 않는다.',
 'AAAI':'PDF 1, 2, 5–6쪽. 주어의 범위, 생략, 부록의 인용과 추론 비판을 따로 기록한다.',
 'SEP':'2019년 여름 보관본과 각주 44. 조건의 차이가 단지 시점 차이일 수 있는가?',
 'Moen':'공개본 3쪽 각주 13 및 5쪽. 괄호는 통제자를 가리키는 약칭일 수 있는가? 인용과 필자의 서술을 구별한다.',
 'Hewitt':'취약성으로의 이행과 병렬적 압축을 구분한다. 소수 권력의 기원까지 추론하지 않는다.',
 'Phillipson':'인용이 앞선 설명을 한정하는가? 다섯 토큰 차이가 해석을 바꾸는지 본다.',
 'Tinline':'누구에게 어떤 전망이 귀속되는가? 조건부 표현을 함께 확인한다.',
 'Messerly':'집단적 선택과 권한의 분포를 구별한다. 개인 장치 통제가 명시되는가?',
 'Marti':'PDF 43쪽. 주민의 운명에 관한 권한과 기계 운영권의 차이를 확인한다.',
 'Jones':'38–39쪽 조이의 독서 경위와 선행 해석을 직접 대조한다.',
 'Galliott':'기술 이해 부담에 관한 요약의 범위를 확인한다. 초록 이상의 주장은 본문에서 확인한다.',
 'Sneiderman26':'불일치의 소실과 양립 가능한 진술의 잘못된 귀속을 대조한다.',
 'Liu25':'상충하는 문맥에서의 질문응답과 한 쪽의 침묵을 구별한다.'}
 for k,r in refs.items():
  title=re.search(r'\btitle\s*=\s*(.+?)(?:\},|",)\s*(?=[a-zA-Z]+\s*=|\n)',r,re.S|re.I)[1]
  title=' '.join(re.sub(r'\\textquotedbl(?:left|right)|[{}"]','',title).split())
  lines=[str(i) for i,line in enumerate(text.splitlines(),1) if any(k in group.split(',') for group in re.findall(r'\\cite[tp](?:\[.*?\])?\{(.*?)\}',line))]
  assert lines and len(title)<260,(k,lines,title)
  yield row('문헌',k+' · '+title,'paper.tex 행 '+', '.join(lines),checks.get(k,'저자명·서명·일자·판본과 원고에서 인용한 논지를 원자료에 대조한다.'),source(r))
def main():
 data=list(tasks())
 assert len(data)==50
 with open(ROOT/'author-check.csv','w',encoding='utf-8-sig',newline='') as f:
  csv.writer(f,lineterminator='\n').writerows([['구분','대상','원고 위치','확인할 질문','링크','상태','검토 판본과 쪽·각주','확인한 근거를 자기 말로','가장 강한 다른 독해','수정할 문장과 이유']]+data)
if __name__=='__main__':main()
