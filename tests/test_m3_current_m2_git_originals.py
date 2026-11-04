"""Current accepted M2 original tables survive a later M3 formal promotion.

Small real P/C/A fixture and real immutable Git blobs, not a full literary QA
or corpus/install fixture. Test the production guard and atomic writer directly.
"""
import copy
import json
import os
import subprocess
import unittest
from unittest import mock

from scripts import novel_pipeline as p
from tests import test_m2_current_inheritance as fixture_module
from tests import test_m3_candidate_m2_inheritance as candidate_fixture
from tests import test_m3_receipt_git_boundaries as assembly_fixture


class CurrentM2GitOriginalTests(unittest.TestCase):
    def setUp(self):
        self.fixture = fixture_module.CurrentM2InheritanceTests()
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        self.root = self.fixture.root
        self.formal = p.NOMENCLATURE_DIR / 'dossiers.tsv'
        self.before = self.formal.read_bytes()
        self.retained = self.fixture.package / 'locked-inputs' / ('dossiers-' + p.sha256_bytes(self.before)[:12] + '.tsv')
        self.git('init', '-q')
        self.git('config', 'user.email', 'fixture@example.invalid')
        self.git('config', 'user.name', 'Receipt fixture')
        self.git('add', 'data/nomenclature', 'data/research/sources.tsv')
        self.git('commit', '-qm', 'Exact accepted M2 formal table originals')
        self.oid = self.git('rev-parse', 'HEAD').decode().strip()
        self.retained.unlink()
        row = dict.fromkeys(p.NOMENCLATURE_TABLE_SCHEMAS['dossiers'], '')
        row.update(dossier_id='DOS-000002', item_id='NOM-000001', stage='M3',
                   research_batch_id='M3-N2N4-TEST', status='accepted')
        self.after = p._tsv_rows_text(p.NOMENCLATURE_TABLE_SCHEMAS['dossiers'], [row]).encode()

    def git(self, *args):
        return subprocess.run(['git', '-c', 'core.autocrlf=false', '-c', f'core.attributesFile={os.devnull}', '--no-replace-objects', '-C', str(self.root), *args],
            check=True, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout

    def guard(self, oid=None):
        return p.require_m2_external_acceptance_for_m3(p.M2_NOMENCLATURE_SNAPSHOT_PATH,
            **({'m2_evidence_commit_oid': oid} if oid is not None else {}))

    def change_signed_dossier_reference(self, field, value):
        """Regenerate only the fixture's real P/C/A byte links, not production."""
        producer_path = self.fixture.package / 'producer.json'
        producer = json.loads(producer_path.read_bytes())
        for key in ('input_manifest', 'candidate_output_locks'):
            path = self.fixture.package / producer[key]['path'].split('/')[-1]
            doc = json.loads(path.read_bytes())
            refs = doc['candidate_files' if key == 'input_manifest' else 'files']
            next(ref for ref in refs if ref['path'].endswith('/dossiers.tsv'))[field] = value
            raw = self.fixture.encoded(doc)
            path.write_bytes(raw)
            producer[key].update(sha256=p.sha256_bytes(raw), bytes=len(raw))
        raw = self.fixture.encoded(producer)
        producer_path.write_bytes(raw)
        self.fixture.receipts[0].update(input_sha256=producer['input_manifest']['sha256'], output_sha256=p.sha256_bytes(raw))
        for i, link in ((1, 'producer_output_sha256'), (2, 'review_output_sha256')):
            path = self.root / self.fixture.receipts[i]['output_path']
            doc = json.loads(path.read_bytes())
            doc[link] = self.fixture.receipts[i-1]['output_sha256']
            raw = self.fixture.encoded(doc)
            path.write_bytes(raw)
            self.fixture.receipts[i].update(input_sha256=self.fixture.receipts[i-1]['output_sha256'], output_sha256=p.sha256_bytes(raw))
        self.fixture.write_registry()

    def test_before_after_and_fresh_call_read_exact_git_original_without_restoration(self):
        self.assertTrue(self.guard()['valid'])
        self.assertTrue(self.guard(self.oid)['valid'])
        p._atomic_replace_file_set({self.formal: self.after}, verify=lambda: self.assertTrue(self.guard(self.oid)['valid']))
        self.assertEqual(self.formal.read_bytes(), self.after)
        self.assertTrue(self.guard(self.oid)['valid'])  # Independent next invocation, not a memory cache.
        self.assertFalse(self.retained.exists())
        self.assertFalse((self.root / 'build').exists())

    def test_missing_explicit_revision_rejects_and_real_atomic_writer_rolls_back(self):
        companion = self.root / 'data/companion.txt'
        companion.write_bytes(b'before')
        with self.assertRaisesRegex(p.PipelineError, 'missing or drifted'):
            p._atomic_replace_file_set({companion: b'after', self.formal: self.after}, verify=self.guard)
        self.assertEqual(self.formal.read_bytes(), self.before)
        self.assertEqual(companion.read_bytes(), b'before')

    def test_wrong_revision_or_missing_object_rejects_after_promotion(self):
        self.formal.write_bytes(self.after)
        self.git('add', 'data/nomenclature/dossiers.tsv')
        self.git('commit', '-qm', 'Not the signed M2 original')
        wrong = self.git('rev-parse', 'HEAD').decode().strip()
        for oid in (wrong, '0'*40):
            with self.subTest(oid=oid), self.assertRaisesRegex(p.PipelineError, 'exact Git original'):
                self.guard(oid)

    def test_wrong_signed_sha_and_size_do_not_substitute_current_or_git_bytes(self):
        self.formal.write_bytes(self.after)
        self.change_signed_dossier_reference('bytes', len(self.before)+1)
        with self.assertRaisesRegex(p.PipelineError, 'byte count differs'):
            self.guard(self.oid)
        self.change_signed_dossier_reference('bytes', len(self.before))
        self.change_signed_dossier_reference('sha256', 'F'*64)
        with self.assertRaisesRegex(p.PipelineError, 'exact Git original'):
            self.guard(self.oid)

    def test_present_drifted_retained_original_is_not_hidden_by_git_or_formal(self):
        self.retained.write_bytes(b'changed signed original')
        for promoted in (False, True):
            if promoted:
                self.formal.write_bytes(self.after)
            with self.subTest(promoted=promoted), self.assertRaisesRegex(p.PipelineError, 'missing or drifted'):
                self.guard(self.oid)

    def test_current_chinese_drift_still_rejects_even_with_exact_historical_original(self):
        self.formal.write_bytes(self.after)
        self.fixture.change_table('items', 'notes', 'unaccepted Chinese change')
        with self.assertRaisesRegex(p.PipelineError, 'Chinese facts or responsibility changed'):
            self.guard(self.oid)

    def test_current_shared_source_and_acceptance_drift_still_reject(self):
        self.formal.write_bytes(self.after)
        changed = {**self.fixture.source, 'title': 'unaccepted source title'}
        p.RESEARCH_SOURCES_PATH.write_bytes(p._tsv_rows_text(p.RESEARCH_SOURCE_HEADER, [changed]).encode())
        with self.assertRaisesRegex(p.PipelineError, 'source metadata changed'):
            self.guard(self.oid)
        p.RESEARCH_SOURCES_PATH.write_bytes(p._tsv_rows_text(p.RESEARCH_SOURCE_HEADER, [self.fixture.source]).encode())
        self.fixture.receipts[2]['status'] = 'stale'
        self.fixture.write_registry()
        with self.assertRaisesRegex(p.PipelineError, 'exact accepted PROJECT'):
            self.guard(self.oid)

    def test_only_full_lowercase_explicit_commit_oid_is_accepted(self):
        for oid in ('HEAD', self.oid.upper(), '../other', '', 1):
            with self.subTest(oid=oid), self.assertRaisesRegex(p.PipelineError, 'explicit full lowercase'):
                self.guard(oid)


class CurrentM2EvidenceForwardingTests(unittest.TestCase):
    def test_real_current_candidate_guard_receives_explicit_original_revision(self):
        fx = candidate_fixture.M3CandidateM2InheritanceTests()
        fx.setUp()
        self.addCleanup(fx.doCleanups)
        root = fx.root
        def git(*args):
            return subprocess.run(['git', '-c', 'core.autocrlf=false', '-c', f'core.attributesFile={os.devnull}', '--no-replace-objects', '-C', str(root), *args],
                check=True, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout
        git('init', '-q')
        git('-c', 'user.name=fixture', '-c', 'user.email=fixture@example.invalid', 'commit', '--allow-empty', '-qm', 'explicit fixture revision')
        oid = git('rev-parse', 'HEAD').decode().strip()
        result = fx.run_candidate(m2_evidence_commit_oid=oid)
        self.assertEqual(result['m2_validation_scope'], 'accepted-current-m2-inheritance')
        self.assertFalse(result['valid'])  # Incomplete linguistic fixture stays incomplete.
        self.assertEqual(fx.guard.call_count, 1)
        self.assertEqual(fx.guard.call_args.kwargs, {'m2_evidence_commit_oid': oid})

    def test_package_installer_preserves_explicit_m2_originals_before_candidate_and_postwrite(self):
        # Only wiring is mocked here; this fixture grants no literary approval.
        fx = assembly_fixture.AssemblyGitBoundaryTests()
        fx.setUp()
        self.addCleanup(fx.doCleanups)
        from contextlib import ExitStack
        with ExitStack() as stack:
            nomenclature, termbase = fx.root / 'data/nomenclature', fx.root / 'data/termbase'
            source = fx.root / 'data/research/sources.tsv'
            paths = {"NOMENCLATURE_DIR": nomenclature, "TERMBASE_DIR": termbase,
                "RESEARCH_SOURCES_PATH": source, "NOMENCLATURE_MANIFEST_PATH": nomenclature / 'manifest.json'}
            controls = {name: fx.root / 'data/editorial' / filename for name, filename in (
                ('M3_NAMING_SNAPSHOT_PATH', 'm3.json'), ('PILOT_APPROVAL_PATH', 'pilot.json'),
                ('STYLE_FREEZE_PATH', 'style.json'), ('GATE_PATH', 'gate.json'))}
            for name, path in {**paths, **controls}.items():
                stack.enter_context(mock.patch.object(p, name, path))
            for path in controls.values():
                path.write_bytes((json.dumps({'status': 'stale'})).encode('utf-8'))
            fx.snapshot.write_bytes((json.dumps({'schema_version': 2, 'chinese_projection_sha256': 'B'*64})).encode('utf-8'))
            manifest = json.dumps({'schema_version': 2, 'acceptance_profile': p.M2_EXTERNAL_PROFILE}).encode()
            for target in (nomenclature / 'manifest.json', fx.candidate / 'nomenclature/manifest.json'):
                target.write_bytes(manifest)
            for family, schemas in (('nomenclature', p.NOMENCLATURE_TABLE_SCHEMAS), ('termbase', p.TERMBASE_TABLE_SCHEMAS)):
                for name, header in schemas.items():
                    raw = p._tsv_rows_text(header, []).encode()
                    for target in (fx.root / 'data' / family / (name+'.tsv'), fx.candidate / family / (name+'.tsv')):
                        target.parent.mkdir(parents=True, exist_ok=True)
                        target.write_bytes(raw)
            for target in (source, fx.candidate / 'research/sources.tsv'):
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(p._tsv_rows_text(p.RESEARCH_SOURCE_HEADER, []).encode())
            result = dict(valid=True, english_naming_complete=True, canonical_promotion_complete=True,
                accepted_m3_batches=1, m3_batch_total=1, chinese_projection_sha256='B'*64, errors=[])
            guard_result = dict(result, validation_scope='accepted-current-m2-inheritance',
                m2_snapshot={'valid': True, 'complete': True})
            guard = stack.enter_context(mock.patch.object(p, 'require_m2_external_acceptance_for_m3', return_value=guard_result))
            validate = stack.enter_context(mock.patch.object(p, 'validate_nomenclature', return_value=result))
            stack.enter_context(mock.patch.object(p, '_current_corpus_for_assembly', return_value=({}, '', [], [], object(), 'C'*64)))
            prestate = stack.enter_context(mock.patch.object(p, '_m3_post_m2_successor_prestate', return_value={}))
            stack.enter_context(mock.patch.object(p, '_prepare_m3_successor_registry', return_value=(p._tsv_rows_text(p.TASK_RECEIPT_HEADER, fx.rows), fx.rows, {'M3-N2N4-FIXTURE'})))
            stack.enter_context(mock.patch.object(p, 'm3_n2n4_batches', return_value=[{'batch_id': 'M3-N2N4-FIXTURE'}]))
            stack.enter_context(mock.patch.object(p, 'validate_termbase', return_value={'valid': True}))
            def projected_install(payloads, *, verify):
                verify()
            stack.enter_context(mock.patch.object(p, '_atomic_replace_file_set', side_effect=projected_install))
            # The boundary fixture mocks this higher-level writer; replace it
            # with the actual production handoff wrapper for this wiring test.
            fx.writer.side_effect = lambda payloads, *, verify, handoff: p._atomic_replace_file_set(payloads, verify=verify)
            report = p.assemble_m3_naming_system(fx.candidate, registry_path=fx.work.registry_path,
                successor_registry_path=fx.incoming, predecessor_commit_oid='1'*40,
                m3_evidence_commit_oid=fx.revision, m2_evidence_commit_oid=fx.empty_revision)
            self.assertTrue(report['valid'])
            self.assertEqual(guard.call_count, 1)
            self.assertEqual(guard.call_args.kwargs, {'m2_evidence_commit_oid': fx.empty_revision})
            self.assertEqual(validate.call_count, 2)  # candidate and post-write
            for call in validate.call_args_list:
                self.assertEqual(call.kwargs['m2_evidence_commit_oid'], fx.empty_revision)
                self.assertEqual(call.kwargs['m3_evidence_commit_oid'], fx.revision)
                self.assertTrue(call.kwargs['inherit_current_m2'])
            self.assertEqual(prestate.call_args.kwargs, {'predecessor_commit_oid': '1'*40})

    def test_cli_current_m2_evidence_reaches_existing_command_owners(self):
        revision = '2'*40
        cases = (
            ('m3-assemble', 'assemble_m3_naming_system', {'approved_renderings': 1, 'accepted_m3_batches': 1, 'formal_write_count': 0}),
            ('m3-receipts-assemble', 'assemble_m3_task_receipts', {'receipt_count': 3, 'accepted_chains': 1}),
            ('m4-receipts-assemble', 'assemble_m4_task_receipts', {'receipt_count': 3, 'accepted_chains': 1}),
        )
        for command, owner, result in cases:
            with self.subTest(command=command), mock.patch.object(p, owner, return_value=result) as consumer:
                args = p.build_parser().parse_args([command, '--m2-evidence-commit', revision])
                self.assertEqual(args.func(args), 0)
                self.assertEqual(consumer.call_args.kwargs['m2_evidence_commit_oid'], revision)
        with mock.patch.object(p, '_current_corpus_for_assembly', return_value=({}, '', [], [], object(), 'C'*64)), \
             mock.patch.object(p, '_m2_external_route', return_value=True), \
             mock.patch.object(p, 'load_json', return_value={}), \
             mock.patch.object(p, 'validate_nomenclature', return_value={}) as validate, \
             mock.patch.object(p, 'capture_m3_naming_snapshot', return_value={'complete': True}):
            args = p.build_parser().parse_args(['m3-snapshot-capture', '--m2-evidence-commit', revision])
            self.assertEqual(args.func(args), 0)
            self.assertEqual(validate.call_args.kwargs['m2_evidence_commit_oid'], revision)

    def test_project_receipt_assembly_forwards_both_distinct_versions(self):
        fx = assembly_fixture.AssemblyGitBoundaryTests()
        fx.setUp()
        self.addCleanup(fx.doCleanups)
        for row in fx.rows:
            row['scope_id'] = 'PROJECT'
        fx.split()
        with mock.patch.object(p, '_preflight_m3_project_receipts', side_effect=assembly_fixture.ReachedNextConsumer) as preflight:
            with self.assertRaises(assembly_fixture.ReachedNextConsumer):
                p.assemble_m3_task_receipts(fx.incoming, registry_path=fx.work.registry_path,
                    m3_evidence_commit_oid=fx.revision, m2_evidence_commit_oid=fx.empty_revision)
        self.assertEqual(preflight.call_args.kwargs,
            {'m3_evidence_commit_oid': fx.revision, 'm2_evidence_commit_oid': fx.empty_revision})
        fx.no_write()

    def test_m4_receipt_preflight_forwards_current_m2_revision_to_real_naming_entry(self):
        fx = assembly_fixture.AssemblyGitBoundaryTests()
        fx.setUp()
        self.addCleanup(fx.doCleanups)
        fx.work._rows = []
        pilot = fx.work.add_accepted_chain(stage='M4', scope_id='PROJECT-M4-PILOT', subject_sha256='A'*64, label='pilot')
        style = fx.work.add_accepted_chain(stage='M4', scope_id='PROJECT-M4-STYLE', subject_sha256='B'*64, label='style')
        fx.rows = copy.deepcopy(fx.work._rows)
        fx.split()
        pilot_path, style_path = fx.root / 'pilot.json', fx.root / 'style.json'
        pilot_path.write_bytes((json.dumps(pilot.artifact_fields())).encode('utf-8'))
        style_path.write_bytes((json.dumps(style.artifact_fields())).encode('utf-8'))
        manifest = fx.root / 'manifest.json'
        manifest.write_bytes((json.dumps({'schema_version': 2, 'acceptance_profile': p.M2_EXTERNAL_PROFILE})).encode('utf-8'))
        with mock.patch.object(p, 'PILOT_APPROVAL_PATH', pilot_path), \
             mock.patch.object(p, 'STYLE_FREEZE_PATH', style_path), \
             mock.patch.object(p, 'NOMENCLATURE_MANIFEST_PATH', manifest), \
             mock.patch.object(p, '_current_corpus_for_assembly', return_value=({}, '', [], [], object(), 'C'*64)), \
             mock.patch.object(p, 'validate_nomenclature', side_effect=assembly_fixture.ReachedNextConsumer) as validate:
            with self.assertRaises(assembly_fixture.ReachedNextConsumer):
                p.assemble_m4_task_receipts(fx.incoming, registry_path=fx.work.registry_path,
                    m3_evidence_commit_oid=fx.revision, m2_evidence_commit_oid=fx.empty_revision)
        self.assertEqual(validate.call_args.kwargs['m2_evidence_commit_oid'], fx.empty_revision)
        self.assertEqual(validate.call_args.kwargs['m3_evidence_commit_oid'], fx.revision)
        self.assertTrue(validate.call_args.kwargs['inherit_current_m2'])
        fx.no_write()


if __name__ == '__main__':
    unittest.main(verbosity=2)
