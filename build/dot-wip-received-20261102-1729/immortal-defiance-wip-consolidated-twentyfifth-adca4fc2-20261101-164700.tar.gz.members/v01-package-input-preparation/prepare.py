#!/usr/bin/env python3
"""Read-only TR-V01 inventory using retained source caches and existing validator."""
from __future__ import annotations
import csv, hashlib, io, json, sys, tempfile
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
sys.dont_write_bytecode = True
ROOT = Path(sys.argv[1]).resolve()
OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'scripts'))
import novel_pipeline as np

def identity(path):
    p = ROOT / path
    h = hashlib.sha256()
    with p.open('rb') as f:
        for block in iter(lambda: f.read(1024*1024), b''):
            h.update(block)
    return {'path':path, 'sha256':h.hexdigest().upper(), 'bytes':p.stat().st_size}

def save(name, obj):
    p = OUT / name
    p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    b=p.read_bytes()
    return {'path':str(p), 'sha256':hashlib.sha256(b).hexdigest().upper(),'bytes':len(b)}

plan_path='data/editorial/translation-volume-plan.tsv'
with (ROOT/plan_path).open(encoding='utf-8',newline='') as f:
    raw_plan=next(r for r in csv.DictReader(f,delimiter='\t') if r['checkpoint_id']=='TR-V01')
assert raw_plan['first_source_unit']=='SU-000001' and raw_plan['last_source_unit']=='SU-000056'
ids=[f'SU-{n:06d}' for n in range(1,57)]
assert int(raw_plan['expected_units'])==56 and int(raw_plan['expected_paragraphs'])==1951
units_path='data/source/history/source-units-8E0A7047DCB2.jsonl'
paragraphs_path='data/source/history/paragraphs-BFB1F7BD9B4C.jsonl'
units=[]
with (ROOT/units_path).open(encoding='utf-8') as f:
    for line in f:
        if len(units)==56: break
        units.append(np.SourceUnit(**json.loads(line)))
assert [u.source_unit_id for u in units]==ids and all(u.volume_id=='V01' for u in units)
paragraphs=[]
with (ROOT/paragraphs_path).open(encoding='utf-8') as f:
    for line in f:
        if len(paragraphs)==1951: break
        p=np.Paragraph(**json.loads(line))
        assert p.source_unit_id in ids
        assert np.sha256_text(p.zh_critical)==p.critical_sha256
        paragraphs.append(p)
by_unit=Counter(p.source_unit_id for p in paragraphs)
for u in units:
    own=[p for p in paragraphs if p.source_unit_id==u.source_unit_id]
    assert by_unit[u.source_unit_id]==u.paragraph_count
    assert [p.paragraph_id for p in own]==[f'{u.source_unit_id}-P{n:04d}' for n in range(1,u.paragraph_count+1)]
assert sum(by_unit.values())==1951
scope={'scope_id':'TR-V01','kind':'volume','volume_id':'V01','source_unit_ids':ids}
corpus=np.Corpus(volumes=[],units=units,paragraphs=paragraphs,paratext_paragraphs=[],coverage={})

status_path='data/alignment/status.tsv'
with (ROOT/status_path).open(encoding='utf-8',newline='') as f:
    reader=csv.DictReader(f,delimiter='\t'); header=reader.fieldnames
    rows=[r for r in reader if r['source_unit_id'] in ids]
assert len(rows)==56 and len({r['source_unit_id'] for r in rows})==56
rows.sort(key=lambda r: ids.index(r['source_unit_id']))
assert [r['source_unit_id'] for r in rows]==ids
status_text=io.StringIO(newline='')
w=csv.DictWriter(status_text,fieldnames=header,delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(rows)
selected_status=status_text.getvalue().encode('utf-8')
# This is a scoped validation input, not a second formal status ledger.
(OUT/'status-selected.tsv').write_bytes(selected_status)

with tempfile.TemporaryDirectory(prefix='validate-v01-',dir=OUT) as temp:
    linked=Path(temp)/'units'; linked.mkdir()
    for source_id in ids:
        (linked/(source_id+'.json')).symlink_to(ROOT/'translation/en/units'/f'{source_id}.json')
    report=np.validate_translation_units(corpus,translation_dir=linked,status_path=OUT/'status-selected.tsv',validation_only=True)
assert report['valid'], report['errors']
assert not report['warnings'],report['warnings']
assert report['translation_files']==56 and report['status_counts']=={'draft':56}
assert all(r['complete_source_coverage'] and r['empty_english_segments']==0 and r['title_translated'] for r in report['files'])
assert sum(r['source_paragraphs_covered'] for r in report['files'])==1951

files=[]; documents=[]
for u in units:
    rel=f'translation/en/units/{u.source_unit_id}.json'
    record=identity(rel)
    d=np.load_json(ROOT/rel)
    assert d['source_unit_id']==u.source_unit_id and d['source_critical_sha256']==u.critical_sha256
    assert d['status']=='draft'
    files.append({**record,'source_critical_sha256':u.critical_sha256,'paragraph_count':u.paragraph_count})
    documents.append(d)
subject=np.translation_work_package_subject_sha256(milestone_id='M5',scope=scope,documents=documents)

# Only a completed, verified M4 installation can enter the final input candidate.
install_path='data/editorial/history/m5-local-successors-20261025/dot-next-locals-m4-install-20261028.json'
install=np.load_json(ROOT/install_path)
assert install['state']=='returned: standard M4 complete and existing pilot/style gates verified'
assert install['actual_summary']['valid'] and install['actual_summary']['pilot_complete'] and install['actual_summary']['style_complete']
assert not install['actual_summary']['errors']
gate_path='data/editorial/gate.json';gate=np.load_json(ROOT/gate_path)
for name in ['pilot_translation_approved','style_guide_frozen']:
    assert install['actual_gate_check']['verified'][name] is True
    assert gate['editorial_decisions'][name] is True
    for item in gate['artifact_locks'][name]:
        assert item['sha256']==identity(item['path'])['sha256'],item
    for item in install['actual_gate_check']['details'][name]:
        assert item['matches'] is True
        assert item['expected_sha256']==item['actual_sha256']==identity(item['path'])['sha256'],item
for path in ['data/editorial/pilot-approval.json','data/editorial/style-freeze.json',gate_path,'data/editorial/m3-english-naming-snapshot.json','data/nomenclature/manifest.json']:
    assert install['after'][path]==identity(path)['sha256'],path
actual_return=identity(install['actual_return']['path'])
assert actual_return==install['actual_return']
pilot=np.load_json(ROOT/'data/editorial/pilot-approval.json');style=np.load_json(ROOT/'data/editorial/style-freeze.json')
assert pilot['status']=='approved' and style['status']=='frozen'
assert style['pilot_approval_sha256']==identity('data/editorial/pilot-approval.json')['sha256']
assert style['style_guide_sha256']==identity('docs/editorial/translation-style-guide.md')['sha256']
assert style['taste_profile_sha256']==identity('docs/editorial/taste-profile.md')['sha256']
assert style['nomenclature_manifest_sha256']==pilot['nomenclature_manifest_sha256']==identity('data/nomenclature/manifest.json')['sha256']
assert style['termbase_manifest_sha256']==identity('data/termbase/corpus-manifest.json')['sha256']
assert pilot['source_critical_sha256']==install['actual_summary']['source_critical_sha256']

package_path='data/editorial/translation-work-packages.json'
package=next(p for p in np.load_json(ROOT/package_path)['packages'] if p['scope_id']=='TR-V01')
assert package['m5']['status']=='not-started' and package['m5']['producer_receipt_id'] is None
assert package['m6']['status']=='not-started'

core_inputs=[
 'docs/workflow/translation-production.md',plan_path,
 'data/source/history/zh-critical-B180D6461297.txt',units_path,paragraphs_path,
 'data/editorial/m3-english-naming-snapshot.json','data/nomenclature/manifest.json',
 'data/termbase/corpus-manifest.json','docs/editorial/translation-style-guide.md','docs/editorial/taste-profile.md',
 'data/editorial/pilot-approval.json','data/editorial/style-freeze.json',gate_path,install_path,
]
input_records=[identity(p) for p in core_inputs]
assert next(r for r in input_records if r['path']==units_path)['sha256']=='8E0A7047DCB2B6A968360736C9C8F6B8F2CE8A27A87B0ECB0BE37D7A449E6141'
assert next(r for r in input_records if r['path']==paragraphs_path)['sha256']=='BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD'
assert next(r for r in input_records if r['path'].endswith('zh-critical-B180D6461297.txt'))['sha256']==pilot['source_critical_sha256']

manifest={
 'schema_version':1,
 'artifact':'TR-V01 M5 exact volume input preparation',
 'prepared_by':'/root',
 'mechanical_preparer_task_id':'/root/prepare_v01_package_input',
 'prepared_at_utc':datetime.now(timezone.utc).isoformat(),
 'proposed_domain_path':'data/editorial/m5/local-20261028/v01-eight/volume-input-manifest.json',
 'scope':scope,
 'm5_subject_sha256':subject,
 'subject_method':'scripts/novel_pipeline.py::translation_work_package_subject_sha256(milestone_id="M5", scope=exact membership, documents=56 actual JSON documents in source order)',
 'summary':{'expected_units':56,'formal_draft_units':56,'expected_paragraphs':1951,'covered_paragraphs':1951,'nonempty_english_segments':sum(x['nonempty_english_segments'] for x in report['files']),'empty_english_segments':0,'source_hash_mismatches':0,'unknown_paragraph_ids':0,'backward_alignments':0,'missing_status_rows':0,'required_chapter_titles':sum(bool(u.title_zh) for u in units),'required_chapter_titles_present':True},
 'inputs':input_records,
 'scoped_status_evidence':{'source_path':status_path,'selection':'TR-V01 source_unit_ids in source order; original rows, standard header, UTF-8/LF TSV','selected_rows':56,'selected_tsv_sha256':hashlib.sha256(selected_status).hexdigest().upper(),'selected_tsv_bytes':len(selected_status),'note':'Scoped rows are checked by the existing validator. The full mutable ledger is not a permanent raw-hash dependency of this volume input.'},
 'm4_installation':{'state':install['state'],'finished_at':install['finished_at'],'pilot_translation_approved_verified':True,'style_guide_frozen_verified':True,'current_pilot_style_gate_locks_match':True,'actual_return':actual_return,'actual_return_use':'Exact installation-return provenance verified now; the durable installation record is the retained summary/input, not a new dependency on a replayed full build.'},
 'work_package_observation':{'path':package_path,'scope_id':'TR-V01','m5_status':'not-started','m6_status':'not-started','note':'No receipt allocated or registered. Root alone may register one M5 producer after the actual producer confirms the final exact volume dossier/input; no M6 chain.'},
 'metadata_boundary':{'unit_chapter_titles':'All required source chapter titles are translated. SU-000052 has no source title and its empty English title is not an omission. SU-000054 declared 63; SU-000055 declared 64-70; SU-000056 declared 71 are source facts, not stable-SU renumbering errors.','volume_heading_and_paratext':'Separate TR-META scope; not incorporated into this TR-V01 subject.','metadata_translation_path':'translation/en/metadata.json','metadata_translation_present':(ROOT/'translation/en/metadata.json').exists(),'whole_book_m5_accepted':False},
 'limits':'Mechanical inventory/coverage/title/source/status and completed M4 input binding only. No new literary judgment, no claim of a new full-volume bilingual reread, no per-unit P/C/A, no package-produced transition, no M5 PROJECT acceptance, no M6/M7.',
 'files':files,
}
qa={'schema_version':1,'scope':scope,'m5_subject_sha256':subject,'validator':'scripts/novel_pipeline.py::validate_translation_units(..., validation_only=True)','checked_source_units':56,'checked_source_paragraphs':1951,'source_cache_read_scope':'Only the first 56 source-unit objects and first 1951 paragraph objects were parsed; full retained files were streamed only for exact raw SHA-256. No baseline rebuild, full-book segmentation or all-book target scan.','report':report,'m4_installation_verified':True,'metadata_boundary':manifest['metadata_boundary']}
records=[save('volume-input-manifest.json',manifest),save('mechanical-qa.json',qa)]
inventory=io.StringIO(newline='');w=csv.DictWriter(inventory,fieldnames=['path','sha256','bytes','source_critical_sha256','paragraph_count'],delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(files)
(OUT/'volume-files.tsv').write_text(inventory.getvalue(),encoding='utf-8')
for name in ['volume-files.tsv','status-selected.tsv']:
 p=OUT/name;b=p.read_bytes();records.append({'path':str(p),'sha256':hashlib.sha256(b).hexdigest().upper(),'bytes':len(b)})
# Detect changes to selected formal files while preparing, without touching them.
for row in files:
 assert identity(row['path'])=={k:row[k] for k in ['path','sha256','bytes']}
for row in input_records:
 assert identity(row['path'])==row
print(json.dumps({'subject_sha256':subject,'files':records,'formal_unit_bytes':sum(r['bytes'] for r in files),'chapter_title_count':manifest['summary']['required_chapter_titles'],'metadata_present':manifest['metadata_boundary']['metadata_translation_present'],'special_units':[{'unit':u.source_unit_id,'declared_start':u.declared_start,'declared_end':u.declared_end,'paragraphs':u.paragraph_count,'title_zh':u.title_zh,'chapter_title_en':d['chapter_title_en'],'raw_sha256':r['sha256']} for u,d,r in zip(units,documents,files) if u.source_unit_id in ['SU-000047','SU-000052','SU-000054','SU-000055','SU-000056']]},ensure_ascii=False,indent=2))
