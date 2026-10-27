"""Bounded byte/identity/reading-carrier checks; never an acceptance validator."""
import json,hashlib,re,sys,importlib.util
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path('.')
JOB=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
if (JOB/'output-locks.json').exists():raise SystemExit('Frozen output exists. Use verify_frozen.py; do not overwrite it.')
CP='data/nomenclature/batches/attempts/M3-N2N4-20261011-ABILITIES.final-20261013-counter'
PP='data/nomenclature/batches/attempts/M3-N2N4-20261011-ABILITIES.final-20261013.producer.json'
C=ROOT/CP
def read(p):return json.loads(Path(p).read_text('utf-8-sig'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest().upper()
def write(name,v): (JOB/name).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
inputs={}
def lock(p,expected=None,scope='mechanical byte verification'):
 p=Path(p); h=sha(p)
 if expected: assert h==expected.upper(),(str(p),h,expected)
 key=p.relative_to(ROOT).as_posix()
 if key not in inputs:inputs[key]={'path':key,'sha256':h,'bytes':p.stat().st_size,'scopes':[]}
 if scope not in inputs[key]['scopes']:inputs[key]['scopes'].append(scope)
 return h
P=read(ROOT/PP); CR=read(C/'counter-review.json')
lock(ROOT/PP,'E3970E9CAB0DC5AE655DD35799744412AE0E53E72760122D9403EE966139E161','exact current producer')
lock(C/'counter-review.json','F2D2F199FDFB5D783ECEDC61B732E633526AD6C22EED56966F6DDE5DFBC41A13','exact current counter-review')
ci=read(C/'input-locks.json'); co=read(C/'output-locks.json')
for x in ci['inputs']:lock(ROOT/x['path'],x['sha256'],'C input byte lock (not by itself a claim of A reading)')
for x in co['outputs']:lock(C/x['path'],x['sha256'],'C frozen output byte lock')
lock(C/'output-locks.json','1A12F81F846697E17A790AB6550FFB31A2FFB0F666F043529A3F4C3A08A5EE31')
for l in (JOB/'reading-log.jsonl').read_text('utf-8').splitlines():
 x=json.loads(l);lock(ROOT/x['path'],x['sha256'],json.dumps(x['scope'],ensure_ascii=False))
for field in ['attachments','same_P_lifecycle_supplement']:
 for x in P[field]:
  lock(ROOT/x['candidate_local_path'],x['sha256'],'P direct '+field)
for path,scope in [
 ('docs/editorial/codex-governance.md','complete applicable governance read before range logger was created'),
 ('build/cli-construction/m3-resume-natural-producers-20261007-ay/job-02/producer.md','Green Demon dependency: complete matching lines 419,423,431,441,445,465 read with rg'),
 ('data/nomenclature/batches/attempts/M3-other-20261007-complete/adjudication.md','Green Demon soul dependency: lines 5,7,33 read with rg; not whole other package'),
 ('build/cli-construction/m3-final-natural-producers-20261007-bp/job-02/literary.md','Green Demon soul dependency: complete NOM1362 row at line 78 read with rg'),
 ('build/cli-construction/m3-final-natural-producers-20261007-bp/job-02/usage.md','Green Demon soul dependency: complete lines 95-96 read with rg'),
 ('build/cli-construction/m3-ready-counters-species-local-20261007-by/job-01/item-review.md','Green Demon soul dependency: complete NOM1362 row at line 51 read with rg'),
]:lock(ROOT/path,scope=scope)
# These precise EF operations were read in full inside EI; prove identity to EF.
ef=read(ROOT/ci['inputs'][15]['path']);ei=read(ROOT/ci['inputs'][7]['path'])
assert [x['producer_operation'] for x in ei['operations']]==ef['operations']

# Expand every exact template without losing item-specific variables or short fields.
templates={}; expanded=[]; views=[json.loads(l) for l in (C/'producer-lossless-view.jsonl').read_text('utf-8').splitlines()]
def expand(x,vs):
 if isinstance(x,dict) and set(x)=={'$template'}:
  s=templates[x['$template']]
  for k,v in vs.items():s=s.replace('{{'+k+'}}',v)
  return s
 if isinstance(x,dict):return {k:expand(v,vs) for k,v in x.items()}
 if isinstance(x,list):return [expand(v,vs) for v in x]
 return x
for v,i in zip(views,P['item_records']):
 templates.update(dict(v['new_templates'])); z=expand(v['record'],v['vars']);assert z==i,i['item_id'];expanded.append(z)
assert len(views)==len(expanded)==len(P['item_records'])==171
delta={};headers=[]
for l in (C/'producer-delta-reading.txt').read_text('utf-8').splitlines():
 if not l:continue
 if l.startswith('NOM-'):
  k,vs=l.split(' ',1);headers.append((k,json.loads(vs)));continue
 if not re.match(r'T\d+ ',l):continue
 m=re.fullmatch(r'(T\d+) = (T\d+) with (.*)',l)
 if m:
  target,base,ds=m.groups();s=delta[base]; pieces=[];last=0
  for d in json.loads(ds):
   a,b=d['old_range'];assert s[a:b]==d['old'];pieces.extend([s[last:a],d['new']]);last=b
  pieces.append(s[last:]);delta[target]=''.join(pieces)
 else:
  k,s=l.split(' ',1);delta[k]=s
assert delta==templates
assert headers==[(v['item'],v['vars']) for v in views]

# C reason text is the fully displayed readable table, not an unseen parallel review.
md=(C/'item-assessment.md').read_text('utf-8')
crefs=set()
for i,c in zip(P['item_records'],CR['item_reviews']):
 assert c['item_id']==i['item_id'] and c['item_subject_sha256']==i['item_subject_sha256']
 assert c['reason'].replace('|','\\|') in md,c['item_id']
 for v in c['evidence_refs']:crefs.add(json.dumps(v,ensure_ascii=False,sort_keys=True))

# Verify exactly the 115 source paragraphs that the A actually read, not the full novel.
windows=[json.loads(l) for l in (C/'source-windows.jsonl').read_text('utf-8').splitlines()]
w={v['paragraph_id']:v for v in windows}; found={}
extra=[json.loads(l) for l in (JOB/'source-2695-current.jsonl').read_text('utf-8').splitlines()]
wx={v['paragraph_id']:v for v in extra};assert len(wx)==44
combined=w|wx
for l in (ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8-sig'):
 x=json.loads(l)
 if x.get('paragraph_id') in combined:found[x['paragraph_id']]=x
assert len(w)==115 and len(found)==len(combined)==159
for k,v in combined.items():assert found[k]['zh_critical']==v['zh_critical'],k
lock(ROOT/'build/zh-critical.txt','D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A','current source version only; no whole-book rereading claim')
lock(ROOT/'build/manifests/paragraphs.jsonl','EBE43470FE1D43775AB76999A4E1C69BE93487AC96F20287F88C80C5C70C9204','current source version and exact 115 read windows')

# Import canonical serialization only; never invoke a fabricated M2 guard or package acceptance.
sys.path.insert(0,str(ROOT/'scripts'))
import novel_pipeline as pipeline
subject=pipeline.canonical_payload_sha256([{'item_id':i['item_id'],'item_subject_sha256':i['item_subject_sha256']} for i in sorted(P['item_records'],key=lambda i:i['item_id'])])
assert subject==P['subject_sha256']==CR['subject_sha256']=='09E361067E8B0516613337E9D01FAE9F156E0793DFC49618BDDA2D65B0480987'
assert P['input_manifest_sha256']==CR['input_manifest_sha256']=='47340B7DBAD046878E307553BE7F60C01440D0C70C5210DC84A7EB6CB93EDC1A'

# Exact frozen independent report segments visible before adjudication freeze.
sol='build/native-construction/m3-final-delivery-verification-sol-20261013/end-to-end-delivery-20261013/'
for segment in ['abilities-v1','inheritance-priority-v1']:
 d=ROOT/sol/segment;lo=read(d/'output-locks.json');lock(d/'output-locks.json',scope='frozen Sol segment lock')
 for x in lo['files']:
  p=ROOT/x['path'] if (ROOT/x['path']).is_file() else d/x['path']
  lock(p,x['sha256'],'Sol output byte verification; report read, not a new literary A')

with (JOB/'stdout.jsonl').open('rb') as f:line=f.readline()
event=json.loads(line);assert event['type']=='thread.started'
task=event['thread_id'];assert task=='01a133ff-110d-78f1-9523-b5369f87ddd5'
assert len({task,P['producer_task_id'],CR['counter_reviewer_task_id']})==3
identity={'schema_version':1,'task_id':task,'role':'adjudicator','source':'stdout.jsonl:first event','event':event,'first_line_sha256':hashlib.sha256(line).hexdigest().upper(),'first_line_bytes':len(line),'producer_task_id':P['producer_task_id'],'counter_reviewer_task_id':CR['counter_reviewer_task_id'],'distinct_identities':True,'model_effort_assignment':'GPT-6 Astra/xhigh per dispatch; thread.started proves identity only','context_policy':'isolated-context','observed_at':datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}
write('identity-witness.json',identity)
write('input-locks.json',{'schema_version':1,'task_id':task,'batch_id':P['batch_id'],'inputs':[inputs[k] for k in sorted(inputs)],'limits':'Locks prove exact bytes; substantive reading scope is reading-scope.md and the logged displays. No claim of reading all archived materials or all source paragraphs.'})
out={'schema_version':1,'task_id':task,'producer_sha256':sha(ROOT/PP),'counter_review_sha256':sha(C/'counter-review.json'),'canonical_subject_sha256':subject,'manifest_sha256':P['input_manifest_sha256'],'c_input_locks_verified':len(ci['inputs']),'c_output_locks_verified':len(co['outputs']),'lossless_items_equal_to_P':len(expanded),'delta_templates_reconstructed':len(delta),'EF_operations_read_inside_EI_equal_to_original':2,'c_reasons_equal_to_readable_table':len(CR['item_reviews']),'source_windows_equal_to_current':len(w),'identities_distinct':True,'acceptance_validator_invoked':False,'full_M2_guard_reexecuted':False,'full_delivery_QA_claimed':False,'limits':'Only byte, identity, coverage and carrier equivalence checks. These do not decide literary quality or confer acceptance.'}
out['additional_2695_source_windows_equal_to_current']=44
write('input-qa.json',out)
write('c-evidence-ref-index.json',{'refs':[json.loads(s) for s in sorted(crefs)]})
print(json.dumps(out,ensure_ascii=False))
