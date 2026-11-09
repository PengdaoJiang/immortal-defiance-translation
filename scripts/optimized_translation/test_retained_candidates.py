"""Zero-delta regression tests. All content and Git state here are synthetic."""
import copy
import os
import pathlib
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

import combined_adjudication as c
import git_install as g
import mainline_bridge as b
import scoped_source as s
from test_combined_adjudication import Fixture, ROOT, TARGET, UNIT, UNIT_HASH, PARAGRAPH_HASH


class RetainedFixture(Fixture):
    def single(self):
        self.components[:] = self.components[:1]
        self.selected_edges[:] = self.selected_edges[:1]
        self.seal_a()
        return self

    def retain(self, index=0, targets=None):
        component = self.components[index]
        prefix = 'fixture/' + component['component_id']
        delta = self.doc(prefix + '/P/changes.json')
        delta.update(changes=[], change_count=0)
        self.put(prefix + '/P/changes.json', delta)
        # The concrete judgment deliberately covers P0001 only. Selecting its
        # containing file is not a claim that P approved every other paragraph.
        self.put(prefix + '/P/report.md', 'Synthetic P: retain ' + UNIT + '-P0001 exactly; preserve its stated local dependency. Other paragraphs are not this conclusion.')
        self.seal_component(index)
        carrier = self.evidence(prefix + '/P/report.md')
        component['accepted_change_pointers'] = []
        component['retained_scope'] = {'target_bases': [self.evidence(path) for path in (targets or [TARGET])], 'producer_retention_output': copy.deepcopy(carrier)}
        cpath = prefix + '/C/input-locks.json'
        inputs = self.doc(cpath)
        inputs['exact_producer'].append(carrier)
        self.put(cpath, inputs)
        lock_path = prefix + '/C/output-locks.json'
        lock = self.doc(lock_path)
        lock['files'] = [self.evidence(row['path']) for row in lock['files']]
        component['counter_output_lock'] = self.put(lock_path, lock)
        self.selected_edges[index]['counter_inputs'].append(carrier)
        self.seal_a()
        return self

    def reseal_counter(self, index=0):
        component = self.components[index]
        path = component['counter_output_lock']['path']
        lock = self.doc(path)
        lock['files'] = [self.evidence(row['path']) for row in lock['files']]
        component['counter_output_lock'] = self.put(path, lock)
        self.seal_a()


class RetainedCandidateTests(unittest.TestCase):
    def reject(self, fixture, reason):
        with self.assertRaisesRegex(b.Rejected, reason):
            fixture.prepare()

    def test_one_empty_component_keeps_real_chain_and_concrete_judgment(self):
        f = RetainedFixture().single().retain()
        before = copy.deepcopy(f.data)
        plan, patches = f.prepare()
        self.assertEqual(patches, {})
        self.assertEqual(plan['changes'], [])
        self.assertEqual(plan['target_outputs'], {})
        self.assertEqual(plan['scope_units'], [TARGET])
        component = plan['components'][0]
        self.assertEqual(component['accepted_change_pointers'], [])
        self.assertEqual(component['producer_task_id'], '/root/old_p')
        self.assertEqual(component['counter_reviewer_task_id'], '/root/old_c')
        carrier = component['retained_scope']['producer_retention_output']
        self.assertIn(carrier, plan['direct_inputs'])
        self.assertIn('-P0001 exactly', f.read(carrier['path']).decode())
        self.assertNotIn('retained_paragraphs', plan)
        for field in ('new_approval', 'formal_installation', 'native_pending_resolution', 'recursive_history_revalidation'):
            self.assertFalse(plan[field])
        self.assertEqual(before, f.data)
        b.recheck_plan(f, plan, b.sha(b.canonical(plan)))
        self.assertFalse(any(path.startswith('MUST-NOT-READ') for path in f.read_paths))

    def test_one_empty_one_changed_in_either_component_order(self):
        for index in (0, 1):
            with self.subTest(empty=index):
                f = RetainedFixture().retain(index)
                plan, patches = f.prepare()
                result = b.strict_json(patches[TARGET])
                self.assertEqual(result['segments'][index]['en'], ['First old.', 'Second old.'][index])
                self.assertEqual(result['segments'][1-index]['en'], ['First accepted.', 'Second accepted.'][1-index])
                self.assertEqual(len(plan['changes']), 1)
                self.assertEqual(len(plan['components']), 2)
                self.assertIn('retained_scope', plan['components'][index])

    def test_two_empty_components_retain_both_real_chains_without_writes(self):
        f = RetainedFixture().retain(0).retain(1)
        plan, patches = f.prepare()
        self.assertEqual((patches, plan['changes'], len(plan['components'])), ({}, [], 2))

    def test_empty_delta_declared_count_must_be_integer_exact_zero(self):
        for count in (1, False, None, '0'):
            with self.subTest(count=count):
                f = RetainedFixture().single().retain()
                path = f.components[0]['change_file']['path']
                delta = f.doc(path); delta['change_count'] = count; f.put(path, delta)
                f.seal_component(0); f.seal_a()
                self.reject(f, 'declared change count')

    def test_empty_delta_must_have_exactly_empty_accepted_pointers(self):
        for accepted in (['/changes/0'], ['extra-operation'], None):
            with self.subTest(accepted=accepted):
                f = RetainedFixture().single().retain()
                f.components[0]['accepted_change_pointers'] = accepted; f.seal_a()
                self.reject(f, 'accepted change pointers|accepted once')

    def test_no_missing_empty_or_extra_retained_scope_shape(self):
        for scope in (None, {}, {'target_bases': [], 'producer_retention_output': {}}, {'target_bases': [{'path': ['bad']}], 'producer_retention_output': {}}, {'target_bases': [], 'producer_retention_output': {}, 'extra_operation': 'replace'}):
            with self.subTest(scope=scope):
                f = RetainedFixture().single().retain(); f.components[0]['retained_scope'] = scope; f.seal_a()
                self.reject(f, 'retained scope|target scope')

    def test_no_A_target_base_scope_rejected(self):
        f = RetainedFixture().single().retain(); f.ai['target_bases'] = []; f.seal_a()
        self.reject(f, 'A target base rows')

    def test_retained_scope_cannot_read_non_target_or_outside_A_allowlist(self):
        for path in ('MUST-NOT-READ/history.json', '仙逆.txt', 'translation/en/units/SU-000099.json'):
            with self.subTest(path=path):
                f = RetainedFixture().single().retain()
                f.components[0]['retained_scope']['target_bases'] = [{'path': path, 'bytes': 1, 'sha256': 'f'*64}]; f.seal_a()
                self.reject(f, 'current target scope')
                self.assertNotIn(path, f.read_paths)

    def test_retained_scope_current_base_identity_must_match(self):
        f = RetainedFixture().single().retain()
        f.components[0]['retained_scope']['target_bases'][0]['sha256'] = 'f'*64; f.seal_a()
        self.reject(f, 'direct input changed')

    def test_retained_scope_must_be_selected_exact_current_P_input(self):
        f = RetainedFixture().single().retain()
        f.selected_edges[0]['producer_inputs'] = [f.evidence('fixture/interface.json')]
        path = 'fixture/old/P/input-locks.json'; inputs = f.doc(path); inputs['other'] = [f.evidence('fixture/interface.json')]; f.put(path, inputs)
        # Refresh own locks without restoring a missing selected current base.
        f.seal_component(0); f.retain(); f.selected_edges[0]['producer_inputs'] = [f.evidence('fixture/interface.json')]; f.seal_a()
        self.reject(f, 'selected P current target bases')

    def test_retention_carrier_must_be_own_frozen_non_input_non_delta_output(self):
        for path in ('fixture/interface.json', 'fixture/old/P/input-locks.json', 'fixture/old/P/changes.json', 'MUST-NOT-READ/history.json'):
            with self.subTest(path=path):
                f = RetainedFixture().single().retain()
                carrier = f.evidence(path) if path in f.data else {'path': path, 'bytes': 1, 'sha256': 'f'*64}
                f.components[0]['retained_scope']['producer_retention_output'] = carrier; f.seal_a()
                self.reject(f, 'own locked P output')
                self.assertNotIn('MUST-NOT-READ/history.json', f.read_paths)

    def test_retention_carrier_hash_mismatch_rejected(self):
        f = RetainedFixture().single().retain(); f.components[0]['retained_scope']['producer_retention_output']['sha256'] = 'f'*64; f.seal_a()
        self.reject(f, 'direct input changed')

    def test_empty_P_carrier_is_not_a_retention_judgment(self):
        f = RetainedFixture().single().retain(); path = 'fixture/old/P/report.md'
        f.put(path, ''); f.seal_component(0)
        carrier = f.evidence(path)
        f.components[0]['retained_scope']['producer_retention_output'] = copy.deepcopy(carrier)
        inputs_path = 'fixture/old/C/input-locks.json'; inputs = f.doc(inputs_path); inputs['exact_producer'].append(carrier); f.put(inputs_path, inputs)
        f.selected_edges[0]['counter_inputs'].append(carrier); f.reseal_counter()
        self.reject(f, 'nonempty own locked P output')

    def test_C_must_select_the_exact_locked_P_judgment(self):
        f = RetainedFixture().single().retain(); f.selected_edges[0]['counter_inputs'] = f.selected_edges[0]['counter_inputs'][:1]; f.seal_a()
        self.reject(f, 'C must select exact locked P retention judgment')

    def test_C_carrier_selection_must_exist_in_its_frozen_inputs(self):
        f = RetainedFixture().single().retain(); path = 'fixture/old/C/input-locks.json'
        inputs = f.doc(path); inputs['exact_producer'] = inputs['exact_producer'][:-1]; f.put(path, inputs); f.reseal_counter()
        self.reject(f, 'unstated role direct input')

    def test_empty_still_requires_real_distinct_complete_P_C_and_final_A(self):
        for role in ('producer_output_lock', 'counter_output_lock'):
            with self.subTest(role=role):
                f = RetainedFixture().single().retain(); f.components[0][role]['sha256'] = 'f'*64; f.seal_a()
                self.reject(f, 'direct input changed')
        f = RetainedFixture().single().retain(); f.components[0]['counter_reviewer_task_id'] = '/root/old_p'; f.seal_a()
        self.reject(f, 'three distinct')
        f = RetainedFixture().single().retain(); del f.a['author_confirmation']['actual_final_literary_adjudication']; f.seal_a()
        self.reject(f, 'author confirmation')
        f = RetainedFixture().single().retain(); f.a['status'] = 'pending'; f.seal_a()
        self.reject(f, 'unfinished')

    def test_empty_still_rejects_every_hold_pending_requirement_and_extra_edit(self):
        for field, value in [('new_mandatory_revisions', 1), ('new_local_holds', 1), ('extra_English_edits', 1), ('pending_requirements', ['local repair']), ('unresolved_holds', ['P0001 remains dependent'])]:
            with self.subTest(field=field):
                f = RetainedFixture().single().retain(); f.a['candidate'][field] = value; f.seal_a()
                self.reject(f, 'pending A|extra edits')

    def test_empty_target_and_source_staleness_still_rejected(self):
        f = RetainedFixture().single().retain(); document = f.doc(TARGET); document['segments'][0]['en'] = 'Stale base.'; f.put(TARGET, document)
        self.reject(f, 'direct input changed')
        f = RetainedFixture().single().retain(); path = f.index['files']['paragraphs']['path']; f.source_disk_override[path] = f.data[path].replace('源文'.encode(), '改文'.encode())
        self.reject(f, 'selected source bytes changed')
        f = RetainedFixture().single().retain(); f.admission_guards = {'fake/source': 'f'*40}
        self.reject(f, 'snapshot admission correspondence')
        f = RetainedFixture().single().retain(); f.put(f.guard, 'changed source basis')
        self.reject(f, 'source changed')

    def test_nonempty_legacy_component_does_not_accept_ignored_retention_scope(self):
        f = RetainedFixture(); f.components[0]['retained_scope'] = {}; f.seal_a()
        self.reject(f, 'only for an exact zero-change')

    def test_zero_plan_external_hash_and_selected_carrier_rechecked(self):
        f = RetainedFixture().single().retain(); plan, _ = f.prepare(); digest = b.sha(b.canonical(plan))
        changed = copy.deepcopy(plan); changed['components'][0]['retained_scope']['producer_retention_output']['sha256'] = 'f'*64
        with self.assertRaisesRegex(b.Rejected, 'external plan identity'):
            b.recheck_plan(f, changed, digest)
        f.put('fixture/old/P/report.md', 'changed after prepare')
        with self.assertRaisesRegex(b.Rejected, 'prepared direct input changed'):
            b.recheck_plan(f, plan, digest)


def multiscope_fixture():
    """Two selected current units, plus one deliberately unselected source unit."""
    f = RetainedFixture().single()
    for number in (2, 3):
        unit = 'SU-' + str(number).zfill(6)
        f.source['units'].append({'source_unit_id': unit, 'critical_sha256': chr(64+number)*64})
        f.source['paragraphs'].append({'paragraph_id': unit+'-P0001', 'source_unit_id': unit, 'critical_sha256': PARAGRAPH_HASH, 'diplomatic_sha256': PARAGRAPH_HASH, 'zh_critical': '源文', 'zh_diplomatic': '源文', 'source_line': 100+number, 'patch_ids': []})
        f.put('translation/en/units/'+unit+'.json', {'schema_version': 1, 'source_unit_id': unit, 'source_critical_sha256': chr(64+number)*64, 'status': 'draft', 'segments': [{'target_segment_id': unit+'-T0001', 'source_paragraph_ids': [unit+'-P0001'], 'en': 'Synthetic unchanged text.'}]})
    for number, unit in enumerate(f.source['units'], 1):
        unit.update(ordinal=number, volume_id='V01', volume_number=1, volume_title_zh='', declared_start=number, declared_end=number, declared_occurrence=1, heading_kind='chapter', title_zh='', heading_critical='', heading_diplomatic='', source_line_start=100, source_line_end=104, paragraph_count=2 if number == 1 else 1, character_count=2, source_anchor_sha256='D'*64, flags=[], patch_ids=[])
    for ordinal, paragraph in enumerate(f.source['paragraphs'], 1):
        paragraph['ordinal'] = ordinal
    f.admitted = {}
    for kind in ('units', 'paragraphs'):
        path = 'fixture/source-'+kind+'.jsonl'; raw = b''; ranges = {}
        for unit in f.source['units']:
            selected = [row for row in f.source[kind] if row['source_unit_id'] == unit['source_unit_id']]
            chunk = b'\n'.join(b.canonical(row) for row in selected)+b'\n'
            ranges[unit['source_unit_id']] = {'offset': len(raw), 'bytes': len(chunk), 'sha256': b.sha(chunk), 'rows': len(selected)}; raw += chunk
        f.data[path] = raw
        f.index['files'][kind] = {**f.evidence(path), 'ranges': ranges}
    f.admitted = {row['path']: row for row in f.index['files'].values()}
    targets = [TARGET, 'translation/en/units/SU-000002.json']
    f.ai['target_bases'] = [f.evidence(path) for path in targets]
    f.ai['source_inputs'] = [f.evidence(row['path']) for row in f.index['files'].values()]
    ppath = 'fixture/old/P/input-locks.json'; inputs = f.doc(ppath); inputs['current'] = copy.deepcopy(f.ai['target_bases']); f.put(ppath, inputs)
    f.selected_edges[0]['producer_inputs'] = copy.deepcopy(f.ai['target_bases'])
    f.retain(targets=targets)
    header = 'source_unit_id\tvolume_id\tdeclared_chapter\ttranslation_status\tsource_critical_sha256\tupdated_at\tnotes\n'
    f.put('data/alignment/status.tsv', header + ''.join(f"{row['source_unit_id']}\tV01\t{row['declared_start']}\tdraft\t{row['critical_sha256']}\t\t\n" for row in f.source['units']))
    return f


class SyntheticRealRouteTests(unittest.TestCase):
    def test_real_snapshot_tree_preparation_and_existing_scoped_QA_with_no_patches(self):
        f = multiscope_fixture()
        # Import only code from the unchanged original checkout. No actual
        # literary file or real repository prepare/QA is ever invoked.
        original = pathlib.Path(__file__).resolve().parent.parent / 'latest-main'
        sys.path.insert(0, str(original))
        try:
            from scripts import novel_pipeline as pipeline
        finally:
            sys.path.remove(str(original))
        with tempfile.TemporaryDirectory(prefix='retained-real-route-') as folder:
            root = pathlib.Path(folder); repo = root/'synthetic'; repo.mkdir()
            for path, raw in f.data.items():
                target = repo/path; target.parent.mkdir(parents=True, exist_ok=True); target.write_bytes(raw)
            def git(*args):
                return subprocess.check_output(['git', '-C', str(repo), *args], env=b.safe_git_env(), stderr=subprocess.DEVNULL).strip().decode()
            git('init', '-b', 'main'); git('add', '.'); git('-c', 'user.name=synthetic test', '-c', 'user.email=synthetic@example.invalid', 'commit', '-m', 'synthetic fixture')
            commit = git('rev-parse', 'HEAD'); base_tree = git('rev-parse', 'HEAD^{tree}')
            index_path = root/'index.json'; index_raw = b.canonical(f.index); index_path.write_bytes(index_raw); digest = b.sha(index_raw)
            basis = {path: f.ref(path) for path in [f.guard, *f.admitted]}
            with mock.patch.object(c, 'PINNED_SOURCE_INDEX_SHA256', digest), mock.patch.object(s, 'KNOWN_BASIS', basis):
                snapshot = b.Snapshot(repo, commit, index_path, digest)
                with mock.patch.object(snapshot, 'read', wraps=snapshot.read) as reads:
                    plan, patches = c.prepare_combined_adjudication(snapshot, ROOT, index_path, digest)
                    plan_digest = b.sha(b.canonical(plan))
                    self.assertEqual(patches, {})
                    candidate = b.candidate_tree(snapshot, plan, patches, plan_digest)
                    prepared = g.prepare_tree(snapshot, [plan], patches, [plan_digest])
                    self.assertEqual(candidate['candidate_tree'], base_tree)
                    self.assertEqual(prepared['tree'], base_tree)
                    self.assertEqual((candidate['changed_paths'], prepared['changed_paths']), ([], []))
                    with mock.patch.object(pipeline, 'validate_translation_units', wraps=pipeline.validate_translation_units) as validate:
                        qa = s.qa(snapshot, [plan], patches, pipeline, index_path, digest, root/'QA.json')
                        self.assertEqual(validate.call_count, 1)
                    self.assertTrue(qa['valid'], qa['errors'])
                    self.assertEqual(qa['translation_files'], 2)
                    self.assertEqual(qa['scope_units'], [UNIT, 'SU-000002'])
                    self.assertEqual(qa['candidate_source_anchors_checked'], 0)
                    self.assertEqual(qa['calls'], 1)
                    self.assertFalse(qa['new_approval'])
                    self.assertTrue(qa['validation_only'])
                    self.assertFalse(qa['production_authorized'])
                    paths = [call.args[0] for call in reads.call_args_list]
                    self.assertIn(TARGET, paths)
                    self.assertIn('translation/en/units/SU-000002.json', paths)
                    self.assertNotIn('translation/en/units/SU-000003.json', paths)
                    self.assertFalse(any(path.startswith('MUST-NOT-READ') for path in paths))
                    self.assertFalse(any(row['git_blob'] in snapshot.cache for row in f.index['files'].values()))
                    self.assertLess(qa['source_selected_bytes'], sum(row['bytes'] for row in f.index['files'].values()))
                self.assertEqual(git('rev-parse', 'HEAD'), commit)
                self.assertEqual(git('status', '--porcelain'), '')
                for path in plan['scope_units']:
                    self.assertEqual((repo/path).read_bytes(), f.data[path])
                for build in (lambda: b.candidate_tree(snapshot, plan, {TARGET: b'injected'}, plan_digest), lambda: g.prepare_tree(snapshot, [plan], {TARGET: b'injected'}, [plan_digest])):
                    with self.assertRaisesRegex(b.Rejected, 'exact .*write set'):
                        build()
                git('-c', 'user.name=synthetic test', '-c', 'user.email=synthetic@example.invalid', 'commit', '--allow-empty', '-m', 'later synthetic latest')
                with self.assertRaisesRegex(b.Rejected, 'checkout advanced'):
                    b.recheck_plan(snapshot, plan, plan_digest)

    def test_empty_only_retained_file_scopes_must_cover_all_A_bases(self):
        f = multiscope_fixture(); f.components[0]['retained_scope']['target_bases'] = f.components[0]['retained_scope']['target_bases'][:1]; f.seal_a()
        with tempfile.TemporaryDirectory() as folder:
            index_path = pathlib.Path(folder)/'index.json'; raw = b.canonical(f.index); index_path.write_bytes(raw)
            with mock.patch.object(c, 'PINNED_SOURCE_INDEX_SHA256', b.sha(raw)), mock.patch.object(s, 'KNOWN_BASIS', {path: f.ref(path) for path in [f.guard, *f.admitted]}):
                with self.assertRaisesRegex(b.Rejected, 'explicitly retain every A target base'):
                    c.prepare_combined_adjudication(f, ROOT, index_path, b.sha(raw))


if __name__ == '__main__':
    unittest.main(verbosity=2)
