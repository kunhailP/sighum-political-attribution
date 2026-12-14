"""Evidence overview. Regenerate from score summaries without a GPU."""
from design import *
import matplotlib.pyplot as plt
import matplotlib as mpl
from matplotlib.patches import Rectangle
mpl.rcParams.update({'font.family':'DejaVu Sans','pdf.fonttype':42,'font.size':11})
navy='#122f43';green='#006d68';rust='#ab4826';grey='#4b626f';pale='#dce6e8'
f=plt.figure(figsize=(11,8.7),facecolor='#fafbf9')
a=f.add_axes([0,0,1,1]);a.set(xlim=(0,1100),ylim=(870,0));a.axis('off')
def tx(x,y,s,size=11,color=navy,b=False,align='left'):
 a.text(x,y,s,fontsize=size,ha=align,va='center',color=color,fontweight='bold' if b else 'normal')
def rect(x,y,w,h,col=pale):
 a.add_patch(Rectangle((x,y),w,h,facecolor=col,edgecolor='none'))
def line(y):rect(44,y,1010,1.3)
tx(44,33,'HISTORICAL NLP    /    EVIDENCE SUMMARY                                          UNABOMBER RECEPTION    •    1995–2026',10,green,True)
tx(44,81,'Who Is the Human in Human Control?',25,navy,True)
tx(45,122,'The same critic reproduces a distinction in an appendix and leaves it implicit in his account of the argument.',11.5,grey)
line(150)
tx(44,179,'01     Which words travel together?',15,navy,True)
tx(45,213,'Pairs of extracts',10,grey,True);tx(488,213,'Matched positions in the second extract',10,grey,True);tx(1052,213,'Longest run',10,grey,True,'right')
for j,(i,label) in enumerate([(3,'AAAI appendix  /  Joy quotation'),(1,'AAAI reconstruction  /  SEP discussion'),(0,'AAAI critique  /  SEP note 44')]):
 r=load('results/transmission.csv')[i];y=243+j*30;tx(45,y,label)
 rect(490,y-6,268,12);n=0
 for w in r['blocks8'].split():
  _,p,k=map(int,w.split('.'));m=int(r['m']);rect(490+268*p/m,y-6,268*k/m,12,green);n+=k
 tx(890,y,f"{n} / {r['m']}",11,green,True,'right');tx(1046,y,r['longest'],12,navy,True,'right')
tx(45,338,'Bands show exact runs of at least eight normalized tokens. Shared wording alone cannot identify the source used.',10,grey)
line(364)
tx(44,395,'02     Which claim belongs in the 2005 reconstruction?',15,navy,True)
tx(45,426,'Only the companion changes. Each cell counts correct choices across two wordings, two orders and three models.',10.5,grey)
for j,(axis,title,sub) in enumerate([('V','Control of personal devices','Companion     AAAI appendix'),('H','Decisions without supervision','Companion     SEP discussion')]):
 x=45+515*j;tx(x,464,title,12,navy,True);tx(x,488,sub,10,grey)
 rows=[r for r in load('results/redactions.csv') if r['model']=='total' and r['label']=='number' and r['axis']==axis]
 for k,(r,lab) in enumerate(zip(rows,['Intact','Relevant words masked','Other words masked'])):
  y=522+30*k;tx(x,y,lab,10.5)
  for n in range(12):rect(x+205+16*n,y-7,13,14,(green if k==1 else rust) if n<int(r['correct']) else pale)
  tx(x+466,y,r['correct']+' / 12',10.5,navy,True,'right')
tx(45,617,'Target alone was correct in all six distinct trials per field. Matched masks cover 21 and 8 tokens. Contrasts chosen after inspection.',9.6,grey)
line(642)
tx(44,673,'03     The estimated share of disagreement depends on how we ask',15,navy,True)
tx(45,702,'Separate policy exercise    /    576 constructed passages    /    Qwen3    /    reviewer names the adviser first',10.5,grey)
r=next(x for x in load('results/interfaces.csv') if x['model']=='qwen' and x['form']=='swapped')
for j,(k,t) in enumerate([('paired','Pair two answers'),('direct','Ask directly')]):
 y=748+34*j;tx(45,y,t,11,navy);rect(231,y-6,676,12);rect(231,y-6,6.76*float(r[k]),12,[green,rust][j]);tx(1046,y,f"{float(r[k]):.1f}%",13,navy,True,'right')
a.plot([569,569],[732,794],color=navy,linestyle='--',lw=1.2);tx(569,724,'Known 50%',9,navy,True,'center')
tx(45,829,'AAAI = Bringsjord (2005). SEP = Bringsjord and Govindarajulu (Summer 2019). Repeated prompts are dependent observations.',9.5,grey)
f.savefig(ROOT/'Overview.pdf',metadata={'Author':'','Creator':'Matplotlib','CreationDate':None})
f.savefig(ROOT/'Overview.png',dpi=125)
