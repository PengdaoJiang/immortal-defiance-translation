"""Bounded package-external negative-bucket withdrawal; never mere intersection."""
import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock
from contextlib import ExitStack
from scripts import novel_pipeline as p
from tests.receipt_helpers import ReceiptWorkspace


class ScreeningWithdrawalTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory(prefix='screening-withdrawal-');self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name);self.stack=ExitStack();self.addCleanup(self.stack.close)
        for name,value in [('ROOT',self.root),('NOMENCLATURE_DIR',self.root/'data/nomenclature'),
                           ('NOMENCLATURE_MANIFEST_PATH',self.root/'data/nomenclature/manifest.json'),
                           ('RESEARCH_SOURCES_PATH',self.root/'data/research/sources.tsv'),
                           ('M2_NOMENCLATURE_SNAPSHOT_PATH',self.root/'data/editorial/m2.json')]:
            self.stack.enter_context(mock.patch.object(p,name,value))
        self.old={'dispositions':[dict(group_id='NEG',mode='no-additional-external',
            item_ids=['NOM-000001','NOM-000199'],input_ids=['item:NOM-000001','item:NOM-000199'],
            required_claim_ids=[],evidence=[{'sha256':'A'*64}],local_anchors=[{'anchor':'same'}],
            rationale='unchanged per-item negative screening',limits='unchanged limits',destination=None)]}
        self.new=copy.deepcopy(self.old)
        self.new['dispositions'][0]['item_ids']=['NOM-000001'];self.new['dispositions'][0]['input_ids']=['item:NOM-000001']
        self.new['dispositions'].append(dict(group_id='LOCAL',mode='reuse',item_ids=['NOM-000199'],
            input_ids=['item:NOM-000199'],required_claim_ids=['ZHOR-000199']))
        self.tables={'chinese-origins':[]};self.sources={}
        self.old_claims=[];self.old_sources=[]

    @staticmethod
    def encoded(value):return json.dumps(value,sort_keys=True).encode()

    def prepare(self):
        old_raw=self.encoded(self.old);new_raw=self.encoded(self.new)
        old_manifest={'source_critical_sha256':'A'*64,'screening_evidence':{'path':'data/old.json','sha256':p.sha256_bytes(old_raw)}}
        new_manifest={'source_critical_sha256':'A'*64,'screening_evidence':{'path':'data/new.json','sha256':p.sha256_bytes(new_raw)}}
        p.NOMENCLATURE_MANIFEST_PATH.parent.mkdir(parents=True,exist_ok=True)
        p.NOMENCLATURE_MANIFEST_PATH.write_bytes(self.encoded(new_manifest))
        snapshot={'schema_version':2,'status':'captured','source_critical_sha256':'A'*64,
                  'screening_sha256':p.sha256_bytes(new_raw)}
        work=ReceiptWorkspace(p,self.root)
        chain=work.add_accepted_chain(stage='M2',scope_id='PROJECT',subject_sha256=p.governed_subject_sha256(snapshot),label='current_m2')
        snapshot.update(chain.artifact_fields())
        p.M2_NOMENCLATURE_SNAPSHOT_PATH.parent.mkdir(parents=True,exist_ok=True)
        p.M2_NOMENCLATURE_SNAPSHOT_PATH.write_bytes(self.encoded(snapshot))
        receipts=p._validate_document_receipts(snapshot,work.registry_path)
        self.assertTrue(receipts['valid'],receipts['errors'])
        originals={p.NOMENCLATURE_MANIFEST_PATH:self.encoded(old_manifest),
                   p.NOMENCLATURE_DIR/'chinese-origins.tsv':p._tsv_rows_text(p.NOMENCLATURE_TABLE_SCHEMAS['chinese-origins'],self.old_claims).encode(),
                   p.RESEARCH_SOURCES_PATH:p._tsv_rows_text(p.RESEARCH_SOURCE_HEADER,self.old_sources).encode()}
        return originals,(old_raw,new_raw),receipts

    def read(self,items=None,authorize=True):
        originals,screenings,receipts=self.prepare()
        return p._m3_verify_unchanged_m2_dependencies(originals,items or {'NOM-000001'},self.tables,self.sources,
            screening_documents=screenings,**({'current_m2_receipts':receipts} if authorize else {}))

    def test_only_external_199_membership_withdrawal_with_actual_current_chain_passes(self):
        self.assertIsNone(self.read())

    def test_no_current_accepted_m2_binding_rejects(self):
        with self.assertRaisesRegex(p.PipelineError,'actually accepted current M2'):self.read(authorize=False)

    def test_withdrawn_member_inside_this_package_rejects(self):
        with self.assertRaisesRegex(p.PipelineError,'screening dependencies'):self.read(items={'NOM-000001','NOM-000199'})

    def test_addition_reorder_remeaning_or_claim_changes_reject(self):
        original=copy.deepcopy(self.new)
        for field,value in [('item_ids',['NOM-000001','NOM-000002']),('input_ids',['item:NOM-000001','item:NOM-000002']),
                            ('rationale','changed meaning'),('limits','changed limits'),
                            ('local_anchors',[{'anchor':'changed'}]),('required_claim_ids',['ZHOR-000001'])]:
            with self.subTest(field=field):
                self.new=copy.deepcopy(original);self.new['dispositions'][0][field]=value
                with self.assertRaisesRegex(p.PipelineError,'screening dependencies'):self.read()

    def test_consistent_member_addition_is_not_pure_withdrawal(self):
        self.new['dispositions'][0]['item_ids']=['NOM-000001','NOM-000002']
        self.new['dispositions'][0]['input_ids']=['item:NOM-000001','item:NOM-000002']
        with self.assertRaisesRegex(p.PipelineError,'screening dependencies'):self.read()

    def test_remaining_member_reordering_rejects(self):
        self.old['dispositions'][0]['item_ids']=['NOM-000001','NOM-000002','NOM-000199']
        self.old['dispositions'][0]['input_ids']=['item:NOM-000001','item:NOM-000002','item:NOM-000199']
        self.new['dispositions'][0]['item_ids']=['NOM-000002','NOM-000001']
        self.new['dispositions'][0]['input_ids']=['item:NOM-000002','item:NOM-000001']
        with self.assertRaisesRegex(p.PipelineError,'screening dependencies'):self.read()

    def test_missing_duplicate_or_nonlocal_new_destination_rejects(self):
        original=copy.deepcopy(self.new)
        for mode in ('missing','duplicate','nonlocal','not-researched'):
            with self.subTest(mode=mode):
                self.new=copy.deepcopy(original)
                if mode=='missing':self.new['dispositions'].pop()
                elif mode=='duplicate':self.new['dispositions'].append({**self.new['dispositions'][1],'group_id':'DUP'})
                elif mode=='nonlocal':self.new['dispositions'][1]['item_ids'].append('NOM-000002')
                else:self.new['dispositions'][1]['required_claim_ids']=[]
                with self.assertRaisesRegex(p.PipelineError,'screening dependencies'):self.read()

    def test_non199_independent_external_member_has_the_same_safe_semantics(self):
        self.old['dispositions'][0]['item_ids'][1]='NOM-000002'
        self.old['dispositions'][0]['input_ids'][1]='item:NOM-000002'
        self.new['dispositions'][1]['item_ids']=['NOM-000002']
        self.new['dispositions'][1]['input_ids']=['item:NOM-000002']
        self.assertIsNone(self.read())

    def test_each_of_multiple_external_withdrawals_needs_its_own_unique_destination(self):
        self.old['dispositions'][0]['item_ids'].append('NOM-000002')
        self.old['dispositions'][0]['input_ids'].append('item:NOM-000002')
        self.new['dispositions'].append(dict(group_id='LOCAL2',mode='new-research',
            item_ids=['NOM-000002'],input_ids=['item:NOM-000002'],required_claim_ids=['ZHOR-000002']))
        self.assertIsNone(self.read())
        self.new['dispositions'].pop()
        with self.assertRaisesRegex(p.PipelineError,'screening dependencies'):self.read()

    def test_unchanged_shared_group_still_rejects_changed_source(self):
        self.old['dispositions'][0].update(mode='reuse',required_claim_ids=['ZHOR-000001'])
        self.new=copy.deepcopy(self.old)
        claim=dict.fromkeys(p.NOMENCLATURE_TABLE_SCHEMAS['chinese-origins'],'')
        claim.update(claim_id='ZHOR-000001',item_id='NOM-000001',source_id='SRC-TEST')
        self.old_claims=[claim];self.tables['chinese-origins']=[copy.deepcopy(claim)]
        source=dict.fromkeys(p.RESEARCH_SOURCE_HEADER,'');source.update(source_id='SRC-TEST',title='old source')
        self.old_sources=[source];self.sources={'SRC-TEST':{**source,'title':'changed source'}}
        with self.assertRaisesRegex(p.PipelineError,'changed Chinese source: SRC-TEST'):self.read()

    def test_unchanged_shared_group_still_rejects_changed_claim(self):
        self.old['dispositions'][0].update(mode='reuse',required_claim_ids=['ZHOR-000001']);self.new=copy.deepcopy(self.old)
        claim=dict.fromkeys(p.NOMENCLATURE_TABLE_SCHEMAS['chinese-origins'],'');claim.update(claim_id='ZHOR-000001',item_id='NOM-000001')
        self.old_claims=[claim];self.tables['chinese-origins']=[{**claim,'claim_text':'changed sense'}]
        with self.assertRaisesRegex(p.PipelineError,'changed Chinese claim: ZHOR-000001'):self.read()


if __name__=='__main__':unittest.main(verbosity=2)
