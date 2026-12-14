"""F.6 post hoc checks. Preserve all outcomes including repeated prompts."""
from design import write,public,item
from frames import materials,questions,original,tok
from focus import ask
from square import run
import sys

def jobs():
    views,ps,auth=materials()
    p=original()
    sources={'Post':' '.join(p[k] for k in [172,173,174]),'Joy':auth['Joy']}
    for name,full in sources.items():
        prefix,sep,rest=full.partition('On the other hand')
        assert len(tok(prefix)) in (327,329) and len(tok(sep+rest))==284
        assert tok(sep+rest)[:98]==tok(p[174])[:98]
        for scope,s in [('full',full),('short',sep+rest)]:
            for version,t in [('kept',s),('neutral',s.replace('Due to improved techniques','In this projected future'))]:
                assert t.count('Due to improved techniques')==(version=='kept')
                yield from ask('prefix',name+'_'+scope+'_'+version,t,'OI')
    qs,opts=questions['B']
    for d in ('before','question','report'):
        for newq in range(2):
            for newa in range(2):
                for w,q in enumerate(qs):
                    wording=q if not newq else q+' Classify what the writer does in the text even if the issue itself is left open.'
                    alternatives=opts if not newa else opts[:2]+['The passage neither asks whether they agree nor states that they agree']
                    yield item('format',d+'_'+str(newq)+str(newa),'B',w,'full',views[d],wording,alternatives,'-')

if __name__=='__main__':
    j=list(jobs())
    assert len(j)==56
    if '--make' in sys.argv:write('coda.csv',map(public,j))
    if '--run' in sys.argv:run('coda',j)
    print('56 post hoc probes per model.')

