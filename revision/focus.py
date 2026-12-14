"""F.5 historical contrasts, using the F.4 prompt, tokenization and frozen models."""
import sys, re, itertools
from pathlib import Path
from design import ROOT, DATA, item, U, write, load, public, sha, prompt, perms
from ellipsis import tok, gap, original, restorations, queries

cause = ['People increasingly relying on machines to make decisions', 'Improved techniques', U]
asks = {
    'O': (['Which reason does the text explicitly give for a minority FIRST acquiring control of large machine systems?',
           'What, if anything, does the passage identify as the origin of the minority’s control over large systems of machines?'],cause),
    'I': (['Which reason does the text explicitly give for a minority gaining GREATER control over the population?',
           'What, if anything, does the passage identify as the reason a minority’s power over people increases?'],cause),
    'W': (['Why, according to the text, would the population come to be regarded as a burden on the system?',
           'What reason does the passage give for the masses being considered superfluous?'],
          [cause[0], 'Human labor no longer being needed', U]),
    'Q': (['Where does the word “today” occur relative to the quotation about control over large systems of machines?',
           'Is the word “today” inside the quoted words about control of large systems or in the surrounding prose?'],
          ['Inside the quotation', 'Outside the quotation', 'Unspecified because the word is absent']),
    'R':queries['R'], 'T':queries['T']
}

def ask(group, doc, s, axes, targets=None):
    for axis in axes:
        qs,opts=asks[axis]
        for i,q in enumerate(qs):
            yield item(group,doc,axis,i,'full',s,q,opts,str((targets or {}).get(axis,'-')))

def made():
    # One deployment of each of the two causes and a silence slot.
    for t,reverse,o,b in itertools.product(range(2),range(2),range(3),range(3)):
        if o==b:continue
        if t==0:
            terms=['growing reliance on machines for decisions','improved techniques','']
            first='A minority first took control of large machine systems'
            second='The minority gained greater control over the population'
            def mark(effect,code):
                return effect+(' because of '+terms[code] if code<2 else '')+'.'
        else:
            terms=['Growing reliance on machines for decisions','Improved techniques','']
            first='a minority first acquired control of large machine systems'
            second='the minority increased its power over people'
            def mark(effect,code):
                return (terms[code]+ ' explain why '+effect if code==1 else
                        terms[code]+' explains why '+effect if code==0 else effect.capitalize())+'.'
        sentences=[mark(first,o), mark(second,b)]
        if reverse:sentences.reverse()
        yield from ask('control',f'{t}{reverse}{o}{b}',' '.join(sentences),'OI',{'O':o,'I':b})

def witness():
    from bs4 import BeautifulSoup
    path=DATA/'heal2003.html'
    page=BeautifulSoup(path.read_bytes(),'html.parser')
    version=page.find('meta',{'name':'hypermedia_version'})['content']
    assert version=='bafyreigvsk3gr53lbch6afdmxx6ovj7oz4abls5e6r2dobydcqaresizhu'
    lines=[p.get_text(' ',strip=True) for p in page.find_all('p')]
    a,b=lines[10],lines[17]
    # The first sentence of paragraph 17 itself begins with an unrelated Today.
    b=b.split('. ',1)[1].split(' Do all three')[0]
    # Keep the first occurrence's entire paragraph, including the ensuing comparison.
    moved=a.replace('elite - just as it is today,”','elite” - just as it is today,')
    assert a!=moved and tok(a)==tok(moved)
    assert tok(b).count('today')==tok(a).count('today')==1
    ref=tok(original()[174])
    assert ref[47:49]==['will','be']
    bare=[]
    for doc,s,target in [('first',a,0),('moved',moved,1),('second',b,1)]:
        quoted=re.search('“(control over large systems of machines[^”]+)”',s)[1]
        assert tok(quoted)==ref[41:47]+ref[49:61 if target==0 else 56]
        assert ('today' in tok(quoted))==(target==0)
        yield from ask('witness',doc,s,'QT',{'Q':target})
        if doc!='moved':
            bare.append(quoted)
            yield from ask('witness',doc+'_alone','“'+quoted+'”','QT',{'Q':0 if target==0 else 2})
    assert tok(bare[0])[:-5]==tok(bare[1])

def all_rows():
    yield from made()
    yield from witness()
    variants={(g,d):s for g,d,s in restorations()}
    for g in ['course','rewrite']:
        j=variants[g,'J']
        assert j.count(gap()(56,61))==1
        variants[g,'N']=j.replace(gap()(56,61),'as the example makes clear,')
        assert len(tok(j))==len(tok(variants[g,'N']))
        for d in ['A','D','J','N','E','M']:
            yield from ask(g,d,variants[g,d],'TROIW')
    p=original()
    for d,s in [('newspaper',' '.join(p[i] for i in range(172,175))),
                ('paragraph',p[174]), ('Treadway',(DATA/'quotations/P28_1.txt').read_text().strip()),
                ('Thiessen',(DATA/'quotations/P10_2.txt').read_text().strip())]:
        yield from ask('published',d,s,'TROIW')

if __name__=='__main__':
    rows=list(all_rows())
    assert len(rows)==276 and len(set(prompt(r,p) for r in rows for p in perms))==1656
    write('focus.csv',map(public,rows))
    print('Focus design',len(rows),sha(Path(__file__).read_bytes()),flush=True)
    if '--run' in sys.argv:
        import infer,torch
        for key in ['qwen','phi','olmo']:
            if not (ROOT/f'results/focus_{key}.json').exists():
                infer.infer(key,rows,'focus_')
                torch.cuda.empty_cache()

