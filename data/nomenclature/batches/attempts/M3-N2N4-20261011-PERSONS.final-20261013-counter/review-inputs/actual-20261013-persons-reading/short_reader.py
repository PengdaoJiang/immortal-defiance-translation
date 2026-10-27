import audit_reader as a,json,re,collections
seen=set();out=[];links=[]
known='\n'.join(p.read_text('utf-8-sig') for p in (a.ROOT/'data/nomenclature/batches/attempts/M3-persons-20261007-complete').glob('*.md'))
skip={'producer_task_id','A_task_id','counter_task_id','item_id','associated_item_ids','routing_item_ids','linked_item_ids','direct_item_ids','packages','package','route','category','index','kind','status','version','schema_version','record_type','operation','field','table','type','source_key_state','original_P_record_pointer','producer_pointer','counter_pointer','producer_file','producer_json_pointer','source_record_key','source_tuple','row_key','formal_table','destination_role','source_kind','strategy','recommended_strategy','relation','item_subject_sha256','sha256','source_sha256','source_key_sha256','source_record_sha256','actual_use_source_keys','new_source_key_sha256','source_record_hash'}
def w(v,p,k):
 if isinstance(v,dict):
  for z,t in v.items():w(t,p+'/'+z,z)
 elif isinstance(v,list):
  for i,t in enumerate(v):w(t,p+'/'+str(i),k)
 elif isinstance(v,str) and 1<len(v)<=65 and v not in seen:
  seen.add(v)
  if v in known:links.append([p,'already read exact string']);return
  if k in skip or re.fullmatch(r'[A-Fa-f0-9]{64}|(?:NOM|REND|NAME|ENT|ENPR|FORM|RCP|SRC|TERM|SU|DOS)-[A-Za-z0-9#_\-]+|[0-9a-f]{8}-[0-9a-f-]{27}',v):return
  if v.startswith(('/', 'build/','data/','materialization/','raw/','current/','nomenclature/','termbase/')) or re.search(r'\.(?:jsonl|json|md|tsv)(?:[#:/]|$)',v):return
  out.append([p,v])
for x in a.P['attachments']:
 name=x['formal_target_path'].split('/')[-1]
 if name.endswith('.jsonl'):
  for i,l in enumerate(a.read(x['formal_target_path']).splitlines()):w(json.loads(l),name+'/'+str(i),'root')
a.write('asset-short-values.json',out)
b='';pages=[]
for i,(p,t) in enumerate(out):
 s=str(i)+' '+p+'='+t+'\n'
 if len(b)+len(s)>18000 and b:pages.append(b);b=''
 b+=s
if b:pages.append(b)
for i,t in enumerate(pages):(a.JOB/f'asset-short-{i}.txt').write_text(t,encoding='utf-8')
print('values',len(out),'pages',len(pages),'chars',sum(len(x[1]) for x in out))
