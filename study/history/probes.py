"""One-page and within-page diagnostics. Offsets use normalised ASCII tokens, end exclusive."""
import align as a
from align import load,save,words,runs,bigrams
import sys
anchors=[('H',172,71,79),('M',173,213,223),('E',174,41,56)]
days=['persaud','levine_2026','film_2026']
def annotate():
 from bs4 import BeautifulSoup
 docs={}
 for name in ['film_2026','safi_2023','persaud','metz','levine_2026']:
  f=a.base/'cache'/(name+'.html')
  if not f.exists():f=a.base.parent/'argument_history'/'cache'/f.name
  docs[name]=words(BeautifulSoup(f.read_bytes(),'html.parser').get_text(' ',strip=True))
 def find(x,pat):
  t=words(pat);return next(i for i in range(len(x)-len(t)+1) if x[i:i+len(t)]==t)
 t=docs['film_2026']
 start=find(t,'essentially picturing a world')-2
 end=find(t,'no longer possible')+3
 print('local summary',start,end,t[start:start+5],t[end-4:end])
 parts=[]
 for left,right in a.pairs[:2]:
  X=docs[left];Y=docs[right]
  for i,j,n in runs(bigrams(X),bigrams(Y)):
   if n>=8:
    assert X[i:i+n]==Y[j:j+n]
    parts.append(dict(source=left,target=right,start_source=i,start_target=j,length=n))
 save('link_passages.csv',parts)
 summaries=[]
 for k in a.paras:
  rr=list(runs(a.ref[str(k)]['bigram'],bigrams(t[start:end])))
  summaries.append(dict(doc='film_2026',start=start,end=end,p=k,longest=max([n for i,j,n in rr] or [0])))
 save('summary.csv',summaries)
def main():
 R=load('runs.csv');L=load('links.csv')
 def covered(k,p,i,j,budget=None):
  pairs=set()
  for r in R:
   u=int(r['source_start']);v=int(r['page_start']);n=int(r['length'])
   if r['doc']==k and int(r['p'])==p and u<=i and j<=u+n:
    pairs.add((v+i-u,v+j-u))
  if budget is not None:
   pairs={xy for xy in pairs if xy[1]<=budget}
  return sorted(pairs)
 result=[]
 for k in days:
  for sym,p,i,j in anchors:
   matches=covered(k,p,i,j)
   result.append(dict(doc=k,label=sym,para=p,start=i,end=j,hit=int(bool(matches)),target_positions=str(matches)))
 save('anchors.csv',result)
 print(result)
 assert [r['hit'] for r in result]==[1,0,0,0,1,0,0,1,1]
 for r in L[:2]:
  assert int(r['longest_tokens'])==max(int(a['length']) for a in load('link_passages.csv') if a['source']==r['source'])
 # Construct a diagnostic budget ONLY from matched source positions, in target order.
 # At min_run 8 no two qualifying segments overlap in the three articles.
 bounded=[]
 for k in days:
  entries=[r for r in R if r['doc']==k and int(r['length'])>=8]
  seq=[]
  for r in entries:
   for n in range(int(r['length'])):seq.append((int(r['page_start'])+n,int(r['p']),int(r['source_start'])+n))
  seq.sort();assert len(set(t[0] for t in seq))==len(seq)
  for n in [121,262,265,len(seq)]:
   if n>len(seq):continue
   selected={(p,i) for _,p,i in seq[:n]}
   bounded.append(dict(doc=k,first_matched_positions=n,**{sym:int(all((p,z) in selected for z in range(i,j))) for sym,p,i,j in anchors}))
 save('budget.csv',list({(x['doc'],x['first_matched_positions']):x for x in bounded}.values()))
 assert all(int(r['longest'])<8 for r in load('summary.csv') if int(r['p'])==174)
 rows=load('sweep.csv')
 for m in [6,8,10,12,16,20]:
  assert [int(z['any_hit']) for z in rows if z['doc'] in days and int(z['min_run'])==m and int(z['para']) in [172,173,174,175]]==[0,1,0,0,1,1,0,0,0,1,1,1]
 assert all(int(z['any_hit'])==0 for z in rows if z['doc'] in days and int(z['min_run'])==8 and int(z['para']) in [171,176,177])
 print('PASS | 3 texts, 4 paragraphs, 6 thresholds, 3 controls, 3 lexical probes and link spans')
if __name__=='__main__':
 if '--scan' in sys.argv:annotate()
 main()

