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
tx(44,33,'HISTORICAL NLP     /     EVIDENCE SUMMARY',10,green,True)
tx(1055,33,'UNABOMBER RECEPTION     /     1995–2026',10,green,True,'right')
tx(44,80,'Who Is the Human in Human Control?',25,navy,True)
tx(45,122,'A critic preserves a possibility in an appendix that his reconstruction leaves unstated. Can a reader tell them apart?',11.4,grey)
line(150)
tx(44,183,'01     Where two selections from the same paragraph diverge',15,navy,True)
tx(45,216,'Paragraph 174',10,grey,True)
X=lambda p:308+474*p/284
tx(X(29.5),216,'Private devices',9.5,rust,True,'center')
tx(780,216,'284 positions',10,grey,True,'right')
tx(830,216,'What the passage retains',10,grey,True)
rect(X(19),234,X(40)-X(19),125,'#f9e4c8')
for j,(d,label,what) in enumerate([('Joy','Joy / 2005 appendix','Both kinds of control'),('Bringsjord','Bringsjord, p. 1','Who controls machines'),('film_2026','Phillipson','Scale of the systems'),('Moen','Moen, n. 13','Life under management')]):
 y=247+33*j
 tx(45,y,label);rect(X(0),y-6,474,12)
 for r in load('results/locations.csv'):
  if r['doc']!=d or int(r['n'])<8:continue
  i=int(r['source']);n=int(r['n'])
  rect(X(i),y-6,X(i+n)-X(i),12,green)
 if j==0:rect(X(19),y-6,X(40)-X(19),12,rust)
 tx(830,y,what,10)
tx(45,386,'Bringsjord matches positions 46–97 and Moen 177–283. Bars mark runs of eight or more tokens. Position counts start at zero.',9.8,grey)
line(410)
tx(44,443,'02     Can a model answer for each extract in turn?',15,navy,True)
tx(45,476,'One pass requires two correct answers. Only the requested number changes between the questions.',10.5,grey)
rows=load('results/switch_summary.csv')
def data(group,key):
 return next(r for r in rows if r['method']=='mean' and r['model']=='pool' and r['group']==group and r['subset']==key)
for j,(g,title) in enumerate([('long','Full appendix   /   610 tokens'),('short','Two sentences   /   65 tokens')]):
 x=45+515*j;tx(x,514,title,12,navy,True)
 r=data(g,'different')
 for i,(key,label,col) in enumerate([('both_exact','Together',green),('selected_exact','Separate',navy),('yes_twice','Both affirmative¹',rust)]):
  y=548+29*i
  tx(x,y,label,10.5)
  for n in range(48):rect(x+154+5.5*n,y-7,4.5,14,col if n<int(r[key]) else pale)
  tx(x+487,y,r[key]+' / 48',10.3,col,True,'right')
tx(45,641,'¹ Both texts visible. Each comparison uses four readings, three models, two wordings and two orders. All share one appendix.',9.6,grey)
line(666)
tx(44,701,'03     Isolating a source helps unevenly',15,navy,True)
tx(45,735,'Constructed passages use identical word counts within each frame. The target object is mentioned in every passage.',10.4,grey)
for i,(key,label) in enumerate([('opposed','Opposing answers'),('omission','One source silent'),('equal','Same answer')]):
 x=45+345*i
 r=data('balanced',key)
 tx(x,770,label,11,navy,True)
 tx(x,798,r['both_exact']+' of '+r['n']+' together',10.3,green,True)
 tx(x,824,r['selected_exact']+' of '+r['n']+' separate',10.3,navy,True)
tx(45,863,'These are repeated conditions. Historical readings are provisional. Separate presentation assumes known boundaries.',9.9,grey)
f.savefig(ROOT/'Overview.pdf',metadata={'Author':'','Creator':'Matplotlib','CreationDate':None})
f.savefig(ROOT/'Overview.png',dpi=125)
