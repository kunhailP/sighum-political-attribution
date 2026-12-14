"""Build blank forms. No model answers, proposed interpretations or document text embedded."""
from embed import embed
from collate import ROOT,read
import json
s={i['id']:i for i in read('sources.csv')}
items=[
 ('Joy','Bill Joy · Wired (2000)','도입부의 긴 인용과 직후 세 문단'),
 ('hex','Hexmoor, Castelfranchi & Falcone · Agent Autonomy (2003)','연구자 사본 PDF 7쪽의 인용과 앞뒤 단락'),
 ('MK','Millar & Kerr · Robot Law (2016)','출판본 103쪽의 인용, 104쪽, 126–127쪽의 결론. 링크는 PDF 2쪽부터 확인'),
 ('persaud','Christine Persaud · WiFi HiFi (2026)','글 마지막의 긴 인용. 그 앞의 인용과 마지막 평가도 별도로 읽기'),
 ('levine_2026','Judith Levine · The Guardian (2026)','Kurzweil을 소개하는 대목부터 인용 뒤 논의까지'),
 ('film_2026','Daisy Phillipson · The Tab (2026)','기계의 의사결정을 다룬 인용과 다음 단락, 기자의 최종 요약')]
for who,order in [('A',[0,3,1,5,2,4]),('B',[4,2,5,1,3,0])]:
 docs=[dict(k=items[i][0],label=items[i][1],hint=items[i][2],url=s[items[i][0]]['url']) for i in order]
 form=(ROOT/'reader.in').read_text().replace('DOCS_HERE',json.dumps(docs,ensure_ascii=False)).replace('WHO_HERE',who)
 (ROOT/('Reader-'+who+'.html')).write_text(embed(form))
