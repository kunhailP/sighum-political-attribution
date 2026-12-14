"""F.6. Run without -O. Use --source only with the exact local source files."""
from pathlib import Path
import re,sys,subprocess,csv
from collections import Counter
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root/'revision'))
from six_score import audit,select,fields,sha,load,models
from ellipsis import tok
from design import DATA
assert __debug__
src='--source' in sys.argv
p=subprocess.run([sys.executable,str(root/'check_f5.py')]+(['--source'] if src else []),capture_output=True,text=True)
assert p.returncode==0,p.stderr
print('Pilot score archive checked.')
if src:
    for r in load('../sources-F6.csv'):
        assert sha((DATA/r['private_input']).read_bytes())==r['local_bytes_sha256'],r['private_input']
    from goal import inputs
    from difflib import SequenceMatcher
    h=inputs()
    assert [(i,j,n) for i,j,n in SequenceMatcher(None,tok(h['paper']),tok(h['quoted']),autojunk=False).get_matching_blocks() if n]==[(0,0,9),(13,9,96)]
    print('Local source files, Reader alignment and historical inputs checked.')
batches=['square','guard','frames','goal','coda']
t={k:audit(k,src) for k in batches}
assert sum(len(a['votes']) for a in t.values())==7152
def scores(k):return load('results/'+k+'.csv')
for m in models:
    all_ids=[r['input_sha'] for k in batches for r in scores(k+'_'+m)]
    assert len(all_ids)==14304 and len(set(all_ids))==14172
    print(m,len(set(all_ids)),'distinct within-revision strings out of',len(all_ids))
paper=(root/'f6/paper.tex').read_text()
assert not re.search(r'Placeholder|%%|TODO|FIXME',paper)
assert r'\author{Anonymous}' in paper and r'\usepackage[review]{acl}' in paper
bib=(root/'f6/references.bib').read_text()
refs={k for parts in re.findall(r'\\cite[tp](?:\[.*?\])?\{([^}]+)\}',paper) for k in parts.split(',')}
assert refs==set(re.findall(r'(?m)^@\w+\{([^,]+),',bib)) and len(refs)==29
def rd(k='frames',table='votes',**filters):
    return select(t[k][table],**filters)
def triplet(group,doc,axis,k='frames',method='mean'):
    a=rd(k,'summary',rule=method,group=group,doc=doc,axis=axis)
    assert len(a)==1 and int(a[0]['n'])==6
    return [int(a[0][i]) for i in ['option0','option1','unspecified','tied']]
def checkrow(label,nums):
    assert label+' & '+' & '.join(map(str,nums))+r'\\' in paper,(label,nums)
for win,name in [('P01_1','OpenLearn'),('P10_2','Thiessen'),('P28_1','Treadway')]:
    a,=select(scores('quotation_regions'),window=win,min_run='8')
    assert name+' &'+'&'.join(a[k] for k in ['private','minority','present','labor'])+r'\\' in paper
for a in scores('focus_witness'):
    nums=[int(a['left_run']),int(a['right_run'])]
    checkrow(a['doc'].capitalize(),nums+[sum(v for v in nums if v>=8),'In quotation' if a['doc']=='first' else 'In commentary'])
for doc,title in [('before','Before'),('question','Question'),('report','Report'),('affirm','Affirm'),('deny','Deny')]:
    checkrow(title,sum([triplet('speech',doc,a)[:3] for a in 'BN'],[]))
for doc in ('174','Joy','Thiessen'):
    for d,label in [('kept','Original'),('neutral','Neutral'),('swapped','Swapped')]:
        nums=sum([triplet('versions',doc+'_'+d,a)[:3] for a in 'OI'],[])
        checkrow((doc if d=='kept' else '')+' & '+label,nums)
        if d=='neutral':assert nums==sum([triplet('versions',doc+'_absent',a)[:3] for a in 'OI'],[])
assert all(r['pilot']==r['repeat'] for r in rd('frames','repeat'))
assert Counter((r['Treadway'],r['Thiessen']) for r in rd('frames','columns',rule='mean',axis='O'))=={('2','1'):4,('2','2'):1,('0','1'):1}
assert [triplet('reading6',d,'N')[0] for d in ['Thiessen','ThiessenProse','174']]==[5,1,5]
assert [triplet('speech','context','B',method=f)[0] for f in fields]==[2,0]
def uses(r,f='mean'):return int(r['reason']==r[f])
for i,label in enumerate(['MO','PO','MI','PI']):
    entries=[]
    for j in range(4):
        a=rd('square',q=i,pos=j)
        assert len(a)==288
        x=sum(map(uses,a))
        entries.append(r'\textbf{'+str(x)+'}' if i==j else str(x))
    checkrow(label,entries)
for f,levels,complete in [('mean',[1147,940,729,594],84),('four',[1147,927,705,566],65)]:
    assert [sum(uses(r,f) for r in rd('square',loc=k)) for k in ['self','event','object','both']]==levels
    assert sum(r['complete'] for r in rd('square','profiles',rule=f) if r['reason']!='-')==complete
assert [sum(r['complete'] for r in rd('square','profiles',rule='mean',model=m) if r['reason']!='-') for m in models]==[53,31,0]
assert sum(r['mean']=='2' for r in rd('square',loc='none'))==574
assert Counter((r['event']==r['reason'],r['object']==r['reason']) for r in rd('square','pairs',rule='mean'))=={(True,False):268,(False,True):57,(True,True):672,(False,False):155}
assert [sum(map(uses,rd('square',pos='3',q=0,actor='minority',reason='1',model=m))) for m in models]==[5,3,24]
assert [[sum(map(uses,rd('square',model=m,loc=k))) for k in ('event','object','both')] for m in models]==[[292,147,93],[265,215,144],[383,367,357]]
def paired_guard(rule):
    return Counter((r['O']=='2',r['F']=='2') for r in rd('guard','pairs',rule=rule) if r['loc'] not in ('none','self'))
assert paired_guard('mean')=={(True,True):26,(False,False):346,(False,True):34,(True,False):26}
for f,correct in [('mean',[52,60]),('four',[44,36])]:
    for i,a in enumerate('OF'):
        assert sum(r[f]=='2' for r in rd('guard',axis=a) if r['loc'] not in ('none','self'))==correct[i]
        for loc,n in [('self',144),('none',72)]:assert sum(r[f]==r['target'] for r in rd('guard',axis=a,loc=loc))==n
assert [triplet('check121',d,'G','goal')[0] for d in ['paper','quoted','actual','restored','restored_prose','added_yes','added_no']]==[6,0,0,5,5,3,4]
assert [triplet('check121',d,'J','goal')[i] for d,i in [('quoted',0),('actual',2),('added_yes',0),('added_no',1)]]==[4,6,6,6]
assert triplet('check121','actual','E','goal')[0]==6
assert [triplet('versions',d+'_kept','F')[1] for d in ['174','Joy','Thiessen']]==[5,2,4]
for edition in ['Post','Joy']:
    for name,expected in [('full_neutral',[6,0,0,0]),('short_neutral',[0,0,6,0]),('full_kept',[1,5,0,0]),('short_kept',[0,6,0,0])]:
        assert triplet('prefix',edition+'_'+name,'O','coda')==expected
for suffix in ['00','01','10','11']:
    for title,i in [('question',2),('before',2),('report',1)]:
        assert triplet('format',title+'_'+suffix,'B','coda')[i]==6
assert [[sum(map(uses,rd('square',actor=a,loc=k))) for k in ('event','object')] for a in ('minority','council')]==[[488,421],[452,308]]
assert len(load('../F6-review-KO.csv'))==29
assert paper.count(r'\begin{table}')==5 and paper.count(r'\begin{table*}')==1

if '--pdf' in sys.argv:
    import pymupdf
    f=pymupdf.open(root/'f6/paper.pdf')
    s=' '.join(p.get_text()+str(p.get_links()) for p in f)
    assert len(f)==10 and not f.metadata['author'] and 'Conclusion' in f[7].get_text() and 'References' in f[8].get_text()
    assert not re.search(r'github.com|/workspace|\?\?|\ufffd|Placeholder|localhost',s,re.I)
    assert all('Table '+str(i)+':' in s for i in range(1,7))
    print('PDF, anonymity indicators and page budget checked.')
print('F.6 checked. 29 references, 7,152 decisions, 42,912 scored inputs including repetitions.')

