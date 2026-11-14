#!/usr/bin/env python3
"""Focused candidate-only checks; never import or run the installer body."""

import argparse
import ast
import copy
import hashlib
import json
from pathlib import Path
import re
from types import SimpleNamespace
import unittest


BASE = Path(__file__).resolve().parent
ROOT_TOOL = Path('[historical staging path omitted]')
EXPECTED_ROOT_SHA = '58557DEFE4BCE4C53C6E56CFE54AE122FE1D6322A15FAA2078A46712231C1D2F'
NAME = '_qingshui_regression_preflight'
GUARDS = (
    '_storage_pouch_regression_preflight',
    '_thunder_immortal_hall_regression_preflight',
    '_thunder_immortal_realm_regression_preflight',
    '_tianyun_school_regression_preflight',
    '_tianyunzi_regression_preflight',
)


def dump(node):
    return ast.dump(node, include_attributes=False)


def load_guard():
    tree = ast.parse((BASE / 'install_frozen_m5_batch.py').read_bytes())
    functions = [node for node in tree.body
                 if isinstance(node, ast.FunctionDef) and node.name == NAME]
    assert len(functions) == 1
    namespace = {'re': re}
    exec(compile(ast.Module(body=functions, type_ignores=[]), str(BASE / 'install_frozen_m5_batch.py'), 'exec'), namespace)
    return namespace[NAME]


def segment(ids, en, **extra):
    return {'source_paragraph_ids': ids, 'en': en, **extra}


def document(*segments, **extra):
    return {'source_unit_id': 'SU-TEST', 'segments': list(segments), **extra}


def paragraphs(**texts):
    return [SimpleNamespace(paragraph_id=pid, zh_critical=text)
            for pid, text in texts.items()]


class BoundaryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.guard = staticmethod(load_guard())

    def check(self, doc, source, rejects=False):
        before_doc, before_source = copy.deepcopy((doc, source))
        if rejects:
            with self.assertRaises(ValueError) as caught:
                self.guard(doc, source)
            message = str(caught.exception)
            self.assertIn('return to the original producer', message)
            self.assertIn('No automatic replacement.', message)
        else:
            self.assertIsNone(self.guard(doc, source))
        self.assertEqual(doc, before_doc)
        self.assertEqual(source, before_source)

    def test_01_reject_exact_and_same_segment_multi_paragraph_mapping(self):
        self.check(document(segment(['p1'], 'Qing Shui spoke.')),
                   paragraphs(p1='清水说。'), True)
        self.check(document(segment(['p0', 'p1'], 'Qing Shui spoke.')),
                   paragraphs(p0='王林静听。', p1='清水说。'), True)

    def test_02_reject_case_and_whitespace_variants(self):
        for en in ('qing shui', 'QING SHUI', 'Qing\tShui', 'Qing\nShui'):
            with self.subTest(en=en):
                self.check(document(segment(['p1'], en)), paragraphs(p1='清水'), True)

    def test_03_reject_punctuation_and_possessives(self):
        for en in ("Qing Shui's Mountain Collapse", 'Qing Shui’s voice', '(Qing Shui)!'):
            with self.subTest(en=en):
                self.check(document(segment(['p1'], en)), paragraphs(p1='清水'), True)

    def test_04_pass_accepted_joined_root(self):
        self.check(document(segment(['p1'], "Qingshui spoke. Qingshui's art.")),
                   paragraphs(p1='清水说。清水之术。'))

    def test_05_pass_ordinary_clear_water(self):
        self.check(document(segment(['p1'], 'He drank clear water.')),
                   paragraphs(p1='他喝了一口清水。'))

    def test_06_pass_without_mapped_source_root(self):
        self.check(document(segment(['p1'], 'Qing Shui spoke.')),
                   paragraphs(p1='王林说。'))
        self.check(document(segment([], 'Qing Shui spoke.')), [])
        self.check(document(segment(['p1'], 'Qing Shui spoke.')),
                   paragraphs(p1='王林说。', unused='清水说。'))

    def test_07_pass_cross_segment_and_split_english_tokens(self):
        self.check(document(segment(['p1'], 'Qingshui spoke.'),
                            segment(['p2'], 'Qing Shui spoke.')),
                   paragraphs(p1='清水说。', p2='王林说。'))
        self.check(document(segment(['p1'], 'Qing'), segment(['p2'], 'Shui')),
                   paragraphs(p1='清水', p2='清水'))

    def test_08_ignore_notes_titles_and_other_fields(self):
        self.check(document(segment(['p1'], 'Qingshui spoke.', notes='Qing Shui',
                                    title='Qing Shui', zh='清水 Qing Shui'),
                            notes='Qing Shui', title_en='Qing Shui',
                            arbitrary={'en': 'Qing Shui'}), paragraphs(p1='清水说。'))

    def test_09_pass_substrings_joined_forms_and_non_pair_tokens(self):
        for en in ('XQing Shui', 'Qing Shuitan', 'Qing Shuis', 'Qing_Shui',
                   'QingShui', 'Qing-Shui', 'Qing met Shui', 'Shui Qing'):
            with self.subTest(en=en):
                self.check(document(segment(['p1'], en)), paragraphs(p1='清水'))

    def test_10_pass_other_names_and_water_words(self):
        self.check(document(segment(['p1'], 'Qinglin, Shui, Yan Leizi; ordinary water.')),
                   paragraphs(p1='清水青霖炎雷子，普通的水。'))


def structural_checks():
    original = ROOT_TOOL.read_bytes()
    assert len(original) == 8037
    assert hashlib.sha256(original).hexdigest().upper() == EXPECTED_ROOT_SHA
    original_tree = ast.parse(original)
    candidate_bytes = (BASE / 'install_frozen_m5_batch.py').read_bytes()
    candidate_tree = ast.parse(candidate_bytes)
    for name in (*GUARDS, 'verify'):
        old = next(node for node in original_tree.body
                   if isinstance(node, ast.FunctionDef) and node.name == name)
        new = next(node for node in candidate_tree.body
                   if isinstance(node, ast.FunctionDef) and node.name == name)
        assert dump(old) == dump(new), name

    calls = [node for node in ast.walk(candidate_tree)
             if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
             and node.func.id == NAME]
    assert len(calls) == 2
    branches = [node for node in candidate_tree.body if isinstance(node, ast.For)
                and any(isinstance(item, ast.Expr) and isinstance(item.value, ast.Call)
                        and isinstance(item.value.func, ast.Name)
                        and item.value.func.id == NAME for item in node.body)]
    assert len(branches) == 2
    assert {dump(branch.target) for branch in branches} == {
        dump(ast.Name(id='target', ctx=ast.Store())),
        dump(ast.Name(id='rec', ctx=ast.Store())),
    }
    for branch in branches:
        positions = [i for i, node in enumerate(branch.body)
                     if isinstance(node, ast.Expr) and isinstance(node.value, ast.Call)
                     and isinstance(node.value.func, ast.Name) and node.value.func.id == NAME]
        assert len(positions) == 1
        previous = branch.body[positions[0] - 1]
        assert isinstance(previous, ast.Expr)
        assert previous.value.func.id == '_tianyunzi_regression_preflight'

    class RemoveAddition(ast.NodeTransformer):
        def visit_FunctionDef(self, node):
            return None if node.name == NAME else self.generic_visit(node)

        def visit_Expr(self, node):
            if isinstance(node.value, ast.Call) and isinstance(node.value.func, ast.Name) and node.value.func.id == NAME:
                return None
            return self.generic_visit(node)

    assert dump(RemoveAddition().visit(copy.deepcopy(candidate_tree))) == dump(original_tree)
    old_atomic = [node for node in ast.walk(original_tree)
                  if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                  and node.func.attr == '_atomic_replace_file_set']
    new_atomic = [node for node in ast.walk(candidate_tree)
                  if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                  and node.func.attr == '_atomic_replace_file_set']
    assert len(old_atomic) == len(new_atomic) == 1
    assert dump(old_atomic[0]) == dump(new_atomic[0])
    compile(candidate_tree, str(BASE / 'install_frozen_m5_batch.py'), 'exec')
    print('AST PASS: five existing guards, verify(), atomic call unchanged; removing one added function and two calls yields the original AST.', flush=True)
    print(f'Candidate: {len(candidate_bytes)} bytes SHA256 {hashlib.sha256(candidate_bytes).hexdigest().upper()}', flush=True)


def read_exact_unit(root, filename, key, wanted):
    """Read only matching target records; stop once the contiguous unit ends."""
    result = []
    with (root / 'data/source/history' / filename).open() as handle:
        for line in handle:
            if wanted in line:
                record = json.loads(line)
                if record.get(key) == wanted:
                    result.append(record)
                    if key == 'source_unit_id' and filename.startswith('source-units-'):
                        break
            elif result:
                break
    assert result
    return result


def actual_su1092_checks(root, payload_dir):
    source = read_exact_unit(root, 'paragraphs-BFB1F7BD9B4C.jsonl', 'source_unit_id', 'SU-001092')
    manifest, = read_exact_unit(root, 'source-units-8E0A7047DCB2.jsonl', 'source_unit_id', 'SU-001092')
    assert len(source) == manifest['paragraph_count'] == 47
    p44 = next(record for record in source if record['paragraph_id'] == 'SU-001092-P0044')
    assert p44['critical_sha256'] == '46CAA98A8EB0E9741EFB304C8B70A3B37A504ECD787E00F8E9101AE432CBE4CF'
    assert hashlib.sha256(p44['zh_critical'].encode()).hexdigest().upper() == p44['critical_sha256']
    guard = load_guard()
    root_pattern = re.compile(r'\bQing\s+Shui\b', re.IGNORECASE)
    old_bytes = (payload_dir / 'SU-001092.json').read_bytes()
    r2_bytes = (payload_dir / 'SU-001092-r2.json').read_bytes()
    assert len(old_bytes) == 17509
    assert hashlib.sha256(old_bytes).hexdigest().upper() == 'DFC372095ECB0084882F617CA68E77D5F46E173397BBC1033210ACD105739FAD'
    assert len(r2_bytes) == 17507
    assert hashlib.sha256(r2_bytes).hexdigest().upper() == '7666C7674C78FD86888FEE2953DC355E864A03D9C199A5C82BB78584B280E352'
    assert old_bytes.count(b'Qing Shui') == 2
    assert old_bytes.replace(b'Qing Shui', b'Qingshui') == r2_bytes
    old, r2 = json.loads(old_bytes), json.loads(r2_bytes)
    assert old['source_critical_sha256'] == r2['source_critical_sha256'] == manifest['critical_sha256']
    assert [pid for seg in old['segments'] for pid in seg['source_paragraph_ids']] == [row['paragraph_id'] for row in source]
    assert [pid for seg in r2['segments'] for pid in seg['source_paragraph_ids']] == [row['paragraph_id'] for row in source]
    source_objects = [SimpleNamespace(**row) for row in source]
    by_id = {row['paragraph_id']: row for row in source}
    hits = [(n, seg['source_paragraph_ids'], len(root_pattern.findall(seg['en'])))
            for n, seg in enumerate(old['segments'], 1)
            if root_pattern.search(seg['en'])
            and any('清水' in by_id[pid]['zh_critical'] for pid in seg['source_paragraph_ids'])]
    assert hits == [(44, ['SU-001092-P0044'], 2)], hits
    old_before = copy.deepcopy(old)
    try:
        guard(old, source_objects)
    except ValueError as exc:
        assert 'segment 44 (SU-001092-P0044)' in str(exc)
        print('Real original REJECT:', str(exc), flush=True)
    else:
        raise AssertionError('the actual old candidate was not rejected')
    assert old == old_before
    assert guard(r2, source_objects) is None
    print('Real source P0044:', p44['zh_critical'], flush=True)
    print('Real source P0044 SHA256:', p44['critical_sha256'], flush=True)
    print('Real evidence PASS: 47/47 source mapping; old P0044 exactly two rejected spaced-name hits; r2 accepted; only two original byte spans changed by the producer.', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--payload-dir', type=Path, required=True)
    args = parser.parse_args()
    structural_checks()
    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(BoundaryTests))
    if not result.wasSuccessful():
        raise SystemExit(1)
    actual_su1092_checks(args.root, args.payload_dir)
    assert hashlib.sha256(ROOT_TOOL.read_bytes()).hexdigest().upper() == EXPECTED_ROOT_SHA
    print('Formal root tool remains unchanged. Installer top-level body was never executed.', flush=True)
