"""Independent source-installation checks, confined to this job's fixtures.

Load the entire reviewed diff in memory (including its assembler call site).
No production file is patched. All identities in fixtures are explicitly synthetic.
"""
import ast
import contextlib
import hashlib
import importlib.util
import io
import json
import re
import shutil
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode = True
JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[3]
P_JOB = ROOT / 'build/cli-construction/resume-m2-v2-source-installation-20261004-j/job-01'

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()

def protected_hashes():
    paths = [ROOT / 'AGENTS.md', ROOT / '仙逆.txt', ROOT / 'scripts/novel_pipeline.py',
             ROOT / 'data/research/sources.tsv', ROOT / 'data/governance/task-receipts.tsv',
             ROOT / 'data/editorial/patches.json']
    paths += list((ROOT / 'data/editorial').glob('*.json'))
    paths += list((ROOT / 'data/nomenclature').glob('*'))
    paths += [P_JOB / name for name in ('handoff.md', 'candidate-source-registry-v2.patch',
                                      'candidate-source-registry-v2-tests.py')]
    return {p.relative_to(ROOT).as_posix(): sha(p) for p in sorted(set(paths)) if p.is_file()}

BEFORE = protected_hashes()
assert BEFORE['scripts/novel_pipeline.py'] == '31DF739E561D6E9020823F5BB3420B4BC43AA6475F787B2FB797CB5015480294'
assert sha(JOB / 'adopted-source-registry-v2.patch') == '7F26E89731801B6FDD4FD6700083FAEC937FE2AC65F44C36DB6EF3565CAFEBA6'

spec = importlib.util.spec_from_file_location('baseline_source_tests', JOB / 'baseline-source-tests.py')
base = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = base
spec.loader.exec_module(base)
p = base.pipeline

ORIGINAL = (ROOT / 'scripts/novel_pipeline.py').read_text(encoding='utf-8')
AFTER = ORIGINAL
patch_lines = (JOB / 'adopted-source-registry-v2.patch').read_text(encoding='utf-8').splitlines()
starts = [i for i, line in enumerate(patch_lines) if line.startswith('@@ ')] + [len(patch_lines)]
for start, end in zip(starts, starts[1:]):
    block = patch_lines[start+1:end]
    before = '\n'.join(line[1:] for line in block if line.startswith((' ', '-'))) + '\n'
    after = '\n'.join(line[1:] for line in block if line.startswith((' ', '+'))) + '\n'
    assert AFTER.count(before) == 1, 'diff hunk must match exactly once'
    AFTER = AFTER.replace(before, after, 1)
tree = ast.parse(AFTER)
for node in tree.body:
    if isinstance(node, ast.FunctionDef) and node.name in {
        '_assemble_m2_external_repair', '_validate_m2_external_v2_source_registry'
    }:
        exec(compile(ast.Module(body=[node], type_ignores=[]), str(JOB / 'adopted-source-registry-v2.patch'), 'exec'), p.__dict__)

class IndependentInstallationTests(base.counter_tests.CounterTests):
    # Reuse fixtures, not inherited test methods (selected explicitly below).
    def prepare_transaction(self, kind='nom', omit_project=False):
        group, member = self.tp() if kind == 'tp' else self.prepare_inherited()
        self.fx.source_rows = [*base.FORMAL_ROWS, *self.fx.source_rows]
        self.fx.sync()
        old = dict(schema_version=1, status='stale', source_critical_sha256=self.fx.critical,
                   chinese_projection_sha256='A'*64, scope_count=2093, item_count=1,
                   producer_receipt_id=None, review_receipt_id=None, adjudication_receipt_id=None,
                   dossier_path=None, captured_at=None, notes='SYNTHETIC old state')
        self.fx.write(self.fx.snapshot, old)
        old_raw = self.fx.snapshot.read_bytes()
        prior = self.fx.root / f'data/editorial/history/m2-chinese-nomenclature-snapshot-{p.sha256_bytes(old_raw)}.json'
        prior.parent.mkdir(parents=True, exist_ok=True)
        prior.write_bytes(old_raw)
        self.fx.screening['prior_snapshot'] = self.fx.ref(prior)
        self.fx.sync()
        report = self.fx.validate()
        self.assertTrue(report['valid'], report['errors'])
        self.assertTrue(report['chinese_research_complete'])
        records = [] if omit_project else [
            dict(group_id=g['group_id'], record_sha256=p.canonical_payload_sha256(g),
                 checked_input_ids=g['input_ids'], disposition='pass')
            for g in self.fx.screening['dispositions']]
        snap = self.project_with_reviews(report, records)
        self.assertEqual(snap['complete'], not omit_project, snap['errors'])
        self.fx.snapshot.write_bytes(old_raw)
        candidate = self.fx.root / 'candidate-transaction'
        shutil.copytree(self.fx.nom, candidate / 'nomenclature')
        (candidate / 'research').mkdir()
        shutil.copyfile(self.fx.sources, candidate / 'research/sources.tsv')
        shutil.copyfile(self.fx.registry, candidate / 'task-receipts.tsv')
        self.fx.tsv(self.fx.registry, p.TASK_RECEIPT_HEADER, [])
        self.formal = self.fx.root / 'formal-sources.tsv'
        self.fx.tsv(self.formal, p.RESEARCH_SOURCE_HEADER, base.FORMAL_ROWS)
        gate = self.fx.root / 'gate.json'
        decisions = dict(local_source_structure_policy_accepted=True, target_language_confirmed=True,
                         intended_use_confirmed=True, full_text_alignment_completed=True,
                         chinese_nomenclature_research_completed=False, english_naming_system_approved=False)
        self.fx.write(gate, dict(editorial_decisions=decisions, artifact_locks={'chinese_nomenclature_research_completed': []}))
        self.stack.enter_context(mock.patch.object(p, 'RESEARCH_SOURCES_PATH', self.formal))
        self.stack.enter_context(mock.patch.object(p, 'GATE_PATH', gate))
        self.stack.enter_context(mock.patch.object(p, 'N0_INVENTORY_COVERAGE_PATH', self.fx.nom / 'n0-inventory-coverage.tsv'))
        self.stack.enter_context(mock.patch.object(p, '_current_corpus_for_assembly', return_value=(None,None,None,None,self.fx.corpus,self.fx.critical)))
        self.stack.enter_context(mock.patch.object(p, 'validate_chinese_alignment', return_value={'valid':True,'complete_for_translation':True}))
        self.stack.enter_context(mock.patch.object(base.route_tests.successor, 'm0_external_route_compatibility', return_value={'valid':True}))
        self.stack.enter_context(mock.patch.object(p, 'validate_editorial_decisions', side_effect=lambda g:g['editorial_decisions']))
        self.stack.enter_context(mock.patch.object(p, 'validate_gate_artifact_locks', side_effect=lambda g,d:{'verified':{key:True for key in d}}))
        self.stack.enter_context(mock.patch.object(p._m2_recall_projection, 'load_effective_projection', side_effect=AssertionError('v2 accessed old recall projection')))
        self.candidate = candidate
        return group, member

    def assemble(self):
        return p.assemble_m2_repair(self.candidate, dry_run=True, captured_at='2026-10-04T06:00:00Z')

    def mutate_sources(self, change):
        path = self.candidate / 'research/sources.tsv'
        rows = p._read_exact_tsv_rows(path, p.RESEARCH_SOURCE_HEADER, label='SYNTHETIC source mutation')
        change(rows)
        self.fx.tsv(path, p.RESEARCH_SOURCE_HEADER, rows)

    def resync_group(self):
        self.fx.sync()
        shutil.copyfile(self.fx.nom / 'manifest.json', self.candidate / 'nomenclature/manifest.json')

    def test_independent_nom_full_route_and_live_report(self):
        self.prepare_transaction()
        original_validate = p.validate_nomenclature
        original_select = p._validate_m2_external_v2_source_registry
        captured = []
        def validate(*args, **kwargs):
            report = original_validate(*args, **kwargs)
            captured.append((kwargs, report))
            return report
        def select(path, *, candidate_origin_path, candidate_report):
            self.assertEqual(len(captured), 1)
            kwargs, live_report = captured[0]
            self.assertIs(candidate_report, live_report)
            self.assertEqual(path, kwargs['research_sources_path'])
            self.assertEqual(candidate_origin_path, kwargs['nomenclature_dir'] / 'chinese-origins.tsv')
            self.assertTrue(kwargs['_chinese_only'])
            return original_select(path, candidate_origin_path=candidate_origin_path, candidate_report=candidate_report)
        with mock.patch.object(p, 'validate_nomenclature', side_effect=validate), mock.patch.object(p, '_validate_m2_external_v2_source_registry', side_effect=select):
            report = self.assemble()
        self.assertTrue(report['snapshot_complete'])
        self.assertFalse(report['formal_acceptance'])

    def test_independent_tp_full_route(self):
        self.prepare_transaction('tp')
        self.assertEqual(p._read_exact_tsv_rows(self.candidate/'nomenclature/chinese-origins.tsv', p.NOMENCLATURE_TABLE_SCHEMAS['chinese-origins'], label='tp fixture'), [])
        self.assertTrue(self.assemble()['snapshot_complete'])

    def test_independent_missing_chain(self):
        group, _ = self.prepare_transaction('tp')
        del group['inherited_chain']
        self.resync_group()
        with self.assertRaisesRegex(p.PipelineError, 'complete current Chinese evidence'):
            self.assemble()

    def test_independent_lost_review_lock(self):
        group, _ = self.prepare_transaction('tp')
        artifact = self.fx.root / group['inherited_chain']['counter_review']['artifact']['path']
        artifact.write_text(artifact.read_text(encoding='utf-8') + ' drift', encoding='utf-8')
        with self.assertRaisesRegex(p.PipelineError, 'complete current Chinese evidence'):
            self.assemble()

    def test_independent_current_source_drift(self):
        self.prepare_transaction('tp')
        self.mutate_sources(lambda rows: rows[-1].update(title='drifted source metadata'))
        with self.assertRaisesRegex(p.PipelineError, 'projection has drifted'):
            self.assemble()

    def test_independent_member_cannot_add_uncited_source(self):
        _, member = self.prepare_transaction('tp')
        member['source_ids'].append(base.FORMAL_ROWS[0]['source_id'])
        self.resync_group()
        with self.assertRaisesRegex(p.PipelineError, 'source membership differs'):
            self.assemble()

    def test_independent_selected_claim_drift(self):
        self.prepare_transaction()
        path = self.candidate / 'nomenclature/chinese-origins.tsv'
        rows = p._read_exact_tsv_rows(path, p.NOMENCLATURE_TABLE_SCHEMAS['chinese-origins'], label='fixture')
        rows[0]['source_id'] = base.FORMAL_ROWS[0]['source_id']
        self.fx.tsv(path, p.NOMENCLATURE_TABLE_SCHEMAS['chinese-origins'], rows)
        with self.assertRaisesRegex(p.PipelineError, 'complete current Chinese evidence'):
            self.assemble()

    def test_independent_prefix_field_drift(self):
        self.prepare_transaction()
        self.mutate_sources(lambda rows: rows[0].update(notes='prefix drift'))
        with self.assertRaisesRegex(p.PipelineError, 'preserve every formal row exactly and in order'):
            self.assemble()

    def test_independent_prefix_order_drift(self):
        self.prepare_transaction()
        def swap(rows): rows[0], rows[1] = rows[1], rows[0]
        self.mutate_sources(swap)
        with self.assertRaisesRegex(p.PipelineError, 'preserve every formal row exactly and in order'):
            self.assemble()

    def test_independent_duplicate_source(self):
        self.prepare_transaction()
        self.mutate_sources(lambda rows: rows.append(dict(rows[-1])))
        with self.assertRaisesRegex(p.PipelineError, 'duplicate source'):
            self.assemble()

    def test_independent_english_source(self):
        self.prepare_transaction('tp')
        self.mutate_sources(lambda rows: rows[-1].update(language='en'))
        with self.assertRaisesRegex(p.PipelineError, 'qualified Chinese cultural claim/source'):
            self.assemble()

    def test_independent_platform_source(self):
        self.prepare_transaction('tp')
        self.mutate_sources(lambda rows: rows[-1].update(locator='https://webnovel.com/fixture'))
        with self.assertRaisesRegex(p.PipelineError, 'excluded novel translation/platform source'):
            self.assemble()

    def test_independent_low_quality_source(self):
        self.prepare_transaction('tp')
        self.mutate_sources(lambda rows: rows[-1].update(tier='unverified-web', authority_level='unknown'))
        with self.assertRaisesRegex(p.PipelineError, 'qualified Chinese cultural claim/source'):
            self.assemble()

    def test_independent_unselected_addition(self):
        self.prepare_transaction()
        self.mutate_sources(lambda rows: rows.append(dict(rows[-1], source_id='SRC-UNSELECTED-EXTRA')))
        with self.assertRaisesRegex(p.PipelineError, 'only sources selected.*SRC-UNSELECTED-EXTRA'):
            self.assemble()

    def test_independent_supported_history_does_not_select_addition(self):
        self.prepare_transaction()
        self.mutate_sources(lambda rows: rows.append(dict(rows[-1], source_id='SRC-UNSELECTED-HISTORY')))
        path = self.candidate / 'nomenclature/chinese-origins.tsv'
        rows = p._read_exact_tsv_rows(path, p.NOMENCLATURE_TABLE_SCHEMAS['chinese-origins'], label='fixture')
        rows.append(dict(rows[0], claim_id='ZHOR-000002', source_id='SRC-UNSELECTED-HISTORY'))
        self.fx.tsv(path, p.NOMENCLATURE_TABLE_SCHEMAS['chinese-origins'], rows)
        with self.assertRaisesRegex(p.PipelineError, 'only sources selected.*SRC-UNSELECTED-HISTORY'):
            self.assemble()

    def test_independent_project_missing_review_coverage(self):
        self.prepare_transaction('tp', omit_project=True)
        with self.assertRaisesRegex(p.PipelineError, 'snapshot invalid.*coverage'):
            self.assemble()

    def test_independent_project_missing_chain(self):
        self.prepare_transaction('tp')
        self.fx.tsv(self.candidate / 'task-receipts.tsv', p.TASK_RECEIPT_HEADER, [])
        with self.assertRaisesRegex(p.PipelineError, 'PROJECT chain is invalid'):
            self.assemble()

    def test_independent_m1_incomplete_still_rejects(self):
        self.prepare_transaction()
        with mock.patch.object(p, 'validate_chinese_alignment', return_value={'valid':True,'complete_for_translation':False}):
            with self.assertRaisesRegex(p.PipelineError, 'cannot weaken M0 or relabel incomplete M1'):
                self.assemble()

    def test_independent_valid_flag_cannot_enter_installation(self):
        self.prepare_transaction('tp')
        # A saved fabricated report is not read by the transaction. The real
        # candidate remains invalid and the source helper is not reached.
        self.fx.write(self.candidate / 'validation.json', {'valid':True, 'chinese_research_complete':True})
        self.mutate_sources(lambda rows: rows[-1].update(language='en'))
        with mock.patch.object(p, '_validate_m2_external_v2_source_registry', side_effect=AssertionError('helper reached before real validation')):
            with self.assertRaisesRegex(p.PipelineError, 'complete current Chinese evidence'):
                self.assemble()

class StaticRouteChecks(unittest.TestCase):
    def test_non_v2_implementation_and_call_sites_unchanged(self):
        def funcs(text):
            return {node.name: ast.get_source_segment(text,node) for node in ast.parse(text).body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))}
        before, after = funcs(ORIGINAL), funcs(AFTER)
        self.assertEqual(set(after)-set(before), {'_validate_m2_external_v2_source_registry'})
        self.assertEqual([name for name in before if before[name]!=after[name]], ['_assemble_m2_external_repair'])
        for name in before:
            if name != '_assemble_m2_external_repair': self.assertEqual(before[name],after[name])
        calls = [node for node in ast.walk(ast.parse(AFTER)) if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id=='_validate_m2_external_v2_source_registry']
        self.assertEqual(len(calls),1)

def main():
    suite = unittest.TestSuite()
    loader = unittest.defaultTestLoader
    for cls in (base.route_tests.ExternalRouteTests, base.inherited_tests.InheritedChainTests,
                base.counter_tests.CounterTests, base.CandidateSourceSelectionTests):
        suite.addTests(loader.loadTestsFromTestCase(cls))
    # Exclude the two unrelated real-dossier fixture tests; do not reread their
    # historical literary artifacts. Reuse all other P checks with the full diff.
    for name in loader.getTestCaseNames(IndependentInstallationTests):
        if name.startswith('test_independent_'):
            suite.addTest(IndependentInstallationTests(name))
    suite.addTests(loader.loadTestsFromTestCase(StaticRouteChecks))
    log = io.StringIO()
    result = unittest.TextTestRunner(stream=log, verbosity=2).run(suite)
    after = protected_hashes()
    unchanged = BEFORE == after
    summary = {'tests_run':result.testsRun, 'failures':len(result.failures), 'errors':len(result.errors),
               'successful':result.wasSuccessful(), 'protected_inputs_unchanged':unchanged,
               'protected_before':BEFORE, 'protected_after':after,
               'patch_sha256':sha(JOB/'adopted-source-registry-v2.patch'),
               'baseline_scope':'65 of P 67 checks; exclude only two real historical dossier tests',
               'independent_scope':'19 full-route checks + 1 static all-functions/call-site check',
               'limits':'synthetic identities and mocked M0/M1 foundation fixtures; no formal acceptance'}
    (JOB/'test-results.txt').write_text(log.getvalue(), encoding='utf-8')
    (JOB/'test-results.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(log.getvalue())
    print(json.dumps({k:v for k,v in summary.items() if not k.startswith('protected_')},ensure_ascii=False))
    print('Protected input hashes unchanged:', unchanged)
    return 0 if result.wasSuccessful() and unchanged else 1

if __name__ == '__main__':
    raise SystemExit(main())
