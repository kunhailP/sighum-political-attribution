import csv,json,hashlib
from pathlib import Path
base=Path(__file__).parent
def documents(who):
 d=[{'doc':r['doc'],'url':r['url']} for r in csv.DictReader((base/'sampling.csv').open()) if r['candidate']=='1']
 return sorted(d,key=lambda x:hashlib.sha256(('scope01|'+who+'|'+x['doc']).encode()).hexdigest())
if __name__=='__main__':
 urls={r['key']:r['source'] for r in csv.DictReader((base.parent/'study/audit/Sources.csv').open(encoding='utf-8-sig'))}
 src=[['§§42–44','https://www.washingtonpost.com/archive/politics/1995/09/19/industrial-society-and-its-future-part-2-of-10/0c7221bb-7db2-4d98-81a9-68773bdd8beb/'],['§§94–96',urls['K94']],['§§171–177',urls['K']]]
 for who in 'AB':
  d=documents(who)
  page=(base/'template.html.in').read_text().replace('__DOCS__',json.dumps(d)).replace('__WHO__',who).replace('__SOURCES__',json.dumps(src))
  (base/f'reader-{who}.html').write_text(page)
  print(who,[a['doc'] for a in d])
