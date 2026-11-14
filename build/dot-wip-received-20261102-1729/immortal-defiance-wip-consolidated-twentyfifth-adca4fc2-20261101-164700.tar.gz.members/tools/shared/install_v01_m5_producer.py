#!/usr/bin/env python3
"""Root-only narrow TR-V01 M5 producer installation; no literary acceptance.

Default is preflight only. --execute installs registry+control in the existing
atomic writer. The caller supplies the actual frozen P facts and root's ID.
No corpus rebuild, stage QA, M6, PROJECT acceptance, ID allocation, or Git.
"""
from __future__ import annotations
import argparse
from collections import Counter
from copy import deepcopy
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import sys
import tempfile
from types import SimpleNamespace

sys.dont_write_bytecode = True
MANIFEST = 'data/editorial/m5/local-20261028/v01-eight/volume-input-manifest.json'
MANIFEST_SHA = '3790AC384D19A61F33B3CA9632ECB59E12E29B3A087160CCD11101DD0791668A'
SUBJECT = 'BF266D2220924A61E93CF43C5359F1C3062A9AECC49E4D70D19EA2F10773448C'
PRODUCER = '/root/complete_su220_draft'
UNITS = 'data/source/history/source-units-8E0A7047DCB2.jsonl'
PARAS = 'data/source/history/paragraphs-BFB1F7BD9B4C.jsonl'
CONTROL = 'data/editorial/translation-work-packages.json'
REGISTRY = 'data/governance/task-receipts.tsv'
IDS = [f'SU-{n:06d}' for n in range(1, 57)]


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def digest(raw):
    return hashlib.sha256(raw).hexdigest().upper()


def import_pipeline(root):
    sys.path.insert(0, str(root))
    from scripts import novel_pipeline as p
    require(Path(p.ROOT).resolve() == root, 'Pipeline imported from a different checkout')
    return p


class Inputs:
    def __init__(self, root):
        self.root = root
        self.locks = {}

    def path(self, name):
        require(isinstance(name, str) and name and '\\' not in name,
                'Reference is not canonical POSIX')
        path = self.root / name
        require(not Path(name).is_absolute() and all(x not in ('', '.', '..') for x in name.split('/')),
                'Reference is not project-relative')
        require(path.resolve().is_relative_to(self.root), 'Reference escapes checkout')
        return path

    def identity(self, name):
        path = self.path(name)
        sha = hashlib.sha256()
        with path.open('rb') as handle:
            for block in iter(lambda: handle.read(1024 * 1024), b''):
                sha.update(block)
        return sha.hexdigest().upper(), path.stat().st_size

    def check(self, row):
        expected = row['sha256'], row['bytes']
        require(self.identity(row['path']) == expected, 'Byte lock differs: ' + row['path'])
        self.locks[row['path']] = expected

    def read(self, name):
        raw = self.path(name).read_bytes()
        current = digest(raw), len(raw)
        require(name not in self.locks or self.locks[name] == current, 'Input drift: ' + name)
        self.locks[name] = current
        return raw

    def verify(self):
        for name, identity in self.locks.items():
            require(self.identity(name) == identity, 'Input changed during preflight/install: ' + name)


def selected_status(inputs):
    name = 'data/alignment/status.tsv'
    # Other current drafting may append elsewhere in the ledger. Pin only V01.
    with inputs.path(name).open(encoding='utf-8', newline='') as handle:
        reader = csv.DictReader(handle, delimiter='\t')
        header = reader.fieldnames
        rows = [r for r in reader if r['source_unit_id'] in IDS]
    require(len(rows) == 56 and len({r['source_unit_id'] for r in rows}) == 56,
            'V01 ledger coverage/uniqueness differs')
    rows.sort(key=lambda r: IDS.index(r['source_unit_id']))
    output = io.StringIO(newline='')
    writer = csv.DictWriter(output, fieldnames=header, delimiter='\t', lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return output.getvalue().encode('utf-8')


def content_preflight(root, dossier_path, dossier_sha256, confirmed_at, input_sha256, temp, input_manifest_path=MANIFEST):
    """Read-only on the repo; temp contains only explicit mechanical inputs."""
    p = import_pipeline(root)
    inputs = Inputs(root)
    require(re.fullmatch(r'[A-F0-9]{64}', input_sha256), 'Malformed frozen input hash')
    manifest_raw = inputs.read(input_manifest_path)
    require(digest(manifest_raw) == input_sha256, 'Frozen input manifest bytes differ')
    manifest = json.loads(manifest_raw)
    require(manifest['m5_subject_sha256'] == SUBJECT, 'Frozen subject differs')
    for row in manifest['inputs'] + manifest['files']:
        inputs.check(row)
    dossier_raw = inputs.read(dossier_path)
    require(digest(dossier_raw) == dossier_sha256, 'Final dossier bytes differ')
    text = dossier_raw.decode('utf-8')
    def field(name):
        values = re.findall(r'(?m)^' + re.escape(name) + r': ([^\r\n]+)', text)
        require(len(values) == 1, 'Dossier field not unique: ' + name)
        return values[0].strip()
    for key, expected in {'task_id': PRODUCER, 'role': 'producer', 'stage': 'M5',
                          'scope_id': 'TR-V01', 'input_sha256': input_sha256,
                          'formal_target': dossier_path, 'confirmed_at_utc': confirmed_at}.items():
        require(field(key) == expected, 'Dossier field differs: ' + key)
    require(p.read_dossier_subject_sha256(p.Path(inputs.path(dossier_path))) == SUBJECT,
            'Existing subject parser rejects frozen dossier')
    require(re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ', confirmed_at),
            'Receipt timestamp must be actual UTC seconds')

    # Reuse exact retained source originals, not baseline segmentation. All
    # paragraph membership refs feed the REAL existing plan validator; only
    # V01 prose receives scoped translation QA. No synthetic count markers.
    all_units = [p.SourceUnit(**json.loads(line)) for line in inputs.path(UNITS).open(encoding='utf-8')]
    units = all_units[:56]
    require([u.source_unit_id for u in units] == IDS, 'Retained V01 order differs')
    paragraphs = []
    all_paragraph_refs = []
    with inputs.path(PARAS).open(encoding='utf-8') as handle:
        for line in handle:
            row = json.loads(line)
            if row['source_unit_id'] in IDS:
                paragraph = p.Paragraph(**row)
                require(p.sha256_text(paragraph.zh_critical) == paragraph.critical_sha256,
                        'Retained paragraph content/hash differs')
                paragraphs.append(paragraph)
                all_paragraph_refs.append(paragraph)
            else:
                all_paragraph_refs.append(SimpleNamespace(source_unit_id=row['source_unit_id']))
    counts = Counter(x.source_unit_id for x in paragraphs)
    for unit in units:
        own = [x for x in paragraphs if x.source_unit_id == unit.source_unit_id]
        require(counts[unit.source_unit_id] == unit.paragraph_count, 'Source paragraph count differs')
        require([x.paragraph_id for x in own] == [f'{unit.source_unit_id}-P{n:04d}' for n in range(1, unit.paragraph_count + 1)],
                'Retained paragraph anchors differ')
    corpus = p.Corpus(volumes=[], units=units, paragraphs=paragraphs, paratext_paragraphs=[], coverage={})
    plan_corpus = p.Corpus(volumes=[], units=all_units, paragraphs=all_paragraph_refs, paratext_paragraphs=[], coverage={})
    volume_plan = p.validate_translation_volume_plan(plan_corpus)
    require(volume_plan['valid'], 'Existing plan validator rejects current plan: ' + repr(volume_plan['errors']))
    scope = p.translation_work_package_scopes(volume_plan, {'items': []})[0]
    require(scope == manifest['scope'], 'Derived V01 scope differs from frozen manifest')
    status_raw = selected_status(inputs)
    status_lock = manifest['scoped_status_evidence']
    require(digest(status_raw) == status_lock['selected_tsv_sha256'] and len(status_raw) == status_lock['selected_tsv_bytes'],
            'Scoped V01 ledger bytes differ')
    status_path = temp / 'status-selected.tsv'
    status_path.write_bytes(status_raw)
    selected = temp / 'units'
    selected.mkdir()
    for source_id in IDS:
        (selected / (source_id + '.json')).symlink_to(inputs.path(f'translation/en/units/{source_id}.json'))
    report = p.validate_translation_units(corpus, translation_dir=selected, status_path=status_path,
                                         formal_entry_authorized=False, validation_only=True)
    require(report['valid'] and not report['warnings'], 'V01 existing unit validator: ' + repr(report['errors'] + report['warnings']))
    require(report['translation_files'] == 56 and report['status_counts'] == {'draft': 56}, 'V01 draft population differs')
    require(sum(x['source_paragraphs_covered'] for x in report['files']) == 1951,
            'V01 paragraph coverage differs')
    require(all(x['complete_source_coverage'] and not x['empty_english_segments'] and x['title_translated'] for x in report['files']),
            'V01 incomplete content/title')
    documents = [p.load_json(inputs.path(f'translation/en/units/{source_id}.json')) for source_id in IDS]
    require(p.translation_work_package_subject_sha256(milestone_id='M5', scope=scope, documents=documents) == SUBJECT,
            'Existing canonical V01 subject differs')
    inputs.verify()
    return p, inputs, corpus, volume_plan, report, selected, status_raw


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', required=True)
    parser.add_argument('--dossier-path', required=True)
    parser.add_argument('--dossier-sha256', required=True)
    parser.add_argument('--confirmed-at', required=True)
    parser.add_argument('--input-manifest-path', required=True, help='Exact retained same-P input manifest')
    parser.add_argument('--input-sha256', required=True)
    parser.add_argument('--receipt-id', required=True, help='Root-allocated actual ID; never allocated by this script')
    parser.add_argument('--execute', action='store_true')
    args = parser.parse_args()
    require(re.fullmatch(r'RCP-[0-9]{8}-[0-9]{4}', args.receipt_id), 'Malformed root receipt ID')
    require(args.receipt_id[4:12] == args.confirmed_at[:10].replace('-', ''), 'Receipt ID date differs from actual creation date')
    root = Path(args.repo).resolve()
    with tempfile.TemporaryDirectory(prefix='v01-root-install-') as directory:
        temp = Path(directory)
        p, inputs, corpus, plan, target_report, selected, status_raw = content_preflight(
            root, args.dossier_path, args.dossier_sha256, args.confirmed_at, args.input_sha256, temp, args.input_manifest_path)
        before_registry = (root / REGISTRY).read_bytes()
        before_control = (root / CONTROL).read_bytes()
        control = json.loads(before_control)
        require(len(control['packages']) == 14, 'Expected exact 14-package control')
        # First M5 package only. Every other stage must remain untouched/inactive.
        for row in control['packages']:
            for stage in ('m5', 'm6'):
                require(row[stage]['status'] == 'not-started', 'Unexpected existing active package/stage')
        require(not (root / 'translation/en/metadata.json').exists(), 'Metadata now exists; outside this narrow installation')
        receipt = {'receipt_id': args.receipt_id, 'task_id': PRODUCER, 'role': 'producer', 'stage': 'M5',
                   'scope_id': 'TR-V01', 'input_sha256': args.input_sha256, 'output_path': args.dossier_path,
                   'output_sha256': args.dossier_sha256, 'review_of_receipt_id': '', 'context_policy': 'full-context',
                   'status': 'completed', 'created_at': args.confirmed_at,
                   'notes': 'Actual TR-V01 M5 producer; 56 draft units/1951 paragraphs; not M6 or PROJECT acceptance.'}
        incoming = temp / 'incoming.tsv'
        incoming.write_text(p._tsv_rows_text(p.TASK_RECEIPT_HEADER, [receipt]), encoding='utf-8', newline='')
        candidate_registry = temp / 'registry.tsv'
        candidate_registry.write_bytes(before_registry)
        # Existing append validation/writer operates ONLY on the disposable copy.
        append = p.assemble_task_receipts(p.Path(incoming), registry_path=p.Path(candidate_registry))
        require(append['valid'], 'Existing receipt assembly rejects candidate')
        require(append['validated_output_receipt_ids'] == [args.receipt_id]
                or set(append['validated_output_receipt_ids']) == {args.receipt_id}, 'Unexpected receipt output scope')
        candidate = deepcopy(control)
        row = next(x for x in candidate['packages'] if x['scope_id'] == 'TR-V01')
        row['m5'].update(status='produced', producer_receipt_id=args.receipt_id,
                         dossier_path=args.dossier_path, updated_at=args.confirmed_at,
                         notes='Actual volume producer completed; exact draft package only. No M6 or whole-book M5 acceptance.')
        candidate_control = temp / 'translation-work-packages.json'
        candidate_raw = (json.dumps(candidate, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
        candidate_control.write_bytes(candidate_raw)
        original_registry_path = p.TASK_RECEIPTS_PATH

        def validate_package(control_path, registry_path):
            # Explicit temporary registry selection, not a validator replacement.
            p.TASK_RECEIPTS_PATH = p.Path(registry_path)
            try:
                result = p.validate_translation_work_packages(
                    corpus, plan, {'items': []}, target_report, {'present': False},
                    path=p.Path(control_path), translation_dir=p.Path(selected),
                    metadata_path=p.Path(root / 'translation/en/metadata.json'))
            finally:
                p.TASK_RECEIPTS_PATH = original_registry_path
            require(result['valid'], 'Existing package validator: ' + repr(result['errors']))
            require(result['m5_produced_packages'] == 1 and result['by_scope']['TR-V01']['m5_produced'],
                    'V01 is not the sole produced package')
            require(not result['m5_complete'] and not result['m6_complete'] and result['m6_reviewed_packages'] == 0
                    and result['m6_approved_packages'] == 0, 'Unexpected whole-stage or M6 completion')
            return result

        validate_package(candidate_control, candidate_registry)
        payloads = {p.Path(root / REGISTRY): candidate_registry.read_bytes(), p.Path(root / CONTROL): candidate_raw}
        handoff = p._prepare_install_evidence_handoff(payloads, None)
        require(handoff is None, 'Unexpected retired evidence alias handoff')
        inputs.verify()
        require(selected_status(inputs) == status_raw, 'V01 ledger changed during preflight')
        require((root / REGISTRY).read_bytes() == before_registry and (root / CONTROL).read_bytes() == before_control,
                'Formal registry/control changed during preflight')
        # Serialize a scalar-only summary BEFORE the formal transaction.
        summary = {'executed': args.execute, 'receipt_id': args.receipt_id, 'scope_id': 'TR-V01',
                   'm5_subject_sha256': SUBJECT, 'units': 56, 'paragraphs': 1951,
                   'registry_sha256': digest(payloads[p.Path(root / REGISTRY)]),
                   'control_sha256': digest(candidate_raw), 'm5_complete': False, 'm6_complete': False}
        summary_text = json.dumps(summary, ensure_ascii=False, sort_keys=True)
        if args.execute:
            def verify():
                for path, raw in payloads.items():
                    require(path.read_bytes() == raw, 'Installed bytes differ: ' + str(path))
                inputs.verify()
                require(selected_status(inputs) == status_raw, 'V01 ledger drift during installation')
                validate_package(root / CONTROL, root / REGISTRY)
            # The sole formal mutation; verifier is read-only. Any failure rolls
            # BOTH files back. No receipt append or report serialization here.
            p._atomic_replace_file_set(payloads, verify=verify)
        print(summary_text)


if __name__ == '__main__':
    main()
