"""Reproduce a signed old generated ledger; accept only its exact original SHA."""
from pathlib import Path
import csv,io,json,sys,subprocess,hashlib
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE/'candidate'))
from scripts import novel_pipeline as p
from scripts import editorial_delta as editorial
from historical_source_inputs import load_exact_source_history
root=Path(sys.argv[1]).resolve(strict=True);p.ROOT=p.Path(root);p.CONFIG_PATH=p.ROOT/'project.json'
project=json.loads((root/'data/nomenclature/discovery/attempts/m2-eight-source-successor-20261023/PROJECT-input-manifest.json').read_bytes())
prior=project['accepted_successor']['source_predecessor']
raw=subprocess.check_output(['git','--no-replace-objects','-C',str(root),'show','5b65c8b33dd3abee21ef546be266d420b0ac7553:data/governance/task-receipts.tsv'])
assert p.sha256_bytes(raw)==prior['registry']['sha256'],(p.sha256_bytes(raw),prior['registry'])
registry=list(csv.DictReader(io.StringIO(raw.decode()),delimiter='\t'));byid={r['receipt_id']:r for r in registry}
view,refs=load_exact_source_history(root,editorial);witness=json.loads(view.read_bytes(refs[0]['path']))
config=p.load_config();_,_,lines,_=p.read_and_validate_baseline(config)
oldpatch=json.loads(view.read_bytes(witness['before_ledgers']['data/editorial/patches.json']['path']))
oldissues=view.read_bytes(witness['before_ledgers']['data/editorial/issues.tsv']['path'])
records,_=p._apply_patch_document(lines,config,oldpatch,oldissues)
critical=('\r\n'.join(r.text for r in records)+'\r\n').encode();assert p.sha256_bytes(critical)==witness['before_critical_sha256']
corpus=p.segment_corpus(records,lines,config)
currentrows={r['scope_id']:r for r in csv.DictReader(io.StringIO((root/'data/alignment/zh-review.tsv').read_text()),delimiter='\t')}
scopes={r['scope_id']:r for r in p.chinese_alignment_scopes(corpus)}
selected=set();projected=[];fallbacks=[]
for batch in p.chinese_alignment_batches(corpus):
    ars=[r for r in registry if r['stage']=='M1' and r['role']=='adjudicator' and r['scope_id']==batch['batch_id'] and r['status']=='accepted'];assert len(ars)==1
    ar=ars[0];cr=byid[ar['review_of_receipt_id']];pr=byid[cr['review_of_receipt_id']];ids=[pr['receipt_id'],cr['receipt_id'],ar['receipt_id']];selected.update(ids)
    docraw=(root/pr['output_path']).read_bytes();assert p.sha256_bytes(docraw)==pr['output_sha256'];doc=json.loads(docraw)
    prec={r['scope_id']:r for r in doc['scope_records']};assert set(prec)==set(batch['scope_ids'])
    for sid in batch['scope_ids']:
        r=prec[sid]
        candidate={**scopes[sid],'review_status':r['review_status'],'producer_receipt_id':ids[0],'review_receipt_id':ids[1],'adjudication_receipt_id':ids[2],'dossier_path':pr['output_path'],'updated_at':ar['created_at'],'issue_ids':';'.join(r['issue_ids']),'notes':r.get('notes','')}
        digest=p.governed_subject_sha256(candidate,exclude_status=False)
        if digest!=r['scope_subject_sha256']:
            candidate['notes']=currentrows[sid]['notes'];fallbacks.append(sid)
            assert p.governed_subject_sha256(candidate,exclude_status=False)==r['scope_subject_sha256'],(sid,'no exact P-bound note',digest,r['scope_subject_sha256'])
        projected.append(candidate)
def reader(logical):return raw if logical=='data/governance/task-receipts.tsv' else (root/logical).read_bytes()
report=p._pipeline_governance.validate_selected_task_receipts(selected,workspace_root=p.ROOT,byte_reader=reader)
assert report['valid'],report['errors']
out=('\t'.join(p.CHINESE_REVIEW_HEADER)+'\n'+''.join('\t'.join(r[k] for k in p.CHINESE_REVIEW_HEADER)+'\n' for r in projected)).encode()
sha=p.sha256_bytes(out);expected=prior['alignment']['sha256'];print(json.dumps(dict(reproduced_sha256=sha,expected_sha256=expected,exact_match=sha==expected,scopes=len(projected),actual_receipts=len(selected),subject_bound_prior_note_fallbacks=fallbacks),indent=2),flush=True)
assert sha==expected,'NOT an accepted reproduction: exact original byte lock did not match'
(HERE/'reproduced-zh-review-7A9D2398CF22.tsv').write_bytes(out)
view.verify()
