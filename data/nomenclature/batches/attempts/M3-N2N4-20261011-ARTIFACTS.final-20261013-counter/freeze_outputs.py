"""Freeze this job's outputs once; never touch host-owned files."""
import json, pathlib, hashlib
J=pathlib.Path(__file__).resolve().parent
R=pathlib.Path('.')
target=J/'output-locks.json'
assert not target.exists(),'Already frozen: no rewrite permitted'
def h(p):
    b=p.read_bytes();return hashlib.sha256(b).hexdigest().upper(),len(b)
q=json.loads((J/'qa.json').read_text(encoding='utf-8'))
assert q['status']=='pass'
for row in json.loads((J/'input-locks.json').read_text(encoding='utf-8'))['files']:
    assert h(R/row['path'])==(row['sha256'],row['bytes']),row['path']
names=['counter-review.json','review.md','item-opinions.tsv','findings.json','reading-boundary.md','identity.json','input-locks.json','input-audit.json','qa.json','specific-chinese-windows.json','external-recheck.md','reading-checkpoint.md','assemble_review.py','audit_inputs.py','read_support.py','freeze_outputs.py','item-opinions-draft.tsv']
names += [p.name for p in sorted(J.glob('opinions-*.tsv'))]
files=[]
for n in names:
    sha,size=h(J/n); files.append({'path':n,'sha256':sha,'bytes':size})
out={'task_id':q['task_id'],'status':'frozen-counter-review-only-not-adjudication-or-acceptance','batch_id':'M3-N2N4-20261011-ARTIFACTS','producer_output_sha256':q['producer_sha256'],'subject_sha256':q['subject_sha256'],'path_base':'this job directory','files':files,'primary_standard_artifact':'counter-review.json','recommendations':q['recommendation_counts'],'limits':'Only E17D exact P. Accepted is a C recommendation. No receipt rows, formal table writes, future-byte approval, or M3 acceptance. Process drafts/scripts are frozen for traceability, not parallel review versions.'}
target.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
for x in files: assert h(J/x['path'])==(x['sha256'],x['bytes'])
print(json.dumps({'output_lock_sha256':h(target)[0],'files':len(files),'counter_review_sha256':h(J/'counter-review.json')[0],'recommendations':q['recommendation_counts']},ensure_ascii=False))
