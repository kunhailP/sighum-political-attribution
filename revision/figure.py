"""Place each matched span on the same paragraph. These are token positions, not influence."""
from design import *
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
mpl.rcParams.update({'font.family':'DejaVu Sans','pdf.fonttype':42,'font.size':9})
fig=plt.figure(figsize=(7.05,2.17))
ax=fig.add_axes([0,0,1,1]);ax.set(xlim=(0,1),ylim=(0,1));ax.axis('off')
ink='#162F43';sea='#12655E';copper='#93411C'
data=load('results/locations.csv')
def X(t):return .323+.548*t/284
ax.text(.009,.915,'Reading',weight='bold',color=ink,va='center')
ax.text(.965,.915,'Total',weight='bold',color=ink,va='center',ha='right')
ax.text(X(29.5),.915,'Private devices',ha='center',color=copper,weight='bold',va='center',size=8.4)
ax.text(X(211),.915,'Positions in §174',ha='center',color=ink,weight='bold',va='center',size=8.4)
ax.add_patch(Rectangle((X(19),.153),X(40)-X(19),.683,facecolor='#F9E4C8'))
for j,(k,label) in enumerate([('Joy','Joy / 2005 appendix'),('Bringsjord','Bringsjord, p. 1'),('film_2026','Phillipson'),('Moen','Moen, n. 13')]):
 y=.757-.173*j
 ax.text(.009,y,label,color=ink,va='center')
 ax.add_patch(Rectangle((X(0),y-.039),X(284)-X(0),.078,facecolor='#DAE4E9'))
 covered=set()
 for r in data:
  if r['doc']!=k or int(r['n'])<8:continue
  i=int(r['source']);n=int(r['n']);covered.update(range(i,i+n))
  ax.add_patch(Rectangle((X(i),y-.039),X(i+n)-X(i),.078,facecolor=sea))
 if j==0:ax.add_patch(Rectangle((X(19),y-.039),X(40)-X(19),.078,facecolor=copper))
 ax.text(.965,y,str(len(covered)),size=10,weight='bold',ha='right',va='center',color=sea)
for t in [19,40]:ax.plot([X(t)]*2,[.153,.836],color=copper,lw=.58,ls=':')
for t in [0,46,98,177,242,284]:
 ax.plot([X(t)]*2,[.155,.126],lw=.64,color=ink)
 ax.text(X(t),.065,str(t),size=8,va='center',ha='center',color=ink)
fig.savefig(ROOT/'article'/'traces.pdf',metadata={'Creator':'Matplotlib','CreationDate':None,'Author':''})
fig.savefig(ROOT/'article'/'traces.png',dpi=220)
