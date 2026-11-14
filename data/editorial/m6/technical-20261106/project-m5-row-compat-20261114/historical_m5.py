"""Bounded original M5 acceptance inheritance candidate. Never replay source/ZIP.

Requires existing Snapshot, pipeline and guarded current selected receipt reader.
Not activated. Its fixed accepted commit is the actual historical domain boundary,
not a newly authored accepted report. No caller-supplied machine PASS is accepted.
"""
import ast
import csv
import io
import json
from datetime import datetime, timezone
try:
    from .reuse_kernel import need
except ImportError:
    from reuse_kernel import need
ACCEPTED='676cd0d2361d45efea7d6967ba5e46fd247fc569'
APPROVAL='data/editorial/full-draft-approval.json'
SNAPSHOT='data/editorial/m5-full-draft-snapshot.json'
ARCHIVE='data/editorial/history/M5-full-draft.zip'
DELIVERY='data/editorial/delivery-gate.json'
DEFINITION='data/editorial/milestones.json'
M5_IDS=('RCP-20261104-4203','RCP-20261104-4204','RCP-20261104-4205')
FACTS={'translation_qa_valid','translation_issue_ledger_valid','all_source_units_have_complete_drafts',
       'all_m5_work_packages_produced','metadata_draft_complete'}
CLOSURE=('project.json','data/source/baseline.json','data/editorial/patches.json',
 'data/editorial/issues.tsv','data/editorial/issue-scopes.tsv','data/editorial/typo-candidates.tsv',
 'data/alignment/zh-review.tsv','data/editorial/translation-volume-plan.tsv',DEFINITION,
 'data/editorial/gate.json','data/editorial/pilot-approval.json','data/editorial/style-freeze.json',
 'data/editorial/m2-chinese-nomenclature-snapshot.json','data/editorial/m3-english-naming-snapshot.json',
 'data/editorial/m5/local-20261028/metadata/input-manifest.json',APPROVAL,SNAPSHOT,ARCHIVE) + tuple(
 'data/editorial/m5/project-20261104/'+name for name in ('producer-input-manifest.json',
 'producer-dossier.md','counter-input-manifest.json','counter-review.md','adjudicator-input-manifest.json','adjudication.md'))

def _same_functions(old_raw,new_raw):
    a,b=ast.parse(old_raw),ast.parse(new_raw)
    for name in ('_milestone_row','_stage_machine_facts'):
        aa=next(n for n in a.body if isinstance(n,ast.FunctionDef) and n.name==name)
        bb=next(n for n in b.body if isinstance(n,ast.FunctionDef) and n.name==name)
        need(ast.dump(aa)==ast.dump(bb),'original M5 row/fact algorithm changed')

def _same_original_receipt(original, reported, producer_subject):
    """Compare all original columns, then exactly the validator's typed additions.

    Only the authenticated original three M5 PROJECT rows are eligible. Unknown
    additions are rejected, not ignored as arbitrary private/underscore keys.
    """
    columns = {'receipt_id', 'task_id', 'role', 'stage', 'scope_id',
        'input_sha256', 'output_path', 'output_sha256', 'review_of_receipt_id',
        'context_policy', 'status', 'created_at', 'notes'}
    need(isinstance(original, dict) and isinstance(reported, dict)
         and set(original) == columns, 'original M5 registry schema changed')
    roles = dict(zip(M5_IDS, ('producer', 'counter-reviewer', 'adjudicator')))
    rid = original['receipt_id']
    need(rid in roles and original['role'] == roles[rid]
         and original['stage'] == 'M5' and original['scope_id'] == 'PROJECT',
         'not an original M5 PROJECT receipt')
    extras = {'_created_at_datetime'}
    if rid == M5_IDS[0]:
        extras.add('_subject_sha256')
    need(set(reported) == columns | extras,
         'original M5 validator representation changed')
    need(all(type(reported[key]) is str and reported[key] == original[key]
             for key in columns), 'original M5 registry row or identity changed')
    expected_time = datetime.strptime(original['created_at'], '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=timezone.utc)
    actual_time = reported['_created_at_datetime']
    need(type(actual_time) is datetime and actual_time.tzinfo is timezone.utc
         and actual_time == expected_time, 'original M5 derived timestamp changed')
    if rid == M5_IDS[0]:
        need(type(producer_subject) is str and len(producer_subject) == 64
             and all(c in '0123456789ABCDEF' for c in producer_subject)
             and reported['_subject_sha256'] == producer_subject,
             'original M5 derived producer subject changed')

def prepare(p,accepted,current,guard,bounded_helpers):
    """Prepare inherited M5 row through exact originals and actual current chain.

    This function is not run by toy tests or during development. It requires the
    caller's independently pinned pipeline/guard and authenticated Snapshot API.
    It does not produce M6 machine facts or authorize a final writer.
    """
    need(accepted.commit==ACCEPTED,'wrong historical accepted boundary')
    config=accepted.doc('project.json')
    for path in (*CLOSURE,config['source_path'],config['cleaning_log_path']):
        need(current.ref(path)==accepted.ref(path),'inherited source/control original drift: '+path)
    _same_functions(accepted.read('scripts/novel_pipeline.py'),current.read('scripts/novel_pipeline.py'))
    old_delivery=accepted.doc(DELIVERY)
    need(old_delivery['editorial_decisions']['full_draft_accepted'] is True,'original M5 decision absent')
    oldlocks=old_delivery['artifact_locks']['full_draft_accepted']
    need(len(oldlocks)==3 and {r['path'] for r in oldlocks}=={APPROVAL,SNAPSHOT,ARCHIVE},'original three-lock set')
    # Small controls are read from guarded worktree because existing selected
    # receipt validation uses it. Source/large ZIP themselves stay immutable Git.
    controls={}
    for path in (APPROVAL,SNAPSHOT,DEFINITION):
        raw=guard.add(path)
        need(raw==current.read(path),'selected worktree control differs from pinned current Git')
        controls[path]=json.loads(raw)
    delivery=json.loads(guard.add(DELIVERY))
    need(delivery['editorial_decisions']['full_draft_accepted'] is True and
         delivery['artifact_locks']['full_draft_accepted']==oldlocks,'current inherited M5 decision/locks drift')
    approval,snapshot=controls[APPROVAL],controls[SNAPSHOT]
    for lock in oldlocks:
        if lock['path'] != ARCHIVE:
            need(p.sha256_bytes(current.read(lock['path']))==lock['sha256'],'original small artifact lock mismatch')
    need(next(x['sha256'] for x in oldlocks if x['path']==ARCHIVE)==snapshot['archive_sha256'],
         'archive lock disagrees with authenticated snapshot')
    need(snapshot['status']=='frozen' and snapshot['milestone_id']=='M5'
         and snapshot['quality_profile']=='full-draft-v1' and snapshot['file_count']==2083,
         'original M5 snapshot scope')
    facts=snapshot['machine_facts']
    need(set(facts)==FACTS and all(x is True for x in facts.values()),'historical full-draft facts incomplete')
    need(tuple(approval[x] for x in ('producer_receipt_id','review_receipt_id','adjudication_receipt_id'))==M5_IDS,
         'actual original PROJECT chain required')
    need(approval['source_critical_sha256']==snapshot['source_critical_sha256'] and
         approval['translation_snapshot_sha256']==snapshot['translation_snapshot_sha256'],'original approval binding')
    # This uses the existing selected-output validator and actual original role
    # hashes. No all-history semantic replay. Guard watches its precise inputs.
    receipt_report=bounded_helpers._watch_receipts(p,guard,approval)
    original_registry=accepted.read('data/governance/task-receipts.tsv').decode('utf-8')
    original_rows={row['receipt_id']:row for row in csv.DictReader(io.StringIO(original_registry),delimiter='\t') if row['receipt_id'] in M5_IDS}
    k=tuple(M5_IDS)
    need(set(original_rows)==set(k),'original actual M5 three registry rows missing')
    original_producer = original_rows[M5_IDS[0]]
    producer_subject = p._pipeline_governance._parse_dossier_subject_sha256(
        accepted.read(original_producer['output_path']).decode('utf-8'), suffix='.md',
        expected_producer_task_id=original_producer['task_id'])
    for rid in k:
        _same_original_receipt(original_rows[rid], receipt_report['by_id'][rid], producer_subject)
    report=p.validate_delivery_approval(p.FULL_DRAFT_APPROVAL_PATH,entry_authorized=True,
        machine_evidence_complete=all(facts.values()),critical_sha256=snapshot['source_critical_sha256'],
        translation_snapshot=snapshot['translation_snapshot_sha256'],historical_acceptance=True)
    need(report['complete'] is True,'actual M5 PROJECT approval/chain no longer valid')
    definitions={x['milestone_id']:x for x in controls[DEFINITION]['milestones']}
    row=p._milestone_row(definitions['M5'],machine_checks={**facts,
        'full_draft_snapshot_valid':True,'full_draft_approval_valid':report['complete']},
        progress={'current':2079,'total':2079,'unit':'complete source-unit drafts'},
        dependency_rows={'M4':{'state':'accepted'}},decisions=delivery['editorial_decisions'],
        artifact_locks={'verified':{'full_draft_accepted':True},'states':{'full_draft_accepted':'verified'}},has_work=True)
    # True values above denote inherited checks of this exact accepted original,
    # not a caller flag or today's re-execution of historical source/target QA.
    guard.verify();current.unchanged_head()
    return {'row':row,'critical':snapshot['source_critical_sha256'],
            'inheritance':'actual-accepted-M5-immutable-originals','accepted_commit':ACCEPTED,
            'historical_semantic_replay_calls':0,'new_literary_approval':False}
