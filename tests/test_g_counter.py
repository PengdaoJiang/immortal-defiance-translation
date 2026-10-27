from __future__ import annotations
import contextlib
import copy
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

JOB = Path(__file__).resolve().parents[1] / 'build/test-g-counter'
JOB.mkdir(parents=True, exist_ok=True)

from test_termbase import pipeline as p, WORKSPACE_ROOT
import test_g_compat as producer_helpers
tempfile.tempdir = str(JOB)
LEGACY = ('candidates.tsv', 'candidate-links.tsv', 'corpus-manifest.json')

@contextlib.contextmanager
def local_paths(root):
    """Redirect all pipeline absolute file constants into this job fixture."""
    with contextlib.ExitStack() as stack:
        for name, value in list(vars(p).items()):
            if isinstance(value, Path) and value.is_absolute():
                for prefix in (WORKSPACE_ROOT, Path(p.__file__).resolve().parents[1]):
                    if value.is_relative_to(prefix):
                        stack.enter_context(mock.patch.object(p, name, root / value.relative_to(prefix)))
                        break
        stack.enter_context(mock.patch.object(p, 'ROOT', root))
        stack.enter_context(mock.patch.object(p, 'TERMBASE_DIR', root / 'data/termbase'))
        stack.enter_context(mock.patch.object(p, 'NOMENCLATURE_DIR', root / 'data/nomenclature'))
        stack.enter_context(mock.patch.object(p, 'TASK_RECEIPTS_PATH', root / 'data/governance/task-receipts.tsv'))
        stack.enter_context(mock.patch.object(p, 'NOMENCLATURE_MANIFEST_PATH', root / 'data/nomenclature/manifest.json'))
        stack.enter_context(mock.patch.object(p, 'GATE_PATH', root / 'data/editorial/gate.json'))
        yield

def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False) + '\n', encoding='utf-8')

class CounterFingerprintTests(unittest.TestCase):
    def check_fingerprint(self, origin):
        with tempfile.TemporaryDirectory(dir=JOB) as temporary, local_paths(Path(temporary)):
            root = Path(temporary)
            p.TERMBASE_DIR.mkdir(parents=True)
            refs = []
            for name in (*LEGACY, 'entities.tsv', 'terms.tsv', 'aliases.tsv', 'relations.tsv', 'term-variants.tsv'):
                file = p.TERMBASE_DIR / name
                file.write_text('{}\n' if name.endswith('.json') else 'fixture\n', encoding='utf-8')
                refs.append({'path': file.relative_to(root).as_posix(), 'sha256': p.sha256_bytes(file.read_bytes())})
            gate = {'artifact_locks': {'english_naming_system_approved': refs}} if origin == 'gate' else {}
            write_json(p.GATE_PATH, gate)
            write_json(p.NOMENCLATURE_MANIFEST_PATH, {'evidence': refs} if origin == 'recursive-evidence' else {})
            original_load = p.load_json
            def load(path):
                return original_load(path) if Path(path).is_file() else {}
            config = {'cleaning_log_path': 'source-cleaning-log.md', 'source_path': 'source.txt', 'patches_path': 'patches.json'}
            with mock.patch.object(p, 'load_json', side_effect=load):
                before = p.build_input_fingerprint(config)
                for name in LEGACY:
                    (p.TERMBASE_DIR / name).write_text('changed historic bytes\n', encoding='utf-8')
                self.assertEqual(before, p.build_input_fingerprint(config), origin)
                for name in LEGACY:
                    (p.TERMBASE_DIR / name).unlink()
                self.assertEqual(before, p.build_input_fingerprint(config), origin + '-missing')
                for name in ('entities', 'terms', 'aliases', 'relations', 'term-variants'):
                    f = p.TERMBASE_DIR / (name + '.tsv')
                    f.write_text('changed current bytes\n', encoding='utf-8')
                    self.assertNotEqual(before, p.build_input_fingerprint(config), name)
                    f.write_text('fixture\n', encoding='utf-8')
                # The evidence document itself and unrelated witnesses still lock.
                write_json(p.NOMENCLATURE_MANIFEST_PATH, {'changed': True})
                self.assertNotEqual(before, p.build_input_fingerprint(config))

    def test_gate_cannot_reintroduce_retired_fingerprint_dependencies(self):
        self.check_fingerprint('gate')

    def test_recursive_evidence_cannot_reintroduce_retired_fingerprint_dependencies(self):
        self.check_fingerprint('recursive-evidence')

class SeedReadProbeTests(unittest.TestCase):
    def test_only_external_history_reads_two_tables(self):
        class ProbeComplete(Exception): pass
        class StopAtFirstConsumption(list):
            def __iter__(self): raise ProbeComplete()
        corpus = SimpleNamespace(units=[], volumes=[], paragraphs=[], paratext_paragraphs=[])
        for external, permission, chinese_only, expected in (
            (False, False, False, 5), (False, True, False, 5),
            (True, False, False, 2), (True, True, False, 5),
            (True, True, True, 2),
        ):
            with self.subTest(external=external, permission=permission, chinese_only=chinese_only):
                loaded = []
                def seed(_dir, name, errors):
                    loaded.append(name)
                    return StopAtFirstConsumption()
                screen = {'errors': [], 'inherited_item_ids': [], 'required_item_ids': [], 'groups': [], 'inherited_membership': {}}
                with (
                    mock.patch.object(p, 'validate_task_receipts', return_value={'valid': True, 'by_id': {}}),
                    mock.patch.object(p, 'load_json', return_value={}),
                    mock.patch.object(p, '_m2_external_route', return_value=external),
                    mock.patch.object(p, '_m2_external_english_permission', return_value=permission),
                    mock.patch.object(p, '_load_nomenclature_table', return_value=[]),
                    mock.patch.object(p, 'validate_m2_external_screening', return_value=screen),
                    mock.patch.object(p, '_load_termbase_table', side_effect=seed),
                ):
                    with self.assertRaises(ProbeComplete):
                        p.validate_nomenclature(corpus, 'A' * 64, _chinese_only=chinese_only)
                self.assertEqual(loaded, ['entities', 'terms'] if expected == 2 else list(p.TERMBASE_TABLE_SCHEMAS))

class AssemblyTests(unittest.TestCase):
    def exercise(self, failure=None):
        with tempfile.TemporaryDirectory(dir=JOB) as temporary, local_paths(Path(temporary)):
            root = Path(temporary)
            target = root / 'package'
            formal = root / 'data'
            registry = root / 'data/governance/task-receipts.tsv'
            for name in p.NOMENCLATURE_TABLE_SCHEMAS:
                path = target / 'nomenclature' / (name + '.tsv')
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(('new-nomenclature-' + name).encode())
            for name in p.TERMBASE_TABLE_SCHEMAS:
                path = target / 'termbase' / (name + '.tsv')
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(('new-termbase-' + name).encode())
            (target / 'research').mkdir()
            (target / 'research/sources.tsv').write_bytes(b'new-sources')
            (target / 'nomenclature/manifest.json').write_bytes(b'{}')
            census = target / 'nomenclature/n0-inventory-coverage.tsv'
            census.write_bytes(b'unchanged-legacy-census')
            p.N0_INVENTORY_COVERAGE_PATH.parent.mkdir(parents=True, exist_ok=True)
            p.N0_INVENTORY_COVERAGE_PATH.write_bytes(census.read_bytes())
            paths = [registry, p.NOMENCLATURE_MANIFEST_PATH, p.RESEARCH_SOURCES_PATH]
            paths += [p.NOMENCLATURE_DIR / (n + '.tsv') for n in p.NOMENCLATURE_TABLE_SCHEMAS]
            paths += [p.TERMBASE_DIR / (n + '.tsv') for n in p.TERMBASE_TABLE_SCHEMAS]
            for path in paths:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(b'old-' + path.name.encode())
            for name in LEGACY:
                (p.TERMBASE_DIR / name).write_bytes(b'preserved-legacy-' + name.encode())
            original = {f: f.read_bytes() for f in formal.rglob('*') if f.is_file()}
            batch = 'M3-N2N4-FIXTURE'
            roles = [('producer', 'p', ''), ('counter-reviewer', 'c', 'p'), ('adjudicator', 'a', 'c')]
            rows = [{'receipt_id': rid, 'stage': 'M3', 'role': role, 'status': 'accepted', 'scope_id': batch, 'review_of_receipt_id': prev} for role, rid, prev in roles]
            by_id = {v['receipt_id']: v for v in rows}
            if failure == 'missing-batch': by_id = {}
            if failure == 'extra-batch': by_id['extra'] = {**rows[-1], 'receipt_id': 'extra', 'scope_id': 'M3-N2N4-EXTRA'}
            if failure == 'extra-receipt': rows.append({**rows[0], 'receipt_id': 'orphan'})
            valid = {'valid': True, 'errors': [], 'english_naming_complete': True, 'canonical_promotion_complete': True,
                     'accepted_m3_batches': 1, 'm3_batch_total': 1, 'chinese_projection_sha256': 'B' * 64}
            candidate = copy.deepcopy(valid)
            final = copy.deepcopy(valid)
            if failure == 'incomplete-coverage': candidate['accepted_m3_batches'] = 0
            if failure == 'changed-chinese': candidate['chinese_projection_sha256'] = 'C' * 64
            if failure == 'post-write': final['valid'] = False
            check_count = 0
            def validate(*args, **kwargs):
                nonlocal check_count
                check_count += 1
                if check_count == 3:
                    self.assertEqual(registry.read_bytes(), b'new-registry')
                    for name in p.TERMBASE_TABLE_SCHEMAS:
                        self.assertEqual((p.TERMBASE_DIR / (name + '.tsv')).read_bytes(), ('new-termbase-' + name).encode())
                return (valid, candidate, final)[check_count - 1]
            with (
                mock.patch.object(p, '_current_corpus_for_assembly', return_value=({}, '', [], [], object(), 'A' * 64)),
                mock.patch.object(p, 'validate_nomenclature', side_effect=validate),
                mock.patch.object(p, 'validate_m2_nomenclature_snapshot', return_value={'valid': True, 'complete': True}),
                mock.patch.object(p, 'load_json', return_value={'schema_version': 2, 'chinese_projection_sha256': 'B' * 64}),
                mock.patch.object(p, 'require_m2_external_acceptance_for_m3') as prerequisite,
                mock.patch.object(p, '_prepare_m3_receipt_merge', return_value=('new-registry', rows)),
                mock.patch.object(p, 'validate_task_receipts', return_value={'valid': True, 'by_id': by_id}),
                mock.patch.object(p, '_load_nomenclature_table', return_value=[]),
                mock.patch.object(p, 'm3_n2n4_batches', return_value=[{'batch_id': batch}]),
                mock.patch.object(p, 'validate_termbase', return_value={'valid': True}),
            ):
                messages = {'missing-batch': 'complete declared package set', 'extra-batch': 'complete declared package set',
                            'extra-receipt': 'exactly the three-row chain', 'incomplete-coverage': 'complete N2-N4 validation',
                            'changed-chinese': 'changes the accepted frozen M2', 'post-write': 'post-write verification failed'}
                if failure:
                    with self.assertRaisesRegex(p.PipelineError, messages[failure]):
                        p.assemble_m3_naming_system(target, registry_path=registry)
                    self.assertEqual(original, {f: f.read_bytes() for f in formal.rglob('*') if f.is_file()})
                else:
                    report = p.assemble_m3_naming_system(target, registry_path=registry)
                    self.assertEqual(report['formal_write_count'], len(paths))
                    self.assertEqual(check_count, 3)
                prerequisite.assert_called_once()
                for name in LEGACY:
                    self.assertEqual((p.TERMBASE_DIR / name).read_bytes(), b'preserved-legacy-' + name.encode())
                    self.assertFalse((target / 'termbase' / name).exists())
                self.assertEqual(list((root / 'build/staging').glob('*')), [])

    def test_missing_legacy_files_allow_complete_atomic_package(self): self.exercise()
    def test_missing_batch_rejected_without_write(self): self.exercise('missing-batch')
    def test_extra_batch_rejected_without_write(self): self.exercise('extra-batch')
    def test_extra_receipt_rejected_without_write(self): self.exercise('extra-receipt')
    def test_incomplete_coverage_rejected_without_write(self): self.exercise('incomplete-coverage')
    def test_chinese_projection_drift_rejected_without_write(self): self.exercise('changed-chinese')
    def test_failed_formal_verification_rolls_back_entire_package(self): self.exercise('post-write')

class MilestoneInterfaceTests(unittest.TestCase):
    def test_exact_three_deliverables_removal_keeps_contract(self):
        path = WORKSPACE_ROOT / 'build/cli-construction/legacy-assets-G-consumer-counter-20261004-a/job-01/candidate/milestones-G-only.json'
        p.validate_milestone_contract(path)
        before = json.loads((WORKSPACE_ROOT / 'build/cli-construction/legacy-assets-G-consumer-counter-20261004-a/job-01/evidence/milestones-before.json').read_bytes())
        expected = copy.deepcopy(before)
        expected['milestones'][3]['deliverables'] = [v for v in expected['milestones'][3]['deliverables'] if v not in ['data/termbase/' + v for v in LEGACY]]
        self.assertEqual(json.loads(path.read_bytes()), expected)
        self.assertEqual(len(before['milestones'][3]['deliverables']) - len(expected['milestones'][3]['deliverables']), 3)
        with tempfile.TemporaryDirectory(dir=JOB) as temporary:
            for missing in ('M1', 'M2'):
                bad = copy.deepcopy(expected)
                bad['milestones'][3]['depends_on'].remove(missing)
                output = Path(temporary) / 'bad.json'
                write_json(output, bad)
                with self.assertRaises(p.PipelineError): p.validate_milestone_contract(output)

class FiveTableRejectionTests(unittest.TestCase):
    def test_current_five_table_fields_ids_categories_foreign_keys_and_anchors(self):
        _, _, tables = producer_helpers._promotion_fixture()
        tables['terms'][0]['category'] = 'realm'
        units = [SimpleNamespace(source_unit_id=s, ordinal=i, source_line_start=i, source_line_end=i)
                 for i, s in enumerate(('SU-000001', 'SU-000017', 'SU-000106', 'SU-000115'), 1)]
        text = ['王林 铁柱', '凝气 凝气期', '王林 李慕婉', '李慕婉']
        records = [SimpleNamespace(source_line=i, text=v) for i, v in enumerate(text, 1)]
        corpus = SimpleNamespace(units=units)
        mutations = [
            ('entities', 'en_preferred', '', 'en_preferred must not be empty'),
            ('terms', 'en_preferred', '', 'en_preferred must not be empty'),
            ('aliases', 'en_alias', '', 'en_alias must not be empty'),
            ('relations', 'relation_type', '', 'relation_type must not be empty'),
            ('term-variants', 'zh_variant', '', 'zh_variant must not be empty'),
            ('entities', 'category', 'invalid', 'unsupported category'),
            ('terms', 'status', 'invalid', 'unsupported status'),
            ('term-variants', 'term_id', 'TERM-9999', 'unknown term_id'),
            ('term-variants', 'first_source_unit', 'SU-000001', 'does not occur'),
            ('entities', 'first_source_unit', 'SU-000017', 'does not occur'),
            ('terms', 'first_source_unit', 'SU-000001', 'does not occur'),
        ]
        with tempfile.TemporaryDirectory(dir=JOB) as temporary:
            root = Path(temporary)
            def validate(changed):
                for name, header in p.TERMBASE_TABLE_SCHEMAS.items():
                    (root / (name + '.tsv')).write_text(p._tsv_rows_text(header, changed[name]), encoding='utf-8')
                return p.validate_termbase({}, corpus, '\n'.join(text), text, records, termbase_dir=root)
            positive = validate(tables)
            self.assertTrue(positive['valid'], positive['errors'])
            for name, field, value, expected in mutations:
                with self.subTest(table=name, field=field):
                    changed = copy.deepcopy(tables)
                    changed[name][0][field] = value
                    report = validate(changed)
                    self.assertFalse(report['valid'])
                    self.assertIn(expected, '\n'.join(report['errors']))
            for name in tables:
                with self.subTest(duplicate_table=name):
                    changed = copy.deepcopy(tables)
                    changed[name].append(copy.deepcopy(changed[name][0]))
                    report = validate(changed)
                    self.assertFalse(report['valid'])
                    self.assertIn('duplicate', '\n'.join(report['errors']))
            validate(tables)
            (root / 'aliases.tsv').write_text('wrong\theader\n', encoding='utf-8')
            report = p.validate_termbase({}, corpus, '\n'.join(text), text, records, termbase_dir=root)
            self.assertFalse(report['valid'])
            self.assertIn('header', '\n'.join(report['errors']))

class ActiveCoverageTests(unittest.TestCase):
    def test_omitted_active_item_is_rejected_by_actual_nomenclature_validator(self):
        producer_helpers.CandidateNomenclatureTests.setUpClass()
        case = producer_helpers.CandidateNomenclatureTests()
        old_root = p.ROOT
        p.ROOT = producer_helpers.nomenclature_tests.ROOT
        try:
            report = case._validate(
                manifest=case._manifest(inventory_frozen=True, chinese_research_complete=True, english_naming_complete=True),
                tables={'items': [case._item()]},
            )
        finally:
            p.ROOT = old_root
        self.assertFalse(report['valid'])
        self.assertIn('M3 active dossiers must cover the active item set exactly once', '\n'.join(report['errors']))
        self.assertIn("missing=['NOM-000001']", '\n'.join(report['errors']))

class ReceiptRoleTests(unittest.TestCase):
    def test_each_missing_role_and_each_duplicate_task_pair_is_rejected(self):
        # Synthetic registry objects only, never official receipt/signature rows.
        tasks = ['11111111-1111-7111-8111-111111111111', '22222222-2222-7222-8222-222222222222', '33333333-3333-7333-8333-333333333333']
        ids = ('p', 'c', 'a')
        rows = {}
        for i, role in enumerate(('producer', 'counter-reviewer', 'adjudicator')):
            rows[ids[i]] = {'role': role, 'task_id': tasks[i], 'stage': 'M3', 'scope_id': 'M3-N2N4-FIXTURE',
                            'review_of_receipt_id': '' if i == 0 else ids[i-1],
                            'status': 'accepted' if i == 2 else 'completed', 'output_path': ids[i] + '.json', '_subject_sha256': 'A' * 64}
        def validate(current):
            return p.validate_receipt_chain({'valid': True, 'by_id': current}, producer_receipt_id='p', review_receipt_id='c',
                                           adjudication_receipt_id='a', stage='M3', scope_id='M3-N2N4-FIXTURE',
                                           dossier_path='p.json', subject_sha256='A' * 64)
        self.assertEqual(validate(rows), [])
        for removed in ids:
            changed = copy.deepcopy(rows)
            del changed[removed]
            self.assertIn('one or more task receipt IDs are unknown', validate(changed))
        for first, second in (('p', 'c'), ('p', 'a'), ('c', 'a')):
            changed = copy.deepcopy(rows)
            changed[first]['task_id'] = changed[second]['task_id']
            self.assertIn('production, counter-review, and adjudication require distinct Codex tasks', validate(changed))

if __name__ == '__main__': unittest.main()
