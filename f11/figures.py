"""Rebuild the three F.11 figures from the frozen public tables.
Run python3 f11/figures.py from the research packet. Requires PyMuPDF.
"""
from pathlib import Path
import csv
import pymupdf as fitz
from collections import Counter
FOLDER=Path(__file__).resolve().parent
RESULTS=FOLDER.parent/'revision'/'results'
def table(name):
    with (RESULTS/(name+'.csv')).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
def color(s):return tuple(int(s[i:i+2],16)/255 for i in (0,2,4))
ink=color('122d3b')
muted=color('405863')
pale=color('ebf0f1')
teal=color('006861')
jade=color('d9eeea')
rust=color('993f1c')
peach=color('f7e6d9')
white=color('ffffff')
line=color('a1b1b5')
fonts={alias:fitz.Font(key) for alias,key in [('plain','helv'),('bold','hebo'),('book','tiro'),('italic','tiit'),('black','tibo')]}
class Plate:
    def __init__(self,height,width=454):
        self.doc=fitz.open()
        self.page=self.doc.new_page(width=width,height=height)
        self.w=width
        self.h=height
        self.boxes=[]
    def txt(self,x,y,string,size=9,style='plain',fill=ink,align='left',limit=None):
        face=fonts[style]
        width=face.text_length(string,fontsize=size)
        x-={'left':0,'center':.5,'right':1}[align]*width
        if limit is not None:assert width<=limit+0.2,(string,width,limit)
        assert -.15<=x and x+width<=self.w+.15 and y+size*.25<=self.h,(string,x,width)
        self.page.insert_font(fontname='C'+style,fontbuffer=face.buffer)
        self.page.insert_text((x,y),string,fontname='C'+style,fontsize=size,color=fill)
        self.boxes.append((fitz.Rect(x,y-.72*size,x+width,y+.15*size),string))
    def rect(self,x,y,w,h,fill,outline=None,stroke=.55):
        self.page.draw_rect((x,y,x+w,y+h),color=outline,fill=fill,width=stroke)
    def rule(self,x,y,x2,y2,fill=line,w=.6,dash=None):
        self.page.draw_line((x,y),(x2,y2),color=fill,width=w,dashes=dash)
    def save(self,name):
        for i,(r,t) in enumerate(self.boxes):
            for b,u in self.boxes[:i]:
                if (r&b).get_area() > .5:raise ValueError((t,u))
        self.doc.subset_fonts()
        self.doc.save(FOLDER/(name+'.pdf'),garbage=4,deflate=True,no_new_id=True)
        self.doc.close()

def heal():
    rows=table('focus_witness')
    assert [(q['source_left'],q['source_right']) for q in rows]==[('41:47','49:61'),('41:47','49:56')]
    p=Plate(128)
    p.rule(0,1,454,1,ink,1)
    x=[72,72+6*19.1,72+8*19.1,72+15*19.1,454]
    def col(i,j):return (x[i]+x[j])/2
    p.txt(1,13,'Source',8.9,'bold')
    p.txt(1,25,'§174',9.5,'book')
    for i,(s,n) in enumerate([('control over large systems','of machines'),('will be',''),('in the hands of a tiny elite',''),('just as it is today','')]):
        p.rect(x[i]+.6,4,x[i+1]-x[i]-1.2,25,peach if i==1 else pale)
        p.txt(col(i,i+1),14 if n else 20,s,10.4,'book',rust if i==1 else ink,'center',x[i+1]-x[i]-3)
        if n:p.txt(col(i,i+1),25,n,10.4,'book',ink,'center')
    for i,r in enumerate(rows):
        y=32+22*i
        p.txt(1,y+12.8,['First use','Second use'][i],9,'bold')
        for a,b,label in [(0,1,r['left_run']+' words'),(2,4-i,r['right_run']+' words')]:
            p.rect(x[a]+.6,y,x[b]-x[a]-1.2,18,teal if a else jade)
            p.txt(col(a,b),y+12.5,label,9,'bold',white if a else ink,'center')
        p.rect(x[1]+.6,y,x[2]-x[1]-1.2,18,peach)
        for j in [-4,0,4]:p.page.draw_circle((col(1,2)+j,y+9),1.05,color=rust,fill=rust,width=0)
    p.rule(x[3],53.5,x[3],72.5,rust,1.7)
    p.txt(col(3,4),66.5,'5 words absent',8.9,'bold',rust,'center')
    p.rule(0,78,454,78,line)
    p.txt(1,89,'AFTER THE SECOND QUOTATION',7.8,'bold',muted)
    for left,lab,one,two in [(1,'1   Criticism','Joy and Kurzweil overlook a','different division of control.'),(153,'2   Attribution','The essayist credits Kaczynski','with a claim about the present.'),(307,'3   Question','Do the three agree that only a','small elite could exercise control?')]:
        if left>1:p.rule(left-7,94,left-7,127,line,.6)
        p.txt(left,100,lab,9.2,'bold',teal if left==153 else ink)
        p.txt(left,112,one,9.65,'book',ink,'left',146)
        p.txt(left,123,two,9.65,'book',ink,'left',146)
    p.save('quotation')

def cut():
    data=table('ellipsis_matches')
    spans=[tuple(int(r[k]) for k in ('start','target','n')) for r in data if r['source']=='Post']
    assert spans==[(136,0,96),(233,97,17),(328,114,20)]
    p=Plate(125)
    start=2; end=452; w=end-start
    def x(i):return start+w*i/212
    def y(i):return start+w*i/78
    p.txt(2,9.3,'A    Newspaper interval',9.6,'bold')
    p.txt(end,9.3,'212 tokens',9.3,'bold',muted,'right')
    p.rule(start,14,end,14,ink,.8)
    p.rect(start,18,w,20,pale)
    for a,b,n in spans:
        p.rect(x(a-136),18,x(a-136+n)-x(a-136),20,teal)
    p.rect(x(96),18,x(97)-x(96),20,white,ink,.7)
    p.rect(x(114),18,x(192)-x(114),20,peach,rust,.7)
    p.txt(x(48),31.3,'§173   ·   dependence',9.4,'bold',white,'center')
    p.txt(x(153),31.3,'§174   ·   78 omitted',9.25,'bold',rust,'center')
    p.txt(x(202),31.3,'20',9.4,'bold',white,'center')
    p.txt(start,51,'OpenLearn retains 113 of the first 114 tokens',9,'plain',muted,'left',x(114)-5)
    p.txt(end,51,'Labor',9,'bold',teal,'right')
    p.rule(x(202),38,x(202),42,teal,.8)
    p.rule(x(114),38,x(114),54,rust,.75)
    p.rule(x(192),38,x(192),54,rust,.75)
    p.rule(x(114),54,start,72,rust,.75)
    p.rule(x(192),54,end,72,rust,.75)
    p.txt(start,63,'B    Inside the gap',9.6,'bold',rust)
    p.rect(start,73,w,31,pale)
    for i,(a,b,f,g) in enumerate([(0,16,'Humans keep','control'),(16,41,'Individuals may control','private machines'),(41,61,'An elite controls large','systems, as today'),(61,78,'Its power over','people increases')]):
        p.rect(y(a)+.4,73,y(b)-y(a)-.8,31,peach if i%2==0 else pale)
        for pos,t in [(85.5,f),(97,g)]:p.txt((y(a)+y(b))/2,pos,t,9.7,'book',ink,'center',y(b)-y(a)-4)
    for i in (0,16,41,61,78):
        p.rule(y(i),104,y(i),109,muted,.6)
        p.txt(y(i),119,str(i),8.8,'plain',muted,'left' if i==0 else 'right' if i==78 else 'center')
    p.save('gap')

def matrix():
    axes=['MO','PO','MI','PI']
    mat=Counter();n=Counter()
    for r in table('square_votes'):
        if r['pos']=='-':continue
        i=axes.index(r['axis']);j=int(r['pos'])
        mat[i,j]+=int(r['reason']==r['mean'])
        n[i,j]+=1
    assert len(n)==16 and set(n.values())=={288}
    summary=[sum(mat[i,i^k] for i in range(4)) for k in [0,2,1,3]]
    assert summary==[1147,940,729,594]
    p=Plate(138)
    p.rule(0,1,454,1,ink,.85)
    p.txt(1,13,'A    Which change in control gets the reason?',9.7,'bold')
    p.txt(269,13,'B    Features shared by the events',9.7,'bold')
    p.rule(260,7,260,134,line)
    x0=91;w=40.2
    p.txt(1,42,'Asked about',8.6,'bold',muted)
    for j,(a,b) in enumerate([('Initial','systems'),('Initial','people'),('Greater','systems'),('Greater','people')]):
        mid=x0+w*(j+.5)
        p.txt(mid,32,a,8.4,'bold',muted,'center')
        p.txt(mid,42,b,8.3,'plain',muted,'center')
    p.txt(x0+2*w,23,'Reason stated for',8.5,'bold',muted,'center')
    for i,label in enumerate(['Initial / systems','Initial / people','Greater / systems','Greater / people']):
        y=47+i*21.5
        p.txt(1,y+14,label,8.85,'plain',ink,'left',x0-3)
        for j in range(4):
            value=mat[i,j]
            x=x0+j*w
            dark=(i==j)
            fill=teal if dark else tuple(1-(1-v)*(value/288)**1.4 for v in color('e4ac86'))
            p.rect(x+.55,y+.55,w-1.1,20.4,fill)
            p.txt(x+w/2,y+14.5,str(value),10.1,'bold' if dark else 'plain',white if dark else ink,'center')
            if (i,j)==(0,3):p.rect(x+1.1,y+1.1,w-2.2,19.3,None,rust,1.35)
    for i,(v,k) in enumerate(zip(summary,['Both','Object only','Change only','Neither'])):
        y=47+i*21.5
        p.txt(269,y+14,k,8.9,'bold' if i==0 else 'plain')
        p.rect(327,y+5,85,11.6,pale)
        p.rect(327,y+5,85*v/1152,11.6,teal if i==0 else rust)
        p.txt(453,y+14,str(format(v,',')),9.4,'bold',ink,'right')
    p.txt(269,42,'Shared',8.6,'bold',muted)
    p.txt(453,42,'Selections per 1,152',8.6,'bold',muted,'right')
    p.save('events')
if __name__=='__main__':
    heal()
    cut()
    matrix()
