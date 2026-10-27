"""Focused synthetic function/transaction tests plus a real structural audit.

Only this job's temporary fixtures are written. Frozen code is patched in memory.
No historical literary dossier tests, full-pool validator, or real installation.
"""
import ast
import copy
import hashlib
import io
import json
import shutil
import sys
import types
import unittest
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode = True
JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[3]
C_JOB = ROOT / 'build/cli-construction/resume-m2-v2-source-installation-counter-20261004-k/job-01'
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'tests'))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def protected():
    fixed = ['AGENTS.md', '仙逆.txt', 'scripts/novel_pipeline.py',
             'scripts/research/translation-preparation/assemble_current_m2_draft.py',
             'data/research/sources.tsv', 'data/governance/task-receipts.tsv',
             'data/governance/incidents/m2-v2-source-installation-20261004.adjudication.md']
    paths = [ROOT / rel for rel in fixed]
    paths += list((ROOT / 'data/nomenclature').glob('*'))
    paths += list((ROOT / 'data/editorial').glob('*.json'))
    paths += [C_JOB / name for name in ('counter-review.md', 'current-source-audit.json',
              'adopted-source-registry-v2.patch', 'baseline-source-tests.py', 'counter-source-tests.py')]
    paths += [ROOT / 'tests' / name for name in ('test_m2_external_route.py',
              'test_m2_inherited_chain.py', 'test_m2_inherited_counter.py')]
    paths += [ROOT / 'build/cli-construction/root-m2-combined-20261004-m' / name
              for name in ('research/sources.tsv', 'nomenclature/chinese-origins.tsv',
                           'nomenclature/input-dispositions.json', 'validation.json')]
    return {path.relative_to(ROOT).as_posix(): sha(path) for path in sorted(set(paths)) if path.is_file()}


BEFORE = protected()
assert BEFORE['scripts/novel_pipeline.py'] == '31DF739E561D6E9020823F5BB3420B4BC43AA6475F787B2FB797CB5015480294'
assert sha(C_JOB / 'adopted-source-registry-v2.patch') == '7F26E89731801B6FDD4FD6700083FAEC937FE2AC65F44C36DB6EF3565CAFEBA6'
assert sha(C_JOB / 'counter-review.md') == 'EB8D2B6FCC5BC9C641EF99C253D9CA5E6D821DF2A80348D1F8DDE6F38318771D'

# Reuse only existing fixture definitions, redirecting their write root before load.
base_text = (C_JOB / 'baseline-source-tests.py').read_text(encoding='utf-8')
base_text = base_text.replace('JOB = Path(__file__).resolve().parent', 'JOB = Path(' + repr(str(JOB)) + ')', 1)
base_text = base_text.replace('PATCH_PATH = JOB / "adopted-source-registry-v2.patch"',
                             'PATCH_PATH = Path(' + repr(str(C_JOB / 'adopted-source-registry-v2.patch')) + ')', 1)
base = types.ModuleType('tail_base_fixtures')
base.__file__ = str(C_JOB / 'baseline-source-tests.py')
sys.modules[base.__name__] = base
exec(compile(base_text, base.__file__, 'exec'), base.__dict__)
p = base.pipeline


def apply_diff(text, path):
    lines = path.read_text(encoding='utf-8').splitlines()
    starts = [i for i, line in enumerate(lines) if line.startswith('@@ ')] + [len(lines)]
    for start, end in zip(starts, starts[1:]):
        block = lines[start + 1:end]
        before = '\n'.join(line[1:] for line in block if line.startswith((' ', '-'))) + '\n'
        after = '\n'.join(line[1:] for line in block if line.startswith((' ', '+'))) + '\n'
        assert text.count(before) == 1
        text = text.replace(before, after, 1)
    return text


ORIGINAL = (ROOT / 'scripts/novel_pipeline.py').read_text(encoding='utf-8')
ROUTE = apply_diff(ORIGINAL, C_JOB / 'adopted-source-registry-v2.patch')
AFTER = apply_diff(ROUTE, JOB / 'candidate-unselected-source-tail.patch')
# Check that the delta also applies independently to the frozen pipeline.
TAIL_ONLY = apply_diff(ORIGINAL, JOB / 'candidate-unselected-source-tail.patch')
frozen_validate = p.validate_nomenclature
for node in ast.parse(AFTER).body:
    if isinstance(node, ast.FunctionDef) and node.name in {
            'validate_nomenclature', '_assemble_m2_external_repair', '_validate_m2_external_v2_source_registry'}:
        exec(compile(ast.Module(body=[node], type_ignores=[]), str(JOB / 'candidate-unselected-source-tail.patch'), 'exec'), p.__dict__)

# Load the C transaction fixture class, without its main or unrelated tests.
c_tree = ast.parse((C_JOB / 'counter-source-tests.py').read_text(encoding='utf-8'))
c_class = next(node for node in c_tree.body if isinstance(node, ast.ClassDef) and node.name == 'IndependentInstallationTests')
exec(compile(ast.Module(body=[c_class], type_ignores=[]), str(C_JOB / 'counter-source-tests.py'), 'exec'))


class TailTests(IndependentInstallationTests):
    def unknown_history(self, count=1):
        history = []
        for index in range(count):
            history.append(dict(self.fx.tables['chinese-origins'][0],
                claim_id=f'ZHOR-{index+2:06d}', source_id=f'SRC-UNSELECTED-HISTORY-{index+1}',
                evidence_receipt_id=''))
        self.fx.tables['chinese-origins'].extend(history)
        self.fx.sync()
        return history

    def test_tail_16_unselected_history_rows_keep_bytes_without_current_sources(self):
        self.prepare_inherited()
        original_report = self.fx.validate()
        history = self.unknown_history(16)
        path = self.fx.nom / 'chinese-origins.tsv'
        raw = path.read_bytes()
        with mock.patch.object(p, 'validate_nomenclature', frozen_validate):
            old_report = self.fx.validate()
        self.assertEqual(len(old_report['errors']), 16, old_report['errors'])
        self.assertTrue(all('unknown source_id' in error for error in old_report['errors']))
        report = self.fx.validate()
        self.assertTrue(report['valid'], report['errors'])
        self.assertEqual(report['external_screening']['historical_claim_receipts_not_revalidated'],
                         [row['claim_id'] for row in history])
        self.assertEqual(report['external_screening']['groups'], original_report['external_screening']['groups'])
        self.assertEqual(report['accepted_m2_dossiers'], original_report['accepted_m2_dossiers'])
        self.assertEqual(report['external_screening']['external_satisfied_inputs'],
                         original_report['external_screening']['external_satisfied_inputs'])
        self.assertEqual(path.read_bytes(), raw)
        self.assertTrue(all(row['status'] == 'supported' for row in history))

    def test_tail_full_route_retains_history_without_selecting_it(self):
        prepare = self.prepare_inherited
        def prepare_with_history():
            group, member = prepare()
            self.unknown_history()
            return group, member
        # PROJECT must sign the final fixture bytes, including its history.
        with mock.patch.object(self, 'prepare_inherited', side_effect=prepare_with_history):
            self.prepare_transaction()
        path = self.candidate / 'nomenclature/chinese-origins.tsv'
        raw = path.read_bytes()
        report = self.assemble()
        self.assertTrue(report['snapshot_complete'])
        self.assertFalse(report['formal_acceptance'])
        self.assertEqual(path.read_bytes(), raw)

    def test_tail_selected_nom_source_missing_rejected_by_real_validator(self):
        self.prepare_inherited()
        self.fx.source_rows = []
        self.fx.sync()
        report = self.fx.validate()
        self.assertFalse(report['valid'])
        self.assertIn("unknown source_id 'SRC-TEST-CULTURE'", '\n'.join(report['errors']))
        self.assertFalse(report['external_screening']['valid'])

    def test_tail_selected_nom_source_missing_blocks_transaction(self):
        self.prepare_transaction()
        self.mutate_sources(lambda rows: rows.pop())
        with self.assertRaisesRegex(p.PipelineError, 'complete current Chinese evidence'):
            self.assemble()

    def test_tail_selected_tp_source_missing_blocks_transaction(self):
        self.prepare_transaction('tp')
        self.mutate_sources(lambda rows: rows.pop())
        with self.assertRaisesRegex(p.PipelineError, 'qualified Chinese cultural claim/source'):
            self.assemble()

    def test_tail_claim_falsely_unselected_rejected(self):
        group, _ = self.prepare_transaction()
        group['required_claim_ids'] = []
        self.resync_group()
        with self.assertRaisesRegex(p.PipelineError, 'inherited claim membership differs'):
            self.assemble()

    def test_tail_group_redirect_rejected(self):
        group, _ = self.prepare_transaction()
        group['item_ids'] = []
        self.resync_group()
        with self.assertRaisesRegex(p.PipelineError, 'complete current Chinese evidence'):
            self.assemble()

    def test_tail_reselect_history_without_source_rejected(self):
        group, _ = self.prepare_inherited()
        history = self.unknown_history()
        group['required_claim_ids'].append(history[0]['claim_id'])
        self.fx.sync()
        report = self.fx.validate()
        self.assertFalse(report['valid'])
        self.assertIn("unknown source_id 'SRC-UNSELECTED-HISTORY-1'", '\n'.join(report['errors']))
        self.assertIn('inherited claim membership differs', '\n'.join(report['errors']))

    def test_tail_legacy_unknown_source_still_rejected_identically(self):
        self.fx.add_external()
        self.fx.manifest.pop('acceptance_profile')
        self.fx.manifest.pop('screening_evidence')
        self.fx.manifest['schema_version'] = 1
        self.fx.source_rows = []
        self.fx.sync()
        # sync fills the v2 evidence field; remove it to make a true legacy manifest.
        manifest = p.load_json(self.fx.nom / 'manifest.json')
        manifest.pop('screening_evidence')
        self.fx.write(self.fx.nom / 'manifest.json', manifest)
        with mock.patch.object(p, 'validate_nomenclature', frozen_validate):
            old = self.fx.validate()
        new = self.fx.validate()
        self.assertEqual(new, old)
        self.assertFalse(new['valid'])
        self.assertIn("unknown source_id 'SRC-TEST-CULTURE'", '\n'.join(new['errors']))

    def test_tail_unreviewed_nom_source_rejected(self):
        group, _ = self.prepare_transaction()
        del group['inherited_chain']
        self.resync_group()
        with self.assertRaisesRegex(p.PipelineError, 'complete current Chinese evidence'):
            self.assemble()

    def test_tail_project_subject_changes_if_history_bytes_change(self):
        self.prepare_inherited()
        self.fx.project(self.fx.validate())
        self.unknown_history()
        report = self.fx.validate()
        self.assertTrue(report['valid'], report['errors'])
        snapshot = p.validate_m2_nomenclature_snapshot(report, self.fx.critical,
                     snapshot_path=self.fx.snapshot, receipt_path=self.fx.registry)
        self.assertFalse(snapshot['complete'])


class StaticAndRealAudit(unittest.TestCase):
    def test_only_known_source_condition_changes(self):
        def functions(text):
            return {node.name: ast.get_source_segment(text, node) for node in ast.parse(text).body
                    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))}
        original, after = functions(ORIGINAL), functions(TAIL_ONLY)
        self.assertEqual(set(original), set(after))
        self.assertEqual([name for name in original if original[name] != after[name]], ['validate_nomenclature'])
        old_tree = ast.parse(original['validate_nomenclature'])
        new_tree = ast.parse(after['validate_nomenclature'])
        old_nodes = [node for node in ast.walk(old_tree) if isinstance(node, ast.If)]
        new_nodes = [node for node in ast.walk(new_tree) if isinstance(node, ast.If)]
        changed = [(old, new) for old, new in zip(old_nodes, new_nodes)
                   if ast.dump(old.test) != ast.dump(new.test)]
        self.assertEqual(len(changed), 1)
        old, new = changed[0]
        self.assertEqual(new.test.values[0].id, 'current_claim_receipt')
        new.test.values.pop(0)
        self.assertEqual(ast.dump(old_tree), ast.dump(new_tree))

    def test_real_candidate_exact_projection_and_frozen_inputs(self):
        module = types.ModuleType('tail_audit')
        path = JOB / 'audit-tail-projection.py'
        module.__file__ = str(path)
        exec(compile(path.read_text(encoding='utf-8'), str(path), 'exec'), module.__dict__)
        actual = module.audit()
        expected = json.loads((JOB / 'source-tail-projection.json').read_text(encoding='utf-8'))
        self.assertEqual(actual, expected)


def main():
    suite = unittest.TestSuite()
    loader = unittest.defaultTestLoader
    for name in loader.getTestCaseNames(TailTests):
        if name.startswith('test_tail_'):
            suite.addTest(TailTests(name))
    # Focused existing checks on interactions; do not repeat the prior 85-test review.
    inherited_checks = [
        'test_independent_tp_full_route',
        'test_independent_lost_review_lock',
        'test_independent_current_source_drift',
        'test_independent_member_cannot_add_uncited_source',
        'test_independent_supported_history_does_not_select_addition',
        'test_independent_unselected_addition',
        'test_independent_project_missing_review_coverage',
        'test_independent_project_missing_chain',
        'test_independent_english_source',
        'test_independent_low_quality_source',
        'test_independent_valid_flag_cannot_enter_installation',
    ]
    for name in inherited_checks:
        suite.addTest(IndependentInstallationTests(name))
    suite.addTests(loader.loadTestsFromTestCase(StaticAndRealAudit))
    log = io.StringIO()
    result = unittest.TextTestRunner(stream=log, verbosity=2).run(suite)
    after = protected()
    summary = dict(tests_run=result.testsRun, failures=len(result.failures), errors=len(result.errors),
                   successful=result.wasSuccessful(), protected_inputs_unchanged=BEFORE == after,
                   protected_before=BEFORE, protected_after=after,
                   pipeline_patch_sha256=sha(JOB / 'candidate-unselected-source-tail.patch'),
                   log=log.getvalue(), limits='Synthetic corpus, identities, receipts and M0/M1 foundation substitutes. Real screening, nomenclature, source selection, PROJECT and snapshot functions run. One real-candidate ID/status/source audit; no full-pool validation or acceptance.')
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0 if result.wasSuccessful() and BEFORE == after else 1


if __name__ == '__main__':
    raise SystemExit(main())
