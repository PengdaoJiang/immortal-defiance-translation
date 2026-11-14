import sys,json,hashlib
from pathlib import Path
sys.dont_write_bytecode=True
repo=Path('.')
sys.path.insert(0,str(repo))
from scripts import novel_pipeline as p
out=Path('[historical staging path omitted]')
formal='data/editorial/m5/project-20261104/'
snap_rel='data/editorial/m5-full-draft-snapshot.json'; snap=json.loads((repo/snap_rel).read_bytes())
assert snap['status']=='frozen' and snap['file_count']==len(snap['files'])==2083
assert p._target_tree_digest(snap['files'])==snap['translation_snapshot_sha256']
notes=(
'Complete M5 English draft: 2079 source units, 120697 source paragraphs and 23 metadata items, '
'with all 13 volume packages and TR-META produced. The governed object is the exact frozen '
'target tree in data/editorial/m5-full-draft-snapshot.json. Approval of this object requires '
'distinct actual PROJECT production, counter-review and adjudication plus the applicable native '
'validation, and means full-draft acceptance only. Unchanged original production and valid local '
'successors are inherited with their actual authors, scope and conditions; this is not a fresh '
'whole-book bilingual review. SU2073 P0029/P0034 and SU2074 P0001 retain unresolved Chinese '
'wording. Their locally received English and complete reader-visible source notes are inseparable; '
'no conjectural source repair or uninstalled global M1 successor is adopted. All other mandatory '
'joint notes remain part of the draft; reader-edition rendering is not certified. The snapshot '
'records bounded current M4 inheritance, not a new M0-M4 acceptance or recovery of a current-source '
'historical build report. No M6/M7 completion, publication or claim that all draft units are '
'independently approved is conferred.'
)
# The immutable governed payload is distinct from changeable registration fields.
candidate={'schema_version':1,'status':'in-review','source_critical_sha256':snap['source_critical_sha256'],'translation_snapshot_sha256':snap['translation_snapshot_sha256'],'producer_receipt_id':None,'review_receipt_id':None,'adjudication_receipt_id':None,'dossier_path':formal+'producer-dossier.md','updated_at':None,'notes':notes}
subject=p.governed_subject_sha256(candidate)
(out/'full-draft-approval.candidate.json').write_text(json.dumps(candidate,ensure_ascii=False,indent=2)+'\n')
old=json.loads((out/'direct-inputs-unfrozen.json').read_text())
manifest={k:v for k,v in old.items() if k not in ['purpose','observed_head','pending_stage_inputs']}
manifest['purpose']='Actual M5 PROJECT producer direct-input manifest; complete effective literary inputs read as individually specified, unchanged original chapter production inherited.'
manifest['observed_head']='11102c1b358fbf94221615c00c547f7578313991'
manifest['formal_target']=formal+'producer-input-manifest.json'
manifest['producer_output_target']=formal+'producer-dossier.md'
manifest['governed_control_target']='data/editorial/full-draft-approval.json'
manifest['governed_payload']=p.governed_subject_payload(candidate)
manifest['project_subject_sha256']=subject
note=json.loads(snap['notes'])
manifest['frozen_stage']={
'path':snap_rel,'sha256':p.sha256_bytes((repo/snap_rel).read_bytes()),'bytes':(repo/snap_rel).stat().st_size,
'source_critical_sha256':snap['source_critical_sha256'],'translation_snapshot_sha256':snap['translation_snapshot_sha256'],
'archive_path':snap['archive_path'],'archive_sha256':snap['archive_sha256'],'archive_bytes':(repo/snap['archive_path']).stat().st_size,'file_count':snap['file_count'],
'machine_facts':snap['machine_facts'],'captured_at':snap['captured_at'],
'upstream_acceptance_digest':snap['upstream_acceptance_digest'],'bounded_inheritance_contract':note['contract'],
'upstream_digest_role':note['m4_original_row']['role'],'bounded_inheritance_limitations':note['limitations'],
'consumption':'Read the actual snapshot identity, schema/scope, source and target bindings, machine facts, bounded-current-inheritance explanation and selected watched-input identities. Native tree-digest calculation agrees. Archive SHA, byte length and 2083 member paths agree. Inherited native freeze validation is not a new literary review, a full M0-M4 rerun or a second 2083-file content audit.'}
manifest['new_technical_reading']=[{'path':'scripts/novel_pipeline.py','sha256':p.sha256_bytes((repo/'scripts/novel_pipeline.py').read_bytes()),'read_scope':'governed_subject_payload/governed_subject_sha256, target-tree digest, delivery-approval validation and M5 freeze dispatch/validation sections only.'},{'path':'scripts/m5_bounded_freeze.py','sha256':p.sha256_bytes((repo/'scripts/m5_bounded_freeze.py').read_bytes()),'read_scope':'Module boundary and constants, current M4 chain/input verification, genuine historical M4 row compatibility checks and actual M5 machine-fact preparation tail. Not a whole-module independent software audit.'}]
manifest['new_content']='No new chapter translation. Original full-book synthesis and responsibility/condition dispositions in the selected producer dossier; three previously read source-note interfaces only, no new whole-book bilingual reread.'
manifest['limits'] += ['The complete frozen snapshot remains the native 2083-file inventory; no copy of its files or watched-files list is made here.','Approval control registration fields may be populated under the native governed-subject exclusions; the exact governed payload and notes above may not change without returning to the actual literary chain.']
mp=out/'producer-input-manifest.json'; mp.write_text(json.dumps(manifest,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n')
print(json.dumps({'subject_sha256':subject,'input_sha256':p.sha256_bytes(mp.read_bytes()),'input_bytes':mp.stat().st_size,'approval_candidate_raw_sha256':p.sha256_bytes((out/'full-draft-approval.candidate.json').read_bytes()),'notes':notes},ensure_ascii=False,indent=2))
