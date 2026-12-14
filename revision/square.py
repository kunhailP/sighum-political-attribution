"""F.6 controlled relation task. Run from package root. No historical texts required."""
from design import ROOT,sha,public,write,prompt,perms,item,load
from focus import cause
from itertools import permutations,product
from collections import Counter
import sys

axes=('MO','PO','MI','PI')
actors=('minority','council')
objects=('large machine systems','the population')
reasons=('growing reliance on machines for decisions','improved techniques')

def even(p):
    return sum(a>b for i,a in enumerate(p) for b in p[i+1:])%2==0
orders=[''.join(p) for p in permutations('0123') if even(p)]
assert len(orders)==12
for a,b in permutations('0123',2):
    assert Counter((p.index(a),p.index(b)) for p in orders)==Counter(permutations(range(4),2))

def question(actor,i,style):
    obj=objects[i%2]
    if style==0:
        event=['first gained control of ','increased its control over '][i//2]
        return f'What reason is given for why the {actor} {event}{obj}?'
    event=['initial acquisition of control over ','increase in control over '][i//2]
    return f'Which cause, if any, does the record identify for the {actor}’s {event}{obj}?'

def render(actor,i,r):
    verb=['first gained control of ','increased its control over '][i//2]
    return 'The '+actor+' '+verb+objects[i%2]+(' because of '+reasons[int(r)] if r!='-' else '')+'.'

def local(text,axis):
    i=axes.index(axis)
    matches=[s for s in text.split('.') if objects[i%2] in s and ['first gained','increased'][i//2] in s]
    assert len(matches)==1
    return next((str(r) for r,c in enumerate(reasons) if c in matches[0]),'2')

def jobs():
    for actor,order in product(actors,orders):
        for r,pos in [('-','-')]+list(product('01','0123')):
            passage='These records are listed without regard to date. '+' '.join(render(actor,int(i),r if i==pos else '-') for i in order)
            for i,axis in enumerate(axes):
                target=r if str(i)==pos else '2'
                assert local(passage,axis)==target
                for style in range(2):
                    yield item('square',f'{actor}_{order}_{r}{pos}',axis,style,'full',passage,
                               question(actor,i,style),cause,target)

def run(key,rows):
    assert load(key+'.csv')==[{k:str(v) for k,v in public(row).items()} for row in rows]
    assert len({prompt(j,p) for j in rows for p in perms})==6*len(rows)
    for entry in (ROOT/(key+'-lock.sha256')).read_text().splitlines():
        h,file=entry.split()
        assert sha((ROOT.parent/file).read_bytes())==h
    import infer,torch
    for name in ('qwen','phi','olmo'):
        if not (ROOT/f'results/{key}_{name}.json').exists():
            infer.infer(name,rows,key+'_')
            torch.cuda.empty_cache()

if __name__=='__main__':
    rows=list(jobs())
    assert len(rows)==1728 and len({j['passage'] for j in rows})==216
    if '--run' in sys.argv:run('square',rows)
    elif '--make' in sys.argv:write('square.csv',map(public,rows))
    print('216 texts, 1,728 questions per model.')

