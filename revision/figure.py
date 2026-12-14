"""Normalized token bands. Artist coordinates only encode matches, not influence."""
from design import *
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
mpl.rcParams.update({'font.family':'DejaVu Sans','pdf.fonttype':42,'font.size':9})
fig=plt.figure(figsize=(7.05,2.18))
ax=fig.add_axes([0,0,1,1]);ax.set(xlim=(0,1),ylim=(0,1));ax.axis('off')
ink='#162F43';sea='#146B65';copper='#9F471D'
data=load('results/transmission.csv')
for x,t in [(.009,'Compared passages'),(.443,'Tokens in the second passage'),(.826,'Longest run')]:
 ax.text(x,.91,t,weight='bold',color=ink,fontsize=9,va='center')
for j,(i,label,sub,clr) in enumerate([(3,'2005 appendix  /  Joy','A shared quotation',sea),(4,'2005 reconstruction  /  appendix','Different scope for minority rule',sea),(1,'2005 reconstruction  /  SEP','Different place for supervision',copper),(0,'2005 critique  /  SEP note 44','The objection recurs',copper)]):
 r=data[i];y=.758-.209*j
 ax.text(.009,y,label,fontsize=9,color=ink,weight='bold',va='center')
 ax.text(.009,y-.081,sub,fontsize=8.3,color=clr,va='center')
 ax.add_patch(Rectangle((.447,y-.044),.341,.055,facecolor='#DFE6E9'))
 m=int(r['m']);n=0
 for block in r['blocks8'].split():
  _,start,width=map(int,block.split('.'));n+=width
  ax.add_patch(Rectangle((.447+.341*start/m,y-.044),.341*width/m,.055,facecolor=clr))
 ax.text(.447,y-.11,f'{n} of {m} positions',size=8,color=ink)
 ax.text(.915,y-.023,r['longest'],size=12,weight='bold',ha='right',va='center',color=clr)
fig.savefig(ROOT/'article'/'traces.pdf',metadata={'Creator':'Matplotlib','CreationDate':None,'Author':''})
fig.savefig(ROOT/'article'/'traces.png',dpi=235)
