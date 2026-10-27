"""Read-only recovery evidence inspection. Output confined to this job."""
import csv, hashlib, json, sys
from pathlib import Path
ROOT=Path('.')
JOB=Path(__file__).resolve().parent
OLD=ROOT/'build/cli-construction/m3-final-delivery-two-scopes-sol-20261013/job-01'
BASE=ROOT/'build/native-construction/m3-final-combination-astra-20261013'
TASK='01a1344b-4628-74a2-9cfe-baf6555ec829'
READS=json.loads((JOB/'input-observations.json').read_text(encoding='utf-8')) if (JOB/'input-observations.json').exists() else {}
def read(p):
 p=Path(p);p=p if p.is_absolute() else ROOT/p
 b=p.read_bytes();READS[p.relative_to(ROOT).as_posix()]=hashlib.sha256(b).hexdigest().upper();return b.decode('utf-8-sig')
def obj(p):return json.loads(read(p))
def rows(p):return [json.loads(s) for s in read(p).splitlines() if s.strip()]
def save(p,x):
 p=(JOB/p).resolve()
 assert p.is_relative_to(JOB) and p.name not in {'prompt.txt','request.json','request.json.tmp','stdout.jsonl','stderr.log','result.md'}
 p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def sha(p):
 p=Path(p);p=p if p.is_absolute() else ROOT/p
 h=hashlib.sha256(p.read_bytes()).hexdigest().upper();READS[p.relative_to(ROOT).as_posix()]=h;return h
def packages():
 return {x['batch_id'].rsplit('-',1)[-1]:x for x in obj(BASE/'handoff-names-places-v8-20261013.json')['stable_packages']}
def producer(name):
 m=packages()[name];return obj(m.get('latest_producer_path',m['producer_path']))
def diff(a,b,p=''):
 if isinstance(a,dict) and isinstance(b,dict):
  for k in sorted(set(a)|set(b)):
   if k not in a or k not in b:yield {'pointer':p+'/'+k,'before':a.get(k),'after':b.get(k)}
   else:yield from diff(a[k],b[k],p+'/'+k)
 elif isinstance(a,list) and isinstance(b,list) and len(a)==len(b):
  for i,(v,w) in enumerate(zip(a,b)):yield from diff(v,w,p+'/'+str(i))
 elif a!=b:yield {'pointer':p,'before':a,'after':b}
def archive(name):
 p=producer(name);return obj(p['complete_literary_evidence_archive']['candidate_local_path'])['files']
def init():
 expected=obj(OLD/'observed-input-locks.json'); changed=[]
 for p,h in expected.items():
  try:a=sha(p)
  except FileNotFoundError:a='MISSING'
  if a!=h:changed.append({'path':p,'expected':h,'actual':a})
 lock=obj(OLD/'segment-01/output-locks.json');print(json.dumps(lock,ensure_ascii=False))
 lockchecks=[]
 for x in lock['files']:
  p=x['path'];q=ROOT/p
  if not q.exists():q=OLD/'segment-01'/p
  a=sha(q);lockchecks.append({'path':p,'expected':x['sha256'],'actual':a,'equal':a==x['sha256']})
 artifacts=['REPORT.md','segment-02/REPORT.md','segment-02/evidence.json','segment-02-evidence-label-erratum.md','audit_delivery.py','package-inventory.json','mechanical-summary.json','chain-reachability-summary.json','exact-successor-checks.json','source-transfer-summary.json','shared-components-delivery-view.json']
 artifacts += ['mechanical/'+n+'.json' for n in packages()]+['source-transfer/'+n+'.json' for n in packages()]
 artifactlocks=[{'path':(OLD/p).relative_to(ROOT).as_posix(),'sha256':sha(OLD/p)} for p in artifacts]
 s={'task_id':TASK,'old_task_id':'01a1342b-842b-73c3-991b-4ffb0bdd8b6b','observed_old_inputs':len(expected),'changed_old_inputs':changed,'stable_segment_lock_checks':lockchecks,'reused_mechanical_artifacts':artifactlocks,'boundary':'hash equality and prior stated reading only; no new literary reading implied'}
 save('recovery-inheritance.json',s);print(json.dumps({'old_inputs':len(expected),'changes':changed,'lock_differences':[x for x in lockchecks if not x['equal']]},ensure_ascii=False,indent=2))
def signed():
 out=[]
 for name,h in [('0080','8CE1A825687F30A12D67B23DB7477116E8903647340882B9642A72F960DEF0F4'),('ORGANIZATIONS','61FFC1672077FE94288E7B9EAF353A188D84E82748D3B5957BDB326FAE01BD58')]:
  p=ROOT/f'data/nomenclature/batches/attempts/M3-N2N4-20261011-{name}.final-20261013.producer.json'
  if not p.exists():p=ROOT/f'build/native-construction/m3-p-names-titles-20261013/final-standard-{name.lower()}-v8-20261013/producer.json'
  after=obj(p);before=producer(name);d=list(diff(before,after));out.append({'package':name,'path':p.relative_to(ROOT).as_posix(),'expected_sha256':h,'actual_sha256':sha(p),'item_records_equal':before['item_records']==after['item_records'],'subject_equal':before['subject_sha256']==after['subject_sha256'],'input_manifest_equal':before['input_manifest_sha256']==after['input_manifest_sha256'],'deltas':d})
 save('signed-P-deltas.json',out);print(json.dumps([{**{k:v for k,v in x.items() if k!='deltas'},'delta_pointers':[d['pointer'] for d in x['deltas']],'metadata_changes':[d for d in x['deltas'] if d['pointer']!='/attachments'],'attachments_preserved':x['deltas'][0]['after'][:-1]==x['deltas'][0]['before'] if x['deltas'][0]['pointer']=='/attachments' else None} for x in out],ensure_ascii=False,indent=2))
def nav(name):
 p=producer(name);a=archive(name)
 print('PACKAGE',name,'items',len(p['item_records']))
 print('ATTACHMENTS',json.dumps([{'name':Path(x['candidate_local_path']).name,'bytes':x['bytes']} for x in p['attachments']],ensure_ascii=False))
 print('ARCHIVE_CHAIN',json.dumps([{'original':x['original_path'],'bytes':x.get('bytes'), 'local':x['candidate_local_path']} for x in a if any(s in x['original_path'].lower() for s in ['producer.md','counter-review.md','adjudication.md','representation.md','precise-delta','delta.json','confirmation.md','handoff.md'])],ensure_ascii=False,indent=2))
 print('ITEM_KEYS',list(p['item_records'][0]))
def textfile(path,start=1,end=None):
 t=read(path).splitlines();end=end or len(t)
 print('PATH',path,'TOTAL_LINES',len(t),'RANGE',start,end,'SHA',sha(path))
 for i in range(start-1,min(end,len(t))):print(f'{i+1}: {t[i]}')
def conditions(name):
 p=producer(name);ar=archive(name);bysha={x['sha256']:x for x in ar};checks=[]
 for at in p['attachments']:
  if not at['candidate_local_path'].endswith('/complete-package-condition-carriers.jsonl'):continue
  for ln,row in enumerate(rows(at['candidate_local_path']),1):
   s=row['source'];content=row.get('content_utf8_exact')
   result={'line':ln,'source':s,'other_fields':{k:v for k,v in row.items() if k not in {'source','content_utf8_exact'}},'has_exact_text':content is not None}
   if content is not None:
    result['content_sha256']=hashlib.sha256(content.encode('utf-8')).hexdigest().upper()
    result['byte_equal_source']=result['content_sha256']==s['sha256']
   match=bysha.get(s['sha256'])
   result['same_byte_archive_path']=match['candidate_local_path'] if match else None
   result['archive_hash_equal']=sha(match['candidate_local_path'])==s['sha256'] if match else False
   checks.append(result)
 save('condition-checks/'+name+'.json',checks)
 print(json.dumps([{k:v for k,v in x.items() if k!='other_fields'} for x in checks],ensure_ascii=False,indent=2))
if __name__=='__main__':
 cmd=sys.argv[1]
 if cmd=='init':init()
 elif cmd=='signed':signed()
 elif cmd=='nav':nav(sys.argv[2])
 elif cmd=='read':textfile(sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else 1,int(sys.argv[4]) if len(sys.argv)>4 else None)
 elif cmd=='conditions':conditions(sys.argv[2])
 save('input-observations.json',READS)
