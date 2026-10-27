"""Exact selected M3 originals reach latest-scope and promotion consumers.

Disposable local Git fixtures only; no acceptance, corpus or installation.
"""
import copy
import json
import os
from pathlib import Path
import subprocess
import unittest
from unittest import mock
from scripts import novel_pipeline as p
from tests import test_m3_recent_scope_inheritance as recent_fixture
from tests import test_m3_exact_original_reader as exact_fixture


def git(root,*args):
    env={k:v for k,v in os.environ.items() if not k.upper().startswith('GIT_')}
    return subprocess.run(['git','-C',str(root),*args],env=env,check=True,
                          stdout=subprocess.PIPE,stderr=subprocess.PIPE).stdout.decode().strip()


class LatestScopeRetiredReaderTests(unittest.TestCase):
    def setUp(self):
        self.f=recent_fixture.RecentScopeTests();self.f.setUp();self.addCleanup(self.f.doCleanups)
        self.path=self.f.root/self.f.package_chain[0]['output_path']
        self.raw=self.path.read_bytes()
        git(self.f.root,'add',self.f.package_chain[0]['output_path'])
        git(self.f.root,'-c','user.name=fixture','-c','user.email=fixture@example.invalid','commit','-qm','M3 original, distinct from M2 prestate')
        self.revision=git(self.f.root,'rev-parse','HEAD');self.path.unlink()

    def test_real_scope_reader_uses_separate_explicit_m3_revision_without_restoring(self):
        self.assertNotEqual(self.revision,self.f.commit)
        self.assertEqual(self.f.read(m3_evidence_commit_oid=self.revision),self.f.package_chain[0]['input_sha256'])
        self.assertFalse(self.path.exists())

    def test_no_or_wrong_revision_cannot_replace_a_selected_original(self):
        for chosen in (None,self.f.commit):
            with self.subTest(revision=chosen),self.assertRaises(p.PipelineError):
                self.f.read(**({'m3_evidence_commit_oid':chosen} if chosen is not None else {}))
        self.assertFalse(self.path.exists())

    def test_live_drift_never_uses_correct_git_instead(self):
        self.path.write_bytes(b'live drift')
        with self.assertRaises(p.PipelineError):self.f.read(m3_evidence_commit_oid=self.revision)
        self.assertEqual(self.path.read_bytes(),b'live drift')


class PromotionRetiredChainReaderTests(unittest.TestCase):
    def setUp(self):
        self.f=exact_fixture.M3ExactOriginalReaderTests();self.f.setUp();self.addCleanup(self.f.doCleanups)
        for row in self.f.rows:row['task_id']=row['task_id'].replace('-','_')
        self.declaration={'producer_task_id':self.f.rows[0]['task_id'],'retained_limit':'fixture only'}
        self.f.documents[0]['item_records'][0]['n4_system_review']={'promotion_representation':self.declaration}
        for index,(row,doc) in enumerate(zip(self.f.rows,self.f.documents)):
            if index:
                row['input_sha256']=self.f.rows[index-1]['output_sha256']
                doc['producer_output_sha256' if index==1 else 'review_output_sha256']=row['input_sha256']
            raw=(json.dumps(doc,ensure_ascii=False,indent=2)+'\n').encode()
            row['output_sha256']=p.sha256_bytes(raw)
            (self.f.root/row['output_path']).write_bytes(raw)
        self.registry=self.f.root/'data/governance/task-receipts.tsv';self.registry.parent.mkdir(parents=True)
        self.registry.write_text(p._tsv_rows_text(p.TASK_RECEIPT_HEADER,self.f.rows))
        git(self.f.root,'add','data')
        git(self.f.root,'-c','user.name=fixture','-c','user.email=fixture@example.invalid','commit','-qm','exact declared promotion fixture')
        self.revision=git(self.f.root,'rev-parse','HEAD')
        self.path=self.f.root/self.f.rows[0]['output_path'];self.path.unlink()

    def validate(self,revision):
        receipts=p._validate_document_receipts({'adjudication_receipt_id':self.f.rows[2]['receipt_id']},
            self.registry,m3_evidence_commit_oid=revision)
        self.assertTrue(receipts['valid'],receipts['errors'])
        self.f.receipts=receipts
        with mock.patch.object(p,'TASK_RECEIPTS_PATH',self.registry), \
             mock.patch.object(p,'_validate_m3_promotion_representation',return_value=[]), \
             mock.patch.object(p,'m3_n2n4_batch_subject_sha256',return_value=self.f.subject):
            return self.f.validate(m3_evidence_commit_oid=revision)

    def test_exact_promotion_tail_reads_missing_p_from_selected_git(self):
        result=self.validate(self.revision)
        self.assertEqual(result['errors'],[])
        self.assertEqual(result['promotion_representations'],{'one':self.declaration})
        self.assertFalse(self.path.exists())

    def test_promotion_does_not_hide_current_output_drift(self):
        self.path.write_bytes(b'live changed producer')
        report=p._validate_document_receipts({'adjudication_receipt_id':self.f.rows[2]['receipt_id']},
            self.registry,m3_evidence_commit_oid=self.revision)
        self.assertFalse(report['valid'])
        self.assertEqual(self.path.read_bytes(),b'live changed producer')


if __name__=='__main__':unittest.main(verbosity=2)
