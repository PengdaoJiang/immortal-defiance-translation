"""Independent M7 final-QA C exact-input and actual-reader checks. No formal writes."""
from pathlib import Path
import sys,json,hashlib,importlib.util,collections,datetime,html,re
ROOT=Path.cwd().resolve()
OUT=Path(__file__).resolve().parent
assert OUT==ROOT/'data/editorial/m7/final-qa/counter/job-01'
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'data/editorial/m7/technical/final-reception'))
import write_steps as w
from scripts import read_master_chapter as reader
from scripts.master_note_text import note_digest,note_parts
from scripts.translation_presentation import PresentationError
TASK='/root/review_final_qa_astra'
P='data/editorial/m7/final-qa/producer/'
LOCK_SHA='E68CE7B14AEA6D55220293C15E200074E4FAC25078CD4392CE27C7561C959BFE'
checked={}
def digest(raw):return hashlib.sha256(raw).hexdigest().upper()
def ref(path):
 raw=(ROOT/path).read_bytes();return dict(path=path,bytes=len(raw),sha256=digest(raw))
def check(r):
 raw=(ROOT/r['path']).read_bytes();assert digest(raw)==r['sha256'].upper(),r['path'];assert 'bytes' not in r or len(raw)==r['bytes'],r['path'];checked[r['path']]=ref(r['path']);return raw
def load(path):return json.loads((ROOT/path).read_bytes())
def save(name,obj):
 with (OUT/name).open('x',encoding='utf-8',newline='\n') as f:json.dump(obj,f,ensure_ascii=False,indent=2);f.write('\n')
def formatted(value,origins):
 parts=note_parts(value)
 if len(parts)>1:return ''.join('<p>'+html.escape(t)+'</p>' for t in parts)
 s=html.escape(parts[0])
 if 'SU-000405-T0023' in origins and note_digest(value)=='9bfb9e25454bd6d8d67c410ee43595814f045abf9c15f327ce5945fbcb1195b6':
  return ''.join('<strong>'+v+'</strong>' if i%2 else v for i,v in enumerate(s.split('**')))
 return s
start=datetime.datetime.now(datetime.timezone.utc).isoformat()
lock=json.loads(check(dict(path=P+'output-locks.json',bytes=5992,sha256=LOCK_SHA)))
assert lock['task_id']=='/root/prepare_final_qa_p' and lock['frozen'] is True
for r in lock['outputs']:check(r)
manifest=json.loads(check(lock['input_manifest']))
for r in manifest['inputs']:check(r)
control=load(P+'final-qa-candidate.json');subject=w.p.governed_subject_sha256(control)
assert subject==lock['subject_sha256']=='F974FE575851EC1262FA91894DB0B8274ADFC11AA3CFCEC73C3C32EC86DE2258'
assert len(control['checks'])==6 and all(x['passed'] is True for x in control['checks'])
assert control['status']=='in-review' and all(control[k] is None for k in ['producer_receipt_id','review_receipt_id','adjudication_receipt_id'])
# Distinct upstream accepted roots are checked without editing or re-signing them.
for r in list(checked.values()):
 if '/reader-notes/' in r['path'] and r['path'].endswith('/output-locks.json'):
  v=load(r['path'])
  for o in v.get('outputs',v.get('files',[])):check(o)
head=w.a.head()
prepared=w.a.prepare_current(head,ref('scripts/novel_pipeline.py')['sha256'],successor=manifest['current_successors'])
assert all(prepared.checks.values()),prepared.checks
assert prepared.snapshot==manifest['translation_snapshot_sha256'] and prepared.current_tree==manifest['current_target_tree_sha256']
for r in checked.values():prepared.guard.add_ref(r)
members=w.bind_existing_master(prepared);canonical=w.canonical_readback(prepared,members)
assert canonical['valid'] and not canonical['complete'] and not canonical['receipt_chain_accepted']
print('Independent original-validator preparation and fresh canonical comparison passed.',flush=True)
# Exact seven-A composition, not a whole-book flag and not P's declared counts.
spec=importlib.util.spec_from_file_location('c_actual_assembly',ROOT/'data/editorial/m7/technical/reader-note-assembly/prepare.py')
asmb=importlib.util.module_from_spec(spec);spec.loader.exec_module(asmb)
oldread=asmb.read
assembly_reads=set()
def watched(path):
 data=oldread(path);assert prepared.guard.add(str(path))==data;assembly_reads.add(str(path));return data
asmb.read=watched
arows=[];holds=[];groups={}
for group,method in [('v01-v05',asmb.process_opening),('v06-v08',asmb.process_v06_v08),('v09',asmb.process_v09),('v10',asmb.process_v10),('v11',asmb.process_v11),('v12',asmb.process_v12),('v13',asmb.process_v13)]:
 selection,lk=asmb.FROZEN[group];asmb.locked(str(asmb.BASE/group/selection),str(asmb.BASE/group/lk));before=len(arows);method(arows,holds);groups[group]=len(arows)-before
segments,placements=asmb.selection_projection(arows)
assert not holds
assert load('data/editorial/m7/reader-notes.json')==dict(coverage='whole-book',segments=segments,placements=placements)
print('Exact selected seven-A object comparison passed.',flush=True)
lines=(ROOT/'build/master/immortal-defiance.bilingual.jsonl').read_text(encoding='utf-8').splitlines()
rows=[json.loads(s) for s in lines];byid={x['target_segment_id']:x for x in rows};positions={x['target_segment_id']:i for i,x in enumerate(rows)}
assert len(byid)==len(rows)==122799
counts=collections.Counter(x['kind'] for x in rows);assert counts==dict(metadata=23,**{'chapter-heading':2079},paragraph=120697)
chapters=collections.defaultdict(list);meta=[]
for line,row in zip(lines,rows):
 if row['kind']=='metadata':meta.append(line)
 else:chapters[row['target_segment_id'][:9]].append(line)
html_sha=[];deferred=0;originals=0;chapterends=0;displayed=0;silent=[];negatives=0
for uid,clines in chapters.items():
 page=reader.render_master_chapter(clines,uid).decode('utf-8');html_sha.append(dict(unit=uid,sha256=digest(page.encode())))
 if uid=='SU-001927':(OUT/'SU-001927-current.html').write_bytes(page.encode())
 localrows=[json.loads(s) for s in clines]
 for row in localrows:
  tid=row['target_segment_id'];values=row.get('reader_notes',[row['reader_note']] if 'reader_note' in row else [])
  assert all(formatted(v,[tid]) in page for v in values)
  displayed+=len(values)+len(row.get('chapter_end_reader_notes',[]))+len(row.get('released_reader_notes',[]))
  for value in row.get('chapter_end_reader_notes',[]):
   sha=note_digest(value);nid='chapter-note-'+tid+'-'+sha;body=formatted(value,[tid]);boundary=page.index('<section><h2>Chapter notes</h2>')
   assert body not in page[:boundary],tid
   assert page.count('id="'+nid+'"')==1 and page.index('id="'+nid+'"')>boundary
   assert 'href="#'+nid+'"' in page[:boundary]
   assert '--lookup-note '+tid+' --note-sha256 '+sha in page[:boundary]
   assert '<a href="#'+tid+'">'+tid+'</a>: '+body in page[boundary:]
   got=reader.lookup_master_note(clines,tid,sha).decode()
   assert '<aside>Note to '+tid+' (normally at chapter end): '+body+'</aside>' in got and got.count('<aside>')==1
   for mode in ('wrong-sha','original'):
    try:
     if mode=='wrong-sha':reader.lookup_master_note(clines,tid,'f'*64)
     else:reader.lookup_master_original(clines,tid,sha)
    except PresentationError:negatives+=1
    else:raise AssertionError((tid,mode,'should refuse'))
   chapterends+=1
  for r in row.get('reader_note_refs',[]):
   aft=r['after_target_id'];assert positions[tid]<positions[aft]
   other=byid[aft];matches=[v for v in other['released_reader_notes'] if v['reader_sha256']==r['reader_sha256']]
   assert len(matches)==1
   rel=matches[0];assert note_digest(rel['text'])==r['reader_sha256']
   o=[o for o in rel['origins'] if o['target_id']==tid];assert len(o)==1 and o[0]['source_ids']==row['source_ids']
   assert other['source_ids']==r['after_source_ids'] and o[0].get('original_sha256')==r.get('original_sha256')
   pair=[json.dumps(row,ensure_ascii=False),json.dumps(other,ensure_ascii=False)]
   got=reader.lookup_master_note(pair,tid,r['reader_sha256']).decode()
   assert '<aside>Note to '+tid+' (normally after '+aft+'): '+formatted(rel['text'],[tid])+'</aside>' in got
   if 'original_sha256' in r:
    value=reader.lookup_master_original(pair,tid,r['reader_sha256']);assert digest(value).lower()==r['original_sha256'] and value==rel['originals'][r['original_sha256']].encode();originals+=1
   local=reader._notes(row,[],None)
   assert formatted(rel['text'],[tid]) not in local
   if r.get('origin_marker') is False:
    assert '--lookup-note '+tid not in local;silent.append(tid)
   else:assert '--lookup-note '+tid+' --note-sha256 '+r['reader_sha256'] in local
   # Deliberately remove the reciprocal release origin; must fail, not silently return a nearby note.
   bad=json.loads(json.dumps(other));bad['released_reader_notes']=[v for v in bad['released_reader_notes'] if v['reader_sha256']!=r['reader_sha256']]
   if not bad['released_reader_notes']:bad.pop('released_reader_notes')
   try:reader.lookup_master_note([json.dumps(row),json.dumps(bad)],tid,r['reader_sha256'])
   except PresentationError:negatives+=1
   else:raise AssertionError((tid,'missing-release accepted'))
   deferred+=1
assert (chapterends,deferred,originals,displayed,len(silent))==(477,377,26,1640,9),(chapterends,deferred,originals,displayed,len(silent))
reader.render_master_metadata(meta)
assert sum(len(x.get('presentation',{}).get('spans',[])) for x in rows)==4
for tid in ['SU-000216-T0038','SU-000216-T0043']:
 row=byid[tid];assert reader.render_segment(row).count('<i data-start=')==len(row['presentation']['spans'])
embedded=['SU-002073-T0029','SU-002073-T0034','SU-002074-T0001']
for tid in embedded:
 row=byid[tid];formal=load('translation/en/units/'+tid[:9]+'.json');orig=next(x for x in formal['segments'] if x['target_segment_id']==tid)
 assert row['en']==orig['en'] and not any(k in row for k in ['reader_note','reader_notes','chapter_end_reader_notes','reader_note_refs'])
assert not any(k in byid['SU-001997-T0049'] for k in ['reader_note','reader_notes','chapter_end_reader_notes','reader_note_refs'])
assert any(k in byid['SU-002065-T0022'] for k in ['reader_note','reader_notes'])
assert '</strong>' in reader.render_master_chapter(chapters['SU-000405'],'SU-000405').decode()
expected_cross={'SU-000369-T0049':'SU-000374-T0018','SU-000436-T0005':'SU-001908-T0018','SU-001297-T0021':'SU-002056-T0030','SU-001376-T0026':'SU-002055-T0031','SU-001948-T0054':'SU-001949-T0023'}
for tid,aft in expected_cross.items():assert any(x['after_target_id']==aft for x in byid[tid]['reader_note_refs'])
for r in list(checked.values()):check(r)
prepared.guard.verify();w.a.require_head(head);assert members==w.master_members(prepared.guard)
report=dict(task_id=TASK,role='counter-reviewer',started_at=start,finished_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),checked_head=head,producer_lock=ref(P+'output-locks.json'),producer_subject_sha256=subject,exact_direct_references_verified=len(checked),reference_inventory_digest=w.p.canonical_payload_sha256(sorted(checked.values(),key=lambda x:x['path'])),facts=w.current_facts(prepared),inherited_M6_state=prepared.upstream['state'],effective_bilingual_basis=prepared.translation['current_approval_basis'],canonical_rebuild=canonical,canonical_members=sorted(members),seven_A_composition=dict(equal=True,segments=len(segments),placements=len(placements),holds=holds,group_physical_rows=groups,actual_assembly_read_files=len(assembly_reads)),actual_reader=dict(counts=dict(counts),chapters=len(chapters),metadata=len(meta),all_html_digest=w.p.canonical_payload_sha256(html_sha),chapter_end_origins=chapterends,deferred_lookups=deferred,exact_originals=originals,default_external_displays=displayed,silent_origins=silent,negative_cases=negatives,cross_release_assertions=expected_cross,embedded_source_notes_preserved=embedded,italic_spans=4),formal_outputs_written=False,receipts_written=False,accepted_by_C_A=False)
# Do not mirror the full inherited package report; record only current chain summary.
basis=report['effective_bilingual_basis'];report['effective_bilingual_basis']={k:basis[k] for k in ['current_bilingual_approved','changed_paths','new_m6_approval']};report['effective_bilingual_basis']['local_chains']=len(basis['current_local_m7_chains'])
save('machine-evidence.json',report)
save('input-manifest.json',dict(task_id=TASK,stage='M7',scope_id='MASTER',role='counter-reviewer',source_critical_sha256=manifest['source_critical_sha256'],translation_snapshot_sha256=manifest['translation_snapshot_sha256'],checked_head=head,inputs=[ref(P+'output-locks.json'),ref(P+'final-input-manifest.json'),ref(P+'producer-dossier.md'),ref(P+'final-qa-candidate.json'),ref('scripts/read_master_chapter.py'),ref('scripts/novel_pipeline.py'),ref('data/editorial/m7/technical/final-reception/check_current.py'),ref('data/editorial/m7/technical/final-reception/write_steps.py'),ref('data/editorial/m7/technical/reader-note-assembly/prepare.py'),ref(str((OUT/'check_current_candidate.py').relative_to(ROOT)).replace('\\','/'))],exact_effective_dependencies='All final-P manifest references and selected role output roots were read and hash-verified; necessary domain originals remain at those references, not duplicated in C.',verified_reference_count=len(checked),verified_reference_inventory_digest=report['reference_inventory_digest']))
print(json.dumps(report,ensure_ascii=False,indent=2))