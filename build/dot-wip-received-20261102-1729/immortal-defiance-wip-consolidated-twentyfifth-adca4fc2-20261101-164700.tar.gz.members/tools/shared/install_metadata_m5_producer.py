#!/usr/bin/env python3
"""Root-only narrow TR-META M5 registration; default is read-only preflight.

No literary acceptance, ID allocation, corpus rebuild, M6, PROJECT gate or Git.
Only root may invoke --execute. Frozen producer bytes are never rewritten.
"""
from __future__ import annotations
import argparse
from copy import deepcopy
import importlib.util
import itertools
import json
from pathlib import Path
import re
import sys
import tempfile
from types import SimpleNamespace

sys.dont_write_bytecode = True
BASE = Path('[historical staging path omitted]')
spec = importlib.util.spec_from_file_location('v01_m5_install_primitives', BASE)
v = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v)
require, digest = v.require, v.digest
MANIFEST = 'data/editorial/m5/local-20261028/metadata/input-manifest.json'
DOSSIER = 'data/editorial/m5/local-20261028/metadata/production-notes.md'
METADATA = 'translation/en/metadata.json'
MANIFEST_SHA = 'F066D51B08B8F746810217B14F5CFCFA835C372DC7A317DE5137A4CE81E973FA'
DOSSIER_SHA = '2FEFF6B64A53DED33D29E84D9B0FEA3DEFE0FBB0D1CFEFCF940CB088859CD788'
METADATA_SHA = 'C0F0E0B1392EB2495494113312504F29AE6C5BF6FD6F0F9DE986DC4D8BD2F517'
SUBJECT = '2EAC5F9D38BD7E9C3759AF4F03197CD2651BC795161143BDDD496DE79BFAC8B2'
SOURCE_SHA = 'E9B94EB1FFF5D5F5206A9360D5989966943240B22326CE91B5A07378054415B8'
PRODUCER = '/root/draft_m5_metadata'
HANDOFF_AT = '2026-10-28T01:07:48Z'
V01_MANIFEST = 'data/editorial/m5/local-20261028/v01-eight/volume-input-manifest-reference-corrected.json'
V01_DOSSIER = 'data/editorial/m5/local-20261028/v01-eight/volume-producer-reference-correction.md'


def retained_metadata_source(p, inputs, manifest, plan):
    """Read the retained exact generated source; do not regenerate/segment it.

    Existing apply_patches preserves source_line, and only replace_line changes
    record cardinality. The current frozen patch ledger has no embedded newline
    in its other operations. Derive that position map (not new Chinese prose),
    use the current heading parser, then the actual build_metadata_source.
    """
    config = json.loads(inputs.read('project.json'))
    patches = json.loads(inputs.read('data/editorial/patches.json'))
    require(patches['application_model'] == 'line-anchored-first-then-ordered-global',
            'Unsupported source-position model')
    approved = [x for x in patches['patches'] if x['status'] == 'approved']
    anchored = [x for x in approved if x['kind'] == 'replace_line']
    require(len({x['source_line'] for x in anchored}) == len(anchored),
            'Duplicate replacement source lines')
    for row in approved:
        values = row['replacement'] if row['kind'] == 'replace_line' else [row['expected'], row['replacement']]
        require(all('\r' not in x and '\n' not in x for x in values),
                'Source-position map cannot cover embedded newline patch')
    cardinalities = {x['source_line']: len(x['replacement']) for x in anchored}
    line_count = config['expected_source']['crlf_count']
    original_lines = (source_line for source_line in range(1, line_count + 1)
                      for _ in range(cardinalities.get(source_line, 1)))
    source_path = 'data/source/history/zh-critical-B180D6461297.txt'
    require(inputs.identity(source_path)[0] == manifest['source_critical_sha256'],
            'Retained generated critical source hash differs')
    volumes, pretext = [], []
    sentinel = object()
    with inputs.path(source_path).open(encoding='utf-8', newline='') as handle:
        for index, pair in enumerate(itertools.zip_longest(handle, original_lines, fillvalue=sentinel)):
            line, source_line = pair
            require(line is not sentinel and source_line is not sentinel, 'Retained source record count differs')
            require(line.endswith('\r\n'), 'Retained critical source is not exact CRLF records')
            text = line[:-2]
            heading = p.parse_volume_heading(text)
            if heading:
                number, title = heading
                volumes.append(SimpleNamespace(volume_id=f'V{number:02d}', source_line=source_line,
                                               heading_critical=text))
            elif not volumes and text:
                require(p.parse_chapter_heading(text) is None, 'Chapter before first volume')
                pretext.append(SimpleNamespace(paragraph_id=f'PT-000001-P{len(pretext)+1:04d}',
                                               source_line=source_line, zh_critical=text,
                                               critical_sha256=p.sha256_text(text)))
    require([x.volume_id for x in volumes] == [x['volume_id'] for x in plan['rows']],
            'Retained metadata volume membership differs from actual validated plan')
    require(len(pretext) == 10 and len(volumes) == 13, 'Retained metadata population differs')
    source = p.build_metadata_source(p.Corpus(volumes=volumes, units=[], paragraphs=[],
                                             paratext_paragraphs=pretext, coverage={}))
    require(source == manifest['source_metadata'], 'Actual retained metadata source differs from embedded frozen 23 items')
    require(source['source_metadata_sha256'] == SOURCE_SHA, 'Source metadata hash differs')
    return source


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', required=True)
    parser.add_argument('--receipt-id', required=True, help='Actual root-allocated ID; never allocated here')
    parser.add_argument('--execute', action='store_true', help='Root alone; one atomic registry/control transaction')
    args = parser.parse_args()
    require(re.fullmatch(r'RCP-20261028-[0-9]{4}', args.receipt_id), 'Malformed receipt ID/date')
    root = Path(args.repo).resolve()
    p = v.import_pipeline(root)
    inputs = v.Inputs(root)
    for name, sha, size in ((MANIFEST, MANIFEST_SHA, 21808), (DOSSIER, DOSSIER_SHA, 15720),
                            (METADATA, METADATA_SHA, 5163)):
        inputs.check({'path': name, 'sha256': sha, 'bytes': size})
    manifest = json.loads(inputs.read(MANIFEST))
    require(manifest['producer_task_id'] == PRODUCER and manifest['m5_subject_sha256'] == SUBJECT,
            'Frozen producer/subject differs')
    for row in manifest['inputs']:
        inputs.check(row)  # Direct frozen edges only; no old-P recursion/alias lookup.
    inputs.check(manifest['output'])
    dossier_text = inputs.read(DOSSIER).decode('utf-8')
    def field(name):
        values = re.findall(r'(?m)^' + re.escape(name) + r': ([^\r\n]+)', dossier_text)
        require(len(values) == 1, 'Dossier field not unique: ' + name)
        return values[0].strip()
    for key, expected in {'task_id': PRODUCER, 'role': 'producer', 'stage': 'M5', 'scope_id': 'TR-META',
                          'context_policy': 'full-context', 'input_sha256': MANIFEST_SHA,
                          'formal_target': DOSSIER}.items():
        require(field(key) == expected, 'Frozen dossier field differs: ' + key)
    require(p.read_dossier_subject_sha256(p.Path(inputs.path(DOSSIER))) == SUBJECT,
            'Existing subject parser rejects exact frozen dossier')
    # HANDOFF_AT is actual tool-handoff provenance, not a missing frozen field.
    # Do not rewrite/re-sign a valid producer dossier to add confirmed_at.
    before_registry = inputs.read(v.REGISTRY)
    before_control = inputs.read(v.CONTROL)
    registry_rows = list(__import__('csv').DictReader(before_registry.decode('utf-8').splitlines(), delimiter='\t'))
    require(args.receipt_id not in {x['receipt_id'] for x in registry_rows}, 'Root-allocated receipt ID is already used')
    old_v01 = [x for x in registry_rows if x['receipt_id'] == 'RCP-20261028-0001']
    require(len(old_v01) == 1 and old_v01[0]['scope_id'] == 'TR-V01'
            and old_v01[0]['output_path'] == V01_DOSSIER, 'Actual V01 producer receipt differs')
    control = json.loads(before_control)
    require(len(control['packages']) == 14, 'Expected exact 14-package control')
    for row in control['packages']:
        require(row['m6']['status'] == 'not-started', 'Unexpected active M6 stage')
        expected = 'produced' if row['scope_id'] == 'TR-V01' else 'not-started'
        require(row['m5']['status'] == expected, 'Unexpected existing active M5 package')
    require(next(x for x in control['packages'] if x['scope_id'] == 'TR-V01')['m5']['producer_receipt_id']
            == 'RCP-20261028-0001', 'V01 control receipt differs')
    with tempfile.TemporaryDirectory(prefix='meta-root-install-') as directory:
        temp = Path(directory)
        # Keep the other active package valid using the existing narrow V01
        # validator on its exact frozen source/target files and scoped ledger.
        vp, vinputs, corpus, plan, unit_qa, selected, status_raw = v.content_preflight(
            root, V01_DOSSIER, old_v01[0]['output_sha256'], old_v01[0]['created_at'],
            old_v01[0]['input_sha256'], temp, V01_MANIFEST)
        require(vp is p, 'Different pipeline instance')
        source = retained_metadata_source(p, inputs, manifest, plan)
        scope = p.translation_work_package_scopes(plan, source)[-1]
        require(scope == manifest['scope'], 'Actual derived metadata scope differs')
        metadata_qa = p.validate_metadata_translation(source, translation_path=p.Path(inputs.path(METADATA)),
                                                       pilot_entry_authorized=True, formal_entry_authorized=True)
        require(metadata_qa == manifest['metadata_qa'], 'Actual metadata QA differs from frozen recorded return')
        require(metadata_qa['valid'] and metadata_qa['status'] == 'draft'
                and metadata_qa['source_items_covered'] == 23 and not metadata_qa['warnings'], 'Metadata QA failed')
        target = json.loads(inputs.read(METADATA))
        require(p.translation_work_package_subject_sha256(milestone_id='M5', scope=scope, documents=[target]) == SUBJECT,
                'Existing canonical metadata subject differs')
        receipt = {'receipt_id': args.receipt_id, 'task_id': PRODUCER, 'role': 'producer', 'stage': 'M5',
                   'scope_id': 'TR-META', 'input_sha256': MANIFEST_SHA, 'output_path': DOSSIER,
                   'output_sha256': DOSSIER_SHA, 'review_of_receipt_id': '', 'context_policy': 'full-context',
                   'status': 'completed', 'created_at': HANDOFF_AT,
                   'notes': 'Actual TR-META M5 producer; 23 metadata source items, draft only; no M6 or PROJECT acceptance.'}
        incoming = temp / 'incoming.tsv'
        incoming.write_text(p._tsv_rows_text(p.TASK_RECEIPT_HEADER, [receipt]), encoding='utf-8', newline='')
        candidate_registry = temp / 'registry.tsv'
        candidate_registry.write_bytes(before_registry)
        append = p.assemble_task_receipts(p.Path(incoming), registry_path=p.Path(candidate_registry))
        require(append['valid'] and set(append['validated_output_receipt_ids']) == {args.receipt_id},
                'Existing receipt assembler rejects narrow candidate/output scope')
        require(candidate_registry.read_bytes().startswith(before_registry), 'Candidate alters existing registry bytes')
        candidate = deepcopy(control)
        meta_row = next(x for x in candidate['packages'] if x['scope_id'] == 'TR-META')
        meta_row['m5'].update(status='produced', producer_receipt_id=args.receipt_id, dossier_path=DOSSIER,
                              updated_at=HANDOFF_AT,
                              notes='Actual metadata producer completed; 23-item draft only. No M6 or whole-book M5 acceptance.')
        require([x for x in candidate['packages'] if x['scope_id'] != 'TR-META']
                == [x for x in control['packages'] if x['scope_id'] != 'TR-META'], 'Other package controls changed')
        require(meta_row['m6'] == control['packages'][-1]['m6'], 'Metadata M6 changed')
        candidate_raw = (json.dumps(candidate, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
        candidate_control = temp / 'translation-work-packages.json'
        candidate_control.write_bytes(candidate_raw)
        original_registry_path = p.TASK_RECEIPTS_PATH
        def validate_package(control_path, registry_path):
            p.TASK_RECEIPTS_PATH = p.Path(registry_path)
            try:
                result = p.validate_translation_work_packages(
                    corpus, plan, source, unit_qa, metadata_qa, path=p.Path(control_path),
                    translation_dir=p.Path(selected), metadata_path=p.Path(inputs.path(METADATA)))
            finally:
                p.TASK_RECEIPTS_PATH = original_registry_path
            require(result['valid'], 'Existing actual package validator: ' + repr(result['errors']))
            require(result['m5_produced_packages'] == 2
                    and result['by_scope']['TR-V01']['m5_produced']
                    and result['by_scope']['TR-META']['m5_produced'], 'Expected two produced packages differ')
            require(not result['m5_complete'] and not result['m6_complete']
                    and result['m6_reviewed_packages'] == result['m6_approved_packages'] == 0,
                    'Unexpected whole-stage/M6 completion')
            return result
        validate_package(candidate_control, candidate_registry)
        payloads = {p.Path(root / v.REGISTRY): candidate_registry.read_bytes(), p.Path(root / v.CONTROL): candidate_raw}
        require(p._prepare_install_evidence_handoff(payloads, None) is None, 'Unexpected retired evidence alias handoff')
        def verify_inputs():
            inputs.verify()
            vinputs.verify()
            require(v.selected_status(vinputs) == status_raw, 'Existing V01 scoped ledger drift')
        verify_inputs()
        require((root / v.REGISTRY).read_bytes() == before_registry
                and (root / v.CONTROL).read_bytes() == before_control, 'Formal state drift during preflight')
        summary = {'executed': args.execute, 'receipt_id': args.receipt_id, 'scope_id': 'TR-META',
                   'metadata_items': 23, 'metadata_status': 'draft', 'm5_subject_sha256': SUBJECT,
                   'other_active_scope_preserved': 'TR-V01', 'other_active_scope_actual_qa_units': 56,
                   'm5_produced_packages': 2, 'm5_complete': False, 'm6_complete': False,
                   'registry_sha256': digest(payloads[p.Path(root / v.REGISTRY)]), 'control_sha256': digest(candidate_raw)}
        summary_text = json.dumps(summary, ensure_ascii=False, sort_keys=True)
        if args.execute:
            # Input locks include the OLD formal bytes; verify all frozen input
            # edges separately in the atomic verifier, then verify NEW payloads.
            del inputs.locks[v.REGISTRY]
            del inputs.locks[v.CONTROL]
            def verify():
                for path, raw in payloads.items():
                    require(path.read_bytes() == raw, 'Installed formal bytes differ: ' + str(path))
                verify_inputs()
                validate_package(root / v.CONTROL, root / v.REGISTRY)
            p._atomic_replace_file_set(payloads, verify=verify)
        print(summary_text)


if __name__ == '__main__':
    main()
