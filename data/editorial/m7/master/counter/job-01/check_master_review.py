"""Independent MASTER C read-only verification. Writes only this C domain."""
from pathlib import Path
import sys,json,hashlib,datetime,collections,copy
ROOT=Path.cwd().resolve(); OUT=Path(__file__).resolve().parent
assert OUT==ROOT/'data/editorial/m7/master/counter/job-01'
sys.path[:0]=[str(ROOT),str(ROOT/'data/editorial/m7/technical/final-reception')]
import write_steps as w
from scripts import read_master_chapter as r
from scripts.master_note_text import note_digest
from scripts.translation_presentation import PresentationError
TASK='/root/review_master_astra'; HEAD='cb47be631b8a746b7d3af506adb61df72ec12fa0'
SUBJECT='FFB853EB51DFC72039579D0FF2EC1EC51172C3B5CAD177A07B306F3C2AF3C9B3'
seen={}
def sha(b):return hashlib.sha256(b).hexdigest().upper()
def ref(path):
 b=(ROOT/path).read_bytes();return dict(path=path,bytes=len(b),sha256=sha(b))
def check(x):
 b=(ROOT/x['path']).read_bytes();assert len(b)==x.get('bytes',len(b)) and sha(b)==x['sha256'].upper(),x['path'];seen[x['path']]=ref(x['path']);return b
def load(path):return json.loads((ROOT/path).read_bytes())
def save(name,obj):
 with (OUT/name).open('x',encoding='utf-8',newline='\n') as f:json.dump(obj,f,ensure_ascii=False,indent=2);f.write('\n')
start=datetime.datetime.now(datetime.timezone.utc).isoformat();w.a.require_head(HEAD)
proot=dict(path='data/editorial/m7/master/producer/output-locks.json',bytes=3804,sha256='360AB9E40D8505317EF45837ECA5BEEBB3AB8E18B84291A538B879E7CF8297DE')
pl=json.loads(check(proot));assert pl['frozen'] and pl['subject_sha256']==SUBJECT and pl['task_id']!=TASK
for x in pl['outputs']:check(x)
pm=json.loads(check(pl['input_manifest']))
for x in pm['inputs']:check(x)
pc=load('data/editorial/m7/master/producer/book-master-approval.json'); assert w.p.governed_subject_sha256(pc)==SUBJECT
assert pc['status']=='in-review' and all(pc[x] is None for x in ('producer_receipt_id','review_receipt_id','adjudication_receipt_id'))
qa=load('data/editorial/final-qa.json');assert qa['status']=='approved' and w.p.governed_subject_sha256(qa)!=SUBJECT
qroots=['data/editorial/m7/final-qa/producer/output-locks.json','data/editorial/m7/final-qa/counter/job-01/output-locks.json','data/editorial/m7/final-qa/adjudication/job-01/output-locks.json']
qtasks=[]; qpaths=set()
for path in qroots:
 q=json.loads(check(next(x for x in pm['inputs'] if x['path']==path)));assert q['frozen'];qtasks.append(q['task_id'])
 for x in q['outputs']:check(x);qpaths.add(x['path'])
assert len(set(qtasks))==3 and not ({x['path'] for x in pl['outputs']} & qpaths)
mandatory=('data/editorial/final-qa.json','data/editorial/local-master-checksums.json','data/editorial/m7/reader-notes.json','data/editorial/translation-issues.tsv')
assert all(sum(x['path']==p for x in pm['inputs'])==1 for p in mandatory)
prepared=w.a.prepare_current(HEAD,ref('scripts/novel_pipeline.py')['sha256'],successor=pm['current_successors'])
assert all(prepared.checks.values()) and prepared.snapshot==pm['translation_snapshot_sha256']==pc['translation_snapshot_sha256']==qa['translation_snapshot_sha256']
assert prepared.current_tree==pm['current_target_tree_sha256'] and pc['source_critical_sha256']==qa['source_critical_sha256']==w.a.CRITICAL
for x in seen.values():prepared.guard.add_ref(x)
qb=w.a.bind_master_role_input(prepared,qa,include_final_qa=False)
members=w.bind_existing_master(prepared);canonical=w.canonical_readback(prepared,members)
assert canonical['valid'] and canonical['complete'] and canonical['receipt_chain_accepted'] and canonical['checks_passed']==canonical['checks_total']==6
assert sorted(members)==sorted(x['path'] for x in pl['canonical_artifacts'])
for x in pl['canonical_artifacts']:check(x)
mb=w.p.validate_delivery_approval(w.p.BOOK_MASTER_APPROVAL_PATH,entry_authorized=True,machine_evidence_complete=True,critical_sha256=w.a.CRITICAL,translation_snapshot=prepared.snapshot)
assert mb['status']=='not-started' and not mb['complete']
print('Independent MASTER C: current basis, formally approved QA and canonical rebuild verified.',flush=True)
lines=(ROOT/'build/master/immortal-defiance.bilingual.jsonl').read_text(encoding='utf-8').splitlines();rows=list(map(json.loads,lines));byid={x['target_segment_id']:x for x in rows}
counts=dict(collections.Counter(x['kind'] for x in rows));assert counts=={'metadata':23,'chapter-heading':2079,'paragraph':120697} and len(byid)==len(rows)==122799
assert all(x['kind']=='metadata' for x in rows[:23]) and rows[23]['target_segment_id']=='SU-000001-H' and rows[-1]['target_segment_id'].startswith('SU-002079-T')
pe=load('data/editorial/m7/master/producer/machine-evidence.json'); chapters={x['unit']:[] for x in pe['reader_checks']['chapter_renders']}
chapters['SU-000369']=[];chapters['SU-000374']=[]
for line,row in zip(lines,rows):
 u=row['target_segment_id'][:9]
 if u in chapters:chapters[u].append(line)
html={u:r.render_master_chapter(ls,u).decode() for u,ls in chapters.items()}
for x in pe['reader_checks']['chapter_renders']:assert sha(html[x['unit']].encode())==x['html_sha256']
meta=r.render_master_metadata(lines);assert sha(meta)==pe['reader_checks']['metadata_html_sha256']
queries=[];negatives=[]
def refuse(label,fun):
 try:fun()
 except PresentationError as e:negatives.append(dict(test=label,reason=str(e)))
 else:raise AssertionError('unexpected success: '+label)
for q in pe['reader_checks']['queries']:
 raw=r.lookup_master_note(lines,q['origin'],q['reader_sha256']);assert len(raw)==q['lookup_html_bytes'] and sha(raw)==q['lookup_html_sha256']
 queries.append(dict(origin=q['origin'],bytes=len(raw),sha256=sha(raw)))
 refuse(q['origin']+':wrong-digest',lambda q=q:r.lookup_master_note(lines,q['origin'],'f'*64))
# The delivered full stream must not silently turn an isolated origin chapter into a full note service.
cross={'SU-000369-T0049':'SU-000374-T0018','SU-000436-T0005':'SU-001908-T0018','SU-001297-T0021':'SU-002056-T0030','SU-001376-T0026':'SU-002055-T0031','SU-001948-T0054':'SU-001949-T0023'}
for origin,release in cross.items():
 o=byid[origin];rr=next(x for x in o['reader_note_refs'] if x['after_target_id']==release);dig=rr['reader_sha256']
 raw=r.lookup_master_note(lines,origin,dig);assert raw
 body=r._note_html(next(x['text'] for x in byid[release]['released_reader_notes'] if x['reader_sha256']==dig),(origin,))
 assert body not in html[origin[:9]] and body in html[release[:9]]
 refuse(origin+':origin-only-chapter',lambda origin=origin,dig=dig:r.lookup_master_note(chapters[origin[:9]],origin,dig))
 # Copy just the reciprocal pair in original order; source mutation must not be accepted by the lookup.
 bad=copy.deepcopy(byid[release]);bad['source_ids']=['SU-999999-P9999']
 refuse(origin+':release-source-mismatch',lambda origin=origin,dig=dig,o=o,bad=bad:r.lookup_master_note([json.dumps(o),json.dumps(bad)],origin,dig))
# Chapter-end defaults remain late, whereas deliberate exact lookup can reveal them early.
endids=['SU-001649-T0054','SU-001681-T0051','SU-001927-H','SU-001927-T0038']
for tid in endids:
 row=byid[tid];page=html[tid[:9]];before,tail=page.split('<section><h2>Chapter notes</h2>',1)
 for n in row['chapter_end_reader_notes']:
  dig=note_digest(n);body=r._note_html(n,(tid,));assert body not in before and body in tail
  assert '--lookup-note '+tid+' --note-sha256 '+dig in before
  assert body in r.lookup_master_note(lines,tid,dig).decode()
  refuse(tid+':no-original-binding',lambda tid=tid,dig=dig:r.lookup_master_original(lines,tid,dig))
# Full original is neither the reader rendering nor a made-up substitute.
tid='SU-000979-T0004';rr=next(x for x in byid[tid]['reader_note_refs'] if 'original_sha256' in x)
original=r.lookup_master_original(lines,tid,rr['reader_sha256']);assert sha(original)==rr['original_sha256'].upper()
for tid in ['SU-002073-T0029','SU-002073-T0034','SU-002074-T0001']:
 formal=next(x for x in load('translation/en/units/'+tid[:9]+'.json')['segments'] if x['target_segment_id']==tid)
 assert byid[tid]['en']==formal['en'] and not any(k in byid[tid] for k in ('reader_note','reader_notes','reader_note_refs','chapter_end_reader_notes'))
assert html['SU-000216'].count('<i data-start=')==4 and '<strong>' in html['SU-000405']
assert not any(k in byid['SU-001997-T0049'] for k in ('reader_note','reader_notes','reader_note_refs','chapter_end_reader_notes'))
assert len(byid['SU-002065-T0022']['reader_note'].encode())==232
prepared.guard.verify();w.a.require_head(HEAD)
for x in list(seen.values()):check(x)
assert members==w.master_members(prepared.guard)
# This manifest cites existing exact tables rather than mirroring the entire inherited chain.
paths=[proot['path'],pl['input_manifest']['path']]+[x['path'] for x in pl['outputs']]+list(mandatory)+qroots+[x['path'] for x in pl['canonical_artifacts']]+['scripts/read_master_chapter.py','scripts/novel_pipeline.py','scripts/master_note_text.py','scripts/translation_presentation.py','data/editorial/m7/technical/final-reception/check_current.py','data/editorial/m7/technical/final-reception/write_steps.py','data/governance/task-receipts.tsv','data/editorial/book-master-approval.json','data/editorial/delivery-gate.json']
manifest=dict(task_id=TASK,role='counter-reviewer',stage='M7',scope_id='MASTER',subject_sha256=SUBJECT,checked_head=HEAD,source_critical_sha256=w.a.CRITICAL,translation_snapshot_sha256=prepared.snapshot,current_target_tree_sha256=prepared.current_tree,producer_lock=proot,immediate_reviewed_dossier_sha256=ref('data/editorial/m7/master/producer/producer-dossier.md')['sha256'],inputs=[ref(p) for p in sorted(set(paths))],selected_table_policy='Read and verified all 108 MASTER P direct inputs, all P outputs, and all selected approved-QA role outputs through their exact existing manifest/root references. Their locked lists are inherited, not copied into a new whole-chain mirror. Historical QA manifests are not assertions about the current registry.',reading_scope='Complete MASTER P and approved final-QA P/C/A judgments, controls and current evidence; both literary A judgments; complete reader-note V11/V12/V13 A judgments and remaining four reader groups through their accepted QA dispositions. Ten specified canonical bilingual records personally read. Own machine checks below are not a fresh whole-book literary reread.')
save('input-manifest.json',manifest)
report=dict(task_id=TASK,started_at=start,finished_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),checked_head=HEAD,producer_lock=proot,subject_sha256=SUBJECT,approved_QA_subject_sha256=w.p.governed_subject_sha256(qa),verified_direct_references=len(seen),verified_reference_digest=w.p.canonical_payload_sha256(sorted(seen.values(),key=lambda x:x['path'])),facts=w.current_facts(prepared),canonical=canonical,canonical_rebuild_equal=True,canonical_members=sorted(members),approved_QA_input_binding=qb,master_before=mb,reader=dict(record_counts=counts,ordered_start_and_end_verified=True,reproduced_P_chapter_hashes=len(pe['reader_checks']['chapter_renders']),additional_chapters=['SU-000369','SU-000374'],metadata_html_sha256=sha(meta),reproduced_P_full_stream_queries=queries,cross_chapter_boundary_checks=cross,chapter_end_no_early_body_checked=endids,original_979=dict(bytes=len(original),sha256=sha(original)),negative_cases=negatives,three_source_uncertainty_unions_equal=True,four_italic_spans=True,strong_405=True,withdrawn_1997_absent=True,new_2065_full_232_bytes=True),formal_outputs_written=False,receipts_written=False,MASTER_accepted=False,limitations='Independent MASTER C support only. Full accepted-QA coverage is inherited with its authors. No new all-chapter QA, seven-table literary adjudication, device/accessibility certification or self-contained excerpt approval. Only this C domain was written.')
save('machine-evidence.json',report)
print(json.dumps(report,ensure_ascii=False,indent=2))
