"""Post hoc cue-placement control, run after inspecting the first F.5 results."""
from design import ROOT,sha,public,write,prompt,perms
from focus import ask
import itertools,sys

def placements():
    statements=['A minority first took control of large machine systems',
                'The minority gained greater control over the population',
                'The cost of processing invoices fell']
    reasons=['growing reliance on machines for decisions','improved techniques']
    for order in itertools.permutations('012'):
        for option,where in [('-','-')]+list(itertools.product('01','012')):
            s=' '.join(statements[int(i)]+(' because of '+reasons[int(option)] if i==where else '')+'.' for i in order)
            key=''.join(order)+'_'+option+where
            yield from ask('position',key,s,'OI',{'O':option if where=='0' else '2','I':option if where=='1' else '2'})

if __name__=='__main__':
    jobs=list(placements())
    assert len(jobs)==168 and len({prompt(r,p) for r in jobs for p in perms})==1008
    write('placement.csv',map(public,jobs))
    if '--run' in sys.argv:
        import infer,torch
        for key in ['qwen','phi','olmo']:
            if not (ROOT/f'results/position_{key}.json').exists():
                infer.infer(key,jobs,'position_')
                torch.cuda.empty_cache()

