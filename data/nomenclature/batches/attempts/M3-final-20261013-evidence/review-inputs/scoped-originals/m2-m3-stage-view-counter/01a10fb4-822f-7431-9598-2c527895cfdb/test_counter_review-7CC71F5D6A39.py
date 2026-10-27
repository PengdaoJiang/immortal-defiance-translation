from __future__ import annotations
import ast
import contextlib
import copy
import io
import json
import shutil
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock
from review_support import ROOT, JOB, P_JOB, install_write_guard, load_pipeline

install_write_guard()
p = load_pipeline(JOB / 'candidate/after/novel_pipeline.py', 'review_test_candidate')

def producer_namespace(module):
    source = (P_JOB / 'test_stage_view_diagnostic.py').read_text(encoding='utf-8')
    tree = ast.parse(source)
    tree.body = [node for node in tree.body if not (
        isinstance(node, ast.ImportFrom) and node.module == 'scripts' and any(a.name == 'novel_pipeline' for a in node.names)
    )]
    namespace = {'__name__': 'reused_producer_tests', '__file__': str(JOB / 'reused_producer_tests.py'), 'p': module}
    exec(compile(tree, str(P_JOB / 'test_stage_view_diagnostic.py'), 'exec'), namespace)
    return namespace

base = producer_namespace(p)
ProducerTests = base['StageViewDiagnosticTests']

def original_function(name):
    path = ROOT / 'scripts/novel_pipeline.py'
    tree = ast.parse(path.read_text(encoding='utf-8'))
    node = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name)
    ns = dict(vars(p))
    exec(compile(ast.Module(body=[node], type_ignores=[]), str(path), 'exec'), ns)
    return ns[name]

class CounterTests(ProducerTests):
    def setUp(self):
        super().setUp()
        self.stack.enter_context(mock.patch.object(p, 'N0_INVENTORY_COVERAGE_PATH', self.fx.nom / 'n0-inventory-coverage.tsv'))

    def accepted_runtime(self, alignment=None):
        stack = contextlib.ExitStack()
        stack.enter_context(mock.patch.object(p, '_current_corpus_for_assembly', return_value=({}, '', [], [], self.fx.corpus, self.fx.critical)))
        stack.enter_context(mock.patch.object(p, 'validate_editorial_decisions', return_value=self.accepted_decisions))
        stack.enter_context(mock.patch.object(p, 'validate_gate_artifact_locks', return_value={'verified': self.accepted_decisions, 'states': {}}))
        stack.enter_context(mock.patch.object(base['successor'], 'm0_external_route_compatibility', return_value={'valid': True}))
        stack.enter_context(mock.patch.object(p, 'validate_chinese_alignment', return_value=alignment or {'valid': True, 'complete_for_translation': True}))
        stack.enter_context(mock.patch.object(p, 'load_config', return_value={}))
        return stack

    def invalid_english(self):
        row = dict.fromkeys(p.NOMENCLATURE_TABLE_SCHEMAS['english-precedents'], '')
        row.update(precedent_id='ENPR-000001', item_id='NOM-000001', status='synthetic-invalid-status', notes='SYNTHETIC ONLY')
        self.fx.tables['english-precedents'] = [row]
        self.fx.sync()

    def test_actual_assembly_prelude_root_fails_revised_reaches_n0_guard(self):
        self._accept_project_and_get_views()
        self.invalid_english()
        target = self.fx.root / 'package'
        target.mkdir()
        with self.accepted_runtime():
            old = original_function('assemble_m3_naming_system')
            with self.assertRaisesRegex(p.PipelineError, 'current accepted M2 snapshot'):
                old(target, registry_path=self.fx.registry)
            with mock.patch.object(p, 'require_m2_external_acceptance_for_m3', wraps=p.require_m2_external_acceptance_for_m3) as entry:
                with self.assertRaisesRegex(p.PipelineError, 'missing its frozen N0 census'):
                    p.assemble_m3_naming_system(target, registry_path=self.fx.registry)
                entry.assert_called_once()
        (target / 'nomenclature').mkdir()
        (target / 'nomenclature/n0-inventory-coverage.tsv').write_bytes(b'CHANGED SYNTHETIC N0')
        with self.accepted_runtime(), self.assertRaisesRegex(p.PipelineError, 'may not alter the frozen N0'):
            p.assemble_m3_naming_system(target, registry_path=self.fx.registry)

    def test_assembly_rejects_current_chinese_change_and_bad_m1(self):
        self._accept_project_and_get_views()
        target = self.fx.root / 'absent-package'
        with self.accepted_runtime({'valid': False, 'complete_for_translation': False}):
            with self.assertRaisesRegex(p.PipelineError, 'independently accepted current M1 and M2'):
                p.assemble_m3_naming_system(target, registry_path=self.fx.registry)
        self.fx.corpus.paragraphs[0].zh_critical += '改'
        with self.accepted_runtime(), self.assertRaisesRegex(p.PipelineError, 'current accepted M2 snapshot'):
            p.assemble_m3_naming_system(target, registry_path=self.fx.registry)

    def test_chinese_view_does_not_hide_missing_source_or_m2_distinct_task_failure(self):
        self._accept_project_and_get_views()
        saved = copy.deepcopy(self.fx.receipts)
        # Same canonical task for producer and independent reviewer must fail.
        review = next(r for r in self.fx.receipts if r['stage']=='M2' and r['scope_id']=='PROJECT' and r['role']=='counter-reviewer')
        producer = next(r for r in self.fx.receipts if r['stage']=='M2' and r['scope_id']=='PROJECT' and r['role']=='producer')
        review['task_id'] = producer['task_id']
        self.fx.sync()
        with self.assertRaises(p.PipelineError):
            self._require_m3()
        self.fx.receipts = saved
        self.fx.source_rows = []
        self.fx.sync()
        with self.accepted_runtime():
            report = p.validate_nomenclature(self.fx.corpus, self.fx.critical, _chinese_only=True)
            self.assertFalse(report['valid'])
            self.assertFalse(report['chinese_research_complete'])
            with self.assertRaises(p.PipelineError):
                p.require_m2_external_acceptance_for_m3(self.fx.snapshot)

    def test_candidate_full_validator_still_rejects_invalid_english(self):
        self._accept_project_and_get_views()
        self.invalid_english()
        target = self.fx.root / 'package'
        shutil.copytree(self.fx.nom, target / 'nomenclature')
        shutil.copytree(self.fx.terms, target / 'termbase')
        (target / 'research').mkdir()
        shutil.copyfile(self.fx.sources, target / 'research/sources.tsv')
        # Package topology and termbase are mocked solely to reach the real
        # candidate nomenclature validator. This is not an accepted package.
        observed = []
        validator = p.validate_nomenclature
        def tracked(*args, **kwargs):
            result = validator(*args, **kwargs)
            if kwargs.get('nomenclature_dir') == target / 'nomenclature':
                observed.append((kwargs, result))
            return result
        with self.accepted_runtime(), mock.patch.object(p, '_prepare_m3_receipt_merge', return_value=(self.fx.registry.read_text(encoding='utf-8'), [])), mock.patch.object(p, 'm3_n2n4_batches', return_value=[]), mock.patch.object(p, 'validate_termbase', return_value={'valid': True}), mock.patch.object(p, 'validate_nomenclature', side_effect=tracked), mock.patch.object(p, '_atomic_replace_file_set') as write:
            with self.assertRaisesRegex(p.PipelineError, 'complete N2-N4 validation'):
                p.assemble_m3_naming_system(target, registry_path=self.fx.registry)
            write.assert_not_called()
        self.assertEqual(len(observed), 1)
        kwargs, report = observed[0]
        self.assertFalse(kwargs.get('_chinese_only', False))
        self.assertFalse(report['valid'])
        self.assertTrue(any('english-precedents' in e for e in report['errors']))

    def test_run_build_executes_separate_view_consumers_before_later_build(self):
        self._accept_project_and_get_views()
        self.invalid_english()
        class StopBuild(Exception): pass
        snapshots = []
        snapshot_validator = p.validate_m2_nomenclature_snapshot
        def m2(report, critical):
            result = snapshot_validator(report, critical)
            snapshots.append((report, result))
            return result
        def m3(report, critical):
            self.assertFalse(report['valid'])
            self.assertFalse(report['chinese_research_complete'])
            self.assertTrue(snapshots[0][0]['valid'])
            self.assertTrue(snapshots[0][1]['complete'])
            raise StopBuild()
        with self.accepted_runtime(), contextlib.ExitStack() as stack:
            values = {
                'load_config': {'build_dir': 'build'}, 'validate_baseline_manifest': None,
                'build_input_fingerprint': {}, 'read_and_validate_baseline': (b'', '', [], {}),
                'apply_patches': ([], []), 'segment_corpus': self.fx.corpus,
                'validate_termbase': {'valid': True}, 'termbase_audit_markdown': '',
                'build_audit': {'critical': {'sha256': self.fx.critical}},
                'm0_foundation_subject_sha256': 'A'*64, 'resolve_m0_foundation_chain': {'valid': True},
            }
            for name, value in values.items():
                stack.enter_context(mock.patch.object(p, name, return_value=value))
            stack.enter_context(mock.patch.object(p, 'write_json'))
            stack.enter_context(mock.patch.object(p, 'atomic_write_text'))
            stack.enter_context(mock.patch.object(p, 'validate_m2_nomenclature_snapshot', side_effect=m2))
            stack.enter_context(mock.patch.object(p, 'validate_m3_naming_snapshot', side_effect=m3))
            with self.assertRaises(StopBuild):
                p.run_build(quiet=True)
        self.assertEqual(len(snapshots), 1)

    def test_v1_chinese_flag_keeps_existing_validator_behavior(self):
        self.fx.manifest = {k:v for k,v in self.fx.manifest.items() if k not in {'acceptance_profile','screening_evidence'}}
        self.fx.manifest.update(schema_version=1, inventory_frozen=False, chinese_research_complete=False)
        self.fx.tables = {name: [] for name in p.NOMENCLATURE_TABLE_SCHEMAS}
        self.fx.receipts = []
        self.fx.source_rows = []
        self.fx.sync()
        # sync supplies the v2 screening field; remove it in this v1 fixture.
        self.fx.manifest.pop('screening_evidence', None)
        self.fx.write(self.fx.nom / 'manifest.json', self.fx.manifest)
        with self.accepted_runtime():
            for invalid in [False, True]:
                if invalid:
                    self.invalid_english()
                    self.fx.manifest.pop('screening_evidence', None)
                    self.fx.write(self.fx.nom / 'manifest.json', self.fx.manifest)
                kwargs = dict(nomenclature_dir=self.fx.nom, research_sources_path=self.fx.sources, receipt_path=self.fx.registry, termbase_dir=self.fx.terms, required_seed_forms=set())
                default = p.validate_nomenclature(self.fx.corpus, self.fx.critical, **kwargs)
                chinese = p.validate_nomenclature(self.fx.corpus, self.fx.critical, _chinese_only=True, **kwargs)
                self.assertEqual(default, chinese)
                self.assertEqual(default['valid'], not invalid, default['errors'])

class CliAndScopeTests(unittest.TestCase):
    def test_v2_cli_uses_only_returned_facts_and_v1_output_is_preserved(self):
        args = SimpleNamespace(candidate_root=JOB/'synthetic', captured_at=None, dry_run=False, accidental_prewrite_recovery_manifest=None)
        for dry in [False, True]:
            report = dict(acceptance_profile=p.M2_EXTERNAL_PROFILE, item_count=3338, dry_run=dry, snapshot_complete=True, formal_acceptance=not dry)
            if dry: report['formal_write_count'] = 16
            stream = io.StringIO()
            with mock.patch.object(p, 'assemble_m2_repair', return_value=report) as assembly, contextlib.redirect_stdout(stream):
                self.assertEqual(p.command_m2_repair_assemble(args), 0)
            self.assertEqual(assembly.call_count, 1)
            self.assertIn('formal acceptance='+str(not dry), stream.getvalue())
            self.assertNotIn('replacement scopes', stream.getvalue())
        report = dict(item_count=4, dry_run=False, replacement_scope_count=2, formal_write_count=7)
        streams = [io.StringIO(), io.StringIO()]
        with mock.patch.object(p, 'assemble_m2_repair', return_value=report):
            for function, stream in zip([original_function('command_m2_repair_assemble'), p.command_m2_repair_assemble], streams):
                with contextlib.redirect_stdout(stream):
                    self.assertEqual(function(args), 0)
        self.assertEqual(streams[0].getvalue(), streams[1].getvalue())

    def test_unchanged_safety_functions_and_exact_m3_assembly_edit(self):
        original = ast.parse((ROOT/'scripts/novel_pipeline.py').read_text(encoding='utf-8'))
        candidate = ast.parse((JOB/'candidate/after/novel_pipeline.py').read_text(encoding='utf-8'))
        original = {n.name:n for n in original.body if isinstance(n, ast.FunctionDef)}
        candidate = {n.name:n for n in candidate.body if isinstance(n, ast.FunctionDef)}
        changed = {name for name in original if ast.dump(original[name]) != ast.dump(candidate[name])}
        self.assertEqual(changed, {'audit_markdown','nomenclature_markdown','compute_pretranslation_milestones','evaluate_gate','run_build','command_nomenclature_qa','assemble_m3_naming_system','command_m2_repair_assemble'})
        assembly = copy.deepcopy(candidate['assemble_m3_naming_system'])
        assignment = next(n for n in assembly.body if isinstance(n, ast.Assign) and any(isinstance(t,ast.Name) and t.id=='current_report' for t in n.targets))
        keywords = assignment.value.keywords
        flag = next(k for k in keywords if k.arg=='_chinese_only')
        self.assertTrue(flag.value.value)
        keywords.remove(flag)
        self.assertEqual(ast.dump(assembly), ast.dump(original['assemble_m3_naming_system']))

if __name__ == '__main__':
    suite = unittest.TestSuite()
    suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(CounterTests))
    suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(CliAndScopeTests))
    stream = io.StringIO()
    result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
    (JOB/'verification-tests.txt').write_text(stream.getvalue(), encoding='utf-8')
    (JOB/'verification-tests.json').write_text(json.dumps({'tests_run':result.testsRun,'failures':len(result.failures),'errors':len(result.errors),'successful':result.wasSuccessful()}, indent=2)+'\n', encoding='utf-8')
    print(stream.getvalue())
    sys.exit(not result.wasSuccessful())
