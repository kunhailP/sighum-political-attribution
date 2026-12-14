"""Different-author V check. See transfer-plan.md and transfer-selection.md."""
from cut import *
import sys
src={
 'Messerly':('JM.html','81b8d3de79634e72acd5cc88a44cd78cbd16cc0748456b24cad59bb2c2646216',
 'https://reasonandmeaning.com/2016/02/15/summary-of-bill-joys-why-the-future-doesnt-need-us/','p tags 2 and 3 from zero','primary'),
 'Marti':('AutonomyReviews.pdf','a3f5525bb3da76e659b213130c7ac36f4f537c24061381a0bc959bae3655cbc8',
 'https://www.media.mit.edu/~stefanm/generals/reviews_autonomy_formatted.pdf','PDF p.43 Joy summary','boundary'),
 'Thiessen':('PAN.html','39f01498dca1b9d02b9b9f910c332efc7cb6fe0de1b57cd195a732d75e9056ef',
 'https://pandata.org/transhumanism-and-the-philosophy-of-the-elites/','p tags 47 to 49 from zero','textual comparison only')}
def windows():
 import bs4,pymupdf
 out={}
 for k,(f,digest,url,loc,role) in src.items():
  b=(DATA/f).read_bytes()
  assert sha(b)==digest,(f,sha(b))
  if f.endswith('.pdf'):
   d=pymupdf.open(stream=b,filetype='pdf')
   text=' '.join(unicodedata.normalize('NFKC',d[42].get_text()).split())
   s=text[text.index('[Theodore'):text.index('- [Hans')].strip()
  else:
   ps=bs4.BeautifulSoup(b,'html.parser').select('p')
   a,h=(2,4) if k=='Messerly' else (47,50)
   s=' '.join(' '.join(t.get_text(' ',strip=True).split()) for t in ps[a:h])
  out[k]=s
 return out
def spec(w):
 return [dict(id=k,role=role,url=url,location=loc,snapshot=digest,window=sha(w[k].encode())) for k,(f,digest,url,loc,role) in src.items()]
def probes(w):
 appendix=extract()['appendix']
 for case in ['Messerly','Marti']:
  for i,q in enumerate(questions['V'][0]):
   yield item('external',case,'V',i,'alone',w[case],q,questions['V'][1],2)
   for tag,other in [('intact',appendix),('minus',cut(appendix,346,367)),('sham',cut(appendix,306,327))]:
    for j in (0,1):
     a,b=[w[case],other][::1-2*j]
     p='Extract 1:\n'+a+'\n\nExtract 2:\n'+b
     yield item('external',case,'V',i,tag+str(j),p,f'Answer for Extract {1+j} alone. '+q,questions['V'][1],2)
def verify(rows):
 assert [{k:str(x) for k,x in public(r).items()} for r in rows]==load('external.csv')
 assert len(rows)==28
 assert len({prompt(r,p) for r in rows for p in perms})==168
if __name__=='__main__':
 w=windows();rows=list(probes(w))
 if '--record' in sys.argv:
  write('external.csv',map(public,rows));write('external_sources.csv',spec(w))
 else:
  assert spec(w)==load('external_sources.csv');verify(rows)
  if '--run' in sys.argv:
   import torch,infer
   for k in ('qwen','phi','olmo'):
    infer.infer(k,rows,prefix='external_')
    torch.cuda.empty_cache()
