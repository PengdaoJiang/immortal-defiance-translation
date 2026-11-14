from pathlib import Path
from unittest.mock import patch
from copy import deepcopy
from types import SimpleNamespace
import ast,csv,hashlib,importlib.util,io,json,shutil,tempfile,sys
sys.dont_write_bytecode=True
R=Path('.');C=R.parent/'v10-package-current-layout-20261101';A=R.parent/'v10-final-independent-tool-audit-20261101';checks=[]
def identity(path):
 b=path.read_bytes();return {'sha256':hashlib.sha256(b).hexdigest().upper(),'bytes':len(b)}
initial=json.loads((A/'initial-lock-diff-checks.json').read_text())
for name,want in initial['snapshot'].items():assert identity(Path(name))==want
for group,rows in json.loads((C/'FINAL-code-artifact-identities.json').read_text()).items():
 if isinstance(rows,list):
  for row in rows:assert identity(Path(row['path']))=={k:row[k] for k in ('sha256','bytes')}
def load(name,path):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
q=load('independent_v10_preview',C/'preview_v10_m5_inputs_final.py');m=load('independent_v10_installer',C/'install_v10_m5_producer_final.py');p=q.import_locked_pipeline(R)
def reject(name,call,contains=None):
 try:call()
 except (RuntimeError,ValueError,FileNotFoundError) as e:
  if contains:assert contains in str(e),(name,str(e))
  checks.append({'case':name,'rejected':True,'exception':type(e).__name__});return
 raise AssertionError('accepted invalid state: '+name)
# Source/title denominator independently observed, no target QA/manifest generation.
u=[json.loads(line) for line in (R/q.v.UNITS).read_text().splitlines()];u=[x for x in u if x['source_unit_id'] in q.IDS]
assert [x['source_unit_id'] for x in u]==q.IDS and len(u)==136 and sum(x['paragraph_count'] for x in u)==8010 and sum(bool(x['title_zh']) for x in u)==136
paragraphs=[]
with (R/q.v.PARAS).open() as f:
 for line in f:
  x=json.loads(line)
  if x['source_unit_id'] in q.IDS:paragraphs.append(x)
assert len(paragraphs)==8010
for unit in u:
 ps=[x for x in paragraphs if x['source_unit_id']==unit['source_unit_id']];assert [x['paragraph_id'] for x in ps]==[f"{unit['source_unit_id']}-P{n:04d}" for n in range(1,unit['paragraph_count']+1)]
 assert all(hashlib.sha256(x['zh_critical'].encode()).hexdigest().upper()==x['critical_sha256'] for x in ps)
checks.append({'case':'independent source order/hash/136 units/8010 paragraphs/136 titles','passed':True})
# Native selected receipts, no old target-unit QA invoked or needed.
registry=(R/q.v.REGISTRY).read_bytes();control=json.loads((R/q.v.CONTROL).read_bytes());rows=list(csv.DictReader(io.StringIO(registry.decode()),delimiter='\t'));selected=[x['receipt']['receipt_id'] for x in m.PRIOR]
with patch.object(p,'validate_translation_units',side_effect=AssertionError('old-volume QA forbidden in this audit')):
 receipt_report=p._pipeline_governance.validate_selected_task_receipts(selected,workspace_root=p.Path(R),byte_reader=q.v.Inputs(R).read)
 assert receipt_report['valid'] and set(receipt_report['validated_output_receipt_ids'])==set(selected)
 for prior in m.PRIOR:
  assert next(x for x in rows if x['receipt_id']==prior['receipt']['receipt_id'])==prior['receipt']
  assert identity(R/prior['manifest_path'])=={'sha256':prior['manifest_sha256'],'bytes':prior['manifest_bytes']}
  assert identity(R/prior['receipt']['output_path'])['sha256']==prior['receipt']['output_sha256']
  stage=next(x for x in control['packages'] if x['scope_id']==prior['scope_id'])['m5'];report=p.validate_codex_artifact_receipts(stage,receipt_report,stage='M5',scope_id=prior['scope_id'],producer_required=True,subject_sha256=prior['subject_sha256']);assert report['valid']
assert len(m.PRIOR)==10 and len(control['packages'])==14 and all(x['m6']['status']=='not-started' for x in control['packages'])
checks.append({'case':'ten exact produced native selected receipts, no old-unit QA; fourteen M6 inactive','passed':True})
# Bounded current interfaces only, no old tree/mirror/alias is materialized.
with tempfile.TemporaryDirectory(prefix='independent-fixtures-',dir=A) as td:
 F=Path(td);fixed=q.FINAL_LOCAL_BINDINGS+q.FINAL_CANONICAL_BINDINGS+q.FINAL_NAMED_ROOT_INPUTS+q.FINAL_PROTECTED_UNCHANGED
 paths={x['path'] for x in fixed}|{f"translation/en/units/{r['source_unit_id']}.json" for r in q.FINAL_REVISION_RECIPES}
 for path in paths:
  dest=F/path;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes((R/path).read_bytes())
 assert len(q.final_current_successors(q.v.Inputs(F))['per_unit'])==10
 for path in sorted({x['path'] for x in fixed}):
  target=F/path;raw=target.read_bytes();target.unlink();reject('missing exact input '+path,lambda:q.final_current_successors(q.v.Inputs(F)));target.write_bytes(raw)
 for binding in q.FINAL_NOTES_PREFIXES:
  target=F/binding['path'];raw=target.read_bytes();n=binding['bytes']-1;changed=raw[:n]+(b'X' if raw[n:n+1]!=b'X' else b'Y')+raw[n+1:];target.write_bytes(changed)
  updates={name:[{**x,'sha256':q.digest(changed)} if x['path']==binding['path'] else x for x in getattr(q,name)] for name in ('FINAL_LOCAL_BINDINGS','FINAL_CANONICAL_BINDINGS','FINAL_NAMED_ROOT_INPUTS','FINAL_PROTECTED_UNCHANGED')}
  with patch.multiple(q,**updates):reject('signed prefix retained under refreshed full lock '+str(binding['bytes'])+' '+binding['path'],lambda:q.final_current_successors(q.v.Inputs(F)),'Previously signed note prefix changed')
  target.write_bytes(raw)
 # Refresh a proof file's external full lock solely to reach its malformed JSON parser.
 b=next(x for x in q.FINAL_LOCAL_BINDINGS if x['path'].endswith('.json'));target=F/b['path'];raw=target.read_bytes();target.write_bytes(b'{not-json')
 updates=[{**x,'sha256':q.digest(b'{not-json'),'bytes':9} if x['path']==b['path'] else x for x in q.FINAL_LOCAL_BINDINGS]
 with patch.object(q,'FINAL_LOCAL_BINDINGS',updates):reject('malformed proof fails parser after synthetic refreshed lock',lambda:q.final_current_successors(q.v.Inputs(F)))
 target.write_bytes(raw)
 # Native transaction, separately asserted oracle for all three outcomes.
 D=F/'atomic';D.mkdir();a,b,c=[D/x for x in ('a','b','c')];a.write_bytes(b'A');b.write_bytes(b'B');payloads={p.Path(a):b'next-A',p.Path(b):b'next-B',p.Path(c):b'next-C'}
 def failed_verify():assert a.read_bytes()==b'next-A';raise RuntimeError('audit verifier failure')
 reject('independent native post-verifier rollback',lambda:p._atomic_replace_file_set(payloads,verify=failed_verify));assert a.read_bytes()==b'A' and b.read_bytes()==b'B' and not c.exists()
 real=p.os.replace;calls=[0]
 def replace_fail_once(src,dst):
  calls[0]+=1
  if calls[0]==2:raise RuntimeError('audit second replace failure')
  return real(src,dst)
 with patch.object(p.os,'replace',side_effect=replace_fail_once):reject('independent native partial-replace rollback',lambda:p._atomic_replace_file_set(payloads))
 assert a.read_bytes()==b'A' and b.read_bytes()==b'B' and not c.exists()
 def success_verify():
  for path,body in payloads.items():assert path.read_bytes()==body
 p._atomic_replace_file_set(payloads,verify=success_verify);success_verify();assert sorted(x.name for x in D.iterdir())==['a','b','c'];checks.append({'case':'independent native commit and temporary cleanup','passed':True})
# Current exact dual edges remain with their base author and only 6/3 carriers.
inv=json.loads((C/'FINAL-inventory-unfrozen.json').read_text())
changes=[json.loads(x) for x in (R/'data/editorial/m5/local-20261031/v10-1556-1563/current-forms-01/corrections.jsonl').read_text().splitlines()]
for n,count in ((1556,6),(1557,3)):
 uid=f'SU-{n:06d}';row=next(x for x in inv['files'] if x['source_unit_id']==uid);doc=json.loads((R/row['path']).read_text());edges=doc['notes'].splitlines()[0].removeprefix('M5 producer rationale: ').split('; ');assert edges==row['expected_notes_paths'] and len(edges)==2
 selected=[x for x in changes if x['source_unit_id']==uid];assert len(selected)==count
 for x in selected:
  found=[s for s in doc['segments'] if s['source_paragraph_ids']==[x['source_paragraph_id']]];assert len(found)==1 and found[0]['en']==x['new_en']
 assert row['original_author_task_id']=='/root/resume_1315_1322_drafts'
checks.append({'case':'1556/1557 preserved dual-first-edges and six/three exact current carriers','passed':True})
for name,want in initial['snapshot'].items():assert identity(Path(name))==want
results={'passed':True,'independent_cases':len(checks),'checks':checks,'candidate_snapshot_unchanged':True,'not_run':['actual full target QA/prepare-manifest','actual installer main/default preflight','actual receipt assembly/registration','formal execution','literary acceptance','Git writes','M6/M7']}
(A/'independent-adversarial-results.json').write_text(json.dumps(results,indent=2)+'\n');print(json.dumps({k:v for k,v in results.items() if k!='checks'}))
