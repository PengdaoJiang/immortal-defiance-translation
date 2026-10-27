"""Exact deduplicated textual views with pointers; no inferred literary decisions."""
import remainder_audit as a,json,csv,sys,re
def locate(n,h):return next(x['candidate_local_path'] for x in a.arc(n) if x['sha256'].startswith(h))
def load(p):
 q=a.path(p);t=q.read_text(encoding='utf-8-sig')
 if q.suffix=='.jsonl':return [json.loads(s) for s in t.splitlines() if s.strip()]
 if q.suffix=='.tsv':return list(csv.DictReader(t.splitlines(),delimiter='\t'))
 return json.loads(t)
def build(n,h,explicit_path=None,selected=None):
 p=explicit_path or locate(n,h);v=load(p);groups={};omitted=[]
 if selected is not None:v=[v[i-1] for i in selected]
 for pt,x in a.walk(v):
  if not isinstance(x,str) or not x:continue
  key=pt.rsplit('/',1)[-1]
  if any(y in key for y in ['sha256','task_id','receipt_id']) or re.fullmatch(r'(?:[A-Z]+-\d+|[0-9A-Fa-f]{64}|\d+)',x) or x.startswith(('build/','data/','docs/','scripts/','http://','https://')):
   omitted.append(pt);continue
  groups.setdefault(x,[]).append(pt)
 output={'source_path':p,'source_sha256':a.sha(p),'selected_source_rows':selected,'raw_record_count':len(v) if isinstance(v,list) else None,'groups':[{'exact_text':k,'pointers':ps} for k,ps in groups.items()],'omitted_metadata_pointers':omitted,'boundary':'all remaining exact strings displayed in pages, identical strings deduplicated; omitted identity/path/hash fields are mechanical only'}
 a.save('views/'+n+'-'+h+'.json',output)
 print('VIEW',n,h,'records',output['raw_record_count'],'unique exact strings',len(groups),'chars',sum(len(x) for x in groups))
def page(n,h,start,limit=14000):
 x=a.obj(a.JOB/('views/'+n+'-'+h+'.json'));i=start-1;size=0
 while i<len(x['groups']) and (size+len(x['groups'][i]['exact_text'])<=limit or i==start-1):
  r=x['groups'][i];print(str(i+1)+':',r['exact_text']);size+=len(r['exact_text']);i+=1
 a.save('view-read-observations/'+n+'-'+h+'-'+str(start)+'.json',{'source':x.get('source_path',x.get('sources')),'source_sha256':x.get('source_sha256'),'view_sha256':a.sha(a.JOB/('views/'+n+'-'+h+'.json')),'displayed_group_range':[start,i],'boundary':'resolve output truncation before treating displayed groups as model-read'})
 print('NEXT',i+1 if i<len(x['groups']) else 'DONE')
if __name__=='__main__':
 if sys.argv[1]=='build':build(sys.argv[2],sys.argv[3])
 elif sys.argv[1]=='page':page(sys.argv[2],sys.argv[3],int(sys.argv[4]),int(sys.argv[5]) if len(sys.argv)>5 else 14000)
