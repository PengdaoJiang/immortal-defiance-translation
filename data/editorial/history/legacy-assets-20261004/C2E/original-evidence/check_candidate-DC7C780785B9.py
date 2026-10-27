"""Local E counter-review checks; synthetic fixtures are not literary acceptance."""
from __future__ import annotations

import ast
import csv
import hashlib
import io
import json
import sys
import types
import unittest
from collections import Counter
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode = True
JOB = Path(__file__).resolve().parent
ROOT = Path('.')
BASE_SHA = '3DB91D5A904DC1CF00655EF8EC4A12D74A75C9B1FDF2D529A1626EB6DC8B0E71'
PRODUCER = ROOT / 'build/cli-construction/legacy-assets-DE-screen-20261004-a/job-02'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def write_guard(event, args):
    paths = []
    if event == 'open':
        path, mode, flags = args
        if isinstance(path, (str, bytes)) and ((mode and any(c in mode for c in 'wax+')) or flags & (1 | 2 | 64 | 512 | 1024)):
            paths = [path]
    elif event in {'os.mkdir', 'os.remove', 'os.rmdir'}:
        paths = args[:1]
    elif event in {'os.rename', 'os.replace'}:
        paths = args[:2]
    for path in paths:
        resolved = Path(path).resolve()
        if not resolved.is_relative_to(JOB):
            raise RuntimeError(f'Write outside this job prohibited: {event}: {resolved}')


sys.addaudithook(write_guard)
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as p


def family(note):
    if note.startswith('M3 N2-N4 producer dossier,'):
        return 'M3_global_reopen_historical_note'
    if note.startswith('2026-08-28 M2-N1-') and 'planned replacement chain' in note:
        return 'planned_M2_package_pointer_with_possible_item_specific_guidance'
    if note.startswith('producer完成中文构形、本书义与上游处置'):
        return 'historical_earlier_M2_producer_lifecycle_relink_addendum'
    if note.startswith('2026-08-26 replacement producer'):
        return 'replacement_M2_chain_or_pointer_relink'
    if note.startswith('final recall'):
        return 'final_recall_replacement_history'
    if note.startswith('中文全文盘点补回'):
        return 'later_full_text_inventory_addition_history'
    if note.startswith(('2026-08-26', '2026-08-28')):
        return 'dated_M2_lifecycle_or_pointer_history'
    if note.startswith('中文全文同指链将'):
        return 'explicit_same_reference_merge_history'
    raise AssertionError(f'Unclassified note prefix: {note[:60]}')


def scan_inputs(edits):
    scope = json.loads((ROOT / 'data/cli-construction/legacy-assets-20261004.scope.json').read_text(encoding='utf-8'))
    assets = next(g['assets'] for g in scope['groups'] if g['id'] == 'E')
    declared = {x['path']: x for x in edits['input_dispositions']}
    assert set(declared) == {a['path'] for a in assets}
    results = []
    for asset in assets:
        path = ROOT / scope['snapshot_root'] / asset['path']
        raw = path.read_bytes()
        rows = list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'), newline=''), delimiter='\t'))
        assert len(raw) == asset['bytes'] and sha(path) == asset['sha256'] == declared[asset['path']]['sha256']
        assert len(rows) == asset['rows'] == declared[asset['path']]['data_rows']
        assert all(None not in r and None not in r.values() for r in rows)
        assert declared[asset['path']]['table_edits'] == []
        stats = {}
        if path.name == 'dossiers.tsv':
            assert len({r['dossier_id'] for r in rows}) == len(rows)
            stats = dict(stage_counts=dict(Counter(r['stage'] for r in rows)),
                         status_counts=dict(Counter(r['status'] for r in rows)),
                         distinct_notes=len({r['notes'] for r in rows}),
                         note_families_by_rows=dict(Counter(family(r['notes']) for r in rows)))
        elif path.name == 'n0-inventory-coverage.tsv':
            def n0_family(note):
                if note.startswith('producer已完成六路回读，未确认新语义首见；待独立counter挑战遗漏。'):
                    return 'six_route_no_new_item_claims_and_local_correction_annotations'
                if '由中文正文锚确认的完整称名为：' in note:
                    return 'named_item_inventory_with_item_ids'
                if '未见由直接命名、稳定复现或解释性语句建立的独立称名。' in note:
                    return 'scope_note_no_independent_designation_found'
                if 'producer锁定' in note:
                    return 'named_item_inventory_or_lock_notes'
                raise AssertionError('Unclassified N0 note')
            stats = dict(unique_scope_ids=len({r['scope_id'] for r in rows}),
                         inventory_status_counts=dict(Counter(r['inventory_status'] for r in rows)),
                         distinct_notes=len({r['notes'] for r in rows}),
                         note_families_by_rows=dict(Counter(n0_family(r['notes']) for r in rows)))
        else:
            stats = dict(unique_obligation_ids=len({r['obligation_id'] for r in rows}),
                         distinct_zh_forms=len({r['zh_form'] for r in rows}),
                         distinct_allowed_kinds=len({k for r in rows for k in r['allowed_kinds'].split(';')}),
                         allowed_depths=sorted({k for r in rows for k in r['allowed_depths'].split(';')}),
                         blank_canonical_owner_slots=sum(not r['canonical_owner_id'] for r in rows))
        if 'screening' in declared[asset['path']]:
            expected = dict(declared[asset['path']]['screening'])
            if path.name == 'm2-seed-obligations.tsv':
                # P counted 15 whole field values, which encode 14 atomic kinds.
                assert expected['distinct_allowed_kinds'] == len({r['allowed_kinds'] for r in rows}) == 15
                expected['distinct_allowed_kinds'] = 14
            assert stats == expected, (asset['path'], stats)
        results.append(dict(path=asset['path'], sha256=sha(path), bytes=len(raw), rows=len(rows), stats=stats))
    return results


def changes_from(edits):
    for diff in edits['proposed_consumer_diffs']:
        yield from diff.get('changes', [diff])


def candidate_text(source, changes):
    for change in changes:
        old = '\n'.join(change['old_lines']) + '\n'
        new = '\n'.join(change['new_lines']) + ('\n' if change['new_lines'] else '')
        assert source.count(old) == 1, change.get('locator')
        source = source.replace(old, new)
    compile(source, '<E-candidate>', 'exec')
    return source


def install_functions(source):
    tree = ast.parse(source)
    wanted = {'validate_nomenclature', 'nomenclature_markdown'}
    nodes = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in wanted]
    assert {n.name for n in nodes} == wanted
    tree = ast.Module(body=nodes, type_ignores=[])
    exec(compile(tree, '<E-candidate-functions>', 'exec'), p.__dict__)


def load_fixture():
    path = ROOT / 'tests/test_m2_external_route.py'
    tree = ast.parse(path.read_text(encoding='utf-8'))
    # Reuse fixture/classes without executing the original TEST_AREA mkdir.
    nodes = [n for n in tree.body if isinstance(n, (ast.Import, ast.ImportFrom, ast.ClassDef))
             or (isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'TASKS' for t in n.targets))]
    module = types.ModuleType('e_counter_fixture')
    module.__dict__.update(__file__=str(path), TEST_AREA=JOB / 'fixture-work')
    module.TEST_AREA.mkdir(exist_ok=True)
    sys.modules[module.__name__] = module
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path), 'exec'), module.__dict__)
    return module


def main():
    assert sha(ROOT / 'scripts/novel_pipeline.py') == BASE_SHA
    assert sha(PRODUCER / 'proposal.md') == '558A2CC8D0B239942289DD623EE7692F4D4BED495BD916580E8EE38251396530'
    assert sha(PRODUCER / 'edits.json') == '911761CA6D014EBAA2D3666BBA51D43B89BB45CB634DE4BA3E00F4C2F4B53991'
    edits = json.loads((PRODUCER / 'edits.json').read_text(encoding='utf-8'))
    scanned = scan_inputs(edits)
    source = (ROOT / 'scripts/novel_pipeline.py').read_text(encoding='utf-8')
    original_validate, original_markdown = p.validate_nomenclature, p.nomenclature_markdown
    changes = list(changes_from(edits))
    label = 'P-original'
    if '--corrected' in sys.argv:
        corrected = json.loads((JOB / 'corrected-edits.json').read_text(encoding='utf-8'))
        assert corrected['source_sha256_at_review'] == BASE_SHA
        changes = corrected['changes']
        label = 'C-corrected'
    candidate = candidate_text(source, changes)
    old_ast, new_ast = ast.parse(source), ast.parse(candidate)
    unchanged_names = []
    for before, after in zip(old_ast.body, new_ast.body, strict=True):
        if getattr(before, 'name', None) not in {'validate_nomenclature', 'nomenclature_markdown'}:
            assert ast.dump(before) == ast.dump(after)
            if isinstance(before, ast.FunctionDef):
                unchanged_names.append(before.name)
    install_functions(candidate)
    fixture = load_fixture()

    class Targeted(fixture.ExternalRouteTests):
        def test_skip_n0_and_seed_even_when_old_file_is_malformed(self):
            before = self.fx.validate()
            (self.fx.nom / 'n0-inventory-coverage.tsv').write_text('historical malformed fixture\n', encoding='utf-8')
            with mock.patch.object(p, 'validate_n0_inventory_coverage', side_effect=AssertionError('v2 N0 revalidation')), \
                 mock.patch.object(p, '_load_m2_seed_obligations', side_effect=AssertionError('v2 seed loading')):
                report = p.validate_nomenclature(self.fx.corpus, self.fx.critical, nomenclature_dir=self.fx.nom,
                    research_sources_path=self.fx.sources, receipt_path=self.fx.registry, termbase_dir=self.fx.terms,
                    m2_snapshot_path=self.fx.snapshot)
            self.assertTrue(report['valid'], report['errors'])
            self.assertTrue(report['chinese_research_complete'])
            self.assertEqual(report['historical_n0'], {'status': 'retained-not-revalidated'})
            self.assertIsNone(report['inventory_coverage']['complete'])
            self.assertIsNone(report['inventory_coverage']['valid'])
            self.assertTrue(report['inventory_coverage']['not_revalidated'])
            self.assertEqual(before['chinese_projection_sha256'], report['chinese_projection_sha256'])
            text = p.nomenclature_markdown(report)
            self.assertIn('未记为完成', text)
            self.assertIn('不重验', text)
            self.assertNotIn('历史义务完成：', text)

        def test_v1_exact_report_and_markdown_match_base(self):
            self.fx.manifest.pop('acceptance_profile')
            self.fx.manifest.pop('screening_evidence')
            self.fx.manifest['schema_version'] = 1
            self.fx.write(self.fx.nom / 'manifest.json', self.fx.manifest)
            current_validate = p.validate_nomenclature
            with mock.patch.object(p, 'validate_nomenclature', original_validate):
                expected = self.fx.validate()
            with mock.patch.object(p, 'validate_n0_inventory_coverage', wraps=p.validate_n0_inventory_coverage) as n0:
                actual = self.fx.validate()
                n0.assert_called_once()
            self.assertEqual(actual, expected)
            self.assertEqual(p.nomenclature_markdown(actual), original_markdown(expected))
            self.assertIs(p.validate_nomenclature, current_validate)

        def test_v2_current_acceptance_and_projection_unchanged(self):
            self.fx.add_external()
            actual = self.fx.validate()
            with mock.patch.object(p, 'validate_nomenclature', original_validate):
                expected = self.fx.validate()
            for report in (actual, expected):
                self.assertTrue(report['chinese_research_complete'], report['errors'])
            self.assertEqual({k: v for k, v in actual.items() if k not in {'historical_n0', 'inventory_coverage'}},
                             {k: v for k, v in expected.items() if k not in {'historical_n0', 'inventory_coverage'}})
            self.assertEqual(p.m2_nomenclature_snapshot_document(actual, self.fx.critical),
                             p.m2_nomenclature_snapshot_document(expected, self.fx.critical))

    names = [
        'test_positive_no_additional_external_uses_project_chain_with_old_n0_incomplete',
        'test_positive_reuse_and_new_research_require_real_package_links',
        'test_missing_duplicate_and_unknown_inputs_are_rejected',
        'test_locked_universe_cannot_be_redefined',
        'test_actual_addition_cannot_be_omitted',
        'test_required_package_without_acceptance_is_rejected',
        'test_empty_external_claims_without_researched_chain_are_rejected',
        'test_same_person_project_or_n1_chain_is_rejected',
        'test_external_source_metadata_drift_invalidates_projection',
        'test_english_and_platform_sources_and_candidate_structure_are_rejected',
        'test_old_v1_remains_fail_closed_even_with_v2_dispositions_present',
        'test_assembler_and_receipt_preflight_use_new_version',
        'test_versioned_repair_transaction_preserves_m1_and_atomic_acceptance',
    ]
    suite = unittest.TestSuite(fixture.ExternalRouteTests(name) for name in names)
    suite.addTests(Targeted(name) for name in (
        'test_skip_n0_and_seed_even_when_old_file_is_malformed',
        'test_v1_exact_report_and_markdown_match_base',
        'test_v2_current_acceptance_and_projection_unchanged'))
    stream = io.StringIO()
    result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
    (JOB / f'{label}-tests.txt').write_text(stream.getvalue(), encoding='utf-8')
    data = dict(label=label, base_sha256=BASE_SHA, proposal_sha256=sha(PRODUCER / 'proposal.md'),
                edits_sha256=sha(PRODUCER / 'edits.json'), candidate_lf_sha256=hashlib.sha256(candidate.encode()).hexdigest().upper(),
                changed_functions=['validate_nomenclature', 'nomenclature_markdown'],
                other_top_level_definitions_ast_unchanged=True, unchanged_function_count=len(unchanged_names),
                input_scan=scanned, record_occurrences=sum(x['rows'] for x in scanned),
                record_occurrences_after_identical_file_dedup=sum({x['sha256']: x['rows'] for x in scanned}.values()),
                tests_run=result.testsRun, failures=len(result.failures), errors=len(result.errors),
                limits='Mechanical scope/statistics and synthetic consumer checks only; no row-by-row literary re-review or formal acceptance.')
    (JOB / f'{label}-checks.json').write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    assert sha(ROOT / 'scripts/novel_pipeline.py') == BASE_SHA
    print(stream.getvalue())
    print('SCAN:', data['record_occurrences'], data['record_occurrences_after_identical_file_dedup'], 'UNTOUCHED FUNCTIONS:', len(unchanged_names))
    return not result.wasSuccessful()


if __name__ == '__main__':
    raise SystemExit(main())
