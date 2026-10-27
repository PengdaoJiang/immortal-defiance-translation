"""Complete inherited WANGLIN map text, only exact duplicates/locator metadata removed."""
import remainder_audit as a,json,re,sys
def build():
 lock=a.obj(next(x['candidate_local_path'] for x in a.arc('WANGLIN') if x['sha256'].startswith('E3F4ED')))
 srcs=[x for x in lock if x['path'].endswith('.jsonl')];groups={};sources=[];omitted=[]
 for s in srcs:
  assert a.sha(s['path'])==s['sha256'];rs=[json.loads(t) for t in a.path(s['path']).read_text(encoding='utf-8-sig').splitlines() if t]
  sources.append({**s,'records':len(rs)})
  for i,r in enumerate(rs,1):
   for pt,v in a.walk(r):
    if not isinstance(v,str) or not v:continue
    key=pt.rsplit('/',1)[-1]
    if key.endswith(('sha256','task_id','receipt_id')) or re.fullmatch(r'(?:[A-Z]+[-_]?[0-9A-Fa-f]+|SU-\d+-P\d+|SU-\d+#heading|USE-[A-Z0-9]+|R-WL-[A-Z-]+|[0-9A-Fa-f]{64})',v) or v.startswith(('build/','data/','docs/','http://','https://')):
     omitted.append([s['path'],i,pt]);continue
    groups.setdefault(v,[]).append({'source':s['path'],'row':i,'pointer':pt})
 a.save('views/WANGLIN-bodymaps.json',{'sources':sources,'groups':[{'exact_text':k,'pointers':v} for k,v in groups.items()],'omitted_metadata_pointers':omitted,'boundary':'Entire fourteen frozen original mapping sources; exact identical strings grouped across sources; no literary paraphrase or condition omitted. Reading completion only after all displayed groups resolved.'})
 print('sources',len(sources),'records',sum(x['records'] for x in sources),'unique exact texts',len(groups),'chars',sum(len(x) for x in groups))
if __name__=='__main__':build()
