"""Pure reception tests using actual frozen P deltas, never a fabricated final A.

No entry prepare/QA, formal installation, Git mutation or native work is run.
Synthetic count/QA dictionaries below are unit-test inputs, not evidence.
"""
import contextlib
import copy
import importlib.util
import io
import pathlib
import re
import tempfile
import types
import unittest
from unittest import mock

HERE = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('receive_next_slice', HERE / 'receive_next_slice_20261110.py')
h = importlib.util.module_from_spec(spec); spec.loader.exec_module(h)


class HelperTests(unittest.TestCase):
    def candidate(self, selected):
        scope = h.scope_for(selected)
        before = {path: h.b.strict_json((h.REPO / path).read_bytes()) for path in scope}
        after = copy.deepcopy(before)
        name = 'v02/read-109-116-continuation-20261110' if selected.startswith('v02') else 'v03/read-173-180-continuation-20261110'
        proposed = h.b.strict_json((h.REPO / 'data/editorial/m6' / name / 'changes.json').read_bytes())['changes']
        changes = []
        # Use the real P's complete before/after strings without creating any A
        # or claiming that these proposed changes have yet been accepted.
        for row in proposed:
            path = row['path']; index = int(re.fullmatch(r'/segments/([0-9]+)/en', row['pointer'])[1])
            before[path]['segments'][index]['en'] = row['before']
            after[path]['segments'][index]['en'] = row['after']
            changes.append({'path': path, 'pointer': row['pointer'], 'field_kind': 'en', 'operation': 'replace', 'before_present': True, 'after_present': True})
        paragraphs = sum(len(row['segments']) for row in before.values())
        present = sum('notes' in segment for row in before.values() for segment in row['segments'])
        contract = {'scope_units': scope, 'scope_paragraphs': paragraphs, 'en_changes': len(changes),
                    'changed_unit_files': len({row['path'] for row in changes}),
                    'preserved_missing_segment_notes': paragraphs - present,
                    'preserved_present_segment_notes': present, 'notes_additions': 0}
        return before, after, changes, contract

    def totals(self, units=315, paragraphs=18101, en=404, marker02=108, marker03=172):
        raw = ('本轮本地累计%d单元、%d源段已完成独立终裁并写入当前稿（TR-V01为approved，其余已装片为draft），按全书120697源段计落稿覆盖%.2f%%；实际%d处en改动、1处完整notes新增。不等于整卷或M6接受。\n当前滚动工作：V02已装至%d，109—116真实P/C已冻结，独立终裁；V03已装至%d，173—180真实新P/C已冻结，独立终裁；V04已装至216，呈现原限制保留。\n' % (units, paragraphs, 100 * paragraphs / 120697, en, marker02, marker03)).encode()
        row = {'path': h.CONTINUATION, 'bytes': len(raw), 'sha256': h.b.sha(raw)}
        snapshot = types.SimpleNamespace(commit='1' * 40, read=lambda path: raw, verify=lambda selected: h.b.need(selected == row, 'exact synthetic continuation evidence'))
        totals = {'format': 'm6-next-slice-reception-totals/v1', 'base_commit': snapshot.commit, 'units': units, 'paragraphs': paragraphs, 'en_changes': en, 'notes_additions': 1, 'continuation_evidence': row}
        return snapshot, totals, raw

    def qa(self, before, contract):
        files = []
        for path, doc in before.items():
            n = len(doc['segments'])
            files.append({'source_unit_id': pathlib.PurePosixPath(path).stem, 'status': 'draft', 'complete_source_coverage': True, 'title_translated': True,
                          'segments': n, 'source_paragraphs_covered': n, 'source_paragraphs_total': n, 'nonempty_english_segments': n, 'empty_english_segments': 0})
        return {'valid': True, 'new_approval': False, 'validation_only': True, 'production_authorized': False, 'entry_authorized': False,
                'errors': [], 'warnings': [], 'calls': 1, 'translation_files': 8, 'candidate_source_anchors_checked': contract['en_changes'],
                'source_selected_bytes': 100, 'source_index_bytes': 100, 'status_counts': {'draft': 8},
                'scope_units': [row['source_unit_id'] for row in files], 'files': files}

    def test_both_complete_actual_P_proposal_censuses_without_A_claim(self):
        for selected, expected in [('v02-109-116', (458, 21, 437, 457, 1)), ('v03-173-180', (559, 17, 542, 557, 2))]:
            before, after, changes, contract = self.candidate(selected)
            result = h.census(before, after, changes, contract)
            self.assertEqual(tuple(result[key] for key in ('scope_paragraphs', 'en_changes', 'unchanged_en_paragraphs', 'preserved_missing_segment_notes', 'preserved_present_segment_notes')), expected)

    def test_notes_title_source_status_presentation_extra_en_or_segment_changes_reject(self):
        before, after, changes, contract = self.candidate('v02-109-116')
        path = contract['scope_units'][0]
        mutations = [lambda doc: doc.update(notes='changed'), lambda doc: doc.update(chapter_title_en='changed'), lambda doc: doc.update(status='approved'),
                     lambda doc: doc['segments'][0].update(en='extra'), lambda doc: doc['segments'][0].update(notes=''),
                     lambda doc: doc['segments'][0].update(source_paragraph_ids=['changed']), lambda doc: doc['segments'][0].update(target_segment_id='changed'),
                     lambda doc: doc['segments'][0].update(presentation={}), lambda doc: doc['segments'].pop()]
        for mutation in mutations:
            changed = copy.deepcopy(after); mutation(changed[path])
            with self.subTest(mutation=mutation), self.assertRaises(h.b.Rejected): h.census(before, changed, changes, contract)

    def test_existing_complete_segment_notes_cannot_be_normalized_or_truncated(self):
        before, after, changes, contract = self.candidate('v03-173-180')
        for path, doc in before.items():
            for index, segment in enumerate(doc['segments']):
                if 'notes' not in segment: continue
                for value in ('', None, False):
                    altered = copy.deepcopy(after); altered[path]['segments'][index]['notes'] = value
                    with self.subTest(path=path, index=index, value=value), self.assertRaises(h.b.Rejected): h.census(before, altered, changes, contract)

    def test_operation_pointer_or_kind_or_presence_mismatch_reject(self):
        before, after, changes, contract = self.candidate('v02-109-116')
        for modified in [changes[:-1], changes + [changes[0]], [{**changes[0], 'field_kind': 'notes'}, *changes[1:]], [{**changes[0], 'before_present': 1}, *changes[1:]]]:
            with self.assertRaises(h.b.Rejected): h.census(before, after, modified, contract)

    def test_scope_counts_are_actual_checked_inputs_not_hardcoded_expected_proposals(self):
        before, after, changes, contract = self.candidate('v02-109-116')
        # A different real final A would require a new pinned scope input. A pure
        # census accepts a smaller exact selected operation set only when its
        # resulting payload and all declared actual counts agree.
        row = changes.pop(); index = int(row['pointer'].split('/')[2]); after[row['path']]['segments'][index]['en'] = before[row['path']]['segments'][index]['en']
        contract['en_changes'] -= 1
        contract['changed_unit_files'] = len({row['path'] for row in changes})
        self.assertEqual(h.census(before, after, changes, contract)['en_changes'], 20)
        contract['en_changes'] = 21
        with self.assertRaises(h.b.Rejected): h.census(before, after, changes, contract)

    def test_every_scope_count_rejects_bool_float_string_null_and_wrong_count(self):
        before, after, changes, contract = self.candidate('v02-109-116')
        for key in ('scope_paragraphs', 'en_changes', 'changed_unit_files', 'preserved_missing_segment_notes', 'preserved_present_segment_notes', 'notes_additions'):
            for value in (False, True, 0.0, '0', None, contract[key] + 1):
                altered = copy.deepcopy(contract); altered[key] = value
                with self.subTest(key=key, value=value), self.assertRaises(h.b.Rejected): h.census(before, after, changes, altered)

    def test_each_slice_independently_updates_current315_summary_without_waiting_for_other(self):
        for selected, expected in [('v02-109-116', {'units': 323, 'paragraphs': 18559, 'en_changes': 425, 'notes_additions': 1}), ('v03-173-180', {'units': 323, 'paragraphs': 18660, 'en_changes': 421, 'notes_additions': 1})]:
            data = self.candidate(selected); proof = h.census(*data)
            snapshot, totals, raw = self.totals(); actual, updated = h.checked_totals(snapshot, totals, raw, selected, proof)
            self.assertEqual(actual, expected)
            self.assertIn('片段仍draft', updated)
            self.assertIn('V03已装至172，173—180真实新P/C已冻结' if selected.startswith('v02') else 'V02已装至108，109—116真实P/C已冻结', updated)
            self.assertIn('V04已装至216，呈现原限制保留。', updated)

    def test_both_orders_reach331_units19118_paragraphs442_en_without_double_counting(self):
        for selected, initial, markers in [('v03-173-180', (323, 18559, 425), (116, 172)), ('v02-109-116', (323, 18660, 421), (108, 180))]:
            proof = h.census(*self.candidate(selected))
            snapshot, totals, raw = self.totals(*initial, *markers)
            after, _ = h.checked_totals(snapshot, totals, raw, selected, proof)
            self.assertEqual(after, {'units': 331, 'paragraphs': 19118, 'en_changes': 442, 'notes_additions': 1})
        proof = h.census(*self.candidate('v02-109-116'))
        snapshot, totals, raw = self.totals(323, 18559, 425, 116, 172)
        with self.assertRaises(h.b.Rejected): h.checked_totals(snapshot, totals, raw, 'v02-109-116', proof)

    def test_totals_stale_types_duplicate_summary_and_percentage_reject(self):
        proof = h.census(*self.candidate('v02-109-116'))
        for patch in [{'units': True}, {'units': 314}, {'en_changes': 403}, {'notes_additions': 1.0}, {'base_commit': '0' * 40}, {'unknown': 0}]:
            snapshot, totals, raw = self.totals(); totals.update(patch)
            with self.subTest(patch=patch), self.assertRaises(h.b.Rejected): h.checked_totals(snapshot, totals, raw, 'v02-109-116', proof)
        for alter in (lambda raw: raw + raw, lambda raw: raw.replace(b'15.00%', b'14.99%')):
            snapshot, totals, raw = self.totals(); changed = alter(raw)
            totals['continuation_evidence'].update(bytes=len(changed), sha256=h.b.sha(changed))
            snapshot.read = lambda path: changed
            with self.assertRaises(h.b.Rejected): h.checked_totals(snapshot, totals, changed, 'v02-109-116', proof)

    def test_all_QA_count_fields_reject_booleans_floats_strings_and_null(self):
        before, _, _, contract = self.candidate('v02-109-116')
        h.validate_qa(self.qa(before, contract), contract, before)
        for key in ('calls', 'translation_files', 'candidate_source_anchors_checked', 'source_selected_bytes', 'source_index_bytes'):
            for value in (False, True, 0.0, '0', None):
                qa = self.qa(before, contract); qa[key] = value
                with self.subTest(key=key, value=value), self.assertRaises(h.b.Rejected): h.validate_qa(qa, contract, before)
        for key in ('segments', 'source_paragraphs_covered', 'source_paragraphs_total', 'nonempty_english_segments', 'empty_english_segments'):
            for value in (False, True, 0.0, '0', None):
                qa = self.qa(before, contract); qa['files'][0][key] = value
                with self.subTest(key=key, value=value), self.assertRaises(h.b.Rejected): h.validate_qa(qa, contract, before)
        for value in (False, True, 8.0, '8', None):
            qa = self.qa(before, contract); qa['status_counts']['draft'] = value
            with self.subTest(value=value), self.assertRaises(h.b.Rejected): h.validate_qa(qa, contract, before)

    def test_QA_exact_identity_count_complete_scope_and_true_flags(self):
        before, _, _, contract = self.candidate('v03-173-180')
        for alter in [lambda qa: qa['files'].pop(), lambda qa: qa['files'].reverse(), lambda qa: qa['scope_units'].reverse(),
                      lambda qa: qa['files'][0].update(complete_source_coverage=1), lambda qa: qa['files'][0].update(title_translated=1),
                      lambda qa: qa['files'][0].update(segments=1), lambda qa: qa.update(new_approval=0), lambda qa: qa.update(valid=1), lambda qa: qa.update(warnings=['warning'])]:
            qa = self.qa(before, contract); alter(qa)
            with self.subTest(alter=alter), self.assertRaises(h.b.Rejected): h.validate_qa(qa, contract, before)

    def test_plan_semantics_excludes_only_actual_observation_fields(self):
        one = {'read_bytes': 1, 'prepare_seconds': 0.01, 'role_ids': ['actual-role'], 'scope_units': ['actual-unit'], 'direct_inputs': [{'sha256': 'actual-input'}]}
        two = {**copy.deepcopy(one), 'read_bytes': 999, 'prepare_seconds': 1.2}
        self.assertEqual(h.semantic_plan(one), h.semantic_plan(two))
        two['direct_inputs'][0]['sha256'] = 'changed'
        self.assertNotEqual(h.semantic_plan(one), h.semantic_plan(two))
        for key, value in [('read_bytes', True), ('prepare_seconds', True), ('prepare_seconds', float('inf')), ('prepare_seconds', -1)]:
            altered = {**one, key: value}
            with self.subTest(key=key, value=value), self.assertRaises(h.b.Rejected): h.semantic_plan(altered)

    def test_external_pin_detects_changed_bytes_and_bad_digests(self):
        with tempfile.TemporaryDirectory(dir=HERE, prefix='receive-next-slice-test-') as folder:
            path = pathlib.Path(folder) / 'data.json'; raw = b'{"test_only":true}'; path.write_bytes(raw)
            self.assertEqual(h.pinned(path, h.b.sha(raw))[0], raw)
            for pin in ('0' * 64, True, 'A' * 64):
                with self.assertRaises(h.b.Rejected): h.pinned(path, pin)

    def test_default_check_mode_does_not_call_install(self):
        state = {'proof': {}, 'totals_before': {}, 'totals_after': {}, 'plan': {'role_ids': []}}
        args = types.SimpleNamespace(mode='check', expected_head='1' * 40, slice='v02-109-116')
        with mock.patch.object(h, 'parser', return_value=types.SimpleNamespace(parse_args=lambda: args)), mock.patch.object(h, 'preflight', return_value=state), mock.patch.object(h, 'install') as install, contextlib.redirect_stdout(io.StringIO()) as output:
            h.main(); install.assert_not_called(); self.assertIn('NO_INSTALL', output.getvalue())

    def test_parser_defaults_check_and_program_has_no_git_or_native_mutator(self):
        args = ['--slice', 'v03-173-180']
        for name in ('expected-head', 'prepared', 'prepared-sha256', 'qa-sha256', 'plan-sha256', 'final-a-lock', 'scope-input', 'scope-sha256', 'totals', 'totals-sha256', 'output', 'formal-outlet'):
            args += ['--' + name, 'placeholder']
        self.assertEqual(h.parser().parse_args(args).mode, 'check')
        source = (HERE / 'receive_next_slice_20261110.py').read_text()
        for forbidden in ["git('add'", "git('commit'", "git('update-ref'", "git('hash-object'", "git('update-index'", 'prepare_tree(', 'native_use', 'build_runtime', 'admit-source']:
            self.assertNotIn(forbidden, source)
        with self.assertRaises(h.b.Rejected): h.scope_for('v04')


if __name__ == '__main__': unittest.main(verbosity=2)
