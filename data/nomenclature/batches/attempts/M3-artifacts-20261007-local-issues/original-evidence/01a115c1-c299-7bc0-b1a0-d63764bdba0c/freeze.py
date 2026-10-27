import json,hashlib
from pathlib import Path
from datetime import datetime,timezone

J=Path(__file__).resolve().parent
R=Path(r'.')
AY=R/'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-03'
W=R/'build/cli-construction/m3-three-natural-packages-producer-20261007-w/job-03'
assert J==R/'build/cli-construction/m3-three-local-and-artifacts-counters-20261007-br/job-04'
assert not (J/'handoff-locks.json').exists(),'Already frozen: do not rerun'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def rec(p): return {'path':p.relative_to(R).as_posix(),'sha256':sha(p),'bytes':p.stat().st_size}
first=json.loads((J/'stdout.jsonl').open(encoding='utf-8-sig').readline())
assert first=={'type':'thread.started','thread_id':'01a115c1-c299-7bc0-b1a0-d63764bdba0c'}
plock=AY/'handoff-locks.json'
assert sha(plock)=='27D8E4BC6373151667F887FEF7E374591346F46E5B741AD9905682FA975F9950'
p=json.loads(plock.read_text(encoding='utf-8-sig'))
inputs={}
for group in ['effective_output_order','inputs','outputs']:
    for r in p.get(group,[]):
        f=R/r['path']
        assert sha(f)==r['sha256'] and f.stat().st_size==r['bytes'],f
        inputs[r['path']]=rec(f)
for f in [plock,AY/'handoff.md',W/'artifact-naming.md',AY/'artifact-naming.md',W/'artifact-inputs.json',
          R/'AGENTS.md',R/'data/governance/schema.md',R/'docs/editorial/codex-governance.md',
          R/'data/nomenclature/schema.md',R/'docs/workflow/nomenclature-research.md',
          R/'build/manifests/source-units.jsonl',R/'build/manifests/paragraphs.jsonl']:
    inputs[f.relative_to(R).as_posix()]=rec(f)
# Only discard our own never-submitted drafting helpers and disposable output.
for name in ['complete-review.py','refine-review.py','index-build.log']:
    f=J/name
    assert f.resolve().parent==J.resolve()
    if f.exists(): f.unlink()
names=['handoff.md','review.md','literary-tradeoffs.md','forms-review.md','coverage.tsv','n2-review.md',
       'reading-progress.md','source-read-scope.json','source-rereads.jsonl','input-verification.json','qa-report.json',
       'review-tools.py','build-review-index.py','build-forms-review.py','final-qa.py','freeze.py',
       'tmp/pdfs/liu-pdf92.png','tmp/pdfs/liu-pdf93.png']
qa=json.loads((J/'qa-report.json').read_text(encoding='utf-8'))
assert qa['items']['rows']==316 and qa['forms']['rows']==85 and not qa['lock_failures']
result={
 'status':'frozen-complete-counter-review-not-accepted',
 'task_id':first['thread_id'],
 'identity_evidence':{'source':'this job stdout.jsonl first thread.started; host-maintained; no whole-file lock','observed_event':first},
 'producer_task_id':'01a1154b-0640-72b3-b212-bcfdd2a063ce',
 'prior_producer_task_id':'01a1146c-1b29-79a3-9173-53f6d0323b1d',
 'frozen_at':datetime.now(timezone.utc).isoformat(),
 'producer_handoff_lock':rec(plock),
 'effective_literary_order':[
  dict(rec(W/'artifact-naming.md'),consume='first ten batches 121 final choices plus valid N2; exclude superseded eleventh batch'),
  dict(rec(AY/'artifact-naming.md'),consume='batches 11–18, 195 choices, explicit later corrections, early-batch closure and final consistency section')],
 'scope':{'active_artifacts':316,'registered_forms':85,'natural_batches':18,'actual_uses':'complete P decisions on real short forms, competing surfaces, relations and voices reviewed with inherited and local evidence','c_source_reread_unique_paragraphs':320,'c_source_reread_log_records':327},
 'disposition':{'recommendation':'local-revisions-requested','required_revisions':['R1 NOM-001107 English choice/ambiguity rationale','R2 NOM-002309 source label and invented omission rationale'],'unresolved_interface':['U1 Original Spirit / primordial spirit root synchronization'],'reasoning':['review.md','literary-tradeoffs.md','forms-review.md','n2-review.md']},
 'read_scope':'reading-progress.md and source-read-scope.json; prior P reading attribution preserved; navigation is not a reading claim',
 'inputs':list(inputs.values()),
 'outputs':[rec(J/name) for name in names],
 'limits':['C only; no A or accepted','No future mechanical subject or receipt bytes signed','No source, root tables, other jobs or host-maintained files rewritten','No M4/TP5 or pilot/full translation','608 dan-boundary exclusions and wide/empty-regex navigation not claimed all read','PDF93 image generated only; PDF91–93 text and PDF92 image actually examined']
}
out=J/'handoff-locks.json'
out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
# Read-only completion check; no artifact is changed after manifest creation.
for r in result['outputs']:
    f=R/r['path'];assert sha(f)==r['sha256'] and f.stat().st_size==r['bytes']
print(json.dumps({'status':result['status'],'task_id':result['task_id'],'handoff_lock_sha256':sha(out),'input_records':len(result['inputs']),'output_records':len(result['outputs']),'all_output_hashes_match':True},ensure_ascii=False,indent=2))
