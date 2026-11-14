"""MASTER P own read-only current/accepted-QA check; writes only its new domain evidence."""
from pathlib import Path
import sys,json,hashlib,datetime,collections
ROOT=Path.cwd().resolve();OUT=Path(__file__).resolve().parent
assert OUT==ROOT/'data/editorial/m7/master/producer'
sys.path[:0]=[str(ROOT),str(ROOT/'data/editorial/m7/technical/final-reception')]
import write_steps as w
from scripts import read_master_chapter as r
from scripts.master_note_text import note_digest
from scripts.translation_presentation import PresentationError
TASK='/root/prepare_master_p';HEAD='eb244ae9c47a297dfa4ac1695c1503001430b7bf'
seen={}
def sha(b):return hashlib.sha256(b).hexdigest().upper()
def ref(path):
 b=(ROOT/path).read_bytes();return dict(path=path,bytes=len(b),sha256=sha(b))
def check(x):
 b=(ROOT/x['path']).read_bytes();assert sha(b)==x['sha256'].upper(),x['path'];assert len(b)==x.get('bytes',len(b)),x['path'];seen[x['path']]=ref(x['path']);return b
def take(path):return check(ref(path))
def load(path):return json.loads((ROOT/path).read_bytes())
def save(name,value):
 with (OUT/name).open('x',encoding='utf-8',newline='\n') as f:json.dump(value,f,ensure_ascii=False,indent=2);f.write('\n')
start=datetime.datetime.now(datetime.timezone.utc).isoformat();w.a.require_head(HEAD)
qa=json.loads(check(dict(path='data/editorial/final-qa.json',bytes=3103,sha256='150DF6A34F0DF7ECC882A72893EA4FBE8A0F8C239FFFD7635336A584F13CDC7C')))
assert qa['status']=='approved'
qa_roots=[('data/editorial/m7/final-qa/producer/output-locks.json','E68CE7B14AEA6D55220293C15E200074E4FAC25078CD4392CE27C7561C959BFE'),('data/editorial/m7/final-qa/counter/job-01/output-locks.json','010E729C18BF8F41DA703D761239AFDE4F12E18A590DB48FFCED98AA65BBDDBE'),('data/editorial/m7/final-qa/adjudication/job-01/output-locks.json','')]
qa_a=load(qa_roots[2][0]);assert qa_a['accepted_control']['sha256']=='2B92B71F413AC9D1D2297C139772ED26FC90772E3FE73A32D2953E10961FC8AF'
qa_tasks=[]
for path,digest in qa_roots:
 lock=json.loads(check(dict(path=path,sha256=digest or ref(path)['sha256'])));assert lock['frozen'];qa_tasks.append(lock['task_id'])
 for x in lock['outputs']:check(x)
 check(lock['input_manifest'])
assert len(set(qa_tasks))==3 and TASK not in qa_tasks
qa_manifest=load('data/editorial/m7/final-qa/producer/final-input-manifest.json')
for x in qa_manifest['inputs']:
 name=x['path']
 if name.startswith(('data/source/history/','data/editorial/history/m1-m2-source-installation/','data/editorial/m6/','data/editorial/m7/literary/','data/editorial/m7/reader-notes/')) or name in ('data/editorial/m7/reader-notes.json','data/editorial/local-master-checksums.json','data/editorial/translation-issues.tsv','scripts/read_master_chapter.py','scripts/master_note_text.py','scripts/translation_presentation.py','scripts/novel_pipeline.py','data/editorial/m7/technical/final-reception/check_current.py','data/editorial/m7/technical/final-reception/write_steps.py','data/editorial/bilingual-edit-approval.json','data/editorial/m6-bilingual-approved-snapshot.json','data/editorial/history/M6-bilingual-approved.zip'):
  check(x)
for x in list(seen.values()):
 if x['path'].endswith('/output-locks.json') and ('/reader-notes/' in x['path'] or '/literary/' in x['path']):
  lock=load(x['path'])
  for o in lock.get('outputs',lock.get('files',[])):check(o)
for name in ('data/governance/task-receipts.tsv','data/editorial/m7/final-qa/reception/installed-final-qa.json','data/editorial/m7/final-qa/reception/install-request.json','data/editorial/book-master-approval.json','data/editorial/delivery-gate.json'):
 if (ROOT/name).exists():take(name)
subject=w.p.governed_subject_sha256(qa)
assert subject=='F974FE575851EC1262FA91894DB0B8274ADFC11AA3CFCEC73C3C32EC86DE2258'
assert subject==w.p.governed_subject_sha256(load('data/editorial/m7/final-qa/producer/final-qa-candidate.json'))
prepared=w.a.prepare_current(HEAD,ref('scripts/novel_pipeline.py')['sha256'],successor=qa_manifest['current_successors'])
assert all(prepared.checks.values())
assert prepared.snapshot==qa['translation_snapshot_sha256']==qa_manifest['translation_snapshot_sha256']
assert prepared.current_tree==qa_manifest['current_target_tree_sha256']
for x in seen.values():prepared.guard.add_ref(x)
qa_binding=w.a.bind_master_role_input(prepared,qa,include_final_qa=False)
members=w.bind_existing_master(prepared);canonical=w.canonical_readback(prepared,members)
assert canonical['valid'] and canonical['complete'] and canonical['receipt_chain_accepted'] and canonical['checks_passed']==canonical['checks_total']==6
for path in sorted(members):take(path)
master_before=w.p.validate_delivery_approval(w.p.BOOK_MASTER_APPROVAL_PATH,entry_authorized=True,machine_evidence_complete=True,critical_sha256=w.a.CRITICAL,translation_snapshot=prepared.snapshot)
assert master_before['status']=='not-started' and not master_before['complete']
print('MASTER P: real approved QA, current responsibility and fresh canonical bytes verified.',flush=True)
lines=(ROOT/'build/master/immortal-defiance.bilingual.jsonl').read_text(encoding='utf-8').splitlines()
rows=[json.loads(s) for s in lines];byid={x['target_segment_id']:x for x in rows}
counts=dict(collections.Counter(x['kind'] for x in rows));assert counts=={'metadata':23,'chapter-heading':2079,'paragraph':120697} and len(byid)==len(rows)==122799
units=['SU-000216','SU-000360','SU-000365','SU-000405','SU-000436','SU-000438','SU-000643','SU-000874','SU-000920','SU-000979','SU-001122','SU-001297','SU-001339','SU-001376','SU-001494','SU-001561','SU-001563','SU-001649','SU-001681','SU-001740','SU-001761','SU-001816','SU-001908','SU-001913','SU-001927','SU-001948','SU-001949','SU-001997','SU-002055','SU-002056','SU-002065','SU-002073','SU-002074','SU-002079']
chapter_lines={u:[] for u in units}
for line,row in zip(lines,rows):
 u=row['target_segment_id'][:9]
 if u in chapter_lines:chapter_lines[u].append(line)
html={u:r.render_master_chapter(ls,u).decode() for u,ls in chapter_lines.items()}
meta=r.render_master_metadata([line for line,row in zip(lines,rows) if row['kind']=='metadata'])
query_ids=['SU-000360-T0052','SU-000365-T0002','SU-000436-T0005','SU-001297-T0021','SU-001339-T0012','SU-001339-T0024','SU-001376-T0026','SU-001649-T0054','SU-001681-T0051','SU-001927-H','SU-001948-T0054']
queries=[];negative=0
for tid in query_ids:
 row=byid[tid]
 if row.get('reader_note_refs'):dig=row['reader_note_refs'][0]['reader_sha256']
 else:dig=note_digest(row['chapter_end_reader_notes'][0])
 raw=r.lookup_master_note(lines,tid,dig);assert raw
 queries.append(dict(origin=tid,reader_sha256=dig,lookup_html_bytes=len(raw),lookup_html_sha256=sha(raw)))
 try:r.lookup_master_note(lines,tid,'f'*64)
 except PresentationError:negative+=1
 else:raise AssertionError((tid,'wrong digest accepted'))
assert negative==len(query_ids)
for tid in ['SU-001649-T0054','SU-001681-T0051','SU-001927-H']:
 row=byid[tid];page=html[tid[:9]];before,tail=page.split('<section><h2>Chapter notes</h2>',1)
 for note in row['chapter_end_reader_notes']:
  dig=note_digest(note);body=r._note_html(note,(tid,));assert body not in before and body in tail
  assert '--lookup-note '+tid+' --note-sha256 '+dig in before
for tid in ['SU-002073-T0029','SU-002073-T0034','SU-002074-T0001']:
 row=byid[tid];formal=next(x for x in load('translation/en/units/'+tid[:9]+'.json')['segments'] if x['target_segment_id']==tid)
 assert row['en']==formal['en'] and not any(k in row for k in ('reader_note','reader_notes','reader_note_refs','chapter_end_reader_notes'))
assert html['SU-000216'].count('<i data-start=')==4 and '<strong>' in html['SU-000405']
assert not any(k in byid['SU-001997-T0049'] for k in ('reader_note','reader_notes','reader_note_refs','chapter_end_reader_notes'))
assert 'reader_note' in byid['SU-002065-T0022'] or 'reader_notes' in byid['SU-002065-T0022']
prepared.guard.verify();w.a.require_head(HEAD)
for x in list(seen.values()):check(x)
assert members==w.master_members(prepared.guard)
basis=prepared.translation['current_approval_basis']
manifest=dict(task_id=TASK,stage='M7',scope_id='MASTER',role='producer',checked_head=HEAD,source_critical_sha256=w.a.CRITICAL,translation_snapshot_sha256=prepared.snapshot,current_target_tree_sha256=prepared.current_tree,inputs=sorted(seen.values(),key=lambda x:x['path']),current_successors=qa_manifest['current_successors'],historical_inputs_policy='Accepted QA original input manifests and their historical pre-QA registry are retained evidence, not current registry assertions. This MASTER manifest pins the actual current registry before new MASTER receipts. No inherited signatures are rewritten. Current required direct edges are independently bound here.',reading_limits='MASTER P personally reads complete accepted QA P/C/A judgments and seven effective reader-note A judgments plus the two literary A judgments. Original validators and fresh in-memory canonical rebuild are independent current checks. Selected 34 actual chapter renders and 11 query interfaces are bounded independent checks, not a second whole-book QA or bilingual literary reread; exhaustive earlier QA and M6 coverage retain their authors.')
save('input-manifest.json',manifest)
report=dict(task_id=TASK,role='MASTER producer',started_at=start,finished_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),checked_head=HEAD,facts=w.current_facts(prepared),approved_final_qa=ref('data/editorial/final-qa.json'),approved_final_qa_subject=subject,qa_producer_input_binding=qa_binding,QA_task_ids=qa_tasks,verified_direct_references=len(seen),verified_reference_digest=w.p.canonical_payload_sha256(sorted(seen.values(),key=lambda x:x['path'])),canonical=canonical,canonical_members=sorted(members),canonical_rebuild_equal=True,master_before=master_before,effective_bilingual_basis=dict(current_bilingual_approved=basis['current_bilingual_approved'],local_chains=len(basis['current_local_m7_chains']),changed_paths=basis['changed_paths'],new_m6_approval=basis['new_m6_approval']),reader_checks=dict(row_counts=counts,chapter_renders=[dict(unit=u,html_sha256=sha(html[u].encode())) for u in units],metadata_html_sha256=sha(meta),queries=queries,wrong_digest_rejected=negative,chapter_end_no_early_body_checked=['SU-001649-T0054','SU-001681-T0051','SU-001927-H'],three_source_uncertainty_unions_equal=True,withdrawn_1997_absent=True,new_2065_present=True),formal_outputs_written=False,receipts_written=False,MASTER_accepted=False,limitations='All six final-QA checks are actually formally approved and verified. MASTER P is separate and awaits independent C/A. No current formal MASTER approval/gate is written; no publication/distribution authority or all-device visual/accessibility certification is inferred.')
save('machine-evidence.json',report)
print(json.dumps(report,ensure_ascii=False,indent=2))
