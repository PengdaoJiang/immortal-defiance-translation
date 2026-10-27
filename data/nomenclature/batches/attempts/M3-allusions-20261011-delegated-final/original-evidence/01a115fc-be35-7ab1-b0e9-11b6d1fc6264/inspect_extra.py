from review_support import *
from bs4 import BeautifulSoup
mode,*args=sys.argv[1:]
if mode=='local':
 s=BeautifulSoup((P/'n2-contact'/args[0]).read_text(encoding='utf-8-sig'),'html.parser')
 for x in s(['script','style','nav']): x.decompose()
 t=s.get_text(' ',strip=True)
 for pat in args[1:]:
  ms=list(re.finditer(pat,t,re.I));print('PATTERN',pat,'MATCHES',len(ms))
  for m in ms[:2]:print(t[max(0,m.start()-450):m.end()+1650])
elif mode=='find':
 c=corpus();ds={k:v for k,v in c.items() if any(re.search(p,v) for p in args)};view(ds,'whole-critical-corpus literal regex: '+'; '.join(args))
elif mode=='itemwindow':
 i,lo,hi=map(int,args);ds={}
 for n,field in [('literal-occurrences','matches'),('supplement-candidates','candidates')]:
  for r in rows(P/(n+'.jsonl')):
   if any(m['item_id']==f'NOM-{i:06}' for m in r.get(field,[])): ds[r['anchor']]=r['text']
 print('TOTAL',len(ds));view(dict(list(ds.items())[lo:hi]),'itemwindow '+' '.join(args))
elif mode=='headings':
 for line in (P/'literary-production.md').read_text(encoding='utf-8').splitlines():
  if line.startswith('| NOM-'): print(line.split('|')[1].strip(),line.split('|')[2].strip())
