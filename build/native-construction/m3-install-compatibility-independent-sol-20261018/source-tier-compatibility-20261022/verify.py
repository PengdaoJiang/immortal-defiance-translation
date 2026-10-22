"""Independent small-fixture source-tier verification; no current-book validation."""
from __future__ import annotations
import ast
import copy
import csv
import difflib
import hashlib
import io
import json
import subprocess
import sys
import time
import types
import unittest
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode = True
OUT = Path(__file__).resolve().parent
ROOT = next(path for path in OUT.parents if (path / 'AGENTS.md').is_file() and (path / 'scripts/novel_pipeline.py').is_file())
SOURCE = ROOT / 'build/native-construction/m4-final-technical-verification-20261018/cultural-transfer-correction/source-tier-compatibility-20261022'
PRIVATE = OUT / 'fixture-workspace'
INPUTS = {}


def sha(raw): return hashlib.sha256(raw).hexdigest().upper()


def read(path):
    raw = path.read_bytes()
    rel = path.relative_to(ROOT).as_posix()
    INPUTS[rel] = {'path': rel, 'sha256': sha(raw), 'bytes': len(raw)}
    return raw


def load(path): return json.loads(read(path).decode('utf-8'))


def emit(name, value):
    path = OUT / name
    assert path.resolve().is_relative_to(OUT.resolve())
    path.write_text(json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + '\n', encoding='utf-8')


def tsv(path, header, rows):
    assert path.resolve().is_relative_to(OUT.resolve())
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=header, delimiter='\t', lineterminator='\n')
        writer.writeheader(); writer.writerows(rows)


def module(name, raw, nominal):
    value = types.ModuleType(name)
    value.__file__ = str(ROOT / nominal)
    sys.modules[name] = value
    exec(compile(raw, value.__file__, 'exec'), value.__dict__)
    return value


def corpus(p):
    volume = p.Volume('V01', 1, 1, '测试卷', '第一卷 测试卷', '第一卷 测试卷', 1, 0, 1)
    unit = p.SourceUnit('SU-000001', 1, 'V01', 1, '测试卷', 1, 1, 1, 'chapter', '测试',
        '第一章 测试', '第一章 测试', 2, 3, 1, 3, 'A' * 64, 'B' * 64, [])
    paragraph = p.Paragraph('SU-000001-P0001', 'SU-000001', 1, 3, '修真。', '修真。', 'A' * 64, 'B' * 64, [])
    return p.Corpus([volume], [unit], [paragraph], [], {})


def main():
    started = time.monotonic()
    assert sha(read(SOURCE / 'output-locks.json')) == '16D7721CAE61FA36839E0900CCA25F9DB5559EF0ABD922B4DE8ED8A5F72BFC3A'
    output_locks = load(SOURCE / 'output-locks.json')
    author_inputs = load(SOURCE / 'input-locks.json')
    for locks in (output_locks, author_inputs):
        for row in locks['files']:
            raw = read(ROOT / row['path'])
            assert sha(raw) == row['sha256'] and len(raw) == row['bytes'], row['path']
    protected = [row['path'] for row in author_inputs['files'] if not row['path'].startswith('build/')]
    protected_start = {rel: sha((ROOT / rel).read_bytes()) for rel in protected}
    m5_paths = sorted((ROOT / 'translation/en/units').glob('*.json'))
    m5_files = {path.relative_to(ROOT).as_posix(): sha(read(path)) for path in m5_paths}
    m5_ids = {path.stem for path in m5_paths}

    def status_rows():
        with (ROOT / 'data/alignment/status.tsv').open(encoding='utf-8-sig', newline='') as stream:
            return {row['source_unit_id']: row for row in csv.DictReader(stream, delimiter='\t') if row.get('source_unit_id') in m5_ids}

    m5_rows = status_rows()
    old = read(SOURCE / 'novel_pipeline.before.py')
    new = read(SOURCE / 'novel_pipeline.py')
    old_tests = read(SOURCE / 'test_nomenclature.before.py')
    new_tests = read(SOURCE / 'test_nomenclature.py')
    assert old == read(ROOT / 'scripts/novel_pipeline.py')
    assert old_tests == read(ROOT / 'tests/test_nomenclature.py')
    assert sha(new) == 'A1B9CDA33925A2D355154077A97B12AC9397BE6619C80F8179F3BBCBA459BCA4'
    assert sha(new_tests) == 'CE26E04ED21CC561251D1BAFED4C5C7E59F4CEA241BC518740B6D8F6F1E5E01C'
    changes = [op for op in difflib.SequenceMatcher(None, old.splitlines(keepends=True), new.splitlines(keepends=True)).get_opcodes() if op[0] != 'equal']
    assert len(changes) == 1 and changes[0][0] == 'insert'
    _, i1, i2, j1, j2 = changes[0]
    assert i1 == i2 and j2 - j1 == 6
    insertion = new.splitlines(keepends=True)[j1:j2]
    assert [line.decode().rstrip('\r\n') for line in insertion] == [
        '                # Scholarly journal references need not assert verified peer review.',
        '                # This metadata combination alone approves no claim or rendering.',
        '                if (source_row["tier"], source_row["source_kind"]) == (',
        '                    "authoritative-reference", "journal-article"',
        '                ):',
        '                    tier_contract = ({"journal-article"}, {"scholarly"})']
    assert b''.join(old.splitlines(keepends=True)[:i1] + insertion + old.splitlines(keepends=True)[i1:]) == new
    old_tree, new_tree = ast.parse(old.decode()), ast.parse(new.decode())
    def remove_function(tree, name):
        tree.body = [node for node in tree.body if not isinstance(node, ast.FunctionDef) or node.name != name]
        return ast.dump(tree, include_attributes=False)
    assert remove_function(old_tree, 'validate_nomenclature') == remove_function(new_tree, 'validate_nomenclature')
    old_tree, new_tree = ast.parse(old_tests.decode()), ast.parse(new_tests.decode())
    old_cls = next(node for node in old_tree.body if isinstance(node, ast.ClassDef) and node.name == 'NomenclatureTests')
    new_cls = next(node for node in new_tree.body if isinstance(node, ast.ClassDef) and node.name == 'NomenclatureTests')
    old_names = {node.name for node in old_cls.body if isinstance(node, ast.FunctionDef)}
    added_methods = {node.name for node in new_cls.body if isinstance(node, ast.FunctionDef)} - old_names
    assert added_methods == {'test_scholarly_journal_reference_need_not_assert_peer_review',
        'test_scholarly_journal_reference_does_not_relax_authority_or_scripture',
        'test_scholarly_journal_metadata_does_not_complete_literary_acceptance'}
    new_cls.body = [node for node in new_cls.body if not isinstance(node, ast.FunctionDef) or node.name not in added_methods]
    assert ast.dump(old_tree, include_attributes=False) == ast.dump(new_tree, include_attributes=False)
    patch_results = []
    for name in ('pipeline.patch', 'tests.patch'):
        run = subprocess.run(['git', 'apply', '--check', (SOURCE / name).relative_to(ROOT).as_posix()], cwd=ROOT, capture_output=True, text=True)
        assert run.returncode == 0, run.stderr
        patch_results.append({'patch': name, 'exit_code': run.returncode, 'stderr': run.stderr})

    cases = load(SOURCE / 'actual-source-cases.json')['cases']
    provenance = []
    for case in cases:
        record = case['record']
        source_path = ROOT / record['source_path']
        raw = read(source_path)
        originals = json.loads(raw) if source_path.suffix == '.json' else [json.loads(line) for line in raw.decode().splitlines() if line]
        if record['local_key'].startswith('PENDING:'):
            original = next(row for row in originals if row.get('source_id') == record['local_key'])
            expected = {**original, 'source_id': record['source_id']}
            assert expected == record['normalized_record']
        else:
            original = next(row for row in originals if row.get('local_key') == record['local_key'])
            normalized = record['normalized_record']
            for field, source_field in {'title': 'title', 'publisher_or_owner': 'publisher', 'locator': 'url', 'accessed_at': 'accessed_at', 'allowed_use': 'support'}.items():
                assert normalized[field] == original[source_field]
            for field in ('read_scope', 'limit', 'author'):
                assert original[field] in normalized['notes']
            assert normalized['source_id'] == 'SRC-M3-' + original['local_key']
            assert 'no independent review-process verification is claimed' in normalized['notes']
        assert original == record['original_author_record']
        assert (record['normalized_record']['tier'], record['normalized_record']['source_kind'], record['normalized_record']['authority_level']) == ('authoritative-reference', 'journal-article', 'scholarly')
        provenance.append({'source_id': record['source_id'], 'source_path': record['source_path'], 'original_record_exact': True, 'limits_preserved': True})

    sys.path.insert(0, str(ROOT))
    before = module('independent_source_tier_before', old, 'scripts/novel_pipeline.py')
    candidate = module('independent_source_tier_candidate', new, 'scripts/novel_pipeline.py')
    PRIVATE.mkdir(parents=True, exist_ok=True)
    for p in (before, candidate):
        p.ROOT = PRIVATE
    nom, terms = PRIVATE / 'data/nomenclature', PRIVATE / 'data/termbase'
    for name, header in candidate.NOMENCLATURE_TABLE_SCHEMAS.items(): tsv(nom / f'{name}.tsv', header, [])
    tsv(nom / 'n0-inventory-coverage.tsv', candidate.N0_INVENTORY_HEADER, [])
    for name, header in candidate.TERMBASE_TABLE_SCHEMAS.items(): tsv(terms / f'{name}.tsv', header, [])
    manifest = {'schema_version': 1, 'source_layer': 'zh-critical', 'source_critical_sha256': None, 'inventory_frozen': False,
        'chinese_research_complete': False, 'english_naming_complete': False, 'external_novel_translations': 'excluded', 'notes': 'Synthetic one-unit technical fixture only.'}
    (nom / 'manifest.json').write_text(json.dumps(manifest), encoding='utf-8')
    source_file = PRIVATE / 'metadata.tsv'
    registry = PRIVATE / 'receipts.tsv'
    tsv(registry, candidate.TASK_RECEIPT_HEADER, [])
    seed = PRIVATE / 'seed.tsv'; tsv(seed, candidate.M2_SEED_OBLIGATION_HEADER, [])
    issues_header = read(ROOT / 'data/editorial/issues.tsv').decode('utf-8-sig').splitlines()[0].split('\t')
    tsv(PRIVATE / 'data/editorial/issues.tsv', issues_header, [])
    tiny_corpus = corpus(candidate)
    def validate(p, rows, *, capture=False):
        tsv(source_file, p.RESEARCH_SOURCE_HEADER, rows)
        captured = []
        prior_profile = sys.getprofile()
        def profile(frame, event, arg):
            if event == 'return' and frame.f_code.co_name == 'validate_nomenclature' and frame.f_globals is p.__dict__:
                captured.append(copy.deepcopy(frame.f_locals['research_source_metadata']))
        if capture: sys.setprofile(profile)
        try:
            report = p.validate_nomenclature(tiny_corpus, 'B' * 64, nomenclature_dir=nom, research_sources_path=source_file,
                termbase_dir=terms, receipt_path=registry, required_seed_forms=set(), m2_seed_path=seed)
        finally:
            if capture: sys.setprofile(prior_profile)
        return report, captured

    records = [case['record']['normalized_record'] for case in cases]
    old_report, _ = validate(before, records)
    new_report, parsed = validate(candidate, records, capture=True)
    assert len(old_report['errors']) == 3 and all('tier/source_kind/authority_level combination is invalid' in err for err in old_report['errors']), old_report['errors']
    assert new_report['valid'] and not new_report['errors'], new_report['errors']
    assert parsed == [{row['source_id']: row for row in records}]
    old_allowed, new_allowed = set(), set()
    assert len(candidate.RESEARCH_SOURCE_TIERS) * len(candidate.RESEARCH_SOURCE_KINDS) * len(candidate.RESEARCH_SOURCE_AUTHORITIES) == 320
    for tier in sorted(candidate.RESEARCH_SOURCE_TIERS):
        for kind in sorted(candidate.RESEARCH_SOURCE_KINDS):
            for authority in sorted(candidate.RESEARCH_SOURCE_AUTHORITIES):
                row = {**records[0], 'tier': tier, 'source_kind': kind, 'authority_level': authority}
                key = (tier, kind, authority)
                a, _ = validate(before, [row]); b, _ = validate(candidate, [row])
                if a['valid']: old_allowed.add(key)
                if b['valid']: new_allowed.add(key)
                assert all('tier/source_kind/authority_level combination is invalid' in err for err in a['errors'] + b['errors'])
    assert len(old_allowed) == 16 and len(new_allowed) == 17
    assert new_allowed - old_allowed == {('authoritative-reference', 'journal-article', 'scholarly')} and not old_allowed - new_allowed
    negative_results = []
    mutations = {'language': 'english', 'accessed_at': '2026-02-30', 'source_id': 'src-lower',
        'tier': 'AUTHORITATIVE-REFERENCE', 'source_kind': 'book-review', 'authority_level': 'peer-reviewed',
        'title': ' ', 'publisher_or_owner': '', 'locator': '', 'allowed_use': ''}
    for key, value in mutations.items():
        report, _ = validate(candidate, [{**records[0], key: value}])
        assert not report['valid'] and report['errors']
        negative_results.append({'mutation': key, 'errors': report['errors']})
    report, _ = validate(candidate, [records[0], records[0]])
    assert any('duplicate source_id' in err for err in report['errors'])
    negative_results.append({'mutation': 'duplicate-source-ID', 'errors': report['errors']})

    # Selected unchanged methods plus the three exact new methods; no setUpClass
    # full-book preparation. Only our one-unit corpus and private base source.
    tests = module('independent_source_tier_tests', new_tests, 'tests/test_nomenclature.py')
    tests.pipeline = candidate
    tests.ROOT = PRIVATE
    candidate.TERMBASE_DIR = terms
    base_source = PRIVATE / 'base-source.tsv'
    local = dict(zip(candidate.RESEARCH_SOURCE_HEADER, ['SRC-LOCAL-CLEAN', 'project-authority', 'zh', 'local-corpus', 'project-only',
        'Synthetic local text', 'Synthetic fixture', 'SU-000001-P0001', '2026-10-22', 'Synthetic technical test only', 'Never project evidence.']))
    tsv(base_source, candidate.RESEARCH_SOURCE_HEADER, [local])
    candidate.RESEARCH_SOURCES_PATH = base_source
    def tiny_setup(cls):
        cls.corpus = tiny_corpus; cls.critical_sha256 = 'B' * 64
        cls.first_source_unit = 'SU-000001'; cls.context_anchor = 'SU-000001-P0001'
    names = ['test_header_only_templates_are_valid_but_incomplete', 'test_research_source_registry_has_an_exact_schema',
        'test_chinese_scripture_edition_is_an_honest_primary_source_kind', 'test_supported_m2_claim_rejects_an_english_language_source'] + sorted(added_methods)
    stream = io.StringIO()
    with mock.patch.object(tests.NomenclatureTests, 'setUpClass', classmethod(tiny_setup)), \
         mock.patch.object(candidate, 'read_and_validate_baseline', side_effect=AssertionError('full baseline preparation forbidden in this narrow check')), \
         mock.patch.object(candidate, 'require_m2_external_acceptance_for_m3', side_effect=AssertionError('real M2 guard forbidden in this narrow check')):
        selected = unittest.TextTestRunner(stream=stream, verbosity=2).run(unittest.TestSuite(tests.NomenclatureTests(name) for name in names))
    (OUT / 'selected-tests.log').write_text(stream.getvalue(), encoding='utf-8')
    assert selected.wasSuccessful(), stream.getvalue()
    assert protected_start == {rel: sha((ROOT / rel).read_bytes()) for rel in protected}
    assert m5_files == {rel: sha((ROOT / rel).read_bytes()) for rel in m5_files}
    assert m5_rows == status_rows()
    result = {'canonical_task_id': '/root/m3_install_compatibility_independent_sol',
        'candidate_pipeline_sha256': sha(new), 'candidate_tests_sha256': sha(new_tests),
        'author_output_locks_verified': len(output_locks['files']), 'author_input_locks_verified': len(author_inputs['files']),
        'only_six_raw_lines_added': True, 'only_validate_nomenclature_AST_changed': True, 'original_test_methods_unchanged': True,
        'patch_checks': patch_results, 'actual_cases_provenance': provenance, 'actual_11_field_parsed_rows': parsed[0],
        'actual_old_errors': old_report['errors'], 'actual_candidate_errors': new_report['errors'],
        'matrix': {'combinations': 320, 'actual_full_small_validator_calls': 640, 'old_allowed': sorted(old_allowed), 'candidate_allowed': sorted(new_allowed),
            'added': sorted(new_allowed - old_allowed), 'removed': sorted(old_allowed - new_allowed)},
        'additional_negative_cases': negative_results,
        'selected_fixture_tests': {'tests_run': selected.testsRun, 'failures': len(selected.failures), 'errors': len(selected.errors), 'names': names},
        'tiny_fixture_scope': 'one synthetic source unit, one paragraph; no full-book test setUpClass, no current M2 guard/reuse proof',
        'protected_formal_and_support_files_before_after_equal': protected_start,
        'existing_M5_files_before_after_equal': m5_files, 'existing_M5_status_rows_before_after_equal': m5_rows,
        'M3_M4_stale_state_not_repaired_or_accepted': True, 'no_formal_writes_or_M2_transaction': True,
        'elapsed_seconds': round(time.monotonic() - started, 3)}
    emit('results.json', result)
    emit('input-locks.json', {'canonical_task_id': '/root/m3_install_compatibility_independent_sol', 'files': [INPUTS[key] for key in sorted(INPUTS)]})
    print(json.dumps({'matrix_cases': 320, 'accepted_before_after': [len(old_allowed), len(new_allowed)], 'added': sorted(new_allowed - old_allowed),
        'actual_source_cases': 3, 'additional_negative_cases': len(negative_results), 'selected_tests': selected.testsRun,
        'formal_inputs_unchanged': True, 'elapsed_seconds': result['elapsed_seconds']}))


if __name__ == '__main__': main()
