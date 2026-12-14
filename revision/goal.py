"""Secondary passage from the Reader. The quoted words and commentary stay local."""
from design import write,public,item,U
from frames import text
from ellipsis import tok
from square import run
import sys
qs={
 'G': (['What purpose of reforming industrial society is explicitly named in the opening sentence of the passage or quotation?',
        'In the opening sentence, what aim of the proposed reform of industrial society is actually spelled out?'],
       ['To advance freedom','To advance medical science',U]),
 'E': (['What does the commentator following the quotation explicitly agree with the quoted author about?',
        'Which view does the writer of the commentary after the quotation expressly endorse as shared with the quoted author?'],
       ['Benefits and risks are intertwined','Both that benefits and risks are intertwined and that industrial society cannot be reformed to advance freedom',U]),
 'J': (['Does the commentator after the quotation explicitly endorse the impossibility of reforming industrial society to advance freedom?',
        'Does the writer following the quotation expressly take a position on the feasibility of reform to advance freedom?'],
       ['The writer says such reform is impossible','The writer says such reform is possible',U])}
def inputs():
    s,q,c=[text(k) for k in ('s121','RKR','RKRcomment')]
    assert len(tok(s))==109 and tok(q)==tok(s)[:9]+tok(s)[13:] and tok(s)[9:13]==['in','favor','of','freedom']
    r=q.replace(' . . . ',' in favor of freedom ')
    assert tok(r)==tok(s)
    return {'paper':s,'quoted':q,'restored':r,'actual':q+' '+c,'restored_prose':r+' '+c,
            'added_yes':q+' '+c+' I also agree that industrial society cannot be reformed to advance freedom.',
            'added_no':q+' '+c+' I believe that industrial society can be reformed to advance freedom.'}
def jobs():
    for d,s in inputs().items():
        for axis,(forms,opts) in qs.items():
            for i,f in enumerate(forms):yield item('check121',d,axis,i,'full',s,f,opts,'-')
if __name__=='__main__':
    j=list(jobs())
    assert len(j)==42
    if '--make' in sys.argv:write('goal.csv',map(public,j))
    if '--run' in sys.argv:run('goal',j)
    print('42 questions per model.')

