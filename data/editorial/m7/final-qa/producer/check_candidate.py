"""P-owned read-only checks of the exact final M7 canonical candidate. Writes only this P evidence directory."""
from pathlib import Path
import sys,json,hashlib,importlib.util,collections,datetime,subprocess,html
ROOT=Path(__file__).resolve().parents[5]
OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
sys.path.insert(0,str(ROOT/'data/editorial/m7/technical/final-reception'))
import write_steps as w
from scripts import read_master_chapter as reader
from scripts.master_note_text import note_digest,note_parts
p=w.p; a=w.a

def ref(name):
    raw=(ROOT/name).read_bytes()
    return {'path':name,'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest().upper()}
def save(name,value):
    path=OUT/name
    if path.exists(): raise RuntimeError('Refuse overwrite '+str(path))
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
def refs(o):
    if isinstance(o,dict):
        if isinstance(o.get('path'),str) and isinstance(o.get('sha256'),str): yield o
        for v in o.values(): yield from refs(v)
    elif isinstance(o,list):
        for v in o: yield from refs(v)

def main():
    started=datetime.datetime.now(datetime.timezone.utc).isoformat()
    result_name='data/editorial/m7/reader-notes/reception/canonical-render-result.json'
    result_ref=ref(result_name); result=json.loads((ROOT/result_name).read_bytes())
    request=json.loads((ROOT/result['request']['path']).read_bytes())
    expected_selection='BE78B08112F0E8FCBE095765F452F1B530BF780412AEB3799F2F6217307DCEA5'
    expected_checksum='E44CD74E8870FF657C3A1C64A471DF0DDD878891A81852ECED18DF686AF9B5C1'
    assert ref('data/editorial/m7/reader-notes.json')['sha256']==expected_selection
    assert ref('data/editorial/local-master-checksums.json')['sha256']==expected_checksum
    head=a.head()
    prepared=a.prepare_current(head,next(r['sha256'] for r in result['code'] if r['path']=='scripts/novel_pipeline.py'),successor=request['current_successors'])
    guard=prepared.guard
    for r in [result_ref,result['request'],*result['code'],*result['outputs'],*request['inputs']['selection_evidence']]: guard.add_ref(r)
    assert all(prepared.checks.values()),prepared.checks
    assert prepared.snapshot==result['facts']['translation_snapshot_sha256']=='9140D45C3BAE345CA67331DBB1DCAA0E275A011364C59B9E675ED9E5DB01A809'
    assert prepared.current_tree==result['facts']['current_target_tree_sha256']
    members=w.bind_existing_master(prepared)
    canonical=w.canonical_readback(prepared,members)
    print('Current corpus, current approval and independent canonical rebuild verified.',flush=True)
    # Reconstruct the exact already-adjudicated selection in memory, not a new selection.
    assembly_path='data/editorial/m7/technical/reader-note-assembly/prepare.py'
    guard.add(assembly_path)
    spec=importlib.util.spec_from_file_location('qa_selected_assembly',ROOT/assembly_path)
    assembly=importlib.util.module_from_spec(spec);spec.loader.exec_module(assembly)
    old_read=assembly.read
    def watched_read(path):
        raw=old_read(path); assert guard.add(str(path))==raw; return raw
    assembly.read=watched_read
    rows=[]; holds=[]; group_counts={}
    methods={'v01-v05':assembly.process_opening,'v06-v08':assembly.process_v06_v08,'v09':assembly.process_v09,'v10':assembly.process_v10,'v11':assembly.process_v11,'v12':assembly.process_v12,'v13':assembly.process_v13}
    for group,method in methods.items():
        selection,lock=assembly.FROZEN[group]
        assembly.locked(str(assembly.BASE/group/selection),str(assembly.BASE/group/lock))
        before=len(rows);method(rows,holds);group_counts[group]=len(rows)-before
    segments,placements=assembly.selection_projection(rows)
    selection=json.loads(guard.add('data/editorial/m7/reader-notes.json'))
    assert selection=={'coverage':'whole-book','segments':segments,'placements':placements},'Final selection differs from exact seven-A composition'
    assert not holds,holds
    print('Exact seven-A selection composition verified.',flush=True)
    # Read actual installed canonical JSONL, independently count and traverse all reader shapes.
    canonical_lines=(ROOT/'build/master/immortal-defiance.bilingual.jsonl').read_text(encoding='utf-8').splitlines()
    records=[json.loads(line) for line in canonical_lines]
    by_id={r['target_segment_id']:r for r in records};assert len(by_id)==len(records)
    counts=collections.Counter(r['kind'] for r in records)
    assert counts=={'metadata':23,'chapter-heading':2079,'paragraph':120697},counts
    positions={r['target_segment_id']:i for i,r in enumerate(records)}
    chapters={}; metadata=[]
    for line,row in zip(canonical_lines,records):
        if row['kind']=='metadata':metadata.append(line)
        else: chapters.setdefault(row['target_segment_id'][:9],[]).append(line)
    html_digests=[]; lookup_count=0; original_count=0; silent=[]; external=0; releases=0
    for uid,lines in chapters.items():
        raw=reader.render_master_chapter(lines,uid)
        html_digests.append({'unit':uid,'sha256':hashlib.sha256(raw).hexdigest().upper()})
        if uid in {'SU-000216','SU-000405','SU-001122','SU-001927','SU-002073','SU-002074'}:
            # Bounded actual-reader witnesses, not a second canonical master.
            dest=OUT/(uid+'.html')
            if dest.exists():raise RuntimeError('Refuse overwrite witness')
            dest.write_bytes(raw)
    reader.render_master_metadata(metadata)
    for row in records:
        target=row['target_segment_id'];rs=row.get('released_reader_notes',[])
        external+=len(row.get('reader_notes',[]))+int('reader_note' in row)+len(row.get('chapter_end_reader_notes',[]))+len(rs)
        releases+=len(rs)
        rr,_=reader._deferred(row)
        for rr0 in rr:
            after=rr0['after_target_id'];assert positions[target]<positions[after]
            # These are the exact actual origin/release rows in their proven full-stream order.
            pair=[json.dumps(row,ensure_ascii=False),json.dumps(by_id[after],ensure_ascii=False)]
            reader.lookup_master_note(pair,target,rr0['reader_sha256']);lookup_count+=1
            if 'original_sha256' in rr0:
                value=reader.lookup_master_original(pair,target,rr0['reader_sha256'])
                assert hashlib.sha256(value).hexdigest()==rr0['original_sha256'];original_count+=1
            if rr0.get('origin_marker') is False:
                silent.append(target)
                single=reader._notes(row,[],{})
                assert '--lookup-note '+target not in single,'silent origin rendered a lookup marker'
    assert len(silent)==9 and len(set(silent))==9,silent
    expected_silent=['SU-000923-T0009','SU-000923-T0019','SU-000924-T0057','SU-000927-T0042','SU-000929-T0041','SU-000959-T0037','SU-000961-T0046','SU-000962-T0076','SU-000979-T0004']
    assert sorted(silent)==sorted(expected_silent)
    exact_releases={'SU-000369-T0049':'SU-000374-T0018','SU-000436-T0005':'SU-001908-T0018','SU-001297-T0021':'SU-002056-T0030','SU-001376-T0026':'SU-002055-T0031','SU-001948-T0054':'SU-001949-T0023'}
    for tid,after in exact_releases.items(): assert any(r['after_target_id']==after for r in by_id[tid]['reader_note_refs'])
    styled=[r for r in records if 'presentation' in r]
    assert [r['target_segment_id'] for r in styled]==['SU-000216-T0038','SU-000216-T0043']
    assert sum(len(r['presentation']['spans']) for r in styled)==4
    for row in styled:
        rendered=reader.render_segment(row)
        assert rendered.count('<i data-start=')==len(row['presentation']['spans'])
        formal=json.loads((ROOT/f"translation/en/units/{row['target_segment_id'][:9]}.json").read_bytes())
        original=next(r for r in formal['segments'] if r['target_segment_id']==row['target_segment_id'])
        assert row['en']==original['en'] and row['presentation']==original['presentation']
    assert '<strong>' in (OUT/'SU-000405.html').read_text(encoding='utf-8')
    embedded=['SU-002073-T0029','SU-002073-T0034','SU-002074-T0001']
    for tid in embedded:
        row=by_id[tid];formal=json.loads((ROOT/f'translation/en/units/{tid[:9]}.json').read_bytes())
        original=next(r for r in formal['segments'] if r['target_segment_id']==tid)
        assert row['en']==original['en'] and not any(k in row for k in ['reader_note','reader_notes','chapter_end_reader_notes'])
    assert external==1640,external
    # Suppressed and new/replaced notes are selected through actual A, not original note-key presence.
    suppressed=by_id['SU-001997-T0049'];assert not any(k in suppressed for k in ['reader_note','reader_notes','chapter_end_reader_notes','reader_note_refs'])
    assert 'reader_note' in by_id['SU-002065-T0022'] or 'reader_notes' in by_id['SU-002065-T0022']
    guard.verify();a.require_head(head)
    assert members==w.master_members(guard)
    chain=prepared.translation['current_approval_basis']
    report={'task_id':'/root/prepare_final_qa_p','role':'producer','scope':'M7/MASTER final QA of exact frozen candidate; not approval by C/A','started_at':started,'finished_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'checked_head':head,'canonical_render_result':result_ref,'facts':w.current_facts(prepared),'inherited_M6_state':prepared.upstream['state'],'effective_bilingual_basis':{'current_bilingual_approved':chain['current_bilingual_approved'],'local_chains':len(chain['current_local_m7_chains']),'changed_paths':chain['changed_paths'],'new_m6_approval':chain['new_m6_approval']},'actual_canonical_validation_before_final_QA_reception':canonical,'canonical_rebuild_equal':True,'recursive_master_members':sorted(members),'selection_composition':{'exact_seven_A_combination':True,'segments':len(segments),'placements':len(placements),'holds':holds,'group_physical_rows':group_counts},'actual_reader':{'record_counts':dict(counts),'all_chapters_rendered':len(chapters),'metadata_items_rendered':len(metadata),'html_witnesses':6,'html_digests_aggregate':p.canonical_payload_sha256(html_digests),'external_default_displays':external,'deferred_release_bodies':releases,'reciprocal_actual_origin_release_lookups':lookup_count,'exact_original_lookups':original_count,'silent_origin_targets':silent,'explicit_cross_chapter_release_assertions':exact_releases,'italic_spans':4,'emphasis_rendered':True,'embedded_source_uncertainties_unchanged':embedded,'suppressed_1997_note_absent':True,'new_2065_note_present':True},'errors':[],'formal_controls_written':False,'receipt_rows_written':False,'M7_MASTER_accepted':False}
    save('machine-evidence.json',report)
    # Compact necessary direct input set. Domain originals remain original, no whole-chain mirror.
    names=[result_name,result['request']['path'],'data/editorial/m7/reader-notes.json','data/editorial/local-master-checksums.json','data/editorial/translation-issues.tsv','data/governance/task-receipts.tsv','data/editorial/final-qa.json',assembly_path,'scripts/read_master_chapter.py','scripts/master_note_text.py','scripts/translation_presentation.py','data/editorial/m7/final-qa/producer/check_candidate.py']
    names+=list(members)+list(a.FIXED)+[v[0] for v in a.SOURCE.values()]+[r['path'] for r in result['code']]+[r['path'] for r in request['inputs']['selection_evidence']]
    for group in request['current_successors']:
        names.append(group['delta']['path'])
        names += [r['path'] for r in group['role_locks'].values()]
    names+=['data/editorial/m7/literary/producer/producer-dossier.md','data/editorial/m7/literary/counter/job-01/counter-review.md','data/editorial/m7/literary/adjudication/adjudication.md','data/editorial/m7/literary/su1740/producer/job-01/producer-dossier.md','data/editorial/m7/literary/su1740/counter/job-01/counter-review.md','data/editorial/m7/literary/su1740/adjudication/job-01/adjudication.md']
    manifest={'task_id':'/root/prepare_final_qa_p','stage':'M7','scope_id':'MASTER','source_critical_sha256':a.CRITICAL,'translation_snapshot_sha256':prepared.snapshot,'current_target_tree_sha256':prepared.current_tree,'checked_head':head,'inputs':[ref(n) for n in dict.fromkeys(names)],'current_successors':request['current_successors'],'reading_limits':'Seven final reader-note A judgments and effective two local en P/C/A chains read in full. Current complete source/target coverage and accepted inherited chain verified via original validators; no fresh whole-book literary reread claimed. Exact canonical bytes rebuilt in memory, all actual canonical chapter reader outputs exercised, actual reciprocal deferred lookups and originals verified. Stored presentation semantics and bounded HTML witnesses, not visual browser screenshot or all-format device certification.'}
    guard.verify();a.require_head(head)
    save('input-manifest.json',manifest)
    print(json.dumps(report,ensure_ascii=False,indent=2),flush=True)

if __name__=='__main__': main()