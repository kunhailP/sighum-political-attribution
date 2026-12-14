"""Build the offline review note, forms, and source index. See font/README.md."""
from forms import *
import markdown,embed,explorer
def build_all():
 s=markdown.markdown((ROOT/'Review.ko.md').read_text(),extensions=['tables'])
 s=s.replace("<p>EXPLORER_HERE</p>",explorer.html())
 page="""<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
 <title>말줄임표의 정치학 · F.4 연구 검토</title>
 <style>body{max-width:850px;font:17px/1.86 system-ui,sans-serif;color:#163443;margin:48px auto;padding:0 22px;word-break:keep-all}h1,h2,h3{line-height:1.42;color:#123448}h2{margin-top:46px;border-top:1px solid #cad7d7;padding-top:22px;font-size:1.33em}blockquote{border-left:5px solid #9d5025;color:#75330f;margin:0;padding:3px 16px;background:#fff6ef}a{color:#00685f;text-underline-offset:.21em}table{border-collapse:collapse;font-size:.9em;word-break:normal;width:100%}th,td{padding:10px 7px;border-bottom:1px solid #bccdcc;text-align:left}th{color:white;background:#164a50}tr:nth-child(even){background:#f1f8f7}li{margin-bottom:10px}@media(max-width:580px){body{font-size:15px;margin:20px auto;padding:0 14px}table{font-size:12px}th,td{padding:7px 3px}h1{font-size:26px}}</style>"""+s+'</html>'
 (ROOT/'Review.html').write_text(embed.embed(page))
 build()
 p={r['doc']:r for r in load('../study/history/results/pages.csv')}
 sources=[]
 for x in docs()[:12]:
  k=x['k'];spec=p.get(k)
  sources.append(dict(id=k,title=x['label'],url=x['url'],location=(str(regions[k][0])+'..'+str(regions[k][1]-1) if spec else 'PDF p. 1' if k=='body' else 'PDF pp. 5–6'),sha256=(spec['sha256'] if spec else '6a3f72ac7255cb2e949017ec8f06a51db4f3113e4585c08b985a79913aa877d2')))
 sources.extend([dict(id='critique',title='Bringsjord · Inference schema',url=aurl+'#page=2',location='PDF p. 2',sha256=sources[-1]['sha256']),dict(id='footnote',title='Bringsjord & Govindarajulu · Notes',url=p['sep_2019']['source']+'notes.html#note-44',location='Note 44',sha256='00c393c818f0974debab9736befcdb47f1244ff0c36a472ce8c51f45e7deb111')])
 write('sources.csv',sources)
if __name__=='__main__':build_all()
