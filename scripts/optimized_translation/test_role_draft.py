"""Tiny synthetic-only tests; never import the real reader or open literary files."""
import copy
import importlib.util
import io
import json
from pathlib import Path
import tempfile
import subprocess
import sys
import time
import unittest
from unittest.mock import patch
import hashlib

spec = importlib.util.spec_from_file_location('role_draft', Path(__file__).with_name('check_role_draft.py'))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
P, C, A = '/root/test_p', '/root/test_c', '/root/test_a'
BASE = 'data/editorial/m6/test/'
EXTERNAL = {'path': 'translation/en/units/SU-000001.json', 'bytes': 999, 'sha256': 'a' * 64}
METRICS = []
CLI = {}


def ref(name):
    return {'path': BASE + name, 'bytes': 99, 'sha256': 'b' * 64}


def fixture(role):
    task = {'producer': P, 'counter-reviewer': C, 'adjudicator': A}[role]
    common = {'schema_version': 1, 'role': role, 'task_id': task}
    root = dict(common, status='unfinished synthetic draft', author_confirmation={'actual_author': task})
    root[m.ROLES[role]] = task
    manifest = dict(common)
    own = {'report.md': b'Synthetic judgment placeholder.\n', 'input-locks.json': manifest}
    if role == 'producer':
        manifest['target_bases'] = [EXTERNAL]
        own['changes.json'] = {'schema_version': 1, 'role': role, 'producer_task_id': P, 'changes': [
            {'path': EXTERNAL['path'], 'pointer': '/segments/0/en', 'target_segment_id': 'SU-000001-T0001',
             'source_paragraph_ids': ['SU-000001-P0001'], 'op': 'replace', 'before_present': True,
             'after_present': True, 'before': 'Synthetic before.', 'after': 'Synthetic after.'}]}
    elif role == 'counter-reviewer':
        root['producer_task_id'] = manifest['producer_task_id'] = P
        root['input_freeze_ref'] = manifest['producer_output_lock'] = ref('p/output-locks.json')
        manifest['producer_children'] = [ref('p/input-locks.json'), ref('p/changes.json'), ref('p/report.md')]
    else:
        root['format'] = 'combined-final-adjudication/v1'
        root['author_confirmation'] = {'confirmed_by': A, 'complete_effective_assigned_P_C_chain_read': False, 'actual_final_literary_adjudication': False}
        root['candidate'] = {'components': [{'component_id': 'one', 'producer_task_id': P, 'counter_reviewer_task_id': C,
            'producer_output_lock': ref('p/output-locks.json'), 'counter_output_lock': ref('c/output-locks.json'),
            'change_file': ref('p/changes.json'), 'accepted_change_pointers': ['/changes/0']}],
            'new_mandatory_revisions': 2, 'new_local_holds': 0, 'extra_English_edits': 0,
            'pending_requirements': ['unfinished'], 'unresolved_holds': []}
        manifest.update(format='combined-final-adjudication-inputs/v1', target_bases=[EXTERNAL], source_inputs=[ref('unread-source.jsonl')], interfaces=[],
            direct_P_C_inputs=[{'component_id': 'one', 'producer_inputs': [EXTERNAL], 'counter_inputs': [ref('p/output-locks.json')]}])
        own['selection.json'] = {'role': 'adjudicator', 'task_id': A}
    return task, root, own


class DraftTests(unittest.TestCase):
    def run_case(self, role='producer', mutate=None, expected=None, damage=None, outside=False):
        task, root, own = fixture(role)
        if mutate:
            mutate(root, own)
        with tempfile.TemporaryDirectory(prefix='role-contract-synthetic-') as directory:
            repo = Path(directory)
            parent = BASE + {'producer': 'p', 'counter-reviewer': 'c', 'adjudicator': 'a'}[role] + '/'
            (repo / parent).mkdir(parents=True)
            root['outputs'] = []
            for name, value in own.items():
                raw = value if type(value) is bytes else json.dumps(value).encode()
                relative = parent + name
                (repo / relative).write_bytes(raw)
                root['outputs'].append({'path': relative, 'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()})
            root_name = parent + 'output-locks.json'
            (repo / root_name).write_text(json.dumps(root))
            if damage:
                damage(repo, root_name)
            before = {p: p.read_bytes() for p in (repo / parent).iterdir() if not p.is_symlink()}
            opened = []
            original = Path.open
            def audit(p, mode='r', *args, **kwargs):
                self.assertNotIn('w', mode)
                self.assertNotIn('a', mode)
                self.assertNotIn('+', mode)
                opened.append(str(p.relative_to(repo)))
                return original(p, mode, *args, **kwargs)
            pairs = [] if role == 'producer' else [(P, C)]
            with patch.object(Path, 'open', audit):
                result = m.check(repo, root_name, role, task, pairs)
            self.assertEqual(result['read_files'], len(opened))
            self.assertLessEqual(len(opened), 4)
            self.assertTrue(all(Path(v).parent == Path(parent) for v in opened))
            self.assertEqual(before, {p: p.read_bytes() for p in before})
            self.assertFalse(result['acceptance_checked'])
            self.assertFalse(result['author_statements_verified'])
            if outside:
                self.assertFalse(result['applicable'])
                self.assertEqual(result['issues'], [])
                self.assertIn('bound', result['reason'])
            elif expected:
                self.assertTrue(any(expected in v for v in result['issues']), result)
            else:
                self.assertEqual(result['issues'], [], result)
            METRICS.append({'test': self._testMethodName, 'role': role, 'read_files': result['read_files'], 'read_bytes': result['read_bytes'], 'seconds': result['seconds'], 'issues': bool(result['issues']), 'applicable': result['applicable']})
            return result

    def test_p(self):
        self.assertEqual(self.run_case()['read_files'], 4)

    def test_c_no_upstream_read(self):
        self.assertEqual(self.run_case('counter-reviewer')['read_files'], 3)

    def test_a_unfinished_false_statements_not_acceptance(self):
        self.assertEqual(self.run_case('adjudicator')['read_files'], 4)

    def test_selection_own_id(self):
        self.run_case('adjudicator', mutate=lambda r, o: o['selection.json'].update(task_id=P), expected='task identity disagreement')

    def test_boolean_row_bytes(self):
        def damage(repo, name):
            p = repo / name
            d = json.loads(p.read_bytes())
            d['outputs'][0]['bytes'] = True
            p.write_text(json.dumps(d))
        self.run_case(damage=damage, expected='identity row types')

    def test_self_root_output(self):
        def damage(repo, name):
            p = repo / name
            d = json.loads(p.read_bytes())
            d['outputs'][0]['path'] = name
            p.write_text(json.dumps(d))
        self.assertEqual(self.run_case(damage=damage, expected='immediate own')['read_files'], 1)

    def test_cli_stdout_and_wall_time(self):
        task, root, own = fixture('counter-reviewer')
        with tempfile.TemporaryDirectory(prefix='role-contract-cli-synthetic-') as directory:
            repo = Path(directory)
            parent = BASE + 'c/'
            (repo / parent).mkdir(parents=True)
            root['outputs'] = []
            for name, value in own.items():
                raw = value if type(value) is bytes else json.dumps(value).encode()
                relative = parent + name
                (repo / relative).write_bytes(raw)
                root['outputs'].append({'path': relative, 'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()})
            name = parent + 'output-locks.json'
            (repo / name).write_text(json.dumps(root))
            before = {p: p.read_bytes() for p in (repo / parent).iterdir()}
            started = time.perf_counter()
            process = subprocess.run([sys.executable, '-B', '-X', 'pycache_prefix=' + directory + '/unused-pycache',
                str(Path(m.__file__)), '--repository', directory, '--root', name, '--role', 'counter-reviewer',
                '--task-id', task, '--pair', P, C], capture_output=True, text=True, check=True)
            CLI.update(json.loads(process.stdout), process_wall_seconds=time.perf_counter() - started)
            self.assertEqual(process.stderr, '')
            self.assertEqual(CLI['issues'], [])
            self.assertEqual(CLI['read_files'], 3)
            self.assertEqual(before, {p: p.read_bytes() for p in before})
            self.assertEqual(set(p.name for p in repo.iterdir()), {'data'})

    def test_whole_notes_replace(self):
        def mutate(root, own):
            own['changes.json']['changes'][0].update(pointer='/segments/0/notes', before='Complete synthetic note before.\nSecond line.', after='Complete synthetic note after.\nSecond line.')
        self.run_case(mutate=mutate)

    def test_a_existing_separate_title_shape(self):
        def mutate(root, own):
            root['candidate']['components'][0].update(title_change_file=ref('p/title-change.json'), accepted_title_change_pointers=['/changes/0'])
        self.run_case('adjudicator', mutate=mutate)

    def test_a_bad_title_pointer(self):
        def mutate(root, own):
            root['candidate']['components'][0].update(title_change_file=ref('p/title-change.json'), accepted_title_change_pointers=['/changes/1'])
        self.run_case('adjudicator', mutate=mutate, expected='title row and pointer')

    def test_role_alias(self):
        self.run_case(mutate=lambda r, o: r.update(C_task_id=C), expected='legacy')

    def test_wrong_real_id_equality(self):
        self.run_case(mutate=lambda r, o: r.update(producer_task_id=C), expected='ID disagreement')

    def test_manifest_id(self):
        self.run_case(mutate=lambda r, o: o['input-locks.json'].update(task_id=C), expected='task identity disagreement')

    def test_bool_count(self):
        self.run_case(mutate=lambda r, o: o['changes.json'].update(change_count=True), expected='change_count')

    def test_bad_pointer(self):
        self.run_case(mutate=lambda r, o: o['changes.json']['changes'][0].update(pointer='/segments/00/en'), expected='pointer')

    def test_c_root_manifest_disagree(self):
        self.run_case('counter-reviewer', mutate=lambda r, o: o['input-locks.json'].update(producer_output_lock=ref('other/output-locks.json')), expected='correspondence')

    def test_a_boolean_counter(self):
        self.run_case('adjudicator', mutate=lambda r, o: r['candidate'].update(new_local_holds=False), expected='counter integer')

    def test_a_flat_chain(self):
        self.run_case('adjudicator', mutate=lambda r, o: o['input-locks.json'].update(complete_locked_P_C_chain=[]), expected='legacy')

    def test_a_duplicate_pointers(self):
        self.run_case('adjudicator', mutate=lambda r, o: r['candidate']['components'][0].update(accepted_change_pointers=['/changes/0'] * 2), expected='unique exact')

    def test_own_byte_identity(self):
        self.run_case(damage=lambda p, n: (p / n).with_name('report.md').write_bytes(b'Changed.'), expected='byte identity')

    def test_external_child_rejected_before_open(self):
        def damage(repo, name):
            p = repo / name
            d = json.loads(p.read_bytes())
            d['outputs'][0]['path'] = EXTERNAL['path']
            p.write_text(json.dumps(d))
        self.assertEqual(self.run_case(damage=damage, expected='immediate own')['read_files'], 1)

    def test_duplicate_key(self):
        def damage(repo, name):
            p = repo / name
            p.write_bytes(p.read_bytes()[:-1] + b',"schema_version":1}')
        self.run_case(damage=damage, expected='duplicate JSON key')

    def test_symlink_not_followed(self):
        def damage(repo, name):
            child = (repo / name).with_name('report.md')
            child.unlink()
            child.symlink_to(repo / EXTERNAL['path'])
        self.run_case(damage=damage, expected='symlink')

    def test_file_bound(self):
        def damage(repo, name):
            (repo / name).with_name('report.md').write_bytes(b'x' * (m.LIMIT + 2))
        with patch.object(m, 'LIMIT', 2048):
            self.run_case(damage=damage, expected='1 MiB')

    def test_fourth_child_no_reads(self):
        self.assertEqual(self.run_case(mutate=lambda r, o: o.update(extra=b'extra'), outside=True)['read_files'], 1)

    def test_a_zero_change_shape(self):
        def mutate(root, own):
            root['candidate']['components'][0].update(accepted_change_pointers=[], retained_scope={'target_bases': [EXTERNAL], 'producer_retention_output': ref('p/report.md')})
        self.run_case('adjudicator', mutate=mutate)

    def test_a_two_components(self):
        task, root, own = fixture('adjudicator')
        second = copy.deepcopy(root['candidate']['components'][0])
        second.update(component_id='two', producer_task_id='/root/test_p2', counter_reviewer_task_id='/root/test_c2', producer_output_lock=ref('p2/output-locks.json'), counter_output_lock=ref('c2/output-locks.json'), change_file=ref('p2/changes.json'))
        # Reuse run_case's independent I/O audit while substituting the ordered external dispatch.
        original = m.check
        def two(repo, name, role, current, pairs):
            return original(repo, name, role, current, pairs + [('/root/test_p2', '/root/test_c2')])
        def mutate(r, o):
            r['candidate']['components'].append(second)
            entry = copy.deepcopy(o['input-locks.json']['direct_P_C_inputs'][0])
            entry['component_id'] = 'two'
            o['input-locks.json']['direct_P_C_inputs'].append(entry)
        with patch.object(m, 'check', two):
            self.run_case('adjudicator', mutate=mutate)


if __name__ == '__main__':
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(DraftTests)
    output = io.StringIO()
    runner = unittest.TextTestRunner(stream=output, verbosity=0).run(suite)
    summary = {'tests_run': runner.testsRun, 'failures': len(runner.failures), 'errors': len(runner.errors),
               'max_files_opened_by_checker': max(v['read_files'] for v in METRICS),
               'max_bytes_read_including_oversize_rejection': max(v['read_bytes'] for v in METRICS),
               'max_seconds': max(v['seconds'] for v in METRICS), 'cases': METRICS,
               'cli': CLI, 'scope': 'synthetic only; external declared files deliberately absent; no real reader/QA/native/cold or acceptance'}
    if not runner.wasSuccessful():
        summary['failure_details'] = output.getvalue()
    print(json.dumps(summary, indent=2))
    raise SystemExit(0 if runner.wasSuccessful() else 1)
