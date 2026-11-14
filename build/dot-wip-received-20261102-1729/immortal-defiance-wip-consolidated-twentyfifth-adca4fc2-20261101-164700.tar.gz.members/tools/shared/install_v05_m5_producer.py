#!/usr/bin/env python3
"""Root-only, one-shot TR-V05 M5 candidate preparation/installation.

Default validates only; --prepare-manifest writes ONLY an external candidate.
Only root may use --execute after the actual producer freezes the exact inputs
and dossier. No ID allocation, literary judgment, full build, M6, or Git.
Reuses the existing V01/V02/V03/V04/metadata primitives and validators.
"""
from __future__ import annotations
import argparse
from collections import Counter
from copy import deepcopy
from datetime import datetime, timezone
import importlib.util
import json
from pathlib import Path
import re
import sys
import tempfile
from types import SimpleNamespace
sys.dont_write_bytecode = True

def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value

v = module('v05_v01_primitives', '[historical staging path omitted]')
m = module('v05_metadata_primitives', '[historical staging path omitted]')
v2 = module('v05_v02_primitives', '[historical staging path omitted]')
v3 = module('v05_v03_primitives', '[historical staging path omitted]')
v4 = module('v05_v04_primitives', '[historical staging path omitted]')
require, digest = v.require, v.digest
IDS = [f'SU-{n:06d}' for n in range(391, 458)]
PRODUCER = '/root/draft_su228_230_scenes'
NEW = [f'SU-{n:06d}' for n in range(455, 458)]
OLD = [x for x in IDS if x not in NEW]
V02_MANIFEST = 'data/editorial/m5/local-20261028/v02-119-125/volume-input-manifest-su112-successor.json'
V02_MANIFEST_SHA = '711E72A0B7274E9B3FB87063C57B43E9D5D8A1138AA70243990F7818429667E5'
V03_MANIFEST = 'data/editorial/m5/local-20261028/v03-180-184/volume-input-manifest-root-successor.json'
V03_MANIFEST_SHA = '1BA52D097D366B15BC274BE0A8DA53CD90BC56994D7E5592F6F305991264359D'
V03_REGISTRATION = 'data/editorial/m5/local-20261028/v03-180-184/producer-registration.md'
V03_LITERARY_DOSSIER = {'path':'data/editorial/m5/local-20261028/v03-180-184/volume-producer-dossier.md',
                        'sha256':'4A28D2C83A3C09EE0E776197543178B20E00901B5830158D517272EFE87EFD73','bytes':15975}
V04_MANIFEST = 'data/editorial/m5/local-20261028/v04-366-373/volume-input-manifest.json'
V04_MANIFEST_SHA = 'CD5FC85B559E150FF6F1B7048DA67A954E516127392361D2843DF13E7B91EFC0'
V04_REGISTRATION = 'data/editorial/m5/local-20261028/v04-366-373/producer-registration.md'
V04_LITERARY_DOSSIER = {'path':'data/editorial/m5/local-20261028/v04-366-373/volume-producer-dossier.md',
                        'sha256':'EC7DF60D6BFCE86FFB23FFF47D736DAB1DEB4F14B26E04AA89B98BD69A247D53','bytes':52409}
PRESERVED = ('TR-V01', 'TR-V02', 'TR-V03', 'TR-V04', 'TR-META')
MANIFEST_KEYS = ('scope','m5_subject_sha256','summary','inputs','files','scoped_status_evidence','production_responsibility')
TEMPLATE = 'data/editorial/m5/local-20261028/v01-eight/volume-input-manifest-reference-corrected.json'
SCOPE = 'TR-V05'


def selected_status(inputs):
    # Reuse the existing projection code with an explicitly scoped module copy.
    saved = v.IDS
    v.IDS = IDS
    try:
        # V01's only hard-coded count in this helper is replaced locally below.
        import csv, io
        with inputs.path('data/alignment/status.tsv').open(encoding='utf-8', newline='') as handle:
            reader = csv.DictReader(handle, delimiter='\t')
            header = reader.fieldnames
            rows = [r for r in reader if r['source_unit_id'] in IDS]
        require(len(rows) == 67 and len({r['source_unit_id'] for r in rows}) == 67,
                'V05 ledger coverage/uniqueness differs')
        rows.sort(key=lambda r: IDS.index(r['source_unit_id']))
        output = io.StringIO(newline='')
        writer = csv.DictWriter(output, fieldnames=header, delimiter='\t', lineterminator='\n')
        writer.writeheader(); writer.writerows(rows)
        return output.getvalue().encode('utf-8')
    finally:
        v.IDS = saved


def content_candidate(root, temp, producer, domain_path):
    p, inputs = v.import_pipeline(root), v.Inputs(root)
    require(producer == PRODUCER, 'V05 real producer differs from root-designated task')
    inputs.path(domain_path)  # Validate the intended canonical domain reference.
    missing = [x for x in IDS if not inputs.path(f'translation/en/units/{x}.json').is_file()]
    require(not missing, 'V05 incomplete: missing formal units ' + ', '.join(missing))
    template = json.loads(inputs.read(TEMPLATE))
    bindings = []
    for old in template['inputs']:
        path = old['path']
        # Immutable retained source originals keep the original explicit locks.
        if path in (v.UNITS, v.PARAS, 'data/source/history/zh-critical-B180D6461297.txt'):
            inputs.check(old)
        raw_sha, size = inputs.identity(path)
        row = {'path': path, 'sha256': raw_sha, 'bytes': size}
        inputs.check(row); bindings.append(row)
    pilot = json.loads(inputs.read('data/editorial/pilot-approval.json'))
    style = json.loads(inputs.read('data/editorial/style-freeze.json'))
    require(pilot['status'] == 'approved' and style['status'] == 'frozen',
            'Current M4 pilot/style are not approved/frozen')
    all_units = [p.SourceUnit(**json.loads(line)) for line in inputs.path(v.UNITS).open(encoding='utf-8')]
    units = [x for x in all_units if x.source_unit_id in IDS]
    require([x.source_unit_id for x in units] == IDS, 'Retained V05 source order differs')
    paragraphs, all_refs = [], []
    with inputs.path(v.PARAS).open(encoding='utf-8') as handle:
        for line in handle:
            row = json.loads(line)
            if row['source_unit_id'] in IDS:
                paragraph = p.Paragraph(**row)
                require(p.sha256_text(paragraph.zh_critical) == paragraph.critical_sha256,
                        'Source paragraph content/hash differs')
                paragraphs.append(paragraph); all_refs.append(paragraph)
            else:
                all_refs.append(SimpleNamespace(source_unit_id=row['source_unit_id']))
    for unit in units:
        own = [x for x in paragraphs if x.source_unit_id == unit.source_unit_id]
        require([x.paragraph_id for x in own] == [f'{unit.source_unit_id}-P{n:04d}' for n in range(1, unit.paragraph_count+1)],
                'Retained V05 paragraph count/order differs: ' + unit.source_unit_id)
    require(len(paragraphs) == 4267 and sum(bool(x.title_zh) for x in units) == 67,
            'V05 expected 4267 paragraphs/67 required titles')
    corpus = p.Corpus(volumes=[], units=units, paragraphs=paragraphs, paratext_paragraphs=[], coverage={})
    plan_corpus = p.Corpus(volumes=[], units=all_units, paragraphs=all_refs, paratext_paragraphs=[], coverage={})
    plan = p.validate_translation_volume_plan(plan_corpus)
    require(plan['valid'], 'Actual volume-plan validator: ' + repr(plan['errors']))
    scope = next(x for x in p.translation_work_package_scopes(plan, {'items': []}) if x['scope_id'] == SCOPE)
    status = selected_status(inputs); status_path = temp / 'v05-status.tsv'; status_path.write_bytes(status)
    selected = temp / 'v05-units'; selected.mkdir()
    documents, files = [], []
    for unit in units:
        path = f'translation/en/units/{unit.source_unit_id}.json'; raw = inputs.read(path); doc = json.loads(raw)
        require(doc['source_critical_sha256'] == unit.critical_sha256, 'V05 unit source hash differs: ' + path)
        documents.append(doc)
        files.append({'path': path, 'sha256': digest(raw), 'bytes': len(raw),
                      'source_critical_sha256': unit.critical_sha256, 'paragraph_count': unit.paragraph_count,
                      'production_notes_pointer_as_saved': doc.get('notes', '')})
        (selected / (unit.source_unit_id + '.json')).symlink_to(inputs.path(path))
    report = p.validate_translation_units(corpus, translation_dir=p.Path(selected), status_path=p.Path(status_path),
                                         formal_entry_authorized=False, validation_only=True)
    require(report['valid'] and not report['warnings'], 'Actual V05 unit validator: ' + repr(report['errors'] + report['warnings']))
    require(report['translation_files'] == 67 and report['status_counts'] == {'draft':67}, 'V05 draft population differs')
    require(sum(x['source_paragraphs_covered'] for x in report['files']) == 4267
            and all(x['complete_source_coverage'] and not x['empty_english_segments'] and x['title_translated'] for x in report['files']),
            'V05 incomplete paragraph/title coverage')
    subject = p.translation_work_package_subject_sha256(milestone_id='M5', scope=scope, documents=documents)
    counts = {u.source_unit_id:u.paragraph_count for u in units}
    require(len(OLD) == 64 and len(set(OLD)) == 64 and len(NEW) == len(set(NEW)) == 3
            and set(OLD).isdisjoint(NEW) and set(OLD + NEW) == set(IDS)
            and sum(counts[x] for x in OLD) == 4064 and sum(counts[x] for x in NEW) == 203,
            'V05 inherited64/direct3 mechanical partition differs')
    manifest = {'schema_version':1, 'artifact':'TR-V05 M5 exact volume input preparation',
                'prepared_by':'/root', 'mechanical_preparer_task_id':'/root/verify_v02_registration_script',
                'prepared_at_utc':datetime.now(timezone.utc).isoformat(), 'proposed_domain_path':domain_path,
                'scope':scope, 'm5_subject_sha256':subject,
                'subject_method':'scripts/novel_pipeline.py::translation_work_package_subject_sha256(M5, exact scope, 67 actual documents in source order)',
                'summary':{'expected_units':67, 'formal_draft_units':67, 'expected_paragraphs':4267,
                           'covered_paragraphs':4267, 'nonempty_english_segments':sum(x['nonempty_english_segments'] for x in report['files']),
                           'required_chapter_titles':67, 'required_chapter_titles_present':True},
                'inputs':bindings, 'files':files,
                'scoped_status_evidence':{'source_path':'data/alignment/status.tsv', 'selected_rows':67,
                    'selection':'V05 source-order rows; original header; UTF-8/LF TSV',
                    'selected_tsv_sha256':digest(status), 'selected_tsv_bytes':len(status)},
                'production_responsibility':{'producer_task_id_supplied_by_root':producer,
                    'direct_production_source_unit_ids':NEW, 'direct_units':3, 'direct_paragraphs':203,
                    'inherited_source_unit_ids':OLD, 'inherited_units':64, 'inherited_paragraphs':4064,
                    'inherited_author_groups':[
                        {'task_id':'/root/complete_su219_221_drafts',
                         'source_unit_ids':[f'SU-{n:06d}' for n in (*range(391,399),*range(415,423),*range(431,439))],
                         'units':24, 'paragraphs':1548},
                        {'task_id':'/root/draft_su270_277_scenes',
                         'source_unit_ids':[f'SU-{n:06d}' for n in (*range(399,407),*range(423,431),*range(447,455))],
                         'units':24, 'paragraphs':1486},
                        {'task_id':'/root/complete_su220_draft',
                         'source_unit_ids':[f'SU-{n:06d}' for n in (*range(407,415),*range(439,447))],
                         'units':16, 'paragraphs':1030}],
                    'boundary':'Mechanical scope only. Actual producer must confirm accurate evidence and authorship; old authors/limits remain. No new full-volume literary reread or independent acceptance asserted.'},
                'metadata_boundary':'TR-META remains separate; existing V01, V02, V03, V04 and metadata controls/receipts are preserved.',
                'limits':'Mechanical candidate only. No producer judgment, receipt allocation, formal installation, M5 PROJECT acceptance, M6 or M7.'}
    groups = manifest['production_responsibility']['inherited_author_groups']
    inherited = [source_id for group in groups for source_id in group['source_unit_ids']]
    require(len(inherited) == len(set(inherited)) and set(inherited) == set(OLD),
            'V05 inherited author scopes overlap or differ')
    for group in groups:
        require(len(group['source_unit_ids']) == group['units']
                and sum(counts[x] for x in group['source_unit_ids']) == group['paragraphs'],
                'V05 inherited author count differs: ' + group['task_id'])
    inputs.verify(); require(selected_status(inputs) == status, 'V05 ledger drift during preparation')
    return p, inputs, corpus, plan, report, selected, status, manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', required=True)
    parser.add_argument('--producer-task-id', required=True, help='Actual producer supplied by root; never invented here')
    parser.add_argument('--input-manifest-path', required=True, help='Exact intended/retained project-relative domain path')
    parser.add_argument('--prepare-manifest', action='store_true')
    parser.add_argument('--output', help='Prepare-mode candidate output OUTSIDE repo only')
    parser.add_argument('--input-sha256')
    parser.add_argument('--dossier-path')
    parser.add_argument('--dossier-sha256')
    parser.add_argument('--confirmed-at', help='Actual producer freeze timestamp, UTC seconds')
    parser.add_argument('--receipt-id', help='Actual root-allocated receipt ID; never allocated here')
    parser.add_argument('--execute', action='store_true', help='Root only; installs registry+control atomically after full preflight')
    args = parser.parse_args(); root = Path(args.repo).resolve()
    require(args.producer_task_id == PRODUCER, 'This narrow V05 candidate requires the actual root-designated P ' + PRODUCER)
    with tempfile.TemporaryDirectory(prefix='v05-root-candidate-') as directory:
        temp = Path(directory)
        p, inputs, corpus, plan, qa, selected, status_raw, generated = content_candidate(root,temp,args.producer_task_id,args.input_manifest_path)
        if args.prepare_manifest:
            require(not args.execute and args.output, 'Prepare mode requires external --output and forbids --execute')
            output=Path(args.output).resolve(); require(not output.is_relative_to(root), 'Candidate output must remain outside repo')
            raw=(json.dumps(generated,ensure_ascii=False,indent=2)+'\n').encode(); output.parent.mkdir(parents=True,exist_ok=True); output.write_bytes(raw)
            print(json.dumps({'prepared_only':True,'path':str(output),'sha256':digest(raw),'bytes':len(raw),'subject_sha256':generated['m5_subject_sha256']})); return
        for name in ('input_sha256','dossier_path','dossier_sha256','confirmed_at','receipt_id'):
            require(getattr(args,name), 'Frozen registration input required: --'+name.replace('_','-'))
        require(re.fullmatch(r'RCP-[0-9]{8}-[0-9]{4}',args.receipt_id), 'Malformed root receipt ID')
        require(re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ',args.confirmed_at), 'Actual freeze timestamp must be UTC seconds')
        require(args.receipt_id[4:12]==args.confirmed_at[:10].replace('-',''),'Receipt date differs from actual freeze')
        raw=inputs.read(args.input_manifest_path); require(digest(raw)==args.input_sha256,'Frozen manifest SHA differs'); manifest=json.loads(raw)
        for key in MANIFEST_KEYS:
            require(manifest[key]==generated[key], 'Frozen manifest differs from actual V05 state: '+key)
        dossier_raw=inputs.read(args.dossier_path); require(digest(dossier_raw)==args.dossier_sha256,'Frozen dossier SHA differs')
        text=dossier_raw.decode('utf-8')
        for key,expected in {'task_id':args.producer_task_id,'role':'producer','stage':'M5','scope_id':SCOPE,
                'input_sha256':args.input_sha256,'formal_target':args.dossier_path,'confirmed_at_utc':args.confirmed_at}.items():
            require(p._pipeline_governance._parse_dossier_scalar_field(text, key) == expected,'Frozen dossier field differs: '+key)
        require(p.read_dossier_subject_sha256(p.Path(inputs.path(args.dossier_path)))==generated['m5_subject_sha256'],'Dossier subject differs')
        before_registry=(root/v.REGISTRY).read_bytes(); before_control=(root/v.CONTROL).read_bytes(); control=json.loads(before_control)
        require(len(control['packages'])==14,'Expected14-package control')
        for row in control['packages']:
            require(row['m6']['status']=='not-started','Unexpected active M6')
            require(row['m5']['status']==('produced' if row['scope_id'] in PRESERVED else 'not-started'),'Unexpected active M5 scope')
        # Preserve all five already-produced packages using their existing exact QA,
        # not synthesized summary markers or renewed literary judgments.
        old_registry=list(__import__('csv').DictReader(before_registry.decode().splitlines(),delimiter='\t'))
        require(args.receipt_id not in {x['receipt_id'] for x in old_registry},
                'Root-supplied V05 receipt ID is already registered')
        old=next(x for x in old_registry if x['receipt_id']==control['packages'][0]['m5']['producer_receipt_id'])
        prior_temp=temp/'prior-v01'; prior_temp.mkdir()
        _, prior_inputs, prior_corpus, prior_plan, prior_qa, prior_selected, prior_status = v.content_preflight(root,old['output_path'],old['output_sha256'],old['created_at'],old['input_sha256'],prior_temp,TEMPLATE)
        # Reuse V02's existing content preparation only, never its main/installer.
        # Its exact current successor manifest and real prior P remain locked.
        v02_row = next(x for x in control['packages'] if x['scope_id'] == 'TR-V02')
        v02_receipts = [x for x in old_registry if x['receipt_id'] == v02_row['m5']['producer_receipt_id']]
        require(len(v02_receipts) == 1, 'Existing V02 producer receipt is not unique')
        v02_receipt = v02_receipts[0]
        require(v02_receipt['task_id'] == '/root/complete_su220_draft'
                and v02_receipt['role'] == 'producer' and v02_receipt['stage'] == 'M5'
                and v02_receipt['scope_id'] == 'TR-V02'
                and v02_receipt['status'] == 'completed'
                and v02_receipt['input_sha256'] == V02_MANIFEST_SHA,
                'Existing V02 producer receipt/manifest binding differs')
        v02_raw = inputs.read(V02_MANIFEST)
        require(digest(v02_raw) == V02_MANIFEST_SHA, 'Existing V02 successor manifest bytes differ')
        v02_manifest = json.loads(v02_raw)
        prior_v02_temp = temp / 'prior-v02'; prior_v02_temp.mkdir()
        _, prior_v02_inputs, _, _, prior_v02_qa, prior_v02_selected, prior_v02_status, prior_v02_generated = v2.content_candidate(
            root, prior_v02_temp, v02_receipt['task_id'], V02_MANIFEST)
        for key in MANIFEST_KEYS:
            require(v02_manifest[key] == prior_v02_generated[key], 'Existing V02 frozen manifest differs: ' + key)
        v02_dossier_raw = inputs.read(v02_receipt['output_path'])
        require(digest(v02_dossier_raw) == v02_receipt['output_sha256'], 'Existing V02 dossier bytes differ')
        v02_dossier_text = v02_dossier_raw.decode('utf-8')
        for key, expected in {'task_id':v02_receipt['task_id'], 'role':'producer', 'stage':'M5',
                'scope_id':'TR-V02', 'input_sha256':V02_MANIFEST_SHA,
                'formal_target':v02_receipt['output_path'], 'confirmed_at_utc':v02_receipt['created_at']}.items():
            require(p._pipeline_governance._parse_dossier_scalar_field(v02_dossier_text, key) == expected, 'Existing V02 dossier field differs: ' + key)
        require(p.read_dossier_subject_sha256(p.Path(inputs.path(v02_receipt['output_path']))) == v02_manifest['m5_subject_sha256'],
                'Existing V02 dossier subject differs')
        # Preserve the actual V03 registration interface, its unchanged literary
        # dossier, and the exact root-successor input manifest. No old tree replay.
        v03_row = next(x for x in control['packages'] if x['scope_id'] == 'TR-V03')
        require(v03_row['m5']['producer_receipt_id'] == 'RCP-20261028-0004'
                and v03_row['m5']['dossier_path'] == V03_REGISTRATION,
                'Existing V03 control/registration differs')
        v03_receipts = [x for x in old_registry if x['receipt_id'] == v03_row['m5']['producer_receipt_id']]
        require(len(v03_receipts) == 1, 'Existing V03 producer receipt is not unique')
        v03_receipt = v03_receipts[0]
        require(v03_receipt['task_id'] == '/root/complete_su219_221_drafts'
                and v03_receipt['role'] == 'producer' and v03_receipt['stage'] == 'M5'
                and v03_receipt['scope_id'] == 'TR-V03' and v03_receipt['status'] == 'completed'
                and v03_receipt['input_sha256'] == V03_MANIFEST_SHA
                and v03_receipt['output_path'] == V03_REGISTRATION,
                'Existing V03 producer receipt/manifest binding differs')
        v03_raw = inputs.read(V03_MANIFEST)
        require(digest(v03_raw) == V03_MANIFEST_SHA, 'Existing V03 root-successor manifest bytes differ')
        v03_manifest = json.loads(v03_raw)
        prior_v03_temp = temp / 'prior-v03'; prior_v03_temp.mkdir()
        _, prior_v03_inputs, _, _, prior_v03_qa, prior_v03_selected, prior_v03_status, prior_v03_generated = v3.content_candidate(
            root, prior_v03_temp, v03_receipt['task_id'], V03_MANIFEST)
        for key in MANIFEST_KEYS:
            require(v03_manifest[key] == prior_v03_generated[key], 'Existing V03 frozen manifest differs: ' + key)
        v03_registration_raw = inputs.read(V03_REGISTRATION)
        require(digest(v03_registration_raw) == v03_receipt['output_sha256'], 'Existing V03 registration bytes differ')
        v03_registration_text = v03_registration_raw.decode('utf-8')
        for key, expected in {'task_id':v03_receipt['task_id'], 'role':'producer', 'stage':'M5',
                'scope_id':'TR-V03', 'input_sha256':V03_MANIFEST_SHA,
                'formal_target':V03_REGISTRATION, 'confirmed_at_utc':v03_receipt['created_at']}.items():
            require(p._pipeline_governance._parse_dossier_scalar_field(v03_registration_text, key) == expected, 'Existing V03 registration field differs: ' + key)
        require(p.read_dossier_subject_sha256(p.Path(inputs.path(V03_REGISTRATION))) == v03_manifest['m5_subject_sha256'],
                'Existing V03 registration subject differs')
        inputs.check(V03_LITERARY_DOSSIER)
        # Preserve the actual V04 registration interface, its unchanged literary
        # dossier, and the exact exact final input manifest. No old tree replay.
        v04_row = next(x for x in control['packages'] if x['scope_id'] == 'TR-V04')
        require(v04_row['m5']['producer_receipt_id'] == 'RCP-20261028-0005'
                and v04_row['m5']['dossier_path'] == V04_REGISTRATION,
                'Existing V04 control/registration differs')
        v04_receipts = [x for x in old_registry if x['receipt_id'] == v04_row['m5']['producer_receipt_id']]
        require(len(v04_receipts) == 1, 'Existing V04 producer receipt is not unique')
        v04_receipt = v04_receipts[0]
        require(v04_receipt['task_id'] == '/root/draft_su228_230_scenes'
                and v04_receipt['role'] == 'producer' and v04_receipt['stage'] == 'M5'
                and v04_receipt['scope_id'] == 'TR-V04' and v04_receipt['status'] == 'completed'
                and v04_receipt['input_sha256'] == V04_MANIFEST_SHA
                and v04_receipt['output_path'] == V04_REGISTRATION,
                'Existing V04 producer receipt/manifest binding differs')
        v04_raw = inputs.read(V04_MANIFEST)
        require(digest(v04_raw) == V04_MANIFEST_SHA, 'Existing V04 final manifest bytes differ')
        v04_manifest = json.loads(v04_raw)
        prior_v04_temp = temp / 'prior-v04'; prior_v04_temp.mkdir()
        _, prior_v04_inputs, _, _, prior_v04_qa, prior_v04_selected, prior_v04_status, prior_v04_generated = v4.content_candidate(
            root, prior_v04_temp, v04_receipt['task_id'], V04_MANIFEST)
        for key in MANIFEST_KEYS:
            require(v04_manifest[key] == prior_v04_generated[key], 'Existing V04 frozen manifest differs: ' + key)
        v04_registration_raw = inputs.read(V04_REGISTRATION)
        require(digest(v04_registration_raw) == v04_receipt['output_sha256'], 'Existing V04 registration bytes differ')
        v04_registration_text = v04_registration_raw.decode('utf-8')
        for key, expected in {'task_id':v04_receipt['task_id'], 'role':'producer', 'stage':'M5',
                'scope_id':'TR-V04', 'input_sha256':V04_MANIFEST_SHA,
                'formal_target':V04_REGISTRATION, 'confirmed_at_utc':v04_receipt['created_at']}.items():
            require(p._pipeline_governance._parse_dossier_scalar_field(v04_registration_text, key) == expected, 'Existing V04 registration field differs: ' + key)
        require(p.read_dossier_subject_sha256(p.Path(inputs.path(V04_REGISTRATION))) == v04_manifest['m5_subject_sha256'],
                'Existing V04 registration subject differs')
        inputs.check(V04_LITERARY_DOSSIER)
        meta_manifest=json.loads(inputs.read(m.MANIFEST)); inputs.check({'path':m.MANIFEST,'sha256':m.MANIFEST_SHA,'bytes':21808})
        for row in meta_manifest['inputs']:inputs.check(row)
        inputs.check(meta_manifest['output'])
        source=m.retained_metadata_source(p,inputs,meta_manifest,plan)
        meta_qa=p.validate_metadata_translation(source,translation_path=p.Path(inputs.path(m.METADATA)))
        require(meta_qa==meta_manifest['metadata_qa'] and meta_qa['valid'],'Existing metadata QA differs')
        combined_report={'files':prior_qa['files']+prior_v02_qa['files']+prior_v03_qa['files']+prior_v04_qa['files']+qa['files']}
        combined_dir=temp/'existing-and-v05-units'; combined_dir.mkdir()
        for folder in (prior_selected,prior_v02_selected,prior_v03_selected,prior_v04_selected,selected):
            for path in folder.glob('*.json'):(combined_dir/path.name).symlink_to(path.resolve())
        receipt={'receipt_id':args.receipt_id,'task_id':args.producer_task_id,'role':'producer','stage':'M5','scope_id':SCOPE,
                 'input_sha256':args.input_sha256,'output_path':args.dossier_path,'output_sha256':args.dossier_sha256,
                 'review_of_receipt_id':'','context_policy':'full-context','status':'completed','created_at':args.confirmed_at,
                 'notes':'Actual TR-V05 M5 producer;67 draft units/4267 paragraphs; original production responsibilities inherited; not M6/PROJECT acceptance.'}
        incoming=temp/'incoming.tsv'; incoming.write_text(p._tsv_rows_text(p.TASK_RECEIPT_HEADER,[receipt]),encoding='utf-8',newline='')
        candidate_registry=temp/'registry.tsv'; candidate_registry.write_bytes(before_registry)
        appended=p.assemble_task_receipts(p.Path(incoming),registry_path=p.Path(candidate_registry))
        require(appended['valid'] and set(appended['validated_output_receipt_ids'])=={args.receipt_id},'Existing temporary receipt assembler rejected candidate')
        require(candidate_registry.read_bytes().startswith(before_registry),'Existing registry bytes changed')
        candidate=deepcopy(control); row=next(x for x in candidate['packages'] if x['scope_id']==SCOPE)
        row['m5'].update(status='produced',producer_receipt_id=args.receipt_id,dossier_path=args.dossier_path,updated_at=args.confirmed_at,
                         notes='Actual volume producer completed; exact67-unit draft only; no M6 or whole-book M5 acceptance.')
        require([x for x in candidate['packages'] if x['scope_id']!=SCOPE]==[x for x in control['packages'] if x['scope_id']!=SCOPE],'Other package control changed')
        require(row['m6']==next(x for x in control['packages'] if x['scope_id']==SCOPE)['m6'],'V05 M6 changed')
        candidate_raw=(json.dumps(candidate,ensure_ascii=False,indent=2)+'\n').encode(); candidate_control=temp/'translation-work-packages.json'; candidate_control.write_bytes(candidate_raw)
        def validate_package(control_path,registry_path):
            saved=p.TASK_RECEIPTS_PATH; p.TASK_RECEIPTS_PATH=p.Path(registry_path)
            try:
                result=p.validate_translation_work_packages(corpus,plan,source,combined_report,meta_qa,path=p.Path(control_path),translation_dir=p.Path(combined_dir),metadata_path=p.Path(inputs.path(m.METADATA)))
            finally:p.TASK_RECEIPTS_PATH=saved
            require(result['valid'],'Actual package validator: '+repr(result['errors']))
            require(result['m5_produced_packages']==6 and all(result['by_scope'][x]['m5_produced'] for x in (*PRESERVED,SCOPE)),'Expected6 produced packages differ')
            require(not result['m5_complete'] and not result['m6_complete'] and result['m6_reviewed_packages']==result['m6_approved_packages']==0,'Unexpected M5/M6 completion')
            return result
        validate_package(candidate_control,candidate_registry)
        payloads={p.Path(root/v.REGISTRY):candidate_registry.read_bytes(),p.Path(root/v.CONTROL):candidate_raw}
        require(p._prepare_install_evidence_handoff(payloads,None) is None,'Unexpected retired alias handoff')
        def verify_inputs():
            inputs.verify(); prior_inputs.verify(); prior_v02_inputs.verify(); prior_v03_inputs.verify(); prior_v04_inputs.verify()
            require(selected_status(inputs)==status_raw and v.selected_status(prior_inputs)==prior_status
                    and v2.selected_status(prior_v02_inputs)==prior_v02_status
                    and v3.selected_status(prior_v03_inputs)==prior_v03_status
                    and v4.selected_status(prior_v04_inputs)==prior_v04_status,'Scoped ledger drift')
        verify_inputs(); require((root/v.REGISTRY).read_bytes()==before_registry and (root/v.CONTROL).read_bytes()==before_control,'Formal state drift')
        summary={'executed':bool(args.execute),'scope_id':SCOPE,'units':67,'paragraphs':4267,'m5_subject_sha256':generated['m5_subject_sha256'],'receipt_id':args.receipt_id,
                 'preserved_produced_scopes':list(PRESERVED),'m5_produced_packages':6,'m5_complete':False,'m6_complete':False,
                 'registry_sha256':digest(payloads[p.Path(root/v.REGISTRY)]),'control_sha256':digest(candidate_raw)}
        summary_text=json.dumps(summary,ensure_ascii=False,sort_keys=True)
        if args.execute:
            def verify():
                for path,raw in payloads.items():require(path.read_bytes()==raw,'Installed bytes differ: '+str(path))
                verify_inputs();validate_package(root/v.CONTROL,root/v.REGISTRY)
            p._atomic_replace_file_set(payloads,verify=verify)
        print(summary_text)

if __name__=='__main__':
    main()
