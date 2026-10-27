"""Independent C regression tests. Generated identities/evidence are fixtures only."""
import copy
import ast
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import finalize_technical_review as f

p, s, ROOT, HERE = f.pipeline, f.successor, f.ROOT, f.CANDIDATE
FAKE_C = '22222222-2222-4222-8222-222222222222'


def write(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


class CounterCompatibilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.receipts = p.validate_task_receipts()
        cls.base = p.load_json(ROOT / s.LEGACY_ASSET_CANDIDATE['path'])

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='c-test-', dir=HERE)
        self.addCleanup(self.temp.cleanup)
        self.job = Path(self.temp.name)
        self.candidate = self.job / 'candidate'
        self.candidate.mkdir()
        write(self.job / 'stdout.jsonl', {'type': 'thread.started', 'thread_id': FAKE_C})
        # First event has to be JSONL, not indented JSON.
        (self.job / 'stdout.jsonl').write_text(json.dumps({'type': 'thread.started', 'thread_id': FAKE_C}) + '\n', encoding='utf-8')
        (self.job / 'counter-review.md').write_text('Synthetic C fixture only; no editorial acceptance.', encoding='utf-8')
        for name in ('m2_recovery_successor.py', 'finalize_technical_review.py', 'novel_pipeline.patch'):
            (self.candidate / name).write_bytes((HERE / name).read_bytes())
        self.review = {
            'schema_version': 1, 'task_id': FAKE_C,
            'subject_sha256': f.canonical({k: v for k, v in self.base.items() if k not in {'technical_evidence', 'notes'}}),
            'producer_output_sha256': s.LEGACY_ASSET_PRODUCER['sha256'],
            'producer_candidate': s.LEGACY_ASSET_CANDIDATE,
            'disposition': 'verified-technical-only',
            'readable_evidence': f.locked_ref(self.job / 'counter-review.md'),
            'reviewed_files': [
                {'path': row[key], 'sha256': row[sha]} for row in self.base['file_transitions']
                for key, sha in (('before_copy', 'before_sha256'), ('candidate_copy', 'after_sha256'))
            ] + [f.locked_ref(self.candidate / name) for name in ('m2_recovery_successor.py', 'finalize_technical_review.py', 'novel_pipeline.patch')],
            'new_literary_acceptance': False,
        }
        self.review_path = self.candidate / 'review.json'
        self.path = self.candidate / 'fixture.json'
        self.sync()

    def sync(self):
        write(self.review_path, self.review)
        manifest = copy.deepcopy(self.base)
        manifest['technical_evidence'] = [
            {'task_id': s.LEGACY_ASSET_PRODUCER_ID, 'artifact': s.LEGACY_ASSET_PRODUCER},
            {'task_id': self.review['task_id'], 'artifact': f.locked_ref(self.review_path)},
        ]
        write(self.path, manifest)
        return manifest

    def validate(self, **kwargs):
        return s.validate_legacy_asset_successor(p, self.path, self.receipts, **kwargs)

    def test_finalizer_uses_existing_markdown_p_and_preserves_m0_metadata(self):
        with mock.patch.object(f, 'CANDIDATE', self.candidate):
            result = f.finalize(ROOT / s.LEGACY_ASSET_CANDIDATE['path'], ROOT / s.LEGACY_ASSET_PRODUCER['path'], self.review_path, self.candidate / 'final.json')
        self.assertTrue(result['valid'])
        self.assertEqual(result['errors'], [])
        self.assertIn('adjudication_receipt_id', result)
        self.assertFalse(result['new_literary_acceptance'])
        self.assertFalse(result['m1_re_signed'])
        self.assertFalse(result['receipt_input_rewritten'])
        self.assertEqual(f.locked_ref(ROOT / s.LEGACY_ASSET_PRODUCER['path']), s.LEGACY_ASSET_PRODUCER)

    def test_finalizer_rejects_overwrite_outside_output_and_failed_publication(self):
        with mock.patch.object(f, 'CANDIDATE', self.candidate):
            for out in (self.path, self.job / 'outside.json'):
                with self.subTest(output=out), self.assertRaises(ValueError):
                    f.finalize(ROOT / s.LEGACY_ASSET_CANDIDATE['path'], ROOT / s.LEGACY_ASSET_PRODUCER['path'], self.review_path, out)
            self.review['subject_sha256'] = '0' * 64
            self.sync()
            out = self.candidate / 'rejected.json'
            with self.assertRaises(p.PipelineError):
                f.finalize(ROOT / s.LEGACY_ASSET_CANDIDATE['path'], ROOT / s.LEGACY_ASSET_PRODUCER['path'], self.review_path, out)
            self.assertFalse(out.exists())
            self.assertEqual(list(self.candidate.glob('finalizer-check-*')), [])

    def test_self_review_wrong_host_id_wrong_lock_and_wrong_subject_rejected(self):
        original = copy.deepcopy(self.review)
        for key, value in [('task_id', s.LEGACY_ASSET_PRODUCER_ID), ('task_id', '33333333-3333-4333-8333-333333333333'),
                           ('producer_output_sha256', '0' * 64), ('subject_sha256', '0' * 64),
                           ('new_literary_acceptance', True)]:
            with self.subTest(key=key, value=value):
                self.review = {**original, key: value}
                self.sync()
                with self.assertRaises(p.PipelineError): self.validate()

    def test_future_version_or_wrong_p_attribution_rejected(self):
        manifest = self.sync()
        manifest['technical_evidence'][0]['task_id'] = FAKE_C
        write(self.path, manifest)
        with self.assertRaises(p.PipelineError): self.validate()
        manifest = self.sync()
        # Same bytes at a new location still constitute a different locked subject.
        row = manifest['file_transitions'][0]
        copied = self.candidate / 'after-AGENTS.md'
        copied.write_bytes((ROOT / row['candidate_copy']).read_bytes())
        row['candidate_copy'] = copied.relative_to(ROOT).as_posix()
        write(self.path, manifest)
        with self.assertRaisesRegex(p.PipelineError, 'subject differs'): self.validate()

    def test_readable_and_implementation_drift_rejected(self):
        for target in [self.job / 'counter-review.md', self.candidate / 'm2_recovery_successor.py', self.candidate / 'finalize_technical_review.py', self.candidate / 'novel_pipeline.patch']:
            original = target.read_bytes()
            with self.subTest(path=target.name):
                target.write_bytes(original + b'changed')
                with self.assertRaisesRegex(p.PipelineError, 'artifact lock'): self.validate()
                target.write_bytes(original)

    def test_wrong_technical_reference_and_external_path_rejected(self):
        original = self.sync()
        for ref in ({'path': self.review_path.relative_to(ROOT).as_posix(), 'sha256': '0' * 64},
                    {'path': '../outside.json', 'sha256': '0' * 64}):
            manifest = copy.deepcopy(original)
            manifest['technical_evidence'][1]['artifact'] = ref
            write(self.path, manifest)
            with self.assertRaises(p.PipelineError): self.validate()

    def test_frozen_boundaries_and_extra_foundation_fields_rejected(self):
        for forbidden in ('仙逆.txt', 'data/editorial/patches.json', 'data/governance/task-receipts.tsv', 'data/editorial/gate.json'):
            manifest = self.sync()
            manifest['file_transitions'][0]['path'] = forbidden
            write(self.path, manifest)
            with self.subTest(path=forbidden), self.assertRaises(p.PipelineError): self.validate()
        for key, value in [('project_id', 'other'), ('target_language', 'fr'), ('use_scope', {}), ('receipt_contract_sha256', '0' * 64), ('unexpected_field', True)]:
            manifest = self.sync()
            manifest['current_payload'][key] = value
            write(self.path, manifest)
            with self.subTest(field=key), self.assertRaisesRegex(p.PipelineError, 'foundation field'): self.validate()

    def test_inherited_three_task_receipts_cannot_be_reassigned(self):
        recovery = p.load_json(p.M2_RECOVERY_ROUTE_SUCCESSOR_PATH)
        ids = recovery['m0_authority']['receipt_ids']
        original = self.receipts
        for key, value in [('task_id', original['by_id'][ids[0]]['task_id']), ('status', 'completed'), ('notes', 'future-wrapper')]:
            self.receipts = copy.deepcopy(original)
            self.receipts['by_id'][ids[2]][key] = value
            with self.subTest(field=key), self.assertRaises(p.PipelineError): self.validate()
        self.receipts = original

    def test_original_operational_and_technical_witness_drift_rejected(self):
        original = Path.read_bytes
        prior = p.load_json(ROOT / s.LEGACY_ASSET_PREDECESSOR['path'])
        operational = p.load_json(ROOT / prior['predecessor']['path'])
        targets = [ROOT / row['path'] for row in operational['current_files'] if row['path'] != 'AGENTS.md']
        targets += [ROOT / operational[key]['path'] for key in ('predecessor', 'continuation', 'incident')]
        targets += [ROOT / row['artifact']['path'] for row in prior['technical_evidence']]
        for target in targets:
            def changed(path, t=target):
                raw = original(path)
                return raw + b'drift' if path.resolve() == t.resolve() else raw
            with self.subTest(path=str(target.relative_to(ROOT))), mock.patch.object(Path, 'read_bytes', changed):
                with self.assertRaises(p.PipelineError): self.validate()

    def test_simulated_install_keeps_live_foundation_gate_and_stage_boundaries(self):
        manifest = self.sync()
        formal = ROOT / 'data/governance/incidents/M0-M2-LEGACY-ASSETS-COMPATIBILITY-20261004.json'
        overlay = {ROOT / row['path']: (ROOT / row['candidate_copy']).read_bytes() for row in manifest['file_transitions']}
        overlay[formal] = self.path.read_bytes()
        original_bytes, original_text, original_is_file = Path.read_bytes, Path.read_text, Path.is_file
        def read_bytes(path): return overlay[path] if path in overlay else original_bytes(path)
        def read_text(path, *args, **kwargs): return overlay[path].decode('utf-8') if path in overlay else original_text(path, *args, **kwargs)
        def is_file(path): return True if path in overlay else original_is_file(path)
        audit = p.load_json(ROOT / 'build/reports/source-audit.json')
        gate_document = p.load_json(p.GATE_PATH)
        decisions = p.validate_editorial_decisions(gate_document)
        gate_before = p.validate_gate_artifact_locks(gate_document, decisions)
        with mock.patch.object(Path, 'read_bytes', read_bytes), mock.patch.object(Path, 'read_text', read_text), mock.patch.object(Path, 'is_file', is_file), mock.patch.dict(sys.modules, {'scripts.m2_recovery_successor': s}):
            result = s.validate_legacy_asset_successor(p, formal, self.receipts, audit=audit, verify_live=True)
            self.assertTrue(result['valid'])
            resolved = p.resolve_m0_foundation_chain(audit, self.receipts)
            self.assertTrue(resolved['valid'], resolved['errors'])
            gate_after = p.validate_gate_artifact_locks(gate_document, decisions)
            self.assertEqual(gate_before['verified'], gate_after['verified'])
            self.assertTrue(gate_after['verified']['full_text_alignment_completed'])
            self.assertFalse(gate_after['verified']['chinese_nomenclature_research_completed'])
            audit['task_receipts']['m0_project_chain'] = resolved
            contract = json.loads(overlay[ROOT / 'data/editorial/milestones.json'])
            states = p.compute_pretranslation_milestones(audit, contract, audit['translation_volume_plan'])
            self.assertEqual({key: states['rows'][key]['state'] for key in ('M0', 'M1', 'M2', 'M3')},
                             {'M0': 'accepted', 'M1': 'accepted', 'M2': 'in_progress', 'M3': 'blocked'})

    def test_single_pipeline_call_change_tracks_c_report_and_byte_witnesses(self):
        source = (ROOT / 'scripts/novel_pipeline.py').read_text(encoding='utf-8')
        old = 'ROOT / "data/governance/incidents/M0-M2-EXTERNAL-COMPATIBILITY-20261003.json"]'
        new = 'ROOT / "data/governance/incidents/M0-M2-EXTERNAL-COMPATIBILITY-20261003.json",\n               ROOT / "data/governance/incidents/M0-M2-LEGACY-ASSETS-COMPATIBILITY-20261004.json"]'
        self.assertEqual(source.count(old), 1)
        parsed = ast.parse(source.replace(old, new))
        function = next(n for n in parsed.body if isinstance(n, ast.FunctionDef) and n.name == 'build_input_fingerprint')
        env = dict(p.__dict__)
        for key, value in list(env.items()):
            if isinstance(value, Path): env[key] = self.job / ('absent-' + key)
        env['ROOT'] = self.job
        empty = self.job / 'empty.json'
        write(empty, {})
        for key in ('GATE_PATH', 'DELIVERY_GATE_PATH', 'LOCAL_MASTER_CHECKSUMS_PATH'): env[key] = empty
        exec(compile(ast.Module(body=[function], type_ignores=[]), '<reviewed-fingerprint>', 'exec'), env)
        fingerprint = env['build_input_fingerprint']
        config = {key: 'absent' for key in ('cleaning_log_path', 'source_path', 'patches_path')}
        incident = self.job / 'data/governance/incidents/M0-M2-LEGACY-ASSETS-COMPATIBILITY-20261004.json'
        incident.parent.mkdir(parents=True)
        witness = self.job / 'before.txt'
        witness.write_bytes(b'byte-witness')
        readable = self.job / 'readable.md'
        readable.write_bytes(b'c-report')
        technical = self.job / 'technical.json'
        ref = lambda path: {'path': path.relative_to(self.job).as_posix(), 'sha256': f.digest(path.read_bytes())}
        write(technical, {'readable_evidence': ref(readable), 'reviewed_files': [ref(witness)]})
        write(incident, {'technical_evidence': [{'artifact': ref(technical)}]})
        for target in (incident, technical, witness, readable):
            original = target.read_bytes()
            before = fingerprint(config)
            with self.subTest(path=target.name):
                target.write_bytes(original + b' ')
                self.assertNotEqual(before, fingerprint(config))
                target.unlink()
                self.assertNotEqual(before, fingerprint(config))
                target.write_bytes(original)


if __name__ == '__main__':
    stream = io.StringIO()
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(CounterCompatibilityTests)
    result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
    output = stream.getvalue()
    print(output)
    (HERE.parent / 'test-results/c-targeted.txt').write_text(output, encoding='utf-8')
    sys.exit(not result.wasSuccessful())
