"""Draw a token-position plot from the published coordinates."""
from collate import ROOT,NAMES,read
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.patches import Rectangle
import matplotlib as mpl
mpl.rcParams.update({'font.size':8,'pdf.fonttype':42,'font.family':'DejaVu Sans'})
fig,ax=plt.subplots(figsize=(6.34,2.35))
ax.set_xlim(-73,272);ax.set_ylim(-.75,7.13);ax.axis('off')
groups=[(0,97,'Premise and objections'),(97,136,'P'),(136,170,'A'),(170,183,'B'),(183,223,'C'),(223,250,'D')]
colors=['#40546a','#40546a','#40546a','#af520f','#00645f','#00645f']
for l,r,label in groups:
 ax.text((l+r)/2,6.64,label,ha='center',va='center',weight='bold',fontsize=7.6)
 ax.text(l,6.02,str(l),ha='center',va='center',color='#3e5056',fontsize=6.5)
ax.text(250,6.02,'250',ha='center',va='center',color='#3e5056',fontsize=6.5)
ax.text(-72,6.64,'Source position',weight='bold',va='center',fontsize=7.6)
ax.text(266,6.64,'A',ha='center',va='center',weight='bold')
ax.text(266,6.02,'form',ha='center',va='center',fontsize=6.5)
runs=read('runs.csv');c={d['id']:d for d in read('coverage.csv')}
for y,name,doc in zip(range(5,-1,-1),['Joy','Hexmoor et al.','Millar & Kerr','Persaud','Levine','Phillipson'],NAMES):
 ax.text(-72,y,name,ha='left',va='center',fontsize=8)
 ax.text(266,y,{'00':'S','11':'L'}[c[doc]['reading']],ha='center',va='center',weight='bold')
 ax.add_patch(Rectangle((0,y-.27),250,.54,color='#e8ecef',lw=0))
 for j,(left,right,_) in enumerate(groups):
  for row in runs:
   if row['id']!=doc or int(row['n'])<3:continue
   i=int(row['source']);a=max(left,i);b=min(right,i+int(row['n']))
   if b>a:ax.add_patch(Rectangle((a,y-.27),b-a,.54,color=colors[j],lw=0))
for left,right,label in groups[1:]:
 ax.plot([left,left],[-.45,5.63],color='#fafafa',lw=.65)
fig.subplots_adjust(0,0,1,1)
fig.savefig(ROOT/'article/positions.pdf',metadata={'CreationDate':None,'ModDate':None})
fig.savefig(ROOT/'article/positions.png',dpi=225)
