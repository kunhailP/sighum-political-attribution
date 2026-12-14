"""Exact pilot O against the explicit reminder F on the minority half of the square."""
from design import write,public
from frames import extra
from square import jobs as grid,run
from focus import ask
import sys

def jobs():
    for j in grid():
        if j['axis']=='MO' and j['style']==0 and j['doc'].startswith('minority_'):
            yield from ask('guard',j['doc'],j['passage'],'O',{'O':j['target']})
            for f in extra('guard',j['doc'],j['passage'],'F'):
                yield dict(f,target=j['target'])

if __name__=='__main__':
    j=list(jobs())
    assert len(j)==432
    if '--make' in sys.argv:write('guard.csv',map(public,j))
    if '--run' in sys.argv:run('guard',j)
    print('108 minority records, O and F in two wordings.')

