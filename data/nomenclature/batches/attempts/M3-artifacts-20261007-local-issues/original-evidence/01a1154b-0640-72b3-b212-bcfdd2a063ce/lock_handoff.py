"""Hash-only local handoff: no naming, corpus editing, subject or root writes."""
import csv, datetime, hashlib, json, re
from read_artifacts import ROOT, OLD, JOB
from select_reading import INHERITED, corpus, anchor
from inventory import D, DONE

def lock(p):
    return {'path':p.relative_to(ROOT).as_posix(), 'sha256':hashlib.sha256(p.read_bytes()).hexdigest().upper(), 'bytes':p.stat().st_size}

def rows(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))

if __name__ == '__main__':
    dest=JOB/'handoff-locks.json'
    assert not dest.exists(), 'Frozen handoff already exists; refuse overwrite'
    identity=json.loads((JOB/'stdout.jsonl').open(encoding='utf-8').readline())
    assert identity=={'type':'thread.started','thread_id':'01a1154b-0640-72b3-b212-bcfdd2a063ce'}
    oldlocks=rows(OLD/'input-locks.json')
    fixed=[r for r in oldlocks['root_inputs'] if r['path'] in {
        'build/zh-critical.txt','build/manifests/paragraphs.jsonl',
        'data/editorial/m2-chinese-nomenclature-snapshot.json',
        'build/cli-construction/m3-first-production-20261006-a/job-01/m3-active-index.jsonl'}]
    for r in fixed:
        assert lock(ROOT/r['path'])['sha256']==r['sha256'], r['path']
    snap=rows(ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json')
    assert snap['chinese_projection_sha256']=='F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C'
    assert lock(OLD/'artifact-inputs.json')['sha256']=='F6D791AC3DF20704207B390D9610D349093CA81D3CC8A26BBE3F298371FE2029'
    item_ids={int(r['item_id'][4:]) for r in D['items']}
    current=list(csv.DictReader((ROOT/'data/nomenclature/items.tsv').open(encoding='utf-8-sig'),delimiter='\t'))
    current_artifacts={int(r['item_id'][4:]) for r in current if r['kind']=='artifact'}
    indexpath=ROOT/'build/cli-construction/m3-first-production-20261006-a/job-01/m3-active-index.jsonl'
    active={int(r['item_id'][4:]) for r in map(json.loads,indexpath.read_text(encoding='utf-8').splitlines()) if r['current_kind']=='artifact'}
    assert active==current_artifacts
    oldtext=(OLD/'artifact-naming.md').read_text(encoding='utf-8')
    owntext=(JOB/'artifact-naming.md').read_text(encoding='utf-8')
    oldids={int(m.group(1)) for m in re.finditer(r'(?m)^(?:### |\| )NOM-0*(\d+) ',oldtext)}
    ownids={int(m.group(1)) for m in re.finditer(r'(?m)^\| (?:NOM-0*)?(\d+) ',owntext)}
    assert len(item_ids)==316 and item_ids==DONE==active==oldids|ownids
    assert len(oldids)==121 and len(ownids)==195 and not oldids&ownids
    assert len(D['forms'])==85
    ownread=['dan-finish-reading.json','swords-new.json','swords-supplement-new.json','armor-focused-new.json','armor-supplement-new.json','armor-armguard-new.json','bone-stele-new.json','symbols-new.json','symbols-supplement-new.json','symbols-ellipsis-new.json','stone-wood-new.json','stone-wood-ellipsis-new.json','puppets-new.json','puppets-ellipsis-new.json','smaller-weapons-new.json','smaller-weapons-ellipsis-new.json','general-artifacts-new.json','closing-early-new.json','registered-residue-reading.json']
    source={r['anchor']:r['text'] for r in corpus()}
    checked=set()
    for p in [OLD/f for f in INHERITED]+[JOB/f for f in ownread]:
        for r in rows(p):
            a=anchor(r); t=r.get('text',r.get('zh_critical'))
            assert source.get(a)==t, (p.name,a)
            checked.add(a)
    oldfiles=['artifact-naming.md','artifact-inputs.json','input-locks.json','artifact-retrieval.json','dan-pellets-new-reading.json','warwick-liu-2024-source.pdf','pregadio-elixirs-alchemy.pdf']+INHERITED
    rootfiles=[r['path'] for r in fixed]+['AGENTS.md','docs/workflow/nomenclature-research.md','data/nomenclature/schema.md','data/cli-construction/m3-artifacts-complete-producer-20261007.txt','build/manifests/source-units.jsonl','build/manifests/paratext.jsonl','build/cli-construction/root-m2-install-20261007-q/installation-result.json','build/cli-construction/m3-reviewed-representation-20261007-n/job-02/item-choices.jsonl','build/cli-construction/m3-reviewed-representation-20261007-n/job-02/derived-use-routing.jsonl','build/cli-construction/m3-reviewed-representation-20261007-n/job-02/handoff-locks.json']
    unused={'armor-all.json','armor-new.json','stone-wood-supplement-all.json','stone-wood-supplement-new.json'}
    outfiles=[p for p in JOB.iterdir() if p.is_file() and p.suffix in {'.py','.json','.md'} and p.name not in unused|{'prompt.txt','request.json','result.md','handoff-locks.json'}]
    report={'status':'frozen-complete-producer-handoff-not-accepted','task_id':identity['thread_id'],'prior_producer_task_id':oldlocks['task_id'],'identity_evidence':'This job stdout.jsonl first thread.started; host maintained, not rewritten or final-hash locked.','frozen_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':{'active_artifacts':316,'registered_forms':85,'inherited_final_choices':121,'current_final_choices':195,'item_ids':sorted(r['item_id'] for r in D['items'])},'effective_output_order':[lock(OLD/'artifact-naming.md'),lock(JOB/'artifact-naming.md')],'consumption':'Prior first ten batches plus current explicit overrides and batches 11-18; current final consistency section resolves provisional wording. Prior batch 11 is fully superseded. No identifier merges.','fixed_chinese_projection_sha256':snap['chinese_projection_sha256'],'inputs':[lock(ROOT/p) for p in rootfiles]+[lock(OLD/p) for p in oldfiles],'outputs':[lock(p) for p in sorted(outfiles)],'reading':{'prior_navigation_arrays':INHERITED,'prior_dan_object_ownership':'1-1470 prior P;1471-2065 current P; full stored array is checked for source fidelity only','prior_dan_new_inherited_indices':[1,380],'current_completed_navigation_arrays':ownread,'overlap_note':'Array counts overlap; no sum is a personal or exclusive reading count. Original first-two-batch exact retrieval selectors and all contextual ranges are documented in the literary dossiers.','not_consumed_as_read':sorted(unused),'prior_608_dan_boundary_exclusions':'Inherited bounded lexical exclusions, not exhaustively read.','source_fidelity_checked_distinct_anchors':len(checked)},'verification':{'item_set_equal':True,'six_test_heading_coverage':316,'all_checked_navigation_text_matches_current_source':True,'automated_literary_acceptance':False,'formal_pipeline_run':False,'formal_subject_written':False,'formal_receipt_written':False,'m3_accepted':False}}
    dest.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'handoff':lock(dest),'effective_outputs':report['effective_output_order'],'verified_artifacts':316,'forms':85,'source_fidelity_distinct_anchors':len(checked)},ensure_ascii=False))
