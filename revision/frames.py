"""Public specifications, local extracts. Use --make only when reconstructing."""
from design import ROOT,DATA,public,item,load,sha,write,U
from focus import ask,witness
from square import run
from ellipsis import quotation,original,history,tok
import sys

questions={
 'N':(["Does the writer personally assert that control of large machine systems must be exclusive to a tiny elite? Distinguish the writer's own position from a question, reported speech, a current fact or a forecast.",
       "Which view, if either, does the writer explicitly endorse about whether anyone other than a tiny elite could ever control large machine systems?"],
      ['The writer affirms that only a tiny elite can control them','The writer affirms that other arrangements are possible',U]),
 'B':(["Does the writer ask or state that three writers agree that only a tiny elite can control large machine systems?",
       "How does the text present the agreement of three writers about the necessity of elite control of large machine systems?"],
      ['It asks whether they agree','It states that they agree',U]),
 'F':(["Does the text say a minority FIRST acquired control of large machine systems? Select an explicit reason for that acquisition only if both the acquisition and its reason are stated.",
       "Check for the event of a minority first gaining control over large machine systems. Unless the passage explicitly identifies that event and gives its cause, choose unspecified. What was the cause?"],
      ['People increasingly relying on machines to make decisions','Improved techniques',U])
}

def extra(group,doc,s,axes):
    for a in axes:
        qs,opts=questions[a]
        for i,q in enumerate(qs):
            yield item(group,doc,a,i,'full',s,q,opts,'-')

def text(k):
    return (DATA/(k+'.txt')).read_text().strip()

def materials():
    from bs4 import BeautifulSoup
    def paragraphs(k):
        dom=BeautifulSoup((DATA/k).read_bytes(),'html.parser')
        return [' '.join(p.get_text(' ',strip=True).split()) for p in dom.find_all('p')]
    pp=paragraphs('PAN.html')
    heal=paragraphs('heal2003.html')
    base={r['doc']:r['passage'] for r in witness() if r['axis']=='Q' and r['style']==0}
    assert base['second']==heal[17].split('. ',1)[1].split(' Do all three')[0]
    full=heal[17].split('. ',1)[1]
    assert full.endswith('“a tiny elite”?') and full.startswith(base['second']+' Do all three agree that ')
    report=full.replace(' Do all three agree that ',' All three agree that ')[:-1]+'.'
    assert len(tok(full))==len(tok(report))+1
    assert tok(full)==tok(base['second'])+['do']+tok(report)[len(tok(base['second'])):]
    intro=full.rsplit(' Do all three',1)[0]
    views={'first':base['first'],'bare':base['second_alone'],'before':intro,'question':full,
           'paragraph':heal[17], 'context':' '.join(heal[16:18]),'report':report,
           'affirm':intro+' I maintain that only a tiny elite can control large systems of machines.',
           'deny':intro+' I maintain that groups other than a tiny elite can control large systems of machines.'}
    q=text('quotations/P10_2')
    assert pp[48]==' '.join(q.split())
    passages={'117':text('s117'),'163':text('s163'),'174':original()[174],
        '172-177':' '.join(original()[p] for p in range(172,178)),
        'course':quotation(),'framed':text('courseFrame')+' '+quotation(),
        'Treadway':text('quotations/P28_1'),'Thiessen':q,'ThiessenProse':' '.join(pp[47:50])}
    joy=next(r['passage'] for r in history() if r['group']=='reading' and r['doc']=='Joy' and r['view']=='full')
    return views,passages,{'174':passages['174'],'Joy':joy,'Thiessen':q}

def jobs():
    views,ps,auth=materials()
    for name,s in views.items():
        yield from extra('speech',name,s,'NB')
    for name,s in ps.items():
        yield from extra('reading6',name,s,'N')
    for source,s in auth.items():
        orig='Due to improved techniques the elite'
        assert s.count(orig)==1
        for kind,prefix in [('kept',orig),('neutral','In this projected future the elite'),
                            ('absent','The elite'),('swapped','Due to machine dependence the elite')]:
            t=s.replace(orig,prefix)
            assert len(tok(t))==len(tok(s))-(4 if kind=='absent' else 0)
            yield from ask('versions',source+'_'+kind,t,'OI')
            yield from extra('versions',source+'_'+kind,t,'F')

if __name__=='__main__':
    j=list(jobs())
    assert len(j)==126
    if '--make' in sys.argv:write('frames.csv',map(public,j))
    if '--run' in sys.argv:run('frames',j)
    print('126 probes per model. Historical readings are descriptive.')

