"""Validate private JSON exports and count pre-adjudication document labels only."""
import sys,json,itertools
from collections import Counter
from pathlib import Path
from build import documents
def check(x,who):
 def need(ok,field):
  if not ok:raise ValueError(f"{who}: incomplete or incompatible {field}")
 need(x.get('who')==who and x.get('version')=='scope-01' and x.get('phase')==2,'reader or stage')
 keys=[d['doc'] for d in documents(who)]
 need(keys==x['order'] and set(keys)==set(x['entries']),'manifest')
 for k in keys:
  e=x['entries'][k];s=e['status']
  need(s in ('yes','none','unclear','unavailable','skip'),k)
  need(isinstance(e['units'],list) and (s=='yes')==bool(e['units']),k)
  if s in ['none','unclear']:need(e.get('note','').strip(),k)
  for u in e['units']:
   for a in 'loc voice controller object mood reason para relation eligible why'.split():need(isinstance(u.get(a),str) and u[a].strip(),k+' '+a)
   need(u['eligible'] in ('yes','no','unknown'),k)
   if u['eligible']=='yes':need(u.get('change') in ('same','different','unknown'),k)
   else:need(not u.get('change'),k)
 return {k:x['entries'][k]['status'] for k in keys}
def compare(x,y):
 a=check(x,'A');b=check(y,'B')
 g=Counter((a[k],b[k]) for k in a)
 use={'yes','none','unclear'};pairs=[(a[k],b[k]) for k in a if a[k] in use and b[k] in use]
 return dict(total=len(a),both_read=len(pairs),inaccessible_or_skipped=len(a)-len(pairs),agree=sum(i==j for i,j in pairs),raw_agreement=sum(i==j for i,j in pairs)/len(pairs) if pairs else None,confusion={i+' / '+j:v for (i,j),v in sorted(g.items())},discrepancies=[k for k in a if a[k]!=b[k]],warning='Document status only. Align claim spans manually before comparing claim labels.')
if __name__=='__main__':
 if len(sys.argv)!=3:raise SystemExit('python reading/compare.py private/A.json private/B.json')
 print(json.dumps(compare(*[json.loads(Path(a).read_text()) for a in sys.argv[1:]]),indent=2))
