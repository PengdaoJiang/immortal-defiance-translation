from read_evidence import *
from collections import defaultdict
SEEDS=['11','12','13','34','35','36','37','138','139','32','33','24','28','55','16']+[CP+'/'+n for n in ['review.md','reading-scope.md','n2-review.md','use-review.md']]
SOURCES=['P','C','actual-use-current.jsonl','conditional-forms-and-local-limits.jsonl','current-P-explicit-historical-noops.jsonl','current-P-use-carrier-operations.jsonl','exact-P-promotion-representations.jsonl','shared-additional-source-records.jsonl','shared-package-bounded-records.jsonl','build/native-construction/m3-p-culture-techniques-20261013/final-standard-other-20261013/lineage-head-interpretations.jsonl','31','30','25','27','52','53','17']
vals=[]; locations=[]; exact={};index=defaultdict(list);K=28;MIN=70
def add(s,loc):
 if s in exact:return exact[s]
 i=len(vals);vals.append(s);locations.append(loc);exact[s]=i
 if len(s)>=MIN:
  for pos in range(len(s)-K+1):
   key=s[pos:pos+K]
   if len(index[key])<4:index[key].append((i,pos))
 return i
for source in SEEDS:
 p=resolve(source)
 for n,s in enumerate(read(p).splitlines()):
  if s:add(s,p.relative_to(R).as_posix()+':'+str(n+1))
seed_count=len(vals);records=[];mapping=[];files=[]
for source in SOURCES:
 p=resolve(source);s=read(p);obj=[json.loads(x) for x in s.splitlines()] if p.suffix=='.jsonl' else json.loads(s);files.append({'alias':source,'path':p.relative_to(R).as_posix(),'sha256':sha(p)})
 for ptr,v in walk(obj):
  loc=p.relative_to(R).as_posix()+'#'+ptr
  if not isinstance(v,str) or not v or re.fullmatch('[A-Fa-f0-9]{64}',v) or v.startswith(('build/','data/')) or re.fullmatch(r'(NOM|REND|TERM|SU|RCP|DOS|NAME|FORM|ENPR|ENT|ALIAS|REL|SRC)-[A-Z0-9;/._#-]+',v):
   mapping.append({'loc':loc,'value':v,'display':'mechanical'});continue
  if v in exact:mapping.append({'loc':loc,'reference':exact[v]});continue
  out=[];at=0;literal=''
  while at<len(v):
   best=None
   if len(v)-at>=MIN:
    for vi,pos in index.get(v[at:at+K],[]):
     w=vals[vi];n=K
     while at+n<len(v) and pos+n<len(w) and v[at+n]==w[pos+n]:n+=1
     if n>=MIN and (best is None or n>best[2]):best=(vi,pos,n)
   if best:
    if literal:out.append(literal);literal=''
    out.append({'ref':best[0],'start':best[1],'length':best[2]});at+=best[2]
   else:literal+=v[at];at+=1
  if literal:out.append(literal)
  rebuilt=''.join(x if isinstance(x,str) else vals[x['ref']][x['start']:x['start']+x['length']] for x in out);assert rebuilt==v
  i=add(v,loc);mapping.append({'loc':loc,'reference':i});render=''.join(x if isinstance(x,str) else '[='+str(x['ref'])+':'+str(x['start'])+'+'+str(x['length'])+']' for x in out)
  if all(not isinstance(x,str) for x in out):continue
  short=ptr.replace('/item_records/','I').replace('/exact_current_projection/','/').replace('/effective_inherited_literary_chain/','/chain/').replace('/item_reviews/','C')
  records.append({'n':i,'source':source,'pointer':short,'encoded':out,'rendered':render})
(J/'lossless-view-map.json').write_text(json.dumps({'seed_count':seed_count,'seeds':SEEDS,'files':files,'values':vals,'locations':locations,'mapping':mapping,'records':records},ensure_ascii=False),encoding='utf-8')
chunks=[];current=''
for x in records:
 line='#'+str(x['n'])+' '+x['source']+' '+x['pointer']+': '+x['rendered']+'\n'
 if len(current)+len(line)>14000 and current:chunks.append(current);current=''
 current+=line
if current:chunks.append(current)
for i,s in enumerate(chunks):(J/f'read-chunk-{i:02d}.txt').write_text(s,encoding='utf-8')
print('lossless reconstruction verified; seeds',seed_count,'new displays',len(records),'chunks',len(chunks),'chars',sum(map(len,chunks)))
for i,s in enumerate(chunks):print(i,len(s),s[:120].split('\n')[0])
