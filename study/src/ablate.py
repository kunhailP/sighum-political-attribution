"""Exploratory comparisons after seeing initial scores. No learned weights on held-out templates or topics."""
import csv,re,json,sys,itertools,collections
from pathlib import Path
import numpy as np
from analysis import read,score,write,group,where,avg
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
def norm(r,part):
 a,b=r['opt'];v='author' if r['focus']==0 else 'reviewer'
 # Avoid using gold sentence membership for selection.
 p=r['premise'].lower()
 if part=='matched':
  s=re.split(r'(?<=\.) ',p)
  assert len(s)==2
  cand=[j for j in s if re.search(r'\b'+v+r'\b',j)]
  assert len(cand)==1 and cand[0]==r['isolate'].lower()
  p=cand[0]
 if part!='raw':p=p.replace(a,' argone ').replace(b,' argtwo ')
 return re.sub(r'\b(?:author|reviewer)\b',lambda m:'focus' if m[0]==v else 'other',p)
def sparse():
 rows=[json.loads(l) for l in open('data/control.jsonl')]
 gold=np.array([r['gold'] for r in rows])
 frames=np.array([r['frame']//2 for r in rows]);topics=np.array([r['topic']%4 for r in rows])
 res=[]
 for mode in ['raw','marked','matched']:
  x=np.array([norm(r,mode) for r in rows]);pred=np.full(len(x),np.nan)
  for t,f in itertools.product(range(4),repeat=2):
   train=(topics!=t)&(frames!=f);test=(topics==t)&(frames==f)
   assert train.sum()==2592 and test.sum()==288 and np.isnan(pred[test]).all()
   clf=make_pipeline(TfidfVectorizer(ngram_range=(1,5),sublinear_tf=True),LogisticRegression(C=2,solver='liblinear',random_state=41))
   clf.fit(x[train],gold[train])
   pred[test]=-clf.decision_function(x[test])
  assert np.isfinite(pred).all()
  for r,val in zip(rows,pred):r[mode]=0. if abs(val)<1e-8 else val
 fields='id cell topic frame kind focus gold other order raw marked matched'.split()
 write('cv_scores',[{k:r[k] for k in fields} for r in rows])
def replace(R,vec):
 pred=[]
 for r,v in zip(R,vec):
  p=np.sign(v);pred.append({**r,'pred':p,'acc':.5+.5*p*r['target']})
 return pred
def run():
 main=[];gap=[];br=[];mask=[];assay=[]
 for p in sorted(Path('results').glob('control_*.csv')):
  name=p.stem[8:];R=read(p);base=score(R)
  idx={(r['cell'],r['focus'],r['gold'],r['other'],r['order']):r['full'] for r in R}
  def rev(r):return idx[r['cell'],r['focus'],r['gold'],r['other'],1-r['order']]
  for mode,v in [('unchanged',[r['full'] for r in R]),('reordered',[(r['full']+rev(r))/2 for r in R]),('target_sentence',[r['isolate'] for r in R])]:
   rr=replace(R,v);d=score(rr)
   main.append(dict(model=name,mode=mode,**d))
   for k in ['ME','EP','MP']:
    q=where(rr,kind=k)
    for x,y in [(1,0),(0,1)]:
     # Post-hoc stress scenario: original author holds fixed, receiver adopts other controller.
     g=where(q,focus=1,gold=x,other=y)
     h=where(q,focus=0,gold=y,other=x)
     rec=avg(g,'pred');auth=avg(h,'pred')
     gap.append(dict(model=name,mode=mode,kind=k,controller_source=y,controller_receiver=x,n=len(g),recovered_fraction=(rec-auth)/(2*(y-x))))
  for sec in ['bridge','alias']:
   sub=Path('results/'+sec+'_'+name+'.csv')
   if not sub.exists():continue
   s=read(sub);d=score(s)
   if sec=='alias':
    me=score(where(R,kind='ME'));mask.append(dict(model=name,ME_conflict=me['conf'],alias_conflict=d['conf'],ME_effect=me['effect'],alias_effect=d['effect']))
   else:
    for r in s:
     if r['focus']==0:r['source']=r['gold'];r['gloss']=r['other']
     else:r['source']=r['other'];r['gloss']=r['gold']
    for fv,label in [(0,'excerpt'),(1,'gloss')]:
     g=where(s,focus=fv)
     for z in [0,1]:
      h=where(g,gold=z)
      br.append(dict(model=name,target=label,answer=z,n=len(h),isolated=avg(h,'single'),agree=avg(where(h,same=True),'acc'),conf=avg(where(h,same=False),'acc')))
    assay.append(dict(model=name,**d))
 if Path('results/cv_scores.csv').exists():
  cv=list(csv.DictReader(open('results/cv_scores.csv')))
  assert [r['id'] for r in R]==[r['id'] for r in cv]
  for mode in ['raw','marked','matched']:
   d=score(replace(R,[float(r[mode]) for r in cv]))
   d['isolated']=''
   main.append(dict(model='sparse_cv',mode=mode,**d))
 write('interventions',main);write('asymmetry',gap);write('bridge_breakdown',br);write('masked',mask);write('historic',assay)
 for r in main:print(r['model'],r['mode'],*(round(100*r[k],1) for k in ['acc','conf','both','collapse','joint4']))
if __name__=='__main__':
 if '--train' in sys.argv:sparse()
 run()

