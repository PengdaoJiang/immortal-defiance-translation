"""Synthetic M6 entry/transaction checks; no project freeze or literary acceptance."""
import contextlib
import ast
import inspect
import io
import json
import sys
import subprocess
import tempfile
import unittest
import zipfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts import novel_pipeline as p, m5_bounded_freeze as b


class Sentinel(Exception):
    pass


class M6DispatchTests(unittest.TestCase):
    def args(self, **updates):
        values = dict(m6_only=True, m5_only=False, refresh=False,
                      editorial_store=None, m3_evidence_commit=None)
        values.update(updates)
        return SimpleNamespace(**values)

    def test_status_uses_bounded_preparation_without_global_build(self):
        with patch.object(b, 'prepare_m6', side_effect=Sentinel) as prepared, \
                patch.object(p, 'run_build') as global_build:
            with self.assertRaises(Sentinel):
                p.command_milestones(self.args())
        prepared.assert_called_once_with(p)
        global_build.assert_not_called()

    def test_m6_only_rejects_conflicting_routes_before_preparation(self):
        for update in ({'refresh': True}, {'editorial_store': Path('isolated')},
                       {'m3_evidence_commit': 'abc123'}, {'m5_only': True}):
            with self.subTest(update=update), \
                    patch.object(b, 'prepare_m6') as prepared, \
                    patch.object(p, 'run_build') as global_build:
                with self.assertRaises(p.PipelineError):
                    p.command_milestones(self.args(**update))
                prepared.assert_not_called()
                global_build.assert_not_called()

    def test_cli_exposes_m6_only(self):
        args = p.build_parser().parse_args(['milestones', '--m6-only'])
        self.assertTrue(args.m6_only)
        self.assertFalse(args.refresh)


class M6OutputTests(unittest.TestCase):
    """Exercise actual archive writes and rollback, with isolated entry evidence."""
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.m5_archive = self.root / 'data/editorial/history/M5-full-draft.zip'
        self.m5_snapshot = self.root / 'data/editorial/m5-full-draft-snapshot.json'
        self.m5_approval = self.root / 'data/editorial/full-draft-approval.json'
        self.m6_archive = self.root / 'data/editorial/history/M6-bilingual-approved.zip'
        self.m6_snapshot = self.root / 'data/editorial/m6-bilingual-approved-snapshot.json'
        self.unit = self.root / 'translation/en/units/SU-000001.json'
        for file in (self.m5_archive, self.m5_snapshot, self.m5_approval,
                     self.m6_archive, self.m6_snapshot, self.unit):
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_bytes(b'original:' + file.name.encode('utf-8'))
        self.unit.write_bytes(b'{"text":"Current revised M6 wording"}')
        self.m5_files = (self.m5_archive, self.m5_snapshot, self.m5_approval)
        self.m5_before = self.identities(self.m5_files)
        self.m6_before = {file: file.read_bytes() for file in (self.m6_archive, self.m6_snapshot)}
        stack = self.enterContext(contextlib.ExitStack())
        for name, value in {'ROOT': self.root, 'M5_TARGET_ARCHIVE_PATH': self.m5_archive,
                            'M5_TARGET_SNAPSHOT_PATH': self.m5_snapshot,
                            'FULL_DRAFT_APPROVAL_PATH': self.m5_approval,
                            'M6_TARGET_ARCHIVE_PATH': self.m6_archive,
                            'M6_TARGET_SNAPSHOT_PATH': self.m6_snapshot}.items():
            stack.enter_context(patch.object(p, name, value))
        self.guard = b.ReadGuard(p)
        for file in (*self.m5_files, self.unit):
            self.guard.add(file.relative_to(self.root).as_posix())
        self.guard.record_units()
        self.prepared = SimpleNamespace(
            guard=self.guard, corpus=SimpleNamespace(units=[SimpleNamespace(source_unit_id='SU-000001')]),
            critical='A' * 64, upstream_row={'state': 'accepted', 'evidence_digest': 'B' * 64},
            translation={'metadata': {}}, issues={})
        stack.enter_context(patch.object(b, 'prepare_m6', return_value=self.prepared))
        stack.enter_context(patch.object(b, 'evidence_note', return_value='synthetic bounded test'))
        self.global_build = stack.enter_context(patch.object(p, 'run_build', side_effect=AssertionError('global build')))
        self.delivery = stack.enter_context(patch.object(p, 'validate_delivery_gate', return_value={
            'decisions': {'full_draft_accepted': True, 'bilingual_edit_approved': False}}))
        self.facts = stack.enter_context(patch.object(p, '_stage_machine_facts', return_value={'reviewed': True}))
        self.entries = [{'path': self.unit.relative_to(self.root).as_posix(),
                         'sha256': p.sha256_bytes(self.unit.read_bytes())}]
        stack.enter_context(patch.object(p, '_target_tree_entries', return_value=self.entries))
        stack.enter_context(patch.object(p, 'validate_translation_volume_plan', return_value={}))
        self.validated = stack.enter_context(patch.object(p, 'validate_target_stage_snapshot',
                                                         return_value={'complete': True}))
        stack.enter_context(contextlib.redirect_stdout(io.StringIO()))

    @staticmethod
    def identities(files):
        return {file: (file.read_bytes(), file.stat().st_ino, file.stat().st_mtime_ns)
                for file in files}

    def freeze(self):
        return p.command_freeze_stage(SimpleNamespace(stage='M6', m3_evidence_commit=None))

    def assert_m5_untouched(self):
        self.assertEqual(self.identities(self.m5_files), self.m5_before)
        self.global_build.assert_not_called()

    def assert_m6_rolled_back(self):
        self.assertEqual({file: file.read_bytes() for file in self.m6_before}, self.m6_before)
        self.assertEqual(list(self.root.rglob('.m5-rollback-*')), [])
        self.assert_m5_untouched()

    def test_freeze_only_writes_m6_and_binds_accepted_m5(self):
        self.assertEqual(self.freeze(), 0)
        document = json.loads(self.m6_snapshot.read_bytes())
        self.assertEqual(document['milestone_id'], 'M6')
        self.assertEqual(document['quality_profile'], 'bilingual-approved-v1')
        self.assertEqual(document['upstream_acceptance_digest'], 'B' * 64)
        self.assertEqual(document['files'], self.entries)
        self.assertEqual(self.validated.call_args.kwargs['historical_acceptance'], False)
        with zipfile.ZipFile(self.m6_archive) as archive:
            self.assertEqual(archive.read(self.entries[0]['path']), self.unit.read_bytes())
        self.assert_m5_untouched()

    def test_unaccepted_m5_prevents_any_m6_output(self):
        self.prepared.upstream_row['state'] = 'in_progress'
        with self.assertRaisesRegex(p.PipelineError, 'M5.*accepted'):
            self.freeze()
        self.facts.assert_not_called()
        self.assert_m6_rolled_back()

    def test_already_accepted_m6_is_not_refrozen(self):
        self.delivery.return_value['decisions']['bilingual_edit_approved'] = True
        with self.assertRaisesRegex(p.PipelineError, 'already editorially accepted'):
            self.freeze()
        self.assert_m6_rolled_back()

    def test_current_m6_quality_failure_cannot_reuse_m5_pass(self):
        self.facts.return_value = {'reviewed': False}
        with self.assertRaisesRegex(p.PipelineError, 'quality profile is incomplete'):
            self.freeze()
        self.validated.assert_not_called()
        self.assert_m6_rolled_back()

    def test_final_m6_validation_failure_rolls_back_only_m6(self):
        self.validated.return_value = {'complete': False, 'errors': ['injected M6 mismatch']}
        with self.assertRaisesRegex(p.PipelineError, 'injected M6 mismatch'):
            self.freeze()
        self.assert_m6_rolled_back()

    def test_partial_m6_archive_failure_rolls_back_only_m6(self):
        def fail_archive(path, entries):
            self.assertEqual(path, self.m6_archive)
            path.write_bytes(b'partial M6 archive')
            raise OSError('injected M6 archive failure')
        with patch.object(p, '_write_deterministic_target_archive', side_effect=fail_archive):
            with self.assertRaisesRegex(OSError, 'injected M6 archive failure'):
                self.freeze()
        self.assert_m6_rolled_back()


class M5HistoricalProgressTests(unittest.TestCase):
    def setUp(self):
        stack = self.enterContext(contextlib.ExitStack())
        stack.enter_context(patch.object(p, '_stage_machine_facts', return_value={'drafts': False}))
        self.snapshot = stack.enter_context(patch.object(p, 'validate_target_stage_snapshot', return_value={
            'complete': True, 'machine_facts': {'drafts': True},
            'translation_snapshot_sha256': 'C' * 64, 'replayed_totals': {'draft_complete_units': 1}}))
        self.approval = stack.enter_context(patch.object(p, 'validate_delivery_approval', return_value={'complete': True}))
        self.arguments = dict(
            audit={'critical': {'sha256': 'A' * 64}}, corpus=SimpleNamespace(units=[object()]),
            volume_plan={}, rows={'M4': {'state': 'accepted', 'evidence_digest': 'B' * 64}},
            definitions={'M5': {'milestone_id': 'M5', 'title_zh': 'synthetic M5',
                               'depends_on': ['M4'], 'decision_names': ['full_draft_accepted'],
                               'machine_profile': 'full-draft-v1'}},
            delivery={'decisions': {'full_draft_accepted': True},
                      'artifact_locks': {'verified': {'full_draft_accepted': True}}},
            decisions={'full_draft_accepted': True},
            locks={'verified': {'full_draft_accepted': True}, 'states': {'full_draft_accepted': 'verified'}},
            translation_report={'translation_files': 1}, translation_issues={}, metadata={},
            totals={'draft_complete_units': 0})

    def test_stable_progress_is_opt_in_and_preserves_original_default(self):
        self.assertIs(inspect.signature(p._evaluate_m5_stage).parameters['stable_historical_progress'].default, False)
        default, _, _ = p._evaluate_m5_stage(**self.arguments)
        explicit_false, _, _ = p._evaluate_m5_stage(**self.arguments, stable_historical_progress=False)
        inherited, _, _ = p._evaluate_m5_stage(**self.arguments, stable_historical_progress=True)
        self.assertEqual(default, explicit_false)
        self.assertEqual(default['progress']['current'], 0)
        self.assertEqual(inherited['progress']['current'], 1)
        self.assertEqual(inherited['state'], 'accepted')
        self.assertTrue(self.snapshot.call_args.kwargs['historical_acceptance'])
        self.assertTrue(self.approval.call_args.kwargs['historical_acceptance'])

    def test_incomplete_snapshot_does_not_use_unverified_replay_totals(self):
        self.snapshot.return_value = {'complete': False, 'machine_facts': {'drafts': True}}
        row, _, _ = p._evaluate_m5_stage(**self.arguments, stable_historical_progress=True)
        self.assertEqual(row['progress']['current'], 0)
        self.assertNotEqual(row['state'], 'accepted')

    def test_unlocked_m5_does_not_inherit_historical_progress_or_facts(self):
        self.arguments['delivery']['artifact_locks']['verified']['full_draft_accepted'] = False
        row, _, _ = p._evaluate_m5_stage(**self.arguments, stable_historical_progress=True)
        self.assertEqual(row['progress']['current'], 0)
        self.assertFalse(row['machine_checks']['drafts'])
        self.assertFalse(self.snapshot.call_args.kwargs['historical_acceptance'])


class M6PreparedInheritanceTests(unittest.TestCase):
    """Run prepare_m6 and its native evaluator, mocking only domain validators."""
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.unit = self.root / 'translation/en/units/SU-000001.json'
        self.unit.parent.mkdir(parents=True)
        self.unit.write_bytes(b'{"text":"M6 work, different from the historical M5 draft"}')
        paths = {'FULL_DRAFT_APPROVAL_PATH': 'data/editorial/full-draft-approval.json',
                 'M5_TARGET_SNAPSHOT_PATH': 'data/editorial/m5-full-draft-snapshot.json',
                 'M5_TARGET_ARCHIVE_PATH': 'data/editorial/history/M5-full-draft.zip',
                 'DELIVERY_GATE_PATH': 'data/editorial/delivery-gate.json',
                 'GATE_PATH': 'data/editorial/gate.json'}
        stack = self.enterContext(contextlib.ExitStack())
        stack.enter_context(patch.object(p, 'ROOT', self.root))
        for name, relative in paths.items():
            file = self.root / relative
            file.parent.mkdir(parents=True, exist_ok=True)
            stack.enter_context(patch.object(p, name, file))
        self.write_json(p.FULL_DRAFT_APPROVAL_PATH, {'status': 'approved', 'marker': 'approval',
                                                   'translation_snapshot_sha256': 'C' * 64})
        self.write_json(p.M5_TARGET_SNAPSHOT_PATH, {'status': 'frozen', 'translation_snapshot_sha256': 'C' * 64})
        self.write_json(p.GATE_PATH, {})
        with zipfile.ZipFile(p.M5_TARGET_ARCHIVE_PATH, 'w') as archive:
            archive.writestr('data/editorial/translation-work-packages.json', b'{"marker":"packages"}')
            archive.writestr('translation/en/units/SU-000001.json', b'{"text":"Old M5 draft"}')
        self.locked = (p.FULL_DRAFT_APPROVAL_PATH, p.M5_TARGET_SNAPSHOT_PATH, p.M5_TARGET_ARCHIVE_PATH)
        self.gate_doc = {'artifact_locks': {'full_draft_accepted': [
            {'path': file.relative_to(self.root).as_posix(), 'sha256': p.sha256_bytes(file.read_bytes())}
            for file in self.locked]}}
        self.write_json(p.DELIVERY_GATE_PATH, self.gate_doc)
        registry = self.root / 'data/governance/task-receipts.tsv'
        registry.parent.mkdir(parents=True)
        registry.write_bytes(b'synthetic receipt registry')
        self.receipt_reports = {}
        for marker in ('approval', 'packages'):
            records = {}
            for role in ('P', 'C', 'A'):
                relative = f'data/editorial/evidence/{marker}-{role}.md'
                file = self.root / relative
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_bytes((marker + ':' + role).encode('utf-8'))
                records[marker + role] = {'output_path': relative, 'output_sha256': p.sha256_bytes(file.read_bytes())}
            self.receipt_reports[marker] = {'valid': True, 'registry_sha256': p.sha256_bytes(registry.read_bytes()),
                                           'validated_output_receipt_ids': list(records), 'by_id': records}
        self.receipts = stack.enter_context(patch.object(p, '_validate_document_receipts',
                                                        side_effect=lambda doc: self.receipt_reports[doc['marker']]))
        self.guard = b.ReadGuard(p)
        self.guard.record_units()
        self.corpus = SimpleNamespace(units=[SimpleNamespace(source_unit_id='SU-000001')])
        stack.enter_context(patch.object(b, '_prepare_upstream', return_value=(
            self.corpus, 'A' * 64, {'state': 'accepted', 'evidence_digest': 'B' * 64}, self.guard, {})))
        self.current_translation = {'metadata': {'present': True}, 'translation_files': 1, 'valid': False}
        def read_current(module, corpus, plan, guard, **options):
            guard.add(self.unit.relative_to(self.root).as_posix())
            return self.current_translation, {'valid': True}
        self.current = stack.enter_context(patch.object(b, '_read_current_target', side_effect=read_current))
        self.delivery = stack.enter_context(patch.object(p, 'validate_delivery_gate', return_value={
            'decisions': {'full_draft_accepted': True},
            'artifact_locks': {'verified': {'full_draft_accepted': True}, 'states': {'full_draft_accepted': 'verified'}}}))
        stack.enter_context(patch.object(p, 'validate_editorial_decisions', return_value={}))
        stack.enter_context(patch.object(p, 'validate_gate_artifact_locks', return_value={'verified': {}, 'states': {}}))
        stack.enter_context(patch.object(p, 'validate_milestone_contract', return_value={'milestones': [{
            'milestone_id': 'M5', 'title_zh': 'synthetic M5', 'depends_on': ['M4'],
            'decision_names': ['full_draft_accepted'], 'machine_profile': 'full-draft-v1'}]}))
        stack.enter_context(patch.object(p, 'build_translation_volume_rollup', return_value={'totals': {'draft_complete_units': 0}}))
        stack.enter_context(patch.object(p, '_stage_machine_facts', return_value={'drafts': False}))
        self.snapshot = stack.enter_context(patch.object(p, 'validate_target_stage_snapshot', return_value={
            'complete': True, 'machine_facts': {'drafts': True}, 'replayed_totals': {'draft_complete_units': 1},
            'translation_snapshot_sha256': 'C' * 64}))
        self.approval = stack.enter_context(patch.object(p, 'validate_delivery_approval', return_value={'complete': True}))
        self.global_build = stack.enter_context(patch.object(p, 'run_build', side_effect=AssertionError('global build')))
        self.before = M6OutputTests.identities(self.locked)

    @staticmethod
    def write_json(file, document):
        file.write_bytes(json.dumps(document).encode('utf-8'))

    def test_real_preparation_inherits_frozen_m5_and_keeps_current_m6_separate(self):
        prepared = b.prepare_m6(p)
        self.assertEqual(prepared.upstream_row['state'], 'accepted')
        self.assertEqual(prepared.upstream_row['progress']['current'], 1)
        self.assertIs(prepared.translation, self.current_translation)
        self.assertFalse(prepared.translation['valid'])
        self.assertTrue(self.current.call_args.kwargs['m5_historical'])
        self.assertTrue(self.snapshot.call_args.kwargs['historical_acceptance'])
        self.assertEqual(self.snapshot.call_args.args[0], p.M5_TARGET_SNAPSHOT_PATH)
        self.assertEqual([call.args[0]['marker'] for call in self.receipts.call_args_list], ['approval', 'packages'])
        for report in self.receipt_reports.values():
            for row in report['by_id'].values():
                self.assertIn(row['output_path'], prepared.guard.files)
        self.assertEqual(M6OutputTests.identities(self.locked), self.before)
        self.global_build.assert_not_called()

    def test_missing_m5_acceptance_lock_blocks_before_reading_current_m6(self):
        self.delivery.return_value['artifact_locks']['verified']['full_draft_accepted'] = False
        with self.assertRaisesRegex(p.PipelineError, 'actual locked M5 acceptance'):
            b.prepare_m6(p)
        self.current.assert_not_called()

    def test_changed_locked_m5_input_is_rejected(self):
        p.M5_TARGET_SNAPSHOT_PATH.write_bytes(b'{"changed":"M5"}')
        with self.assertRaisesRegex(p.PipelineError, 'differs from its lock'):
            b.prepare_m6(p)
        self.current.assert_not_called()

    def test_m5_approval_must_bind_its_frozen_subject_even_with_matching_file_lock(self):
        self.write_json(p.FULL_DRAFT_APPROVAL_PATH, {'status': 'approved', 'marker': 'approval',
                                                   'translation_snapshot_sha256': 'D' * 64})
        self.gate_doc['artifact_locks']['full_draft_accepted'][0]['sha256'] = p.sha256_bytes(p.FULL_DRAFT_APPROVAL_PATH.read_bytes())
        self.write_json(p.DELIVERY_GATE_PATH, self.gate_doc)
        with self.assertRaisesRegex(p.PipelineError, 'exact frozen target'):
            b.prepare_m6(p)
        self.current.assert_not_called()

    def test_invalid_archived_production_receipts_prevent_inheritance(self):
        self.receipt_reports['packages'] = {'valid': False, 'errors': ['invalid archived counter-review']}
        with self.assertRaisesRegex(p.PipelineError, 'invalid archived counter-review'):
            b.prepare_m6(p)
        self.current.assert_not_called()

    def test_failed_native_m5_snapshot_validation_prevents_inheritance(self):
        self.snapshot.return_value['complete'] = False
        with self.assertRaisesRegex(p.PipelineError, 'inherited M5 validation failed'):
            b.prepare_m6(p)

    def test_failed_native_m5_approval_validation_prevents_inheritance(self):
        self.approval.return_value['complete'] = False
        with self.assertRaisesRegex(p.PipelineError, 'inherited M5 validation failed'):
            b.prepare_m6(p)


class M6EvaluatorExtractionTests(unittest.TestCase):
    def test_original_m6_statements_are_unchanged(self):
        root = Path(__file__).resolve().parents[1]
        original = subprocess.check_output(['git', '-C', str(root), 'show',
            '676cd0d2361d45efea7d6967ba5e46fd247fc569:scripts/novel_pipeline.py']).decode('utf-8')
        old = ast.parse(original)
        current = ast.parse((root / 'scripts/novel_pipeline.py').read_text(encoding='utf-8'))
        original_evaluator = next(n for n in old.body if isinstance(n, ast.FunctionDef) and n.name == 'evaluate_milestones')
        extracted = next(n for n in current.body if isinstance(n, ast.FunctionDef) and n.name == '_evaluate_m6_stage')
        def assigned_name(node):
            if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
                return node.targets[0].id
        start = next(i for i, n in enumerate(original_evaluator.body) if assigned_name(n) == 'bilingual_machine_facts')
        end = next(i for i, n in enumerate(original_evaluator.body) if assigned_name(n) == 'master_artifacts')
        self.assertEqual([ast.dump(n, include_attributes=False) for n in original_evaluator.body[start:end]],
                         [ast.dump(n, include_attributes=False) for n in extracted.body[1:-1]])


if __name__ == '__main__':
    unittest.main()
