"""M4 actual assembly forwards bounded inherited M3 context; no new acceptance.

Real production entry, actual synthetic incoming six-role hashes, and the
existing real latest-scope proof in disposable fixtures. No production rewrite.
"""
import copy,csv,json,unittest
from unittest import mock
from scripts import novel_pipeline as p
from tests import test_m3_recent_scope_inheritance as recent
from tests.receipt_helpers import ReceiptWorkspace

class ReachedNextConsumer(Exception):pass

class M4InheritanceBoundaryTests(unittest.TestCase):
    def setUp(self):
        self.f=recent.RecentScopeTests();self.f.setUp();self.addCleanup(self.f.doCleanups)
        official=list(csv.DictReader(p.TASK_RECEIPTS_PATH.open(),delimiter='\t'))
        for row in official:row['task_id']=row['task_id'].replace('-','_')
        self.f.current_m2_row['task_id']=self.f.current_m2_row['task_id'].replace('-','_')
        work=ReceiptWorkspace(p,self.f.root)
        pilot=work.add_accepted_chain(stage='M4',scope_id='PROJECT-M4-PILOT',subject_sha256='A'*64,label='pilot')
        style=work.add_accepted_chain(stage='M4',scope_id='PROJECT-M4-STYLE',subject_sha256='B'*64,label='style')
        self.incoming=self.f.root/'data/incoming-m4.tsv'
        self.incoming.write_text(p._tsv_rows_text(p.TASK_RECEIPT_HEADER,work._rows))
        p.TASK_RECEIPTS_PATH.write_text(p._tsv_rows_text(p.TASK_RECEIPT_HEADER,official))
        p.PILOT_APPROVAL_PATH.write_text(json.dumps(pilot.artifact_fields()))
        p.STYLE_FREEZE_PATH.write_text(json.dumps(style.artifact_fields()))
        self.before=p.TASK_RECEIPTS_PATH.read_bytes()

    def run_boundary(self,*,proof=False,**overrides):
        options=dict(accepted_m3_predecessor=self.f.originals,changed_scopes=set(),predecessor_commit_oid=self.f.commit,
                     m2_evidence_commit_oid='2'*40,m3_evidence_commit_oid='3'*40)
        options.update(overrides)
        def naming(*args,**kwargs):
            self.kwargs=kwargs
            for key in options:self.assertEqual(kwargs[key],options[key])
            if proof:
                result=self.f.read(**{key:kwargs[key] for key in ('accepted_m3_predecessor','changed_scopes','predecessor_commit_oid')})
                self.assertEqual(result,self.f.package_chain[0]['input_sha256'])
            raise ReachedNextConsumer()
        with mock.patch.object(p,'_current_corpus_for_assembly',return_value=({},'',[],[],object(),'C'*64)), \
             mock.patch.object(p,'validate_nomenclature',side_effect=naming), \
             mock.patch.object(p,'_install_receipt_registry') as writer:
            try:return p.assemble_m4_task_receipts(self.incoming,registry_path=p.TASK_RECEIPTS_PATH,**options)
            finally:
                writer.assert_not_called();self.assertEqual(p.TASK_RECEIPTS_PATH.read_bytes(),self.before)
                self.assertIsNone(p._pipeline_governance._active_receipt_context())

    def test_exact_existing_context_and_separate_versions_reach_the_naming_consumer(self):
        with self.assertRaises(ReachedNextConsumer):self.run_boundary()
        self.assertIs(self.kwargs['accepted_m3_predecessor'],self.f.originals)

    def test_existing_real_latest_scope_proof_is_not_replaced_by_forwarding(self):
        with self.assertRaises(ReachedNextConsumer):self.run_boundary(proof=True)
        self.f.old_replay.assert_not_called()

    def test_wrong_predecessor_changed_scope_or_signed_old_bytes_still_reject(self):
        for overrides in ({'predecessor_commit_oid':'0'*40},{'changed_scopes':{self.f.batch}},
                          {'accepted_m3_predecessor':{**self.f.originals,p.GATE_PATH:b'not signed'}}):
            with self.subTest(overrides=list(overrides)),self.assertRaises(p.PipelineError):self.run_boundary(proof=True,**overrides)

    def test_incomplete_context_rejects_before_any_registry_or_corpus_work(self):
        for missing in ('accepted_m3_predecessor','changed_scopes','predecessor_commit_oid'):
            options=dict(accepted_m3_predecessor=self.f.originals,changed_scopes=set(),predecessor_commit_oid=self.f.commit)
            options[missing]=None
            with self.subTest(missing=missing),mock.patch.object(p,'_prepare_task_receipt_merge') as merge, self.assertRaisesRegex(p.PipelineError,'together'):
                p.assemble_m4_task_receipts(self.incoming,**options)
            merge.assert_not_called()

    def test_no_context_keeps_ordinary_call_shape_without_implicit_history(self):
        with mock.patch.object(p,'_current_corpus_for_assembly',return_value=({},'',[],[],object(),'C'*64)), \
             mock.patch.object(p,'validate_nomenclature',side_effect=ReachedNextConsumer) as naming, \
             mock.patch.object(p,'_install_receipt_registry') as writer:
            with self.assertRaises(ReachedNextConsumer):p.assemble_m4_task_receipts(self.incoming,registry_path=p.TASK_RECEIPTS_PATH)
            for key in ('accepted_m3_predecessor','changed_scopes','predecessor_commit_oid'):self.assertNotIn(key,naming.call_args.kwargs)
            writer.assert_not_called()

if __name__=='__main__':unittest.main(verbosity=2)
