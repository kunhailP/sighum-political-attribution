"""Author overview. Rebuild from the scored and aligned tables, without a GPU."""
from design import *
import matplotlib.pyplot as plt
import matplotlib as mpl
from matplotlib.patches import Rectangle
mpl.rcParams.update({'font.family':'DejaVu Sans','pdf.fonttype':42,'font.size':11})
navy='#122f43';green='#006d68';rust='#a74420';grey='#4b626f';pale='#dde7e9'
f=plt.figure(figsize=(11,9),facecolor='#fafbf9')
a=f.add_axes([0,0,1,1]);a.set(xlim=(0,1100),ylim=(900,0));a.axis('off')
def tx(x,y,s,size=11,color=navy,b=False,align='left'):
 a.text(x,y,s,fontsize=size,ha=align,va='center',color=color,fontweight='bold' if b else 'normal')
def rect(x,y,w,h,col=pale):
 a.add_patch(Rectangle((x,y),w,h,facecolor=col,edgecolor='none'))
def line(y):rect(44,y,1010,1.3)
tx(44,33,'SIGHUM    /    EVIDENCE SUMMARY     •     F.3',10,green,True)
tx(1055,33,'HISTORY OF POLITICAL IDEAS     /     NLP',10,green,True,'right')
tx(44,80,'The Politics of an Ellipsis',26,navy,True)
tx(45,122,'What survives when Kaczynski is quoted on AI? A course excerpt joins two claims across a change of scenario.',11.6,grey)
line(150)
tx(44,181,'01    Nearly all the printed words match. What does the cut remove?',15,navy,True)
tx(45,217,'Ordered matches',10,grey,True)
for x,name,lab in [(285,'Post','1995 newspaper'),(680,'Joy','Joy in Wired, 2000')]:
 r=next(i for i in load('results/ellipsis_rates.csv') if i['min_run']=='1' and i['source']==name)
 tx(x,217,lab,10,navy,True);tx(x+180,217,r['matched']+' / 134',12,green,True)
def X(p):return 45+1000*p/212
for first,n,c in [(0,114,green),(114,78,'#eedccc'),(192,20,green)]:rect(X(first),245,1000*n/212-2,33,c)
rect(X(96),245,1000/212,33,pale)
tx(X(54),261,'§173    •    Machine dependence',10,'white',True,'center')
tx(X(153),261,'78 tokens omitted',10,rust,True,'center')
tx(X(202),261,'§174',10,'white',True,'center')
tx(45,306,'The gap opens a second scenario. Ordinary people may retain personal control while a minority directs large systems.',10.4,navy)
tx(45,333,'The 212-token newspaper span also contains one substitution. The course openly marks its omission.',10,grey)
line(360)
tx(44,393,'02    Restore the words and ask about both the actors and the relation',14.7,navy,True)
tx(45,425,'Each cell counts selections of one answer across three models and two wordings. Counts have a maximum of six.',10.5,grey)
for j,txt in enumerate(['Human control','Minority rule','Private control','Alternative','Causal link']):
 tx(382+j*145,462,txt,9.8,navy,True,'center')
for i,(key,title) in enumerate(zip('ABCDE',['Course extract','Human control   +16','Minority rule   +16','Both spans   +32','Whole gap   +78'])):
 y=498+i*30;tx(45,y,key,10.4,green,True);tx(80,y,title,10.5,navy)
 answers={r['field']:r for r in load('results/ellipsis_answers.csv') if r['method']=='mean' and r['model']=='pool' and r['group']=='course' and r['doc']==key}
 for j,k in enumerate('HSVRR'):
  x=333+145*j
  n=int(answers[k]['option1' if j==4 else 'option0'])
  for h in range(6):rect(x+13*h,y-7,10,14,(green if j<4 else rust) if h<n else pale)
  tx(x+89,y,str(n),10.5,navy,True)
line(649)
tx(44,681,'03    A question can make a relation easier to find and harder to revise',14.4,navy,True)
tx(45,714,'Alternative answers in 27 trials per question, across nine continuous passages from the newspaper and three models.',10.1,grey)
for j,title in enumerate(['Relationship','Link','Two cases','Structure']):
 r=next(r for r in load('results/boundary_summary.csv') if r['method']=='mean' and r['model']=='pool' and r['subset']=='style'+str(j))
 x=45+j*253
 tx(x,751,title,11,navy,True)
 tx(x,778,r['source_alt']+' / 27 original',10.4,green,True)
 tx(x,803,r['consequence_alt']+' / 27 after causal edit',10.2,rust)
tx(45,856,'Only A is the course quotation. Edits are research interventions. These repeated prompts are not independent observations.',9.8,grey)
f.savefig(ROOT/'Overview.pdf',metadata={'Author':'','Creator':'Matplotlib','CreationDate':None})
f.savefig(ROOT/'Overview.png',dpi=120)
