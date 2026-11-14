"""Independent MASTER A current verification; only this new A domain is written."""
from pathlib import Path
import sys,json,hashlib,datetime,collections,copy,subprocess
ROOT=Path.cwd().resolve(); OUT=Path(__file__).resolve().parent
assert OUT==ROOT/'data/editorial/m7/master/adjudication/job-01'
sys.path[:0]=[str(ROOT),str(ROOT/'data/editorial/m7/technical/final-reception')]
import write_steps as w
from scripts import read_master_chapter as r
from scripts.master_note_text import note_digest
from scripts.translation_presentation import PresentationError
TASK='/root/adjudicate_master_astra';HEAD='74773e3b7892f4516f064b74ad1e0d887b7bbffb'
SUBJECT='FFB853EB51DFC72039579D0FF2EC1EC51172C3B5CAD177A07B306F3C2AF3C9B3'
seen={}
def sha(b):return hashlib.sha256(b).hexdigest().upper()
def ref(path):
 b=(ROOT/path).read_bytes();return dict(path=path,bytes=len(b),sha256=sha(b))
def check(x):
 b=(ROOT/x['path']).read_bytes();assert sha(b)==x['sha256'].upper() and len(b)==x.get('bytes',len(b)),x['path'];seen[x['path']]=ref(x['path']);return b
def load(path):return json.loads((ROOT/path).read_bytes())
def save(name,obj):
 with (OUT/name).open('x',encoding='utf-8',newline='\n') as f:json.dump(obj,f,ensure_ascii=False,indent=2);f.write('\n')
start=datetime.datetime.now(datetime.timezone.utc).isoformat();w.a.require_head(HEAD)
roots=[dict(path='data/editorial/m7/master/producer/output-locks.json',bytes=3804,sha256='360AB9E40D8505317EF45837ECA5BEEBB3AB8E18B84291A538B879E7CF8297DE'),dict(path='data/editorial/m7/master/counter/job-01/output-locks.json',bytes=3346,sha256='4EAE5DB96762C7294CAF56FD2752EA33F934617B6B2A6CC2C93ED9647EEB6958')]
locks=[]
for x in roots:
 j=json.loads(check(x));assert j['frozen'] and j['subject_sha256']==SUBJECT;locks.append(j)
 for y in j['outputs']:check(y)
 m=json.loads(check(j['input_manifest']))
 for y in m['inputs']:check(y)
pl,cl=locks;assert len({pl['task_id'],cl['task_id'],TASK})==3
assert cl['producer_lock']==roots[0] and cl['receipt_input_sha256']==ref('data/editorial/m7/master/producer/producer-dossier.md')['sha256']
pm=load(pl['input_manifest']['path']);pc=load('data/editorial/m7/master/producer/book-master-approval.json');qa=load('data/editorial/final-qa.json')
assert w.p.governed_subject_sha256(pc)==SUBJECT!=w.p.governed_subject_sha256(qa)
assert qa['status']=='approved' and pc['status']=='in-review'
assert all(pc[k] is None for k in ('producer_receipt_id','review_receipt_id','adjudication_receipt_id'))
changed=copy.deepcopy(pc);changed['notes']+=' Different reader.';assert w.p.governed_subject_sha256(changed)!=SUBJECT
qroots=[x for x in pm['inputs'] if '/final-qa/' in x['path'] and x['path'].endswith('/output-locks.json')];qtasks=[];qoutputs=set()
for x in qroots:
 q=json.loads(check(x));qtasks.append(q['task_id'])
 for y in q['outputs']:check(y);qoutputs.add(y['path'])
assert len(qroots)==len(set(qtasks))==3
assert not qoutputs.intersection(y['path'] for l in locks for y in l['outputs'])
prepared=w.a.prepare_current(HEAD,ref('scripts/novel_pipeline.py')['sha256'],successor=pm['current_successors'])
assert all(prepared.checks.values()) and prepared.snapshot==pm['translation_snapshot_sha256']==pc['translation_snapshot_sha256']==qa['translation_snapshot_sha256']
assert prepared.current_tree==pm['current_target_tree_sha256']
for x in seen.values():prepared.guard.add_ref(x)
qb=w.a.bind_master_role_input(prepared,qa,include_final_qa=False)
members=w.bind_existing_master(prepared);canonical=w.canonical_readback(prepared,members)
assert canonical['valid'] and canonical['complete'] and canonical['receipt_chain_accepted'] and canonical['checks_passed']==canonical['checks_total']==6 and not canonical['errors']
assert sorted(members)==sorted(x['path'] for x in pl['canonical_artifacts'])
mb=w.p.validate_delivery_approval(w.p.BOOK_MASTER_APPROVAL_PATH,entry_authorized=True,machine_evidence_complete=True,critical_sha256=w.a.CRITICAL,translation_snapshot=prepared.snapshot)
assert mb['status']=='not-started' and not mb['complete']
print('A: actual approved QA, current source/target and canonical reconstruction verified.',flush=True)
lines=(ROOT/'build/master/immortal-defiance.bilingual.jsonl').read_text(encoding='utf-8').splitlines();rows=list(map(json.loads,lines));ids={x['target_segment_id']:x for x in rows}
counts=dict(collections.Counter(x['kind'] for x in rows));assert counts==dict(metadata=23,**{'chapter-heading':2079,'paragraph':120697}) and len(ids)==len(rows)==122799
units=['SU-000216','SU-000360','SU-000365','SU-000405','SU-001297','SU-001649','SU-001681','SU-001927','SU-001948','SU-001949','SU-001997','SU-002056','SU-002065','SU-002073','SU-002074','SU-002079']
ls={u:[] for u in units}
for s,row in zip(lines,rows):
 if row['target_segment_id'][:9] in ls:ls[row['target_segment_id'][:9]].append(s)
html={u:r.render_master_chapter(v,u).decode() for u,v in ls.items()};pe=load('data/editorial/m7/master/producer/machine-evidence.json')
for old in pe['reader_checks']['chapter_renders']:
 if old['unit'] in html:assert sha(html[old['unit']].encode())==old['html_sha256']
meta=r.render_master_metadata(lines);assert sha(meta)==pe['reader_checks']['metadata_html_sha256']
queries=[];neg=[]
def refuse(name,fn):
 try:fn()
 except PresentationError as e:neg.append(dict(test=name,reason=str(e)))
 else:raise AssertionError(name)
# Joint entry/late release and chapter-end early lookup are distinct obligations.
for tid in ['SU-000360-T0052','SU-000365-T0002','SU-001297-T0021','SU-001948-T0054','SU-001649-T0054','SU-001681-T0051','SU-001927-H','SU-001927-T0038']:
 row=ids[tid]
 if row.get('reader_note_refs'):dig=row['reader_note_refs'][0]['reader_sha256']
 else:dig=note_digest(row['chapter_end_reader_notes'][0])
 b=r.lookup_master_note(lines,tid,dig);queries.append(dict(origin=tid,bytes=len(b),sha256=sha(b)))
 refuse(tid+':wrong-digest',lambda tid=tid:r.lookup_master_note(lines,tid,'f'*64))
 if row.get('chapter_end_reader_notes'):
  before,tail=html[tid[:9]].split('<section><h2>Chapter notes</h2>',1)
  for n in row['chapter_end_reader_notes']:
   body=r._note_html(n,(tid,));assert body not in before and body in tail
   assert '--lookup-note '+tid+' --note-sha256 '+note_digest(n) in before
  refuse(tid+':unbound-original',lambda tid=tid,dig=dig:r.lookup_master_original(lines,tid,dig))
for origin,release in {'SU-001297-T0021':'SU-002056-T0030','SU-001948-T0054':'SU-001949-T0023'}.items():
 rr=next(x for x in ids[origin]['reader_note_refs'] if x['after_target_id']==release);dig=rr['reader_sha256']
 body=r._note_html(next(x['text'] for x in ids[release]['released_reader_notes'] if x['reader_sha256']==dig),(origin,))
 assert body not in html[origin[:9]] and body in html[release[:9]]
 refuse(origin+':isolated-chapter',lambda origin=origin,dig=dig:r.lookup_master_note(ls[origin[:9]],origin,dig))
 bad=copy.deepcopy(ids[release]);bad['source_ids']=['SU-999999-P9999']
 refuse(origin+':wrong-release-source',lambda origin=origin,dig=dig,bad=bad:r.lookup_master_note([json.dumps(ids[origin]),json.dumps(bad)],origin,dig))
tid='SU-000979-T0004';rr=next(x for x in ids[tid]['reader_note_refs'] if 'original_sha256' in x);original=r.lookup_master_original(lines,tid,rr['reader_sha256']);assert sha(original)==rr['original_sha256'].upper()
assert html['SU-000216'].count('<i data-start=')==4 and '<strong>' in html['SU-000405']
for tid in ['SU-002073-T0029','SU-002073-T0034','SU-002074-T0001']:
 formal=next(s for s in load('translation/en/units/'+tid[:9]+'.json')['segments'] if s['target_segment_id']==tid)
 assert ids[tid]['en']==formal['en'] and not any(k in ids[tid] for k in ('reader_note','reader_notes','reader_note_refs','chapter_end_reader_notes'))
assert not any(k in ids['SU-001997-T0049'] for k in ('reader_note','reader_notes','reader_note_refs','chapter_end_reader_notes'))
assert len(ids['SU-002065-T0022']['reader_note'].encode())==232
prepared.guard.verify();w.a.require_head(HEAD)
for x in list(seen.values()):check(x)
assert members==w.master_members(prepared.guard)
paths=[x['path'] for x in roots]+[y['path'] for l in locks for y in l['outputs']]+[x['path'] for x in pl['canonical_artifacts']]+[x['path'] for x in qroots]+['data/editorial/final-qa.json','data/editorial/local-master-checksums.json','data/editorial/m7/reader-notes.json','data/editorial/translation-issues.tsv','data/governance/task-receipts.tsv','data/editorial/book-master-approval.json','data/editorial/delivery-gate.json','scripts/read_master_chapter.py','scripts/novel_pipeline.py','scripts/master_note_text.py','scripts/translation_presentation.py','data/editorial/m7/technical/final-reception/check_current.py','data/editorial/m7/technical/final-reception/write_steps.py']
manifest=dict(task_id=TASK,role='adjudicator',stage='M7',scope_id='MASTER',subject_sha256=SUBJECT,checked_head=HEAD,producer_lock=roots[0],counter_lock=roots[1],source_critical_sha256=w.a.CRITICAL,translation_snapshot_sha256=prepared.snapshot,current_target_tree_sha256=prepared.current_tree,inputs=[ref(p) for p in sorted(set(paths))],selected_tables='All exact MASTER P/C direct input tables and outputs read for byte integrity; approved-QA role outputs selected through their three existing roots. Existing tables remain referenced, not copied as another entire-chain mirror.',historical_input_policy='Old approved QA registry/HEADs are historical evidence; this current new manifest binds the actual current registry. No old signature is rewritten.')
save('input-manifest.json',manifest)
report=dict(task_id=TASK,started_at=start,finished_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),checked_head=HEAD,roots=roots,subject_sha256=SUBJECT,approved_QA_subject_sha256=w.p.governed_subject_sha256(qa),verified_references=len(seen),verified_reference_digest=w.p.canonical_payload_sha256(sorted(seen.values(),key=lambda x:x['path'])),facts=w.current_facts(prepared),QA_input_binding=qb,canonical=canonical,canonical_members=sorted(members),canonical_rebuild_equal=True,master_before=mb,reader=dict(record_counts=counts,chapter_renders=[dict(unit=u,sha256=sha(html[u].encode())) for u in units],metadata_sha256=sha(meta),full_stream_queries=queries,negative_cases=neg,original_979=dict(bytes=len(original),sha256=sha(original)),four_italic_spans=True,strong_405=True,three_source_uncertainty_unions_equal=True,withdrawn_1997_absent=True,new_2065_complete_232_bytes=True),material_notes_change_alters_governed_subject=True,formal_outputs_written=False,receipts_written=False,formal_MASTER_accepted=False,limits='Current QA/canonical validation and bounded 16 chapter reader checks, not a repeated all-book literary review or new seven-table adjudication. Actual full QA remains with its distinct authors. No formal installation, Git change, public distribution or all-device certification.')
save('machine-evidence.json',report);print(json.dumps(report,ensure_ascii=False,indent=2))
