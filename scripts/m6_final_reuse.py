"""Candidate bounded final preparation and both existing M6 entry handlers.

Not activated; requires externally selected exact evidence manifest. No source
rebuild, whole-target structural QA, native route, or automatic heavy fallback.
Historical provenance admission remains subject to independent code review.
"""
import ast
import csv
import hashlib
import io
import json
import pathlib
import sys
from datetime import datetime,timezone
from types import SimpleNamespace
try:
    from . import reuse_kernel as k, capture_archive as ca, status_relations as sr, historical_m5 as hm
except ImportError:
    import reuse_kernel as k, capture_archive as ca, status_relations as sr, historical_m5 as hm

INDEX='9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca'
METASOURCE='data/editorial/m5/local-20261028/metadata/input-manifest.json'
METASHA='f066d51b08b8f746810217b14f5cfcfa835c372dc7a317de5137a4ce81e973fa'
# Exact historical originals proposed for independent semantic admission.
# Not replaceable by arbitrary files carrying the same purpose labels. Activation
# still requires the independent reviewer to accept these actual original bytes.
HISTORICAL_PROVENANCE = [
 {'commit':'97244e3d99d437423352413deb18a2582c9994db',
  'path':'docs/workflow/continuation-20260919.md','bytes':301712,
  'sha256':'affd4305b8afa760b4b57707770ba99daa25c789473d40d89a986555faa57863',
  'purpose':'actual-accepted-boundary'},
 {'commit':'97244e3d99d437423352413deb18a2582c9994db',
  'path':'data/editorial/m6/technical-20261106/disaster-runtime-assets-20261111/DRIVE_RECOVERY_VERIFIED.json',
  'bytes':3254,'sha256':'e0f2fffc0e5c8088e2af154f4b1c5406f0e3238237a99d08e86dc81eed627141',
  'purpose':'authenticated-recovery'}]

def require_provenance_selection(proofs):
    k.need(proofs == HISTORICAL_PROVENANCE, 'historical admission requires exact independently reviewed originals')

STATUS='data/alignment/status.tsv'
PACKAGES='data/editorial/translation-work-packages.json'
REGISTRY='data/governance/task-receipts.tsv'

def canonical(d):return json.dumps(d,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
def original_function(tree,name):return next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name==name)
def constant(tree,name):
    return ast.literal_eval(next(n.value for n in tree.body if isinstance(n,ast.Assign)
        and any(isinstance(t,ast.Name) and t.id==name for t in n.targets)))

def validator_applicable(old_raw,current_raw):
    old,new=ast.parse(old_raw),ast.parse(current_raw)
    a,b=original_function(old,'validate_translation_units'),original_function(new,'validate_translation_units')
    k.need(ast.dump(original_function(old,'load_json'))==ast.dump(original_function(new,'load_json')),'unproved QA JSON loader change')
    names=('TRANSLATION_TOP_LEVEL_KEYS','TRANSLATION_REQUIRED_KEYS','TRANSLATION_STATUSES',
           'TRANSLATION_SEGMENT_KEYS','TRANSLATION_SEGMENT_REQUIRED_KEYS')
    diff=[]
    for name in names:
        if constant(old,name)!=constant(new,name):diff.append(name)
    if ast.dump(a)==ast.dump(b) and not diff:return
    # Only the independently reviewed empty-applicability presentation addition.
    k.need(diff==['TRANSLATION_SEGMENT_KEYS'] and 'presentation' not in constant(old,diff[0])
       and constant(new,diff[0])==constant(old,diff[0])|{'presentation'},'unproved QA constants change')
    class RemovePresentation(ast.NodeTransformer):
        def visit_If(self,node):
            if ast.unparse(node.test)=="'presentation' in segment":return None
            return self.generic_visit(node)
    b=RemovePresentation().visit(b)
    k.need(ast.dump(a)==ast.dump(b),'unproved QA predicate change')

def _plan(raw):
    reader=csv.DictReader(io.StringIO(raw.decode(),newline=''),delimiter='\t');rows=[];ids=[]
    for row in reader:
        for name in ('expected_units','expected_paragraphs','zh_characters_reference','delivery_order'):row[name]=int(row[name])
        first,last=int(row['first_source_unit'][3:]),int(row['last_source_unit'][3:])
        row['source_unit_ids']=[f'SU-{n:06d}' for n in range(first,last+1)]
        k.need(len(row['source_unit_ids'])==row['expected_units'] and row['volume_id']==f'V{len(rows)+1:02d}'
            and row['checkpoint_id']=='TR-'+row['volume_id'],'inherited plan scope')
        rows.append(row);ids.extend(row['source_unit_ids'])
    k.need(len(rows)==13 and ids==[f'SU-{n:06d}' for n in range(1,2080)],'complete inherited ordered plan')
    return {'valid':True,'rows':rows,'errors':[]},tuple(ids)

def prepare(p,args):
    path=getattr(args,'m6_reuse_input',None);pin=getattr(args,'m6_reuse_input_sha256',None)
    k.need(path is not None and pin is not None,'explicit exact M6 reuse input required; no heavy fallback')
    raw=pathlib.Path(path).read_bytes();selection=k.exact(raw,pin.lower())
    k.need(set(selection)=={'format','expected_head','source_index','whole_receptions','historical_acceptance_evidence','formal_writer_task_id'}
        and selection['format']=='m6-final-reuse-input/v1','exact final input schema')
    k.need(selection['formal_writer_task_id']=='/root/resume_translation_work','selected sole formal writer contract')
    # Existing optimized Snapshot authenticates Git originals, not filesystem aliases.
    optimized=pathlib.Path(p.ROOT)/'scripts/optimized_translation'
    sys.path.insert(0,str(optimized))
    try:
        from mainline_bridge import Snapshot
        import scoped_source
    finally:sys.path.pop(0)
    try:
        from scripts import m5_bounded_freeze as bounded
    except ImportError:import m5_bounded_freeze as bounded
    index=selection['source_index'];index_raw=pathlib.Path(index['path']).read_bytes()
    k.need(set(index)=={'path','sha256'} and index['sha256']==INDEX and len(index_raw)==539241
        and k.digest(index_raw)==INDEX,'actual admitted index identity')
    current=Snapshot(p.ROOT,selection['expected_head'],index['path'],INDEX)
    accepted=Snapshot(p.ROOT,hm.ACCEPTED)
    scoped_source.check_basis(current)
    # Require separately selected historical original/recovery evidence; no
    # newly authored boolean or a bare accepted-commit string counts as this set.
    proofs=selection['historical_acceptance_evidence']
    require_provenance_selection(proofs)
    for proof in proofs:
        k.need(set(proof)=={'commit','path','bytes','sha256','purpose'} and proof['purpose'] in
            {'actual-accepted-boundary','authenticated-recovery'},'historical provenance selector')
        view=Snapshot(p.ROOT,proof['commit']);view.verify(proof)
    k.need({r['purpose'] for r in proofs}=={'actual-accepted-boundary','authenticated-recovery'},'both provenance roles required')
    # An independent review of these exact originals must authorize the
    # historical admission; selector validation alone is not semantic approval.
    guard=bounded.ReadGuard(p);guard.record_units();guard.head=current.commit
    for module in (p,k,ca,sr,hm,sys.modules[__name__],bounded,p._pipeline_governance,
                   sys.modules[Snapshot.__module__],scoped_source,p._project_paths):
        code_path=pathlib.Path(module.__file__).resolve()
        relative=code_path.relative_to(pathlib.Path(p.ROOT).resolve()).as_posix()
        k.need(guard.add(relative)==current.read(relative),'running helper file differs from selected Git: '+relative)
    upstream=hm.prepare(p,accepted,current,guard,bounded)
    plan_raw=guard.add('data/editorial/translation-volume-plan.tsv')
    k.need(plan_raw==current.read('data/editorial/translation-volume-plan.tsv'),'worktree plan differs from selected Git')
    plan,ids=_plan(plan_raw)
    k.need(current.read('data/editorial/translation-volume-plan.tsv')==accepted.read('data/editorial/translation-volume-plan.tsv'),
        'inherited plan bytes changed')
    k.need(guard.unit_names==tuple(sorted(u+'.json' for u in ids)),'current target directory extra/missing files')
    unitpaths={f'translation/en/units/{u}.json' for u in ids}
    captured,entries,tree=ca.capture(ids,{name:guard.add(name) for name in sorted(unitpaths|set(ca.CONTROLS))})
    docs={u:k.document(captured[f'translation/en/units/{u}.json']) for u in ids}
    metadata=k.document(captured['translation/en/metadata.json'])
    current_code=current.read('scripts/novel_pipeline.py')
    k.need(pathlib.Path(p.__file__).read_bytes()==current_code,'running pipeline file differs from selected Git code')
    selected=[];amendments={};certified={};stages={}
    rows=selection['whole_receptions']
    k.need(type(rows) is list and len(rows)==13,'actual 13 whole selections required')
    def receive(row):
        k.need(set(row)=={'manifest','manifest_sha256','qa','qa_sha256','status_commit','successor'},'whole selector schema')
        mraw=guard.add(row['manifest']);qraw=guard.add(row['qa'])
        m,q=k.exact(mraw,row['manifest_sha256']),k.exact(qraw,row['qa_sha256'])
        k.need(current.read(row['manifest'])==mraw and current.read(row['qa'])==qraw,'current evidence not immutable selected Git')
        old_code=current.git('show',m['pipeline_code']['scripts_tree']+':novel_pipeline.py')
        validator_applicable(old_code,current_code)
        if 'presentation' in constant(ast.parse(old_code),'TRANSLATION_SEGMENT_KEYS'):
            previous=current.git('show',m['pipeline_code']['scripts_tree']+':translation_presentation.py')
            k.need(previous==current.read('scripts/translation_presentation.py'),'presentation validator dependency changed')
        pins=k.SelectedPins(m['scope']['scope_id'],row['manifest_sha256'],row['qa_sha256'],INDEX,
            canonical(m['pipeline_code']),tuple(m['scope']['source_unit_ids']),m['subject_sha256'],tuple(m['receipt_ids']))
        old_status=Snapshot(p.ROOT,row['status_commit']).read(STATUS)
        status_rows=sr.admitted_selected_rows(m,old_status,pins.source_ids)
        k.need(not (set(certified)&set(status_rows)),'overlapping status proof')
        certified.update(status_rows);stages[pins.scope_id]=m['final_stage']
        selected.append((pins,mraw,qraw))
        if row['successor'] is not None:
            successor=row['successor'];k.need(set(successor)=={'manifest','manifest_sha256','qa','qa_sha256'},'narrow selector schema')
            a_raw=guard.add(successor['manifest']);aq_raw=guard.add(successor['qa'])
            a=k.exact(a_raw,successor['manifest_sha256']);k.exact(aq_raw,successor['qa_sha256'])
            k.need(current.read(successor['manifest'])==a_raw and current.read(successor['qa'])==aq_raw,'successor immutable originals')
            successor_code=current.git('show',a['pipeline_code']['scripts_tree']+':novel_pipeline.py')
            validator_applicable(successor_code,current_code)
            if 'presentation' in constant(ast.parse(successor_code),'TRANSLATION_SEGMENT_KEYS'):
                k.need(current.git('show',a['pipeline_code']['scripts_tree']+':translation_presentation.py')==current.read('scripts/translation_presentation.py'),'successor presentation dependency changed')
            ap=k.SelectedPins(pins.scope_id,successor['manifest_sha256'],successor['qa_sha256'],INDEX,
                canonical(a['pipeline_code']),tuple(a['scope']['source_unit_ids']),a['subject_sha256'],tuple(a['receipt_ids']))
            amendments[pins.scope_id]=(ap,a_raw,aq_raw);stages[pins.scope_id]=a['final_stage']
    for row in rows:receive(row)
    k.need(set(stages)=={f'TR-V{n:02d}' for n in range(1,14)},'13 distinct real volumes')
    reused=k.prepare_reuse(ids,selected,{path:captured[path] for path in unitpaths},source_index_sha256=INDEX,amendments=amendments)
    sr.validate(captured[STATUS],certified,docs,ids)
    packages=k.document(captured[PACKAGES])
    for package in packages['packages']:
        if package['scope_id'] in stages:k.need(package['m6']==stages[package['scope_id']],'current whole chain differs from selected reception')
    source_raw=current.read(METASOURCE);source=k.exact(source_raw,METASHA)
    k.need(source['source_critical_sha256']==upstream['critical'],'metadata source version mismatch')
    metadata_source=source['source_metadata']
    # Restricted carrier list, not a fabricated full Chinese Corpus. Downstream
    # functions below use only source IDs or the already authenticated plan.
    corpus=SimpleNamespace(units=[SimpleNamespace(source_unit_id=u) for u in ids])
    translation={'valid':True,'files':reused['files'],'translation_files':len(ids),'status_counts':{'approved':len(ids)},'errors':[],'warnings':[]}
    meta=p.validate_metadata_translation(metadata_source,pilot_entry_authorized=True,formal_entry_authorized=True,captured_document=metadata)
    bounded._watch_receipts(p,guard,packages)
    package_report=p.validate_translation_work_packages(corpus,plan,metadata_source,translation,meta,
        m5_historical=True,captured_documents=docs,captured_metadata=metadata)
    issues=p.validate_translation_issues(corpus,captured_documents=docs,captured_metadata=metadata)
    translation.update(metadata=meta,work_packages=package_report)
    translation['valid']=bool(meta['valid'] and package_report['valid'])
    facts=p._stage_machine_facts(quality_profile='bilingual-approved-v1',corpus=corpus,
        translation_report=translation,metadata_report=meta,translation_issues=issues)
    totals=p.build_translation_volume_rollup(corpus,translation,plan)['totals']
    k.need(totals['expected_units']==2079 and totals['expected_paragraphs']==120697
        and totals['covered_paragraphs']==120697,'final global paragraph totals')
    guard.verify();current.unchanged_head()
    return SimpleNamespace(guard=guard,current=current,bounded=bounded,corpus=corpus,plan=plan,
        upstream=upstream,translation=translation,issues=issues,facts=facts,totals=totals,
        captured=captured,entries=entries,tree_digest=tree,selection_sha256=pin.lower())

def _delivery(p,prepared):
    # Watch exact gate and lock bytes BEFORE the actual lock validator. Adding
    # files after validation would bless a replacement as a fresh guard baseline.
    gate=k.document(prepared.guard.add('data/editorial/delivery-gate.json'))
    groups=gate.get('artifact_locks',{})
    refs=groups.get('full_draft_accepted',[])
    k.need(type(refs) is list and len(refs)==3 and
        {r.get('path') for r in refs}=={hm.APPROVAL,hm.SNAPSHOT,hm.ARCHIVE},
        'current M5 exact three-lock set required')
    for locks in groups.values():
        k.need(type(locks) is list,'artifact lock group must be a list')
        for ref in locks:
            prepared.guard.add_ref(ref)
    delivery=p.validate_delivery_gate()
    k.need(delivery['decisions']['full_draft_accepted'] is True and
        delivery['artifact_locks']['verified']['full_draft_accepted'] is True,
        'M6 requires actual current verified M5 decision and three locks')
    # Includes changes during validate_delivery_gate itself. The same guard is
    # rechecked before/after freeze and before reporting status, preserving the
    # existing transaction's rollback semantics on later drift.
    prepared.guard.verify()
    prepared.current.unchanged_head()
    return delivery


def command_freeze(p,args):
    prepared=prepare(p,args);delivery=_delivery(p,prepared)
    k.need(not delivery['decisions']['bilingual_edit_approved'],'already accepted M6 cannot be refrozen')
    k.need(prepared.upstream['row']['state']=='accepted' and all(prepared.facts.values()),'genuine final quality incomplete')
    archive=p.M6_TARGET_ARCHIVE_PATH;snapshot=p.M6_TARGET_SNAPSHOT_PATH
    archive=prepared.guard._path(archive.relative_to(p.ROOT).as_posix())
    snapshot=prepared.guard._path(snapshot.relative_to(p.ROOT).as_posix())
    zipped=ca.build_archive(prepared.captured)
    doc={'schema_version':1,'milestone_id':'M6','quality_profile':'bilingual-approved-v1','status':'frozen',
        'source_critical_sha256':prepared.upstream['critical'],'upstream_acceptance_digest':prepared.upstream['row']['evidence_digest'],
        'translation_snapshot_sha256':prepared.tree_digest,'archive_path':archive.relative_to(prepared.guard.root).as_posix(),
        'archive_sha256':k.digest(zipped).upper(),'file_count':len(prepared.entries),'files':prepared.entries,
        'machine_facts':prepared.facts,'captured_at':datetime.now(timezone.utc).isoformat(),
        'notes':'Bounded inherited actual approved scope QA; final exact target archive; PROJECT acceptance remains separate. Input SHA256 '+prepared.selection_sha256}
    prepared.guard.verify();prepared.current.unchanged_head()
    with prepared.bounded.output_transaction(prepared.guard,(archive,snapshot)):
        archive.parent.mkdir(parents=True,exist_ok=True);archive.write_bytes(zipped);p.write_json(snapshot,doc)
        check=p.validate_target_stage_snapshot(snapshot,milestone_id='M6',quality_profile='bilingual-approved-v1',
            corpus=prepared.corpus,critical_sha256=prepared.upstream['critical'],
            upstream_acceptance_digest=prepared.upstream['row']['evidence_digest'],current_machine_facts=prepared.facts,
            historical_acceptance=False,volume_plan=prepared.plan,captured_entries=prepared.entries)
        k.need(check['complete'],'new frozen archive failed actual snapshot validation')
        prepared.guard.verify();prepared.current.unchanged_head()
    print(json.dumps({'frozen':True,'PROJECT_accepted':False,'archive_sha256':doc['archive_sha256'],'files':len(prepared.entries)}))
    return 0

def command_status(p,args):
    prepared=prepare(p,args);delivery=_delivery(p,prepared)
    for path in (p.BILINGUAL_EDIT_APPROVAL_PATH,p.M6_TARGET_SNAPSHOT_PATH):prepared.guard.add(path.relative_to(p.ROOT).as_posix())
    approval_doc=p.load_json(p.BILINGUAL_EDIT_APPROVAL_PATH)
    prepared.bounded._watch_receipts(p,prepared.guard,approval_doc)
    if p.M6_TARGET_ARCHIVE_PATH.exists():prepared.guard.add(p.M6_TARGET_ARCHIVE_PATH.relative_to(p.ROOT).as_posix())
    snapshot=p.validate_target_stage_snapshot(p.M6_TARGET_SNAPSHOT_PATH,milestone_id='M6',quality_profile='bilingual-approved-v1',
        corpus=prepared.corpus,critical_sha256=prepared.upstream['critical'],upstream_acceptance_digest=prepared.upstream['row']['evidence_digest'],
        current_machine_facts=prepared.facts,historical_acceptance=False,volume_plan=prepared.plan,captured_entries=prepared.entries)
    approval=p.validate_delivery_approval(p.BILINGUAL_EDIT_APPROVAL_PATH,entry_authorized=prepared.upstream['row']['state']=='accepted',
        machine_evidence_complete=all(prepared.facts.values()) and snapshot['complete'],critical_sha256=prepared.upstream['critical'],
        translation_snapshot=snapshot['translation_snapshot_sha256'],historical_acceptance=False)
    definition=next(x for x in p.validate_milestone_contract()['milestones'] if x['milestone_id']=='M6')
    row=p._milestone_row(definition,machine_checks={**prepared.facts,'bilingual_target_snapshot_valid':snapshot['complete'],
        'bilingual_edit_approval_valid':approval['complete']},progress={'current':prepared.totals['approved_units'],'total':2079,'unit':'approved source units'},
        dependency_rows={'M5':prepared.upstream['row']},decisions=delivery['decisions'],artifact_locks=delivery['artifact_locks'],
        has_work=bool(prepared.totals['review_complete_units'] or snapshot['has_work'] or approval['has_work']))
    prepared.guard.verify();prepared.current.unchanged_head()
    print(json.dumps({'scope':'M6-current-bounded-reuse','milestone':row,'upstream_m5':prepared.upstream['row'],
        'snapshot_complete':snapshot['complete'],'approval_complete':approval['complete']},ensure_ascii=False,sort_keys=True))
    return 0 if row['state']=='accepted' else 2
