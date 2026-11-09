"""Independent bounded tests. Synthetic fixtures have NO literary authority.

No prepare, actual successor fabrication, formal install, QA, Git writes or
project writes are performed. Only this external review directory is writable.
"""
import contextlib
import copy
import hashlib
import importlib.util
import io
import json
import pathlib
import sys
import tempfile
import types
import unittest
from unittest import mock

HERE = pathlib.Path(__file__).resolve().parent
HOME = HERE.parent
SPEC = importlib.util.spec_from_file_location('reviewed_v04_helper', HOME / 'receive_v04_presentation_20261110.py')
h = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(h)
FORMAL_REPO = h.REPO
SELECTED = FORMAL_REPO / 'data/editorial/m6/technical-20261106/v04-presentation-20261110/candidate-v2'


class Fixture:
    """Mock downstream identity readers, preserving all helper preflight logic."""
    def __init__(self, base):
        self.repo = base / 'synthetic-repo'
        self.folder = base / 'prepared-test-fixture-not-authority'
        self.folder.mkdir()
        self.before = {p: (FORMAL_REPO / p).read_bytes() for p in h.v.SCOPE}
        self.payloads = {p: (SELECTED / 'payloads' / p).read_bytes() for p in h.v.SCOPE if (SELECTED / 'payloads' / p).exists()}
        for p, raw in self.before.items():
            dst = self.repo / p
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(raw)
        self.continuation = ('本轮本地累计307单元、17398源段已完成独立终裁并写入当前稿，按全书120697源段计落稿覆盖14.41%；实际391处en改动、1处完整notes新增。\n').encode()
        dst = self.repo / h.CONTINUATION
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(self.continuation)
        self.commit = '1' * 40
        self.a_path = 'data/editorial/m6/synthetic-not-authority/output-locks.json'
        candidate_path = 'data/editorial/m6/synthetic-not-authority/candidate.json'
        self.docs = {**self.before, h.CONTINUATION: self.continuation,
                     self.a_path: h.b.canonical({'candidate_plan': {'path': candidate_path, 'bytes': 2, 'sha256': h.b.sha(b'{}')}}),
                     candidate_path: b'{}'}
        def evidence(p):
            raw = self.docs[p]
            return {'path': p, 'bytes': len(raw), 'sha256': h.b.sha(raw), 'git_blob': h.v.identity(raw)['git_blob'], 'commit': self.commit}
        self.evidence = evidence
        self.plan = copy.deepcopy(h.b.strict_json((SELECTED / 'candidate-plan.json').read_bytes()))
        self.plan.update(format='exact-v04-presentation-successor-plan/v1', base_commit=self.commit,
                         adjudication=evidence(self.a_path), direct_inputs=[], role_ids=['synthetic-only-P', 'synthetic-only-C', 'synthetic-only-A'])
        self.code = {'synthetic_only': True}
        self.qa = {'valid': True, 'new_approval': False, 'validation_only': True, 'entry_authorized': False,
                   'production_authorized': False, 'errors': [], 'warnings': [], 'calls': 1,
                   'translation_files': 8, 'candidate_source_anchors_checked': 15,
                   'source_selected_bytes': 1, 'source_index_bytes': 1, 'status_counts': {'draft': 8},
                   'scope_units': [pathlib.PurePosixPath(p).stem for p in h.v.SCOPE], 'files': []}
        for p in h.v.SCOPE:
            n = len(h.b.strict_json(self.before[p])['segments'])
            self.qa['files'].append({'source_unit_id': pathlib.PurePosixPath(p).stem, 'segments': n, 'status': 'draft', 'complete_source_coverage': True,
                                     'empty_english_segments': 0, 'nonempty_english_segments': n, 'title_translated': True,
                                     'source_paragraphs_covered': n, 'source_paragraphs_total': n})
        self.totals = {'format': 'v04-reception-totals/v1', 'base_commit': self.commit,
                       'units': 307, 'paragraphs': 17398, 'en_changes': 391, 'notes_additions': 1,
                       'scope_previously_counted': False, 'continuation_evidence': evidence(h.CONTINUATION)}
        self.args = types.SimpleNamespace(formal_outlet=h.OUTLET, expected_head=self.commit,
                                          output=str(base / 'nonexistent-operation-output'), prepared=str(self.folder),
                                          totals=str(base / 'totals.json'), final_a_lock=self.a_path, mode='check')
        for p, raw in self.payloads.items():
            dst = self.folder / 'payloads' / p
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(raw)
        self.write_pins()

    def write_pins(self):
        self.prepared = {'base_commit': self.commit, 'plan_sha256': [h.b.sha(h.b.canonical(self.plan))],
                         'qa_sha256': h.b.sha(h.b.canonical(self.qa)), 'published': False, 'literary_approval_added': False,
                         'formal_writer_required': True, 'source_index_sha256': h.INDEX_SHA,
                         'pipeline_code': self.code, 'tree': '2' * 40, 'changed_paths': list(self.payloads)}
        for name, obj, attr in [('PREPARED.json', self.prepared, 'prepared_sha256'), ('QA.json', self.qa, 'qa_sha256'), ('plan-1.json', self.plan, 'plan_sha256')]:
            raw = h.b.canonical(obj)
            (self.folder / name).write_bytes(raw)
            setattr(self.args, attr, h.b.sha(raw))
        raw = h.b.canonical(self.totals)
        pathlib.Path(self.args.totals).write_bytes(raw)
        self.args.totals_sha256 = h.b.sha(raw)

    def git(self, *args):
        if args == ('rev-parse', 'HEAD'): return self.commit
        if args[:2] == ('diff', '--name-only') or args[:3] == ('diff', '--cached', '--name-only'): return ''
        if args == ('cat-file', '-t', self.prepared['tree']): return 'tree'
        if args[0] == 'diff-tree': return '\n'.join(self.payloads)
        if args[0] == 'rev-parse':
            selected = args[1].split(':', 1)[1]
            return h.v.identity(self.payloads[selected])['git_blob'] if args[1].startswith(self.prepared['tree'] + ':') else '3' * 40
        raise AssertionError(('unexpected Git call', args))

    def snapshot(self, *unused):
        def verify(row):
            p = row['path']
            h.b.need(row['bytes'] == len(self.docs[p]) and row['sha256'] == h.b.sha(self.docs[p]), 'synthetic exact evidence')
        return types.SimpleNamespace(commit=self.commit, repo=self.repo, read_bytes=0,
                                     read=lambda p: self.docs[p], doc=lambda p: h.b.strict_json(self.docs[p]),
                                     ref=lambda p: self.evidence(p)['git_blob'], verify=verify, unchanged_head=lambda: None)

    def run(self):
        # No fixture writes are permitted during the checked helper execution.
        with contextlib.ExitStack() as stack:
            stack.enter_context(mock.patch.object(h, 'REPO', self.repo))
            stack.enter_context(mock.patch.object(h, 'git', side_effect=self.git))
            stack.enter_context(mock.patch.object(h.b, 'Snapshot', side_effect=self.snapshot))
            stack.enter_context(mock.patch.object(h, 'verify_pipeline', return_value=self.code))
            stack.enter_context(mock.patch.object(h.v, 'bind_successor', return_value=(getattr(self, 'rebound_plan', self.plan), self.payloads)))
            for method in ('mkdir', 'write_bytes', 'write_text', 'touch', 'unlink', 'rename', 'replace'):
                stack.enter_context(mock.patch.object(pathlib.Path, method, side_effect=AssertionError('check attempted filesystem write: ' + method)))
            return h.preflight(self.args)


class IndependentReview(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=HERE, prefix='independent-fixture-')
        self.addCleanup(self.temp.cleanup)
        self.fixture = Fixture(pathlib.Path(self.temp.name))

    def test_full_synthetic_preflight_has_no_write_calls(self):
        state = self.fixture.run()
        self.assertEqual(state['proof']['en_changes'], 13)
        self.assertEqual(state['totals_after'], {'units': 315, 'paragraphs': 18101, 'en_changes': 404, 'notes_additions': 1})
        self.assertFalse(pathlib.Path(self.fixture.args.output).exists())

    def test_fixed_boolean_zero_QA_count_is_rejected(self):
        self.fixture.qa['files'][0]['empty_english_segments'] = False
        self.fixture.write_pins()
        with self.assertRaises(h.b.Rejected): self.fixture.run()

    def test_fixed_inconsistent_nonempty_QA_count_is_rejected(self):
        self.fixture.qa['files'][0]['nonempty_english_segments'] = False
        self.fixture.write_pins()
        with self.assertRaises(h.b.Rejected): self.fixture.run()

    def test_original_v1_reproduces_boolean_gap_without_writes(self):
        spec = importlib.util.spec_from_file_location('original_v1_for_regression_only', HOME / 'receive_v04_presentation_20261110.helper-v1-c6de9f1e.py')
        old = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(old)
        self.fixture.qa['files'][0]['empty_english_segments'] = False
        self.fixture.qa['files'][0]['nonempty_english_segments'] = False
        self.fixture.write_pins()
        with mock.patch.object(sys.modules[__name__], 'h', old):
            self.assertEqual(self.fixture.run()['proof']['scope_paragraphs'], 703)

    def test_QA_bad_valid_scope_coverage_calls_or_empty_count_rejected(self):
        changes = [lambda q: q.update(valid=False), lambda q: q.update(calls=True), lambda q: q.update(calls=0),
                   lambda q: q.update(production_authorized=True), lambda q: q.update(warnings=['x']),
                   lambda q: q['files'][0].update(complete_source_coverage=1), lambda q: q['files'][0].update(empty_english_segments=1),
                   lambda q: q['files'][0].update(segments=True), lambda q: q['files'][0].update(source_paragraphs_covered=True),
                   lambda q: q['files'][0].update(status='approved'), lambda q: q['scope_units'].reverse()]
        original = copy.deepcopy(self.fixture.qa)
        for change in changes:
            self.fixture.qa = copy.deepcopy(original)
            change(self.fixture.qa)
            self.fixture.write_pins()
            with self.subTest(change=change), self.assertRaises(h.b.Rejected): self.fixture.run()

    def test_stale_head_or_WRONG_outlet_rejected(self):
        for key, value in [('expected_head', '0' * 40), ('expected_head', 'A' * 40), ('formal_outlet', '/root/not-authorized')]:
            old = getattr(self.fixture.args, key)
            setattr(self.fixture.args, key, value)
            with self.subTest(key=key, value=value), self.assertRaises(h.b.Rejected): self.fixture.run()
            setattr(self.fixture.args, key, old)

    def test_each_external_pin_and_mutated_payload_rejected(self):
        for key in ('prepared_sha256', 'qa_sha256', 'plan_sha256', 'totals_sha256'):
            old = getattr(self.fixture.args, key)
            setattr(self.fixture.args, key, '0' * 64)
            with self.subTest(pin=key), self.assertRaises(h.b.Rejected): self.fixture.run()
            setattr(self.fixture.args, key, old)
        p = next(iter(self.fixture.payloads))
        target = self.fixture.folder / 'payloads' / p
        target.write_bytes(target.read_bytes() + b' ')
        with self.assertRaises(h.b.Rejected): self.fixture.run()

    def test_dirty_tracked_or_staged_prestate_rejected(self):
        original = self.fixture.git
        for dirty in (('diff', '--name-only'), ('diff', '--cached', '--name-only')):
            with self.subTest(dirty=dirty), mock.patch.object(self.fixture, 'git', side_effect=lambda *args: 'unrelated.txt' if args == dirty else original(*args)):
                with self.assertRaises(h.b.Rejected): self.fixture.run()

    def test_existing_output_or_prior_reception_address_rejected(self):
        paths = [pathlib.Path(self.fixture.args.output), self.fixture.repo / h.INSTALLATION, self.fixture.repo / h.TECH]
        for path in paths:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b'unrelated existing scratch dummy')
            with self.subTest(path=path), self.assertRaises(h.b.Rejected): self.fixture.run()
            self.assertEqual(path.read_bytes(), b'unrelated existing scratch dummy')
            path.unlink()

    def test_tree_extra_path_wrong_payload_blob_or_changed_path_rejected(self):
        original = self.fixture.git
        for kind in ('extra-path', 'wrong-blob'):
            def changed_git(*args):
                result = original(*args)
                if kind == 'extra-path' and args[0] == 'diff-tree': return result + '\nunrelated.txt'
                if kind == 'wrong-blob' and args[0] == 'rev-parse' and args[1].startswith(self.fixture.prepared['tree'] + ':'): return '0' * 40
                return result
            with self.subTest(kind=kind), mock.patch.object(self.fixture, 'git', side_effect=changed_git):
                with self.assertRaises(h.b.Rejected): self.fixture.run()
        self.fixture.prepared['changed_paths'] = []
        raw = h.b.canonical(self.fixture.prepared)
        (self.fixture.folder / 'PREPARED.json').write_bytes(raw)
        self.fixture.args.prepared_sha256 = h.b.sha(raw)
        with self.assertRaises(h.b.Rejected): self.fixture.run()

    def test_selected_successor_path_and_full_rebound_plan_are_required(self):
        self.fixture.args.final_a_lock = '../outside.json'
        with self.assertRaises(h.b.Rejected): self.fixture.run()
        self.fixture.args.final_a_lock = self.fixture.a_path
        altered_plan = copy.deepcopy(self.fixture.plan)
        altered_plan['role_ids'] = ['unrelated-rebound']
        # Exercise full rebound equality independently of the external plan pin.
        self.fixture.rebound_plan = altered_plan
        with self.assertRaises(h.b.Rejected): self.fixture.run()

    def test_changed_scoped_worktree_bytes_and_symlink_rejected(self):
        path = self.fixture.repo / h.v.SCOPE[0]
        raw = path.read_bytes()
        path.write_bytes(raw + b' ')
        with self.assertRaises(h.b.Rejected): self.fixture.run()
        path.write_bytes(raw)
        sibling = path.with_name('nonformal-symlink-target.txt')
        sibling.write_bytes(raw)
        path.unlink()
        path.symlink_to(sibling.name)
        with self.assertRaises(h.b.Rejected): self.fixture.run()

    def test_totals_strict_integer_all_counts_and_repeated_summary(self):
        for key in ('units', 'paragraphs', 'en_changes', 'notes_additions'):
            for value in (False, True, -1, 1.0, '1'):
                totals = copy.deepcopy(self.fixture.totals)
                totals[key] = value
                with self.subTest(key=key, value=value), self.assertRaises(h.b.Rejected):
                    h.checked_totals(self.fixture.snapshot(), totals, self.fixture.continuation)
        self.fixture.docs[h.CONTINUATION] = self.fixture.continuation * 2
        totals = copy.deepcopy(self.fixture.totals)
        totals['continuation_evidence'] = self.fixture.evidence(h.CONTINUATION)
        with self.assertRaises(h.b.Rejected): h.checked_totals(self.fixture.snapshot(), totals, self.fixture.docs[h.CONTINUATION])

    def test_duplicate_json_keys_and_nonfinite_rejected(self):
        for raw in (b'{"calls":1,"calls":0}', b'{"n":NaN}', b'{"n":Infinity}'):
            with self.subTest(raw=raw), self.assertRaises(h.b.Rejected): h.b.strict_json(raw)

    def test_tampered_old_state_notes_status_extra_fields_rejected(self):
        before = {p: h.b.strict_json(raw) for p, raw in self.fixture.before.items()}
        after = {p: h.b.strict_json(self.fixture.payloads.get(p, raw)) for p, raw in self.fixture.before.items()}
        p = h.v.UNIT_PATH
        mutators = [lambda d: d['segments'][0].update(notes=None), lambda d: d['segments'][0].update(notes=''),
                    lambda d: d.update(status='approved'), lambda d: d.update(extra='unrelated'),
                    lambda d: d['segments'][0].update(en=d['segments'][0]['en'] + ' changed'),
                    lambda d: d['segments'][0]['source_paragraph_ids'].append('changed')]
        for change in mutators:
            altered = copy.deepcopy(after)
            change(altered[p])
            with self.subTest(change=change), self.assertRaises(h.b.Rejected): h.census(before, altered, self.fixture.plan['changes'])

    def test_existing_atomic_writer_rolls_back_only_synthetic_files(self):
        # Deliberately test only throwaway scratch bytes, not helper.install.
        sys.path.insert(0, str(FORMAL_REPO))
        from scripts import novel_pipeline as pipeline
        root = pathlib.Path(self.temp.name) / 'writer-dummy-not-formal'
        root.mkdir()
        old = root / 'old.txt'
        new = root / 'new.txt'
        old.write_bytes(b'original dummy')
        def fail_verify(): raise RuntimeError('injected dummy verification failure')
        with self.assertRaises(RuntimeError):
            pipeline._install_with_evidence_handoff({old: b'replacement dummy', new: b'new dummy'}, verify=fail_verify, handoff=None)
        self.assertEqual(old.read_bytes(), b'original dummy')
        self.assertFalse(new.exists())
        self.assertEqual(sorted(p.name for p in root.iterdir()), ['old.txt'])


if __name__ == '__main__': unittest.main(verbosity=2)
