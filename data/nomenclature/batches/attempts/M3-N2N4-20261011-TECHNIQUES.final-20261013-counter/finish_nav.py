import audit_nav as n,json,csv,io,sys,collections,re
def table(p):return list(csv.DictReader(io.StringIO(n.read(p)),delimiter='\t'))
def out(x):print(json.dumps(x,ensure_ascii=False,separators=(',',':')))
act=sys.argv[1]
if act in ('forms','surfaces'):
 b='build/cli-construction/m3-local-final-and-long-resume-20261007-bz/job-03/'
 c='build/cli-construction/m3-techniques-changzun-counters-20261007-cg/job-01/'
 ps=table(b+('forms.tsv' if act=='forms' else 'discovered-surfaces.tsv')); cs=table(c+('form-review.tsv' if act=='forms' else 'surface-review.tsv'))
 a,z=map(int,sys.argv[2:4])
 for i,(p,q) in enumerate(zip(ps,cs)):
  if a<=i<z:
   print(i,' | '.join(p.values()),' | C:',q.get('c_specific_reason','') if q.get('c_specific_reason','').startswith('按本行')==False else '',q.get('c_reason','') if not q.get('c_reason','').startswith(('全134','已读此行')) else '')
elif act=='jsonleaves':
 p=sys.argv[2]; x=json.loads(n.read(n.resolve(p))); seen=set(); rows=[]
 def walk(v,ptr=''):
  if isinstance(v,dict):
   for k,w in v.items():
    if not any(t in k for t in ('sha256','task_id','receipt_id','byte_','source_line_exact','before_line','after_line','line_sha')):walk(w,ptr+'/'+k)
  elif isinstance(v,list):
   for i,w in enumerate(v):walk(w,ptr+'/'+str(i))
  elif isinstance(v,str) and len(v)>12 and not re.fullmatch(r'[A-Fa-f0-9]{64}',v) and v not in seen:
   seen.add(v);rows.append((ptr,v))
 walk(x);a,z=map(int,sys.argv[3:5]);out({'file':p,'leaf_count':len(rows)})
 for i,(ptr,v) in enumerate(rows[a:z],a):out({'i':i,'ptr':ptr,'text':v})
elif act=='shared':
 rows=[json.loads(s) for s in n.read(n.attachment('shared-package-bounded-records.jsonl')).splitlines()];a,z=map(int,sys.argv[2:4]);seen=set()
 for i,r in enumerate(rows):
  if a<=i<z:out({'i':i,'projection':n.compact(r['current_projection'])})
