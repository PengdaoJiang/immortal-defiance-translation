"""PROJECT owns explicit latest-scope context without weakening existing guards.

Actual production functions and disposable fixture Git only. No production
rewriting, AST loading, full corpus/QA, formal install or invented acceptance.
"""
import unittest
from unittest import mock
from scripts import novel_pipeline as p
from tests import test_m3_receipt_git_boundaries as boundary
from tests import test_m3_recent_scope_inheritance as recent


class ProjectInheritanceForwardingTests(unittest.TestCase):
    def test_assembly_forwards_exact_existing_context_and_versions_before_any_write(self):
        f=boundary.AssemblyGitBoundaryTests();f.setUp();self.addCleanup(f.doCleanups)
        for row in f.rows:row['scope_id']='PROJECT'
        f.split()
        originals={p.GATE_PATH:b'fixture context; not acceptance'}
        scopes={'M3-N2N4-CHANGED'}
        options=dict(accepted_m3_predecessor=originals,changed_scopes=scopes,
                     predecessor_commit_oid='1'*40,m2_evidence_commit_oid='2'*40,m3_evidence_commit_oid=f.revision)
        with mock.patch.object(p,'_preflight_m3_project_receipts',side_effect=boundary.ReachedNextConsumer) as preflight:
            with self.assertRaises(boundary.ReachedNextConsumer):
                p.assemble_m3_task_receipts(f.incoming,registry_path=f.work.registry_path,**options)
        self.assertEqual(preflight.call_args.kwargs,options)
        self.assertIs(preflight.call_args.kwargs['accepted_m3_predecessor'],originals)
        self.assertIs(preflight.call_args.kwargs['changed_scopes'],scopes)
        f.no_write()

    def test_preflight_passes_all_three_parameters_to_actual_validator_entry(self):
        options=dict(accepted_m3_predecessor={p.GATE_PATH:b'exact fixture'},changed_scopes=set(),
                     predecessor_commit_oid='1'*40,m2_evidence_commit_oid='2'*40,m3_evidence_commit_oid='3'*40)
        with mock.patch.object(p,'_current_corpus_for_assembly',return_value=({},'',[],[],object(),'C'*64)), \
             mock.patch.object(p,'validate_nomenclature',side_effect=boundary.ReachedNextConsumer) as validate:
            with self.assertRaises(boundary.ReachedNextConsumer):
                p._preflight_m3_project_receipts(p.TASK_RECEIPTS_PATH,**options)
        for key,value in options.items():self.assertEqual(validate.call_args.kwargs[key],value)

    def test_missing_any_context_member_never_falls_back_to_automatic_inheritance(self):
        full=dict(accepted_m3_predecessor={p.GATE_PATH:b'fixture'},changed_scopes=set(),predecessor_commit_oid='1'*40)
        for missing in full:
            options={k:v for k,v in full.items() if k!=missing}
            with self.subTest(missing=missing),mock.patch.object(p,'validate_nomenclature') as validate:
                with self.assertRaisesRegex(p.PipelineError,'together'):
                    p._preflight_m3_project_receipts(p.TASK_RECEIPTS_PATH,**options)
                validate.assert_not_called()

    def test_unspecified_context_keeps_the_existing_noninheritance_call_shape(self):
        with mock.patch.object(p,'_current_corpus_for_assembly',return_value=({},'',[],[],object(),'C'*64)), \
             mock.patch.object(p,'validate_nomenclature',side_effect=boundary.ReachedNextConsumer) as validate:
            with self.assertRaises(boundary.ReachedNextConsumer):
                p._preflight_m3_project_receipts(p.TASK_RECEIPTS_PATH)
        for key in ('accepted_m3_predecessor','changed_scopes','predecessor_commit_oid'):
            self.assertNotIn(key,validate.call_args.kwargs)


class ProjectRealScopeGuardTests(unittest.TestCase):
    def setUp(self):
        self.f=recent.RecentScopeTests();self.f.setUp();self.addCleanup(self.f.doCleanups)

    def invoke(self,**overrides):
        options=dict(accepted_m3_predecessor=self.f.originals,changed_scopes=set(),predecessor_commit_oid=self.f.commit)
        options.update(overrides)
        def actual_scope(*args,**kwargs):
            digest=self.f.read(**{k:kwargs[k] for k in ('accepted_m3_predecessor','changed_scopes','predecessor_commit_oid')})
            self.assertEqual(digest,self.f.package_chain[0]['input_sha256'])
            raise boundary.ReachedNextConsumer()
        with mock.patch.object(p,'_current_corpus_for_assembly',return_value=({},'',[],[],object(),'C'*64)), \
             mock.patch.object(p,'validate_nomenclature',side_effect=actual_scope):
            return p._preflight_m3_project_receipts(p.TASK_RECEIPTS_PATH,**options)

    def test_real_existing_latest_scope_proof_is_still_required_and_can_succeed(self):
        with self.assertRaises(boundary.ReachedNextConsumer):self.invoke()
        self.f.old_replay.assert_not_called()

    def test_wrong_explicit_predecessor_does_not_select_a_default(self):
        with self.assertRaises(p.PipelineError):self.invoke(predecessor_commit_oid='0'*40)

    def test_declared_changed_scope_cannot_silently_inherit(self):
        with self.assertRaisesRegex(p.PipelineError,'Changed or unbound'):
            self.invoke(changed_scopes={self.f.batch})

    def test_wrong_old_bytes_and_wrong_real_package_responsibility_still_reject(self):
        bad=dict(self.f.originals);bad[p.GATE_PATH]=b'not signed'
        with self.assertRaisesRegex(p.PipelineError,'exact locks'):self.invoke(accepted_m3_predecessor=bad)
        self.f.package_chain[1]['task_id']='/root/unrelated_counter'
        with self.assertRaisesRegex(p.PipelineError,'unchanged package P/C/A'):self.invoke()


if __name__=='__main__':unittest.main(verbosity=2)
