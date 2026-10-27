"""Current M3 receipt inputs do not replay signed inherited Chinese history.

Uses the existing real accepted-current M2 fixture/guard, not a fake acceptance.
Its intentionally incomplete linguistic rows do not make this a full QA pass.
"""
import copy
import unittest
from unittest import mock

from scripts import novel_pipeline as p
from tests import test_m3_candidate_m2_inheritance as candidate_fixture

OLD = 'RCP-20260828-0028'
NEW = 'RCP-20261027-9999'


class M3InheritedReceiptScopeTests(unittest.TestCase):
    def setUp(self):
        # Seed the history BEFORE the existing fixture signs its M2 original,
        # projection, input/output locks and actual P/C/A hashes.
        original_projection = p._nomenclature_chinese_projection_sha256
        seeded = False
        def seed(*args, **kwargs):
            nonlocal seeded
            tables = kwargs.get('tables', args[3] if len(args)>3 else None)
            if not seeded:
                seeded=True
                tables['chinese-origins'][0]['evidence_receipt_id']=OLD
                tables['name-analysis'][0].update(status='approved', pinyin_form='Jia',
                    recommended_strategy='pinyin', review_receipt_id=OLD)
                row=dict.fromkeys(p.NOMENCLATURE_TABLE_SCHEMAS['dossiers'],'')
                row.update(dossier_id='DOS-000001',item_id='NOM-000001',stage='M2',
                    research_batch_id='M2-N1-OLD',dossier_path='data/retained-old-m2.json',
                    producer_receipt_id=OLD,review_receipt_id='RCP-20260828-0029',
                    adjudication_receipt_id='RCP-20260828-0030',status='accepted')
                tables['dossiers'].append(row)
            return original_projection(*args,**kwargs)
        self.fixture=candidate_fixture.M3CandidateM2InheritanceTests()
        with mock.patch.object(p,'_nomenclature_chinese_projection_sha256',side_effect=seed):
            self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)

    def run_candidate(self):
        before={path:path.read_bytes() for path in self.fixture.root.rglob('*') if path.is_file()}
        result=self.fixture.run_candidate()
        self.assertEqual(before,{path:path.read_bytes() for path in self.fixture.root.rglob('*') if path.is_file()})
        return result

    def assert_current_unknown(self,result,receipt=NEW):
        self.assertFalse(result['task_receipts_valid'])
        self.assertIn('selected receipt ID is unknown: '+receipt,'\n'.join(result['errors']))
        self.assertNotIn('selected receipt ID is unknown: '+OLD,'\n'.join(result['errors']))

    def test_same_signed_historical_ids_do_not_become_current_registry_dependencies(self):
        result=self.run_candidate()
        self.assertTrue(result['task_receipts_valid'],result['errors'])
        self.assertEqual(result['m2_validation_scope'],'accepted-current-m2-inheritance')
        self.assertFalse(result['m2_historical_research_revalidated'])
        self.assertEqual(self.fixture.guard.call_count,1)
        self.assertNotIn('selected receipt ID is unknown','\n'.join(result['errors']))
        self.assertFalse(result['valid'])  # This is not a literary/full-QA fixture.

    def test_unknown_current_m3_producer_counter_and_adjudicator_are_not_filtered(self):
        for role,field in [('producer','producer_receipt_id'),('counter','review_receipt_id'),('adjudicator','adjudication_receipt_id')]:
            with self.subTest(role=role):
                row=dict.fromkeys(p.NOMENCLATURE_TABLE_SCHEMAS['dossiers'],'')
                row.update(dossier_id='DOS-000002',item_id='NOM-000001',stage='M3',
                    research_batch_id='M3-N2N4-CURRENT',dossier_path='data/current.json',status='accepted')
                row[field]=NEW
                self.fixture.tables['dossiers']=[copy.deepcopy(self.fixture.fixture.tables['dossiers'][0]),row]
                self.fixture.write_table('dossiers')
                self.assert_current_unknown(self.run_candidate())

    def test_unknown_approved_rendering_review_is_not_filtered(self):
        row=dict.fromkeys(p.NOMENCLATURE_TABLE_SCHEMAS['rendering-candidates'],'')
        row.update(rendering_id='REND-000001',item_id='NOM-000001',english_form='Jia',
                   strategy='pinyin',status='approved',review_receipt_id=NEW)
        self.fixture.tables['rendering-candidates']=[row]
        self.fixture.write_table('rendering-candidates')
        self.assert_current_unknown(self.run_candidate())

    def test_unknown_new_english_name_review_is_not_filtered(self):
        self.fixture.tables['name-analysis'][0]['review_receipt_id']=NEW
        self.fixture.write_table('name-analysis')
        self.assert_current_unknown(self.run_candidate())

    def test_live_name_equality_cannot_hide_a_review_not_in_the_signed_m2_original(self):
        # An approved NAME review is M3-owned. Change both current and candidate;
        # only comparison with the SIGNED M2 original can detect the new edge.
        self.fixture.fixture.change_table('name-analysis','review_receipt_id',NEW)
        self.fixture.tables['name-analysis'][0]['review_receipt_id']=NEW
        self.fixture.write_table('name-analysis')
        self.assert_current_unknown(self.run_candidate())

    def test_changed_chinese_responsibility_still_rejects_before_narrow_selection(self):
        self.fixture.tables['chinese-origins'][0]['evidence_receipt_id']=NEW
        self.fixture.write_table('chinese-origins')
        with self.assertRaisesRegex(p.PipelineError,'Chinese facts or responsibility changed'):
            self.run_candidate()

    def test_missing_or_unverified_m2_name_baseline_never_authorizes_inheritance(self):
        tables=self.fixture.tables
        for proof in ({}, {'valid':True,'validation_scope':'accepted-current-m2-inheritance'},
                      {'valid':True,'validation_scope':'accepted-current-m2-inheritance',
                       'inherited_name_review_receipt_ids':{}}):
            with self.subTest(proof=proof),self.assertRaises(p.PipelineError):
                p._m3_inherited_current_receipt_inputs(tables,{},proof)


if __name__=='__main__': unittest.main(verbosity=2)
