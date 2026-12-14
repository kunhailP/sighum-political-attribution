"""Coordinate figure, with semantically interpreted regions keyed to a common source axis."""
from design import *
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
mpl.rcParams.update({'font.family':'DejaVu Sans','pdf.fonttype':42,'font.size':9})
fig=plt.figure(figsize=(7.05,2.45))
a=fig.add_axes([0,0,1,1]);a.set(xlim=(0,1000),ylim=(0,350));a.axis('off')
navy='#122f43';green='#00645e';rust='#934119';grey='#435563';pale='#dce6e8'
def tx(x,y,s,sz=9,col=navy,weight=False,h='left'):
 a.text(x,y,s,fontsize=sz,color=col,weight='bold' if weight else 'normal',ha=h,va='center')
def bar(x,y,w,h,c):a.add_patch(Rectangle((x,y),w,h,color=c,lw=0))
X=lambda p:201+p*3.62
pieces=[(0,16,'H','Human control'),(16,40,'V','Private devices'),(40,56,'S','Large systems'),(56,78,'T','Continuity')]
tx(6,322,'Source span',9,navy,True)
tx(X(57),322,'§173   ·   last 114',9,green,True,'center')
tx(X(163),322,'§174   ·   first 98',9,rust,True,'center')
for i,j in [(0,114),(114,212)]:bar(X(i),291,X(j)-X(i)-1,12,green if i==0 else rust)
for t in (0,114,192,212):
 bar(X(t),281,1,23,navy);tx(X(t),267,str(t),8,navy,False,'center')
tx(6,230,'Course quotation',9,navy,True)
bar(X(0),213,X(212)-X(0),31,pale)
for r in load('results/ellipsis_matches.csv'):
 if r['source']=='Post':
  i=int(r['start'])-136
  bar(X(i),213,3.62*int(r['n']),31,green if i<114 else rust)
tx(X(153),228,'78 omitted',8.5,navy,True,'center')
for x,u in [(114,45),(192,955)]:a.plot([X(x),u],[210,156],color='#738790',lw=.7,ls='--')
for i,j,letter,label in pieces:
 x=45+910*i/78
 w=910*(j-i)/78
 bar(x,117,w-2,39,navy if letter in 'HS' else '#405c70')
 tx(x+w/2,137,letter+'   '+str(j-i),9,'white',True,'center')
 tx(x+w/2,88,label,8.5,navy,True,'center')
 tx(x+w/2,53,dict(H='A second case',V='Personal discretion',S='Who commands',T='Present and future')[letter],8.2,grey,False,'center')
tx(500,15,'Position 0 is token 136 of §173. The narrow break at position 96 marks a substitution.',8.2,grey,False,'center')
fig.savefig(ROOT/'article/ellipsis.pdf',metadata={'Creator':'Matplotlib','CreationDate':None,'Author':''})
fig.savefig(ROOT/'article/ellipsis.png',dpi=185)
