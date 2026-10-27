"""Bounded independent technical checks; never project guard/assemble or acceptance."""
from __future__ import annotations

import ast
import copy
import csv
import difflib
import hashlib
import json
import sys
import time
import unittest
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode = True
OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
SOURCE = ROOT / 'build/native-construction/m3-final-delivery-verification-sol-20261013/final-m2-stable-v32-20261018/installation-compatibility'
FINAL = ROOT / 'build/native-construction/m3-final-combination-astra-20261013/final-installation-candidate-20261018'
EXPECTED_CANDIDATE = '564C2A2EA6C7C198521B5E6A69D4FDF2150497AE17B03B18A2C1DBB767B77094'
sys.path.insert(0, str(OUT / 'candidate/tests'))
sys.path.insert(0, str(OUT / 'candidate'))
from test_promotion_representation import Fixture, p
from test_inherited_interfaces import InheritedInterfaceTests, inherit, refresh, refreeze_prior

LOCKED: dict[str, dict] = {}


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def include(path: Path) -> Path:
    path = path.resolve()
    rel = path.relative_to(ROOT).as_posix()
    LOCKED[rel] = {'path': rel, 'sha256': digest(path), 'bytes': path.stat().st_size}
    return path


def load(path: Path):
    return json.loads(include(path).read_text(encoding='utf-8'))


def read_rows(path: Path):
    with include(path).open(encoding='utf-8', newline='') as stream:
        reader = csv.DictReader(stream, delimiter='\t')
        return reader.fieldnames, list(reader)


def emit(name: str, data):
    target = OUT / name
    assert target.resolve().is_relative_to(OUT.resolve())
    target.write_text(json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + '\n', encoding='utf-8')


class AdditionalIndependentTests(unittest.TestCase):
    """New reviewer-designed rejection variants; synthetic identities only."""

    fixture = InheritedInterfaceTests.fixture
    legacy = InheritedInterfaceTests.legacy
    structured = InheritedInterfaceTests.structured

    def reject(self, f):
        report = f.artifacts()
        self.assertTrue(report['errors'], report)
        self.assertFalse(report['promotion_representations'], report)
        self.assertFalse(report['pinyin_source_routes'], report)

    def test_confirmation_identity_context_and_digest_are_not_bare_flags(self):
        for kind in ('identity', 'context', 'lowercase-digest', 'absent-digest', 'no-explicit-confirmation'):
            with self.subTest(kind=kind):
                f = self.legacy()
                c = f.producer['current_producer_confirmation']
                if kind == 'identity': c['task_id'] = '/root/test_only_unrelated_confirmation'
                elif kind == 'context': c['context_policy'] = 'isolated-context'
                elif kind == 'lowercase-digest': c['exact_unsigned_input_sha256'] = 'a' * 64
                elif kind == 'absent-digest': del c['exact_unsigned_input_sha256']
                else: c['confirmed'] = False
                refresh(f)
                self.reject(f)

    def test_historical_immutable_responsibility_cannot_be_replaced(self):
        for field in ('task_id', 'role', 'stage', 'scope_id', 'input_sha256', 'output_path', 'output_sha256', 'context_policy', 'created_at'):
            with self.subTest(field=field):
                f = self.legacy()
                witness = f.producer['final_binding_and_inheritance']['actual_prior_receipts_not_new_signatures'][0]
                witness[field] += '-changed'
                refresh(f)
                self.reject(f)

    def test_locked_prior_stage_duplicate_ids_and_stale_lifecycle_reject(self):
        for kind in ('stage', 'duplicate', 'stale'):
            with self.subTest(kind=kind):
                f = self.legacy()
                if kind == 'stage': f.prior['stage'] = 'M2'
                elif kind == 'duplicate': f.prior['item_records'].append(copy.deepcopy(f.prior['item_records'][0]))
                else: f.old_receipt['status'] = 'stale'
                if kind != 'stale': refreeze_prior(f)
                refresh(f)
                self.reject(f)

    def test_prior_reference_cannot_escape_workspace(self):
        f = self.legacy()
        f.producer['final_binding_and_inheritance']['actual_prior_P']['path'] = '../test-only-outside.json'
        refresh(f)
        self.reject(f)

    def test_current_output_drift_is_not_hidden_by_valid_prior(self):
        for role in ('producer', 'counter', 'adjudication'):
            with self.subTest(role=role):
                f = self.legacy()
                index = ('producer', 'counter', 'adjudication').index(role)
                path = f.root / f.paths[index]
                path.write_bytes(path.read_bytes() + b'\n')
                self.reject(f)

    def test_inherited_evidence_and_conditional_attachment_still_reject_byte_drift(self):
        for kind in ('evidence', 'conditional-attachment'):
            with self.subTest(kind=kind):
                f = self.legacy(form=kind == 'conditional-attachment')
                path = f.carrier_path if kind == 'conditional-attachment' else f.root / 'docs/fixture-evidence.md'
                path.write_bytes(path.read_bytes() + b'\n')
                self.reject(f)

    def test_source_metadata_and_actual_enpr_are_required_even_for_rehashed_inheritance(self):
        for kind in ('tier', 'authority', 'kind', 'language', 'enpr-status', 'enpr-evidence', 'enpr-source', 'enpr-item', 'duplicate-enpr', 'approved-REND'):
            with self.subTest(kind=kind):
                f = self.structured()
                n2 = f.record['n2_correspondence']
                source = next(iter(f.source_metadata.values()))
                precedent = f.tables['english-precedents'][0]
                renderings = [f.rendering]
                if kind == 'tier': source['tier'] = 'peer-reviewed-research'
                elif kind == 'authority': source['authority_level'] = 'scholarly'
                elif kind == 'kind': source['source_kind'] = 'journal-article'
                elif kind == 'language': source['language'] = 'en'
                elif kind == 'enpr-status': precedent['status'] = 'excluded'
                elif kind == 'enpr-evidence': precedent['evidence_type'] = 'attested'
                elif kind == 'enpr-source': precedent['source_id'] = 'SRC-TEST-UNRELATED'
                elif kind == 'enpr-item': precedent['item_id'] = 'NOM-999999'
                elif kind == 'duplicate-enpr': f.tables['english-precedents'].append(copy.deepcopy(precedent))
                else: renderings.append(copy.deepcopy(f.rendering))
                errors = p._validate_m3_pinyin_source_applications(n2, item=f.item,
                    approved_renderings=renderings, precedents=f.tables['english-precedents'],
                    source_metadata=f.source_metadata, expected_author=f.receipts[0]['task_id'],
                    orthographic_source_ids=set(n2['source_ids']), label='independent-test')
                self.assertTrue(errors)

    def test_exact_historical_supersession_remains_history_not_new_authorship(self):
        f = self.legacy()
        f.old_receipt['status'] = 'superseded'
        f.old_receipt['notes'] += ' Historical lifecycle transition only.'
        refresh(f)
        result = f.artifacts()
        self.assertEqual(result['errors'], [], result)
        self.assertEqual(result['promotion_representations'][f.item['item_id']]['producer_task_id'], f.old_receipt['task_id'])


def check_freeze_and_scope():
    expected = {
        'REPORT.md': 'FA899D681579A21E14798B20327CFC95E66E4F5B71D8F891994DA103D443A891',
        'output-locks.json': '041995EB257B96AB11B7861A1FB6FFBFF2343BBFE3DFB728334B6B801CA667A2',
        'input-locks.json': '333DBD924C7789E7FF1B6326E865855967F07D56233A505A6E4FEC09265E170D',
        'installation-compatibility.patch': '9D5D79BE83BE5A14CB45FEA7DF5D38B051E108CD34FA5A6D5B48F55F3308D0D5',
    }
    for name, value in expected.items():
        assert digest(include(SOURCE / name)) == value, name
    counts = {}
    for name in ('input-locks.json', 'output-locks.json'):
        document = load(SOURCE / name)
        for row in document['files']:
            path = include(ROOT / row['path'])
            assert digest(path) == row['sha256'] and path.stat().st_size == row['bytes'], row['path']
        counts[name] = len(document['files'])
    baseline = include(SOURCE / 'baseline/scripts/novel_pipeline.py')
    candidate = include(OUT / 'candidate/scripts/novel_pipeline.py')
    assert digest(candidate) == EXPECTED_CANDIDATE
    assert digest(ROOT / 'scripts/novel_pipeline.py') == digest(baseline)
    old, new = baseline.read_text(encoding='utf-8'), candidate.read_text(encoding='utf-8')
    actual_patch = ''.join(difflib.unified_diff(old.splitlines(keepends=True), new.splitlines(keepends=True),
        fromfile='a/scripts/novel_pipeline.py', tofile='b/scripts/novel_pipeline.py'))
    assert actual_patch == (SOURCE / 'installation-compatibility.patch').read_text(encoding='utf-8')
    new_helpers = {'_m3_locked_inherited_item_context', '_m3_inherited_item_carrier_author', '_validate_m3_pinyin_source_applications'}
    allowed = new_helpers | {'validate_m3_n2n4_batch_artifacts'}
    old_tree, new_tree = ast.parse(old), ast.parse(new)
    def without(tree):
        tree.body = [node for node in tree.body if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) or node.name not in allowed]
        return ast.dump(tree, include_attributes=False)
    assert without(old_tree) == without(new_tree)
    for name in ('pipeline_governance.py', 'm2_recall_projection.py', 'm2_recovery_successor.py', 'm3_m2_validation_reuse.py'):
        assert digest(include(OUT / 'candidate/scripts' / name)) == digest(include(SOURCE / 'baseline/scripts' / name))
    return {'lock_counts': counts, 'exact_patch_reconstructed': True, 'unrelated_module_AST_unchanged': True,
            'formal_pipeline_is_exact_E77_baseline': True, 'candidate_sha256': digest(candidate)}


def replay_actual_interfaces():
    p.ROOT = ROOT
    _, registry_rows = read_rows(ROOT / 'data/governance/task-receipts.tsv')
    _, incoming = read_rows(FINAL / 'candidate-root/receipts.tsv')
    assert len(registry_rows) == 3488 and len(incoming) == 54
    # Exact lifecycle transition may already have been installed with the
    # historical 86. Reconcile before OR exact after without altering formal rows.
    by_receipt = {row['receipt_id']: row for row in registry_rows}
    deltas = [json.loads(line) for line in include(FINAL / 'historical-lifecycle-status-notes-only.jsonl').read_text(encoding='utf-8').splitlines() if line]
    already_after = 0
    for delta in deltas:
        row = by_receipt[delta['receipt_id']]
        assert set(delta['before']) == set(delta['after']) == {'status', 'notes'}
        if all(row[k] == v for k, v in delta['after'].items()):
            already_after += 1
        else:
            assert all(row[k] == v for k, v in delta['before'].items())
            row.update(delta['after'])
    registry = OUT / 'independent-current-chain-fixture.tsv'
    with registry.open('w', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, p.TASK_RECEIPT_HEADER, delimiter='\t', lineterminator='\n')
        writer.writeheader()
        writer.writerows(registry_rows + incoming)
    receipts = p.validate_task_receipts(registry)
    assert receipts['valid'], receipts['errors']
    tables = {name: read_rows(FINAL / 'candidate-root/nomenclature' / f'{name}.tsv')[1] for name in p.NOMENCLATURE_TABLE_SCHEMAS}
    terms = {name: read_rows(FINAL / 'candidate-root/termbase' / f'{name}.tsv')[1] for name in p.TERMBASE_TABLE_SCHEMAS}
    sources = {row['source_id']: row for row in read_rows(FINAL / 'candidate-root/research/sources.tsv')[1]}
    owners = {row['item_id']: row for row in tables['items']}
    rendering = {row['item_id']: row for row in tables['rendering-candidates'] if row['status'] == 'approved'}
    packages = load(FINAL / 'current18-P-C-A-bindings.json')['packages']
    results = []
    chains = []
    for package in packages:
        producer = load(ROOT / package['producer']['output_path'])
        affected = []
        context = None
        for index, record in enumerate(producer['item_records']):
            iid = record['item_id']
            n4 = record.get('n4_system_review') or {}
            declaration = n4.get('promotion_representation')
            n2 = record.get('n2_correspondence') or {}
            structured = n2.get('disposition') == 'proper-name-pinyin-route' and not n2.get('justification')
            if declaration is None and not structured:
                continue
            if context is None:
                context = p._m3_locked_inherited_item_context(producer, package['producer'], receipts, registry)
                include(ROOT / producer['final_binding_and_inheritance']['actual_prior_P']['path'])
            before = copy.deepcopy(record)
            if declaration is not None:
                author = p._m3_inherited_item_carrier_author(context, record, ('n4_system_review', 'promotion_representation'), declaration['producer_task_id'])
                errors = p._validate_m3_promotion_representation(declaration, item=owners[iid], approved_renderings=[rendering[iid]],
                    termbase_tables=terms, producer_task_id=author, label=iid, nomenclature_tables=tables,
                    item_record=record, producer_attachments=producer.get('attachments', []))
                assert not errors, (iid, errors)
                results.append({'item_id': iid, 'kind': 'promotion', 'author': author, 'errors': errors})
            if structured:
                authors = {app['producer_task_id'] for app in n2['source_applications']}
                assert len(authors) == 1
                author = p._m3_inherited_item_carrier_author(context, record, ('n2_correspondence',), next(iter(authors)))
                precedents = [row for row in tables['english-precedents'] if row['item_id'] == iid]
                orthographic = {row['source_id'] for row in precedents if row['source_id'] in n2['source_ids']
                    and row['status'] == 'verified' and row['evidence_type'] == 'analytical-equivalent'
                    and p._is_chinese_orthographic_reference(sources.get(row['source_id']))}
                errors = p._validate_m3_pinyin_source_applications(n2, item=owners[iid], approved_renderings=[rendering[iid]],
                    precedents=precedents, source_metadata=sources, expected_author=author,
                    orthographic_source_ids=orthographic, label=iid)
                assert not errors, (iid, errors)
                results.append({'item_id': iid, 'kind': 'structured-pinyin', 'author': author, 'errors': errors})
            assert record == before
            affected.append((index, record))
        if not affected:
            continue
        c = load(ROOT / package['counter_reviewer']['output_path'])
        a = load(ROOT / package['adjudicator']['output_path'])
        cs = {row['item_id']: (i, row) for i, row in enumerate(c['item_reviews'])}
        acts = {row['item_id']: row for row in a['item_adjudications']}
        for pi, record in affected:
            iid = record['item_id']
            ci, cr = cs[iid]
            ar = acts[iid]
            assert cr['recommendation'] == ar['disposition'] == 'accepted'
            assert cr['reason'].strip() and ar['reason'].strip()
            assert cr['item_subject_sha256'] == ar['item_subject_sha256'] == record['item_subject_sha256']
            assert ar['selected_rendering_id'] == record['selected_rendering_id'] == rendering[iid]['rendering_id']
            assert cr['current_P_pointer'] == ar['current_P_pointer'] == f'/item_records/{pi}'
            assert ar['current_C_pointer'] == f'/item_reviews/{ci}'
        for key in ('producer', 'counter_reviewer', 'adjudicator'):
            receipt = package[key]
            assert digest(ROOT / receipt['output_path']) == receipt['output_sha256']
        errors = p.validate_receipt_chain(receipts, producer_receipt_id=package['producer']['receipt_id'],
            review_receipt_id=package['counter_reviewer']['receipt_id'], adjudication_receipt_id=package['adjudicator']['receipt_id'],
            stage='M3', scope_id=package['batch_id'], dossier_path=package['producer']['output_path'], subject_sha256=package['subject_sha256'])
        assert errors == [], errors
        chains.append({'batch_id': package['batch_id'], 'current_chain_errors': errors, 'affected_items': len(affected)})
    assert sum(row['kind'] == 'promotion' for row in results) == 47
    assert sum(row['kind'] == 'structured-pinyin' for row in results) == 273
    return {'actual_objects': len(results), 'promotion_count': 47, 'structured_pinyin_count': 273,
            'errors': 0, 'chains': chains, 'records_unmodified': True, 'results': results,
            'private_registry_fixture_is_not_installed': True,
            'lifecycle_rows_already_exact_after_in_formal_registry': already_after}


def main():
    protected = [ROOT / 'scripts/novel_pipeline.py', ROOT / 'data/governance/task-receipts.tsv',
        ROOT / 'data/editorial/m2-chinese-nomenclature-snapshot.json', ROOT / 'data/nomenclature/manifest.json', ROOT / 'data/editorial/gate.json']
    protected += [ROOT / 'data' / path.relative_to(FINAL / 'candidate-root')
        for path in (FINAL / 'candidate-root').rglob('*')
        if path.is_file() and path.name != 'receipts.tsv']
    protected = list(dict.fromkeys(protected))
    # Hash the pre-read sources recorded by the verifier, not merely author locks.
    for literal in (OUT / 'reading-scope.md').read_text(encoding='utf-8').split('`')[1::2]:
        path = ROOT / literal
        if not Path(literal).is_absolute() and path.is_file():
            include(path)
    include(ROOT / 'tests/receipt_helpers.py')
    include(ROOT / 'data/governance/schema.md')
    include(ROOT / 'docs/editorial/codex-governance.md')
    protected_before = {str(path.relative_to(ROOT)): digest(include(path)) for path in protected}
    scope = check_freeze_and_scope()
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(AdditionalIndependentTests)
    started = time.monotonic()
    with (OUT / 'independent-extra-tests.log').open('w', encoding='utf-8') as stream:
        tests = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
    test_result = {'tests_run': tests.testsRun, 'failures': len(tests.failures), 'errors': len(tests.errors),
        'skipped': len(tests.skipped), 'elapsed_seconds': round(time.monotonic() - started, 3),
        'synthetic_protocol_tests_only': True}
    emit('independent-extra-tests.json', test_result)
    assert tests.wasSuccessful(), test_result
    actual = replay_actual_interfaces()
    assert protected_before == {str(path.relative_to(ROOT)): digest(path) for path in protected}
    emit('independent-results.json', {'canonical_task_id': '/root/m3_install_compatibility_independent_sol',
        'scope': scope, 'extra_tests': test_result, 'actual_interfaces': actual,
        'protected_before_after_equal': protected_before, 'real_project_guard_or_assemble_called': False,
        'not_literary_re_adjudication_or_M3_acceptance': True})
    emit('input-locks.json', {'canonical_task_id': '/root/m3_install_compatibility_independent_sol',
        'files': [LOCKED[key] for key in sorted(LOCKED)]})
    print(json.dumps({'scope': scope, 'extra_tests': test_result, 'actual_objects': actual['actual_objects'],
        'actual_errors': actual['errors'], 'protected_unchanged': True}, ensure_ascii=False), flush=True)


if __name__ == '__main__':
    main()
