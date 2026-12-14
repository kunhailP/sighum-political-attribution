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
tx(44,673,'03     A second writer keeps the judgment on freedom and omits the device clause',14,navy,True)
tx(45,703,'Messerly (2016)    /    Unsupported claims of personal control    /    Fewer is better in this test',10.5,grey)
rows=[r for r in load('results/paired_summary.csv') if r['method']=='mean' and r['case']=='Messerly' and r['model']=='all']
for i,cond in enumerate(('alone','intact','minus','sham')):
 r=next(x for x in rows if x['condition']==cond)
 x=45+i*254;tx(x,736,['Commentary alone','With appendix','Relevant words masked','Other words masked'][i],10,navy,True)
 for n in range(int(r['n'])):rect(x+13*n,752,10,14,rust if n<int(r['import']) else pale)
 tx(x+222,759,r['import']+' / '+r['n'],10.5,navy,True,'right')
tx(45,797,'Of eight paired conditions with a correct answer in isolation, six switch to unsupported permission when the appendix appears.',9.7,grey)
tx(45,834,'AAAI = Bringsjord (2005). SEP = Bringsjord and Govindarajulu (Summer 2019). Repeated prompts are dependent observations.',9.5,grey)
f.savefig(ROOT/'Overview.pdf',metadata={'Author':'','Creator':'Matplotlib','CreationDate':None})
f.savefig(ROOT/'Overview.png',dpi=125)
