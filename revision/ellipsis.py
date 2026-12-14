"""A supplied historical contrast and newly authored controls. Keep original passages local."""
from design import *
from locations import tok,hash64
import sys
def original():
 p=(DATA/'Post172.txt').read_text().strip()
 pars=re.split(r'\s17[2-8]\.',p)
 # Also accept a transcription starting directly with paragraph 172.
 if p.startswith('172.'):pars=['',p[4:].split(' 173.')[0]]+pars[1:]
 d=json.loads((ROOT/'../study/history/fingerprints.json').read_text())
 out={}
 for i,s in enumerate(pars[1:7],172):
  w=tok(s);obj=d[str(i)]
  assert len(w)==obj['n'] and [hash64(a+' '+b) for a,b in zip(w,w[1:])]==obj['bigram'],i
  out[i]=s.strip()
 assert len(out)==6
 return out
def quotation():
 q=' '.join((DATA/'OpenLearn.txt').read_text().split())
 assert sha(q+'\n')=='b18687159a4c6cf3f937b0ec24e8190ec4a7a9790447c7250189796d09835c53'
 return q
def gap():
 p=original()[174]
 words=list(re.finditer('[a-zA-Z0-9]+',p))
 assert len(words)==284
 # Include original punctuation preceding the next span.
 return lambda i,j:p[words[i].start():words[j].start()].strip()
intervals={'A':[], 'B':[(0,16)], 'C':[(40,56)],'D':[(0,16),(40,56)],'E':[(0,78)],
 'F':[(0,56)],'G':[(0,16),(40,78)],'J':[(0,16),(40,61)],'M':[(0,16),(65,78)]}
def render(cut,spans):
 x=[];pos=0
 for i,j in spans:
  if pos<i:x.append('…')
  x.append(cut(i,j))
  pos=j
 if pos<78:x.append('…')
 return ' '.join(x)
def restorations():
 q=quotation()
 alt='Residents increasingly let automated networks make decisions for them because the results improve. They become too dependent on the machines to decide for themselves. … and because the networks need no workers the residents have no jobs left.'
 cut=gap()
 for label,outer in [('course',q),('rewrite',alt)]:
  for name,spans in intervals.items():
   s=outer.replace('…',render(cut,spans))
   assert len(tok(s))-len(tok(outer))==sum(j-i for i,j in spans)
   if name=='A':assert s==outer
   yield label,name,s
  for name,i in [('B2',0),('C2',40)]:
   phrase=cut(i,i+16).rstrip(' .-')
   s=outer.replace('…','… '+phrase[0].upper()+phrase[1:]+'. …')
   assert len(tok(s))-len(tok(outer))==16 and s.count('…')==2
   yield label,name,s
  full=outer.replace('…',cut(0,78))
  # Only edit the 16-token actor clause, even if the later phrase still names an elite.
  people=full.replace('in the hands of a tiny elite','in the hands of all citizens')
  denial=full.replace('may have control over certain private machines','cannot have control over certain private machines')
  assert people!=full and denial!=full
  yield label,'citizens',people
  yield label,'denial',denial
 yield 'blank','empty',''
queries={
 'H':(['Is retaining human control of the machines explicitly presented as a possibility in general?', 'What does the text expressly say about the possibility of humans retaining control of the machines?'],
 ['Human control may be retained','Retained human control is ruled out',U]),
 'S':(['Who is specifically said to control the large systems of machines?','Whose hands does the passage explicitly place control of large machine systems in?'],
 ['A small elite','All citizens',U]),
 'V':questions['V'],
 'T':(['What is explicitly stated about the timing of minority control of large systems?', 'Does the text date the concentration of authority over large machine systems in a small group?'],
 ['It already exists today','It starts only in the future',U]),
 'L':(['How does the passage relate reliance on machines to the subsequent account of large systems?', 'What link is marked between dependence on machine decisions and the next arrangement for large systems?'],
 ['They are alternative scenarios','The first brings about the second',U]),
 'R':(['What relationship is explicitly stated between dependence on machine decisions and a small elite controlling large systems?', 'How does the text explicitly link reliance on machines to control of large systems by a ruling minority?'],
 ['They are alternative scenarios','The first brings about the second',U])}
def constructed():
 for domain,form,private,holder,link in itertools.product(range(2),range(2),range(2),range(3),range(3)):
  topic=['transport','manufacturing'][domain]
  if form==0:
   start=f'In {topic}, people might become dependent on machines to make their decisions.'
   actor=['a small elite controls the large systems of machines','all citizens control the large systems of machines','the large systems of machines need repairs'][holder]
   end=['In an alternative scenario, ','As a direct consequence of that dependence, ','The report also states that '][link]+actor+'.'
  else:
   start=f'Consider {topic}. One scenario is dependence on decisions made by machines.'
   actor=['control over large systems of machines is in the hands of a tiny elite','control over large systems of machines is in the hands of all citizens','large systems of machines receive regular maintenance'][holder]
   end=['The alternative is that ','That reliance causes the following outcome. '+actor[0].upper(),'Another sentence records that '][link]+(actor[1:] if link==1 else actor)+'.'
  s=start+' '+end+(' Ordinary people may retain control of their own private equipment.' if private else '')
  name=''.join(str(x) for x in (domain,form,private,holder,link))
  yield name,s,dict(S=holder,L=link,R=link if holder==0 else 2)
def jobs():
 for name,s,gold in constructed():
  for axis in 'SLR':
   qs,opts=queries[axis]
   for j,q in enumerate(qs):yield item('fork',name,axis,j,'full',s,q,opts,gold[axis])
 for label,name,s in restorations():
  for axis,(qs,opts) in queries.items():
   for j,q in enumerate(qs):yield item(label,name,axis,j,'full',s,q,opts,'-')
def export(rows):return [{k:str(v) for k,v in public(r).items()} for r in rows]
def controls():return [dict(id=k,passage=s,**gold) for k,s,gold in constructed()]
if __name__=='__main__':
 rows=list(jobs())
 assert len(rows)==756
 if '--record' in sys.argv:
  write('ellipsis.csv',map(public,rows));write('fork.csv',controls())
 assert export(rows)==load('ellipsis.csv')
 print(len(rows),'aggregate choices per model,',len({prompt(r,p) for r in rows for p in perms}),'unique prompts')
 if '--run' in sys.argv:
  import infer,torch
  for model in ['qwen','phi','olmo']:
   infer.infer(model,rows,prefix='gap_')
   torch.cuda.empty_cache()
