import sys,json,hashlib,importlib.util,subprocess
from pathlib import Path
R=Path.cwd();sys.path.insert(0,str(R));from scripts import novel_pipeline as p
W=R/'data/editorial/m6/technical-20261106/project-native-writer-candidate-20261114/v2/accept_project.py';spec=importlib.util.spec_from_file_location('writer_review',W);w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w)
D=R/'data/editorial/m6/project-20261114/reception';raw=(D/'actual-request.json').read_bytes();assert len(raw)==2046 and w.sha(raw)=='E4D52D553A0E69D7E1A67B1DFE2B8CE1F30A3095746CB4D112900A60E00E65CC';r=w.document(raw);w.check_request(r)
assert subprocess.check_output(['git','rev-parse','HEAD']).decode().strip()==r['expected_head'];assert not subprocess.check_output(['git','status','--porcelain','--untracked-files=no'])
for ref in [r[x] for x in ('reuse_input','receipt_candidate','approval_candidate','producer_manifest','snapshot','archive')]+r['before']:
 b=(R/ref['path']).read_bytes();assert len(b)==ref['bytes'] and w.sha(b)==ref['sha256']
frozen=w.document((R/'data/editorial/m6/project-20261114/actual-freeze-input.json').read_bytes());sel=w.document((R/r['reuse_input']['path']).read_bytes());assert sel['expected_head']==r['expected_head'];assert {k:v for k,v in sel.items() if k!='expected_head'}=={k:v for k,v in frozen.items() if k!='expected_head'}
a=w.document((R/r['approval_candidate']['path']).read_bytes());projection=w.document((R/'data/editorial/m6/project-20261114/approval-subject-projection.json').read_bytes());assert p.governed_subject_sha256(a)==p.governed_subject_sha256(projection)==r['subject_sha256']
roles=json.loads((D/'actual-role-identity-check.json').read_bytes());members=0
for role in roles:
 b=(R/role['root']).read_bytes();assert w.sha(b)==role['root_sha256'];root=w.document(b)
 for ref in root['files']:
  b=(R/ref['path']).read_bytes();assert len(b)==ref['bytes'] and w.sha(b)==ref['sha256'];members+=1
 b=(R/role['output_path']).read_bytes();assert len(b)==role['bytes'] and w.sha(b)==role['output_sha256']
combined,rows,registry_before=p._prepare_task_receipt_merge(R/r['receipt_candidate']['path'],registry_path=p.TASK_RECEIPTS_PATH);w.check_rows(rows,a,r['producer_manifest']['sha256']);assert registry_before==next(x['sha256'] for x in r['before'] if x['path']==w.REGISTRY)
tmp=p._temporary_receipt_registry(combined,prefix='independent-project-preflight-')
try:
 report=p._validate_document_receipts(rows,tmp);assert report['valid'],report['errors']
 chain=p.validate_codex_artifact_receipts(a,report,stage='M6',scope_id='PROJECT',producer_required=True,review_required=True,acceptance_required=True,subject_sha256=r['subject_sha256']);assert not chain['errors'] and chain['receipt_chain_accepted'],chain
finally:tmp.unlink(missing_ok=True)
assert not (R/r['status_evidence_path']).exists();assert subprocess.check_output(['git','rev-parse','HEAD']).decode().strip()==r['expected_head'];assert not subprocess.check_output(['git','status','--porcelain','--untracked-files=no'])
result={'status':'PASS real request and native selected chain only; official acceptance not performed','head':r['expected_head'],'request_sha256':w.sha(raw),'subject_sha256':r['subject_sha256'],'root_members_verified':members,'receipt_ids':[x['receipt_id'] for x in rows],'native_selected_valid':report['valid'],'native_chain_accepted':chain['receipt_chain_accepted'],'actual_status_calls':0,'capture_calls':0,'QA_calls':0,'formal_writes':0}
(D/'independent-preflight/RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
