"""A-owned exact QA-chain adjudication checks; only A-domain evidence is written."""
from pathlib import Path
import sys,json,hashlib,datetime,collections,copy
ROOT=Path.cwd().resolve();OUT=Path(__file__).resolve().parent
assert OUT==ROOT/'data/editorial/m7/final-qa/adjudication/job-01'
sys.path[:0]=[str(ROOT),str(ROOT/'data/editorial/m7/technical/final-reception')]
import write_steps as w
from scripts import read_master_chapter as r
from scripts.master_note_text import note_digest
from scripts.translation_presentation import PresentationError
TASK='/root/adjudicate_final_qa'
P='data/editorial/m7/final-qa/producer/'
C='data/editorial/m7/final-qa/counter/job-01/'
seen={}
def sha(b):return hashlib.sha256(b).hexdigest().upper()
def ref(path):
 raw=(ROOT/path).read_bytes();return dict(path=path,bytes=len(raw),sha256=sha(raw))
def check(x):
 raw=(ROOT/x['path']).read_bytes();assert sha(raw)==x['sha256'].upper(),x['path'];assert x.get('bytes',len(raw))==len(raw),x['path'];seen[x['path']]=ref(x['path']);return raw
def load(path):return json.loads((ROOT/path).read_bytes())
def save(name,value):
 with (OUT/name).open('x',encoding='utf-8',newline='\n') as f:json.dump(value,f,ensure_ascii=False,indent=2);f.write('\n')
start=datetime.datetime.now(datetime.timezone.utc).isoformat()
p_lock=json.loads(check(dict(path=P+'output-locks.json',bytes=5992,sha256='E68CE7B14AEA6D55220293C15E200074E4FAC25078CD4392CE27C7561C959BFE')))
c_lock=json.loads(check(dict(path=C+'output-locks.json',bytes=3465,sha256='010E729C18BF8F41DA703D761239AFDE4F12E18A590DB48FFCED98AA65BBDDBE')))
assert len({TASK,p_lock['task_id'],c_lock['task_id']})==3
for lock in (p_lock,c_lock):
 assert lock['frozen'] is True
 for item in lock['outputs']:check(item)
 check(lock['input_manifest'])
manifest=load(P+'final-input-manifest.json')
for item in manifest['inputs']:check(item)
for item in load(C+'input-manifest.json')['inputs']:check(item)
for item in list(seen.values()):
 if item['path'].endswith('/output-locks.json') and not '/final-qa/' in item['path']:
  locked=load(item['path'])
  for out in locked.get('outputs',locked.get('files',[])):check(out)
control=load(P+'final-qa-candidate.json');subject=w.p.governed_subject_sha256(control)
assert subject==p_lock['subject_sha256']==c_lock['subject_sha256']=='F974FE575851EC1262FA91894DB0B8274ADFC11AA3CFCEC73C3C32EC86DE2258'
assert control['status']=='in-review' and all(control[x] is None for x in ('producer_receipt_id','review_receipt_id','adjudication_receipt_id'))
assert {x['check_id'] for x in control['checks']}=={'source-critical-identity','translation-snapshot-identity','unit-and-metadata-coverage','bilingual-approval','no-high-severity-target-blockers','rebuild-verification'}
assert all(x['passed'] is True for x in control['checks'])
assert c_lock['immediate_reviewed_dossier_sha256']==ref(P+'producer-dossier.md')['sha256']
old={x['path']:x for x in load(P+'input-manifest.json')['inputs']}
new={x['path']:x for x in load(P+'reader-successor/input-manifest.json')['inputs']}
assert old.keys()==new.keys()
history_drift=[k for k in old if old[k]['sha256']!=new[k]['sha256']]
assert history_drift==['scripts/read_master_chapter.py']
head=w.a.head();prepared=w.a.prepare_current(head,ref('scripts/novel_pipeline.py')['sha256'],successor=manifest['current_successors'])
for item in seen.values():prepared.guard.add_ref(item)
assert all(prepared.checks.values()) and prepared.snapshot==manifest['translation_snapshot_sha256'] and prepared.current_tree==manifest['current_target_tree_sha256']
members=w.bind_existing_master(prepared);canonical=w.canonical_readback(prepared,members)
assert canonical['valid'] and not canonical['complete'] and not canonical['receipt_chain_accepted']
print('A exact P/C and current original-validator/canonical check passed.',flush=True)
lines=(ROOT/'build/master/immortal-defiance.bilingual.jsonl').read_text(encoding='utf-8').splitlines()
rows=[json.loads(s) for s in lines];byid={x['target_segment_id']:x for x in rows};positions={x['target_segment_id']:i for i,x in enumerate(rows)}
assert len(rows)==len(byid)==122799
counts=collections.Counter(x['kind'] for x in rows);assert counts=={'metadata':23,'chapter-heading':2079,'paragraph':120697}
chapters=collections.defaultdict(list);meta=[]
for line,row in zip(lines,rows):
 if row['kind']=='metadata':meta.append(line)
 else:chapters[row['target_segment_id'][:9]].append(line)
htmls={};html_hashes=[]
for unit,values in chapters.items():
 page=r.render_master_chapter(values,unit);htmls[unit]=page.decode();html_hashes.append(dict(unit=unit,sha256=sha(page)))
r.render_master_metadata(meta)
html_digest=w.p.canonical_payload_sha256(html_hashes)
assert html_digest==load(P+'reader-successor/machine-evidence.json')['actual_reader']['html_digests_aggregate']==load(C+'machine-evidence.json')['actual_reader']['all_html_digest']
ce=0;deferred=0;original=0;changed_original_rejected=0;external=0;silent=[];negative_chapter=0
for row in rows:
 tid=row['target_segment_id'];unit=tid[:9]
 external+=len(row.get('reader_notes',[]))+int('reader_note' in row)+len(row.get('chapter_end_reader_notes',[]))+len(row.get('released_reader_notes',[]))
 for note in row.get('chapter_end_reader_notes',[]):
  digest=note_digest(note);page=htmls[unit];boundary=page.index('<section><h2>Chapter notes</h2>');nid='chapter-note-'+tid+'-'+digest;body=r._note_html(note,(tid,))
  prefix=page[:boundary];tail=page[boundary:]
  assert body not in prefix and 'href="#'+nid+'"' in prefix
  assert '--lookup-note '+tid+' --note-sha256 '+digest in prefix and 'Optional early lookup (spoilers)' in prefix
  assert tail.count('id="'+nid+'"')==1 and body in tail
  assert '<a href="#'+tid+'">'+tid+'</a>: '+body in tail
  got=r.lookup_master_note(chapters[unit],tid,digest).decode()
  assert got.count('<aside>')==1 and body in got
  for mode in ('bad-digest','unbound-original'):
   try:
    if mode=='bad-digest':r.lookup_master_note(chapters[unit],tid,'f'*64)
    else:r.lookup_master_original(chapters[unit],tid,digest)
   except PresentationError:negative_chapter+=1
   else:raise AssertionError((tid,mode))
  ce+=1
 for edge in row.get('reader_note_refs',[]):
  aft=edge['after_target_id'];assert positions[aft]>positions[tid]
  release=byid[aft];pair=[json.dumps(row,ensure_ascii=False),json.dumps(release,ensure_ascii=False)]
  matches=[x for x in release['released_reader_notes'] if x['reader_sha256']==edge['reader_sha256']]
  assert len(matches)==1
  value=matches[0];assert note_digest(value['text'])==edge['reader_sha256']
  origin=[o for o in value['origins'] if o['target_id']==tid];assert len(origin)==1 and origin[0]['source_ids']==row['source_ids']
  assert release['source_ids']==edge['after_source_ids']
  assert r._note_html(value['text'],(tid,)) in r.lookup_master_note(pair,tid,edge['reader_sha256']).decode()
  local=r._notes(row,[],None);assert r._note_html(value['text'],(tid,)) not in local
  if edge.get('origin_marker') is False:
   silent.append(tid);assert '--lookup-note '+tid not in local
  if 'original_sha256' in edge:
   raw=r.lookup_master_original(pair,tid,edge['reader_sha256']);assert sha(raw).lower()==edge['original_sha256'] and raw==value['originals'][edge['original_sha256']].encode()
   tampered=copy.deepcopy(release)
   altered=next(x for x in tampered['released_reader_notes'] if x['reader_sha256']==edge['reader_sha256'])
   altered['originals'][edge['original_sha256']]+='x'
   try:r.lookup_master_original([pair[0],json.dumps(tampered)],tid,edge['reader_sha256'])
   except PresentationError:changed_original_rejected+=1
   else:raise AssertionError((tid,'corrupt original accepted'))
   original+=1
  deferred+=1
assert (ce,deferred,original,external,len(silent),negative_chapter,changed_original_rejected)==(477,377,26,1640,9,954,26)
for tid in ['SU-002073-T0029','SU-002073-T0034','SU-002074-T0001']:
 actual=byid[tid];unit=load('translation/en/units/'+tid[:9]+'.json');formal=next(x for x in unit['segments'] if x['target_segment_id']==tid)
 assert actual['en']==formal['en'] and not any(k in actual for k in ('reader_note','reader_notes','chapter_end_reader_notes','reader_note_refs'))
for path,values in [(g['delta']['path'],g) for g in manifest['current_successors']]:
 delta=load(path)
 for ch in delta['changes']:
  # Existing current approval reader above owns delta schema, full source anchors and exact after verification.
  pass
prepared.guard.verify();w.a.require_head(head)
for item in list(seen.values()):check(item)
assert members==w.master_members(prepared.guard)
basis=prepared.translation['current_approval_basis']
report=dict(task_id=TASK,role='adjudicator',started_at=start,finished_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),checked_head=head,subject_sha256=subject,producer_lock=ref(P+'output-locks.json'),counter_lock=ref(C+'output-locks.json'),verified_direct_references=len(seen),verified_reference_digest=w.p.canonical_payload_sha256(sorted(seen.values(),key=lambda x:x['path'])),facts=w.current_facts(prepared),effective_bilingual_basis=dict(current_bilingual_approved=basis['current_bilingual_approved'],local_chains=len(basis['current_local_m7_chains']),changed_paths=basis['changed_paths'],new_m6_approval=basis['new_m6_approval']),canonical=canonical,canonical_members=sorted(members),history_only_reader_changed=history_drift,actual_reader=dict(row_counts=dict(counts),chapters=len(chapters),metadata=len(meta),html_digest=html_digest,chapter_end_origins=ce,deferred_origins=deferred,exact_originals=original,default_external_displays=external,silent_origins=silent,wrong_hash_and_unbound_original_rejections=negative_chapter,corrupted_bound_original_rejections=changed_original_rejected),formal_outputs_written=False,receipts_written=False,limitations='A independently checked current identities, original validators, fresh canonical bytes, all chapter reader output and named query classes. Exact seven-A combination is inherited from verified P/C complete recompositions and read accepted A judgments; no third reconstruction or fresh whole-book bilingual review claimed. No MASTER verdict.')
save('machine-evidence.json',report)
print(json.dumps(report,ensure_ascii=False,indent=2))
