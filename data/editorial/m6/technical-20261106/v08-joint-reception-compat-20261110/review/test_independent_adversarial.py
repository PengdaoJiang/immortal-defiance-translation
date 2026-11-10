"""Independent pure-memory technical probes; invented roles only, no real QA/install."""
import argparse
import ast
import copy
import importlib.util
import pathlib
import sys
import tempfile
import unittest
from unittest import mock

p = argparse.ArgumentParser()
p.add_argument('--repository', required=True)
p.add_argument('--proposal', required=True)
p.add_argument('--baseline', required=True)
a = p.parse_args()
repo, proposal, baseline = map(pathlib.Path, (a.repository, a.proposal, a.baseline))
prefix = sys._xoptions.get('pycache_prefix')
assert sys.flags.dont_write_bytecode and '-B' in sys.orig_argv and prefix
assert pathlib.Path(prefix).is_absolute() and not pathlib.Path(prefix).exists() and not pathlib.Path(prefix).is_symlink()
receiver = proposal / 'receive_title_aware_rolling_slices_20261110.py'
sys.argv = [sys.argv[0], '--repository', str(repo), '--receiver', str(receiver)]
spec = importlib.util.spec_from_file_location('v08_author_pure_support', proposal / 'proposal/scripts/optimized_translation/test_note_reception.py')
n = importlib.util.module_from_spec(spec)
spec.loader.exec_module(n)
sys.argv = [sys.argv[0]]
b, r = n.b, n.r
NP, EP, TP = n.NOTE_PATH, n.EN_PATH, n.TITLE_PATH

def unpack(f):
    return f.reception()

def rewrite_delta(f, operation):
    path = 'fixture/old/P/changes.json'
    delta = f.doc(path)
    operation(delta)
    delta['change_count'] = len(delta['changes'])
    f.put(path, delta)
    f.seal_title()

class IndependentAdversarial(unittest.TestCase):
    def setUp(self):
        # A mistaken switch to Fixture.prepare or an installer fails before writes.
        self.stack = __import__('contextlib').ExitStack()
        self.addCleanup(self.stack.close)
        for name in ('TemporaryDirectory', 'NamedTemporaryFile', 'mkdtemp', 'mkstemp'):
            self.stack.enter_context(mock.patch.object(tempfile, name, side_effect=AssertionError('no temporary files permitted')))
        for name in ('write_bytes', 'write_text', 'mkdir', 'unlink', 'rename', 'replace'):
            self.stack.enter_context(mock.patch.object(pathlib.Path, name, side_effect=AssertionError('no filesystem writes permitted')))

    def test_same_unit_en_note_and_title_share_one_complete_payload(self):
        f = n.SyntheticV08()
        segment = f.doc(NP)['segments'][0]
        def move(delta):
            delta['changes'][0].update(path=NP, pointer='/segments/0/en', target_segment_id=segment['target_segment_id'], source_paragraph_ids=segment['source_paragraph_ids'], before=segment['en'], after=segment['en'] + ' revised.')
        rewrite_delta(f, move)
        title = f.doc(f.title_path)
        ch = title['changes'][0]
        unit = next(row for row in f.source['units'] if row['source_unit_id'] == 'SU-000914')
        base = f.evidence(NP)
        old_title = f.doc(NP)['chapter_title_en']
        ch.update(path=NP, source_unit_id='SU-000914', source_heading_anchor='SU-000914#heading', source_line=unit['source_line_start'], source_title_zh=unit['title_zh'], heading_critical=unit['heading_critical'], source_anchor_sha256=unit['source_anchor_sha256'], source_unit_critical_sha256=unit['critical_sha256'], base_file_bytes=base['bytes'], base_file_sha256=base['sha256'], base_git_blob=base['git_blob'], before=old_title, before_utf8_sha256=b.sha(old_title.encode()))
        f.put(f.title_path, title); f.seal_title()
        before, after, plan, contract = unpack(f)
        contract['changed_unit_files'] = 2
        proof = r['census'](before, after, plan['changes'], contract)
        self.assertEqual(set(plan['target_outputs']), {EP, NP})
        self.assertEqual([proof[k] for k in ('en_changes', 'notes_additions', 'title_changes')], [13, 1, 1])
        self.assertEqual(after[NP]['segments'][0]['en'], segment['en'] + ' revised.')
        self.assertEqual(after[NP]['segments'][53]['en'], before[NP]['segments'][53]['en'])
        self.assertEqual(after[NP]['segments'][53]['notes'], n.NOTE)
        self.assertEqual(after[NP]['chapter_title_en'], ch['after'])
        self.assertFalse(f.git_calls)

    def test_omitted_note_cannot_split_all_body_selection(self):
        f = n.SyntheticV08()
        f.components[0]['accepted_change_pointers'].pop()
        f.seal_a()
        with self.assertRaisesRegex(b.Rejected, 'all exact component changes accepted once'):
            n.in_memory_prepare(f)

    def test_omitted_title_cannot_leave_body_and_note_selection(self):
        f = n.SyntheticV08()
        del f.components[0]['title_change_file']
        f.seal_a()
        with self.assertRaisesRegex(b.Rejected, 'explicitly select declared P title'):
            n.in_memory_prepare(f)

    def test_duplicate_note_delta_even_with_resealed_invented_roles_refuses(self):
        f = n.SyntheticV08()
        rewrite_delta(f, lambda d: d['changes'].append(copy.deepcopy(d['changes'][-1])))
        f.components[0]['accepted_change_pointers'].append('/changes/14'); f.seal_a()
        with self.assertRaisesRegex(b.Rejected, 'duplicate or overlapping'):
            n.in_memory_prepare(f)

    def test_present_note_states_cannot_be_relabelled_as_missing_add(self):
        before, after, plan, contract = unpack(n.SyntheticV08())
        for value in (None, '', n.NOTE):
            old = copy.deepcopy(before); old[NP]['segments'][53]['notes'] = value
            with self.subTest(value=value), self.assertRaises(b.Rejected):
                r['census'](old, after, plan['changes'], contract)

    def test_whitespace_note_refuses_even_with_matching_hash(self):
        before, after, plan, contract = unpack(n.SyntheticV08())
        for value in (' ', '\n\t', '\u2003'):
            new, changes = copy.deepcopy((after, plan['changes']))
            new[NP]['segments'][53]['notes'] = value
            next(row for row in changes if row['field_kind'] == 'notes')['after_sha256'] = b.sha(value.encode())
            with self.subTest(value=repr(value)), self.assertRaises(b.Rejected):
                r['census'](before, new, changes, contract)

    def test_noncanonical_or_nearby_note_selectors_refuse(self):
        before, after, plan, contract = unpack(n.SyntheticV08())
        for pointer in ('/segments/053/notes', '/segments/-1/notes', '/segments/53/notes\n', '/segments/54/notes', '/notes'):
            changes = copy.deepcopy(plan['changes'])
            next(row for row in changes if row['field_kind'] == 'notes')['pointer'] = pointer
            with self.subTest(pointer=pointer), self.assertRaises(b.Rejected):
                r['census'](before, after, changes, contract)

    def test_full_unit_inverse_rejects_unrelated_keys_and_reordering(self):
        before, after, plan, contract = unpack(n.SyntheticV08())
        def changes():
            yield 'top-extra', lambda d: d[NP].update(unexpected=True)
            yield 'segment-extra', lambda d: d[NP]['segments'][53].update(unexpected=True)
            yield 'unit-notes-key-removal', lambda d: d[NP].pop('notes')
            yield 'source-id', lambda d: d[NP]['segments'][53].update(source_paragraph_ids=['SU-000914-P0055'])
            yield 'segment-reorder', lambda d: d[NP]['segments'].reverse()
            yield 'null-key-add', lambda d: d[NP]['segments'][52].update(notes=None)
            yield 'empty-key-add', lambda d: d[NP]['segments'][52].update(notes='')
        for name, mutate in changes():
            new = copy.deepcopy(after); mutate(new)
            with self.subTest(name=name), self.assertRaises(b.Rejected):
                r['census'](before, new, plan['changes'], contract)

    def test_current_full_base_drift_cannot_hide_retained_en_change(self):
        f = n.SyntheticV08()
        target = f.doc(NP); target['segments'][53]['en'] += ' drift'
        f.put(NP, target)
        # A freshly names the changed whole unit, but the frozen P edge remains old.
        f.ai['target_bases'] = [f.evidence(row['path']) for row in f.ai['target_bases']]
        f.seal_a()
        with self.assertRaises(b.Rejected): n.in_memory_prepare(f)

    def test_note_target_source_binding_tampering_refuses(self):
        for key, value in (('target_segment_id', 'SU-000914-T0053'), ('source_paragraph_ids', ['SU-000914-P0053'])):
            f = n.SyntheticV08()
            rewrite_delta(f, lambda d: d['changes'][-1].update({key: value}))
            with self.subTest(key=key), self.assertRaisesRegex(b.Rejected, 'exact target and source binding'):
                n.in_memory_prepare(f)

    def test_qa_boolean_counts_and_omitted_separate_anchor_counts_refuse(self):
        before, _, _, contract = unpack(n.SyntheticV08())
        for key, value in (('calls', True), ('candidate_title_anchors_checked', True), ('candidate_paragraph_anchors_checked', None), ('candidate_source_anchors_checked', 16)):
            qa = n.qa_result(before); qa[key] = value
            with self.subTest(key=key), self.assertRaises(b.Rejected):
                r['validate_qa'](qa, contract, before)

    def test_scope_extra_selection_properties_and_reordering_refuse(self):
        f = n.SyntheticV08(); _, _, plan, contract = unpack(f)
        for mutation in ('extra-note-property', 'reversed-units', 'title-bool', 'notes-bool', 'extra-top-property'):
            c = copy.deepcopy(contract)
            if mutation == 'extra-note-property': c['accepted_note_additions'][0]['after_sha256'] = 'f' * 64
            elif mutation == 'reversed-units': c['scope_units'].reverse()
            elif mutation == 'title-bool': c['title_changes'] = True
            elif mutation == 'notes-bool': c['notes_additions'] = True
            else: c['extra_property'] = True
            with self.subTest(mutation=mutation), self.assertRaises(b.Rejected):
                r['check_scope_input'](f, n.SLICE, c, plan['adjudication']['path'])

    def test_preflight_protected_fields_and_atomic_writer_unchanged_ast(self):
        old_tree, new_tree = ast.parse(baseline.read_text()), ast.parse(receiver.read_text())
        functions = lambda t: {node.name: node for node in t.body if isinstance(node, ast.FunctionDef)}
        old, new = functions(old_tree), functions(new_tree)
        modified = {'scope_for', 'check_scope_input', 'census', 'validate_qa', 'install'}
        self.assertEqual(set(old), set(new))
        for name in old.keys() - modified:
            with self.subTest(function=name): self.assertEqual(ast.dump(old[name]), ast.dump(new[name]))
        assignments = lambda t: {node.targets[0].id: ast.dump(node.value) for node in t.body if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name)}
        oa, na = assignments(old_tree), assignments(new_tree)
        for name in oa.keys() - {'SLICES'}:
            with self.subTest(global_name=name): self.assertEqual(oa[name], na[name])
        # No executable install step changed beyond the explanatory proof/record text.
        def executable_tail(node):
            return [ast.dump(step) for step in node.body if not (isinstance(step, ast.Assign) and isinstance(step.targets[0], ast.Name) and step.targets[0].id in {'proof', 'record', 'extra'})]
        self.assertEqual(executable_tail(old['install']), executable_tail(new['install']))

if __name__ == '__main__': unittest.main(verbosity=2)
