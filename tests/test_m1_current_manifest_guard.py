"""Contract regression tests; synthetic review fixtures are never issued receipts."""
import copy
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import test_chinese_alignment as existing

p = existing.pipeline


class CurrentManifestGuardTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        existing.ChineseAlignmentTests.setUpClass()
        cls.fixture = existing.ChineseAlignmentTests()
        cls.fixture.corpus = existing.ChineseAlignmentTests.corpus
        cls.fixture.batches_by_id = existing.ChineseAlignmentTests.batches_by_id
        cls.fixture.scopes_by_id = existing.ChineseAlignmentTests.scopes_by_id
        cls.fixture.batches = existing.ChineseAlignmentTests.batches
        cls.corpus = cls.fixture.corpus
        cls.scopes = p.chinese_alignment_scopes(cls.corpus)
        cls.evidence = p.chinese_alignment_scope_evidence(cls.corpus)
        cls.batch = cls.fixture.batches_by_id['M1-V01-03']

    def run_case(self, mutation=None, receipt_input=None, producer_input=None):
        rows = self.fixture._final_batch_rows(self.batch['batch_id'])
        byscope = {r['scope_id']: r for r in rows}
        with tempfile.TemporaryDirectory(prefix='.test-current-manifest-', dir=p.ROOT/'data') as name:
            directory = Path(name)
            chain = self.fixture._batch_receipt_chain(directory, self.batch, byscope, serial=910)
            if receipt_input:
                chain[0]['input_sha256'] = receipt_input
            if producer_input:
                doc = existing.json.loads((p.ROOT/chain[0]['output_path']).read_text(encoding='utf-8'))
                doc['input_manifest_sha256'] = producer_input
                self.fixture._write_json(p.ROOT/chain[0]['output_path'],doc)
            with mock.patch.object(p,'chinese_alignment_scopes',return_value=self.scopes), mock.patch.object(p,'chinese_alignment_scope_evidence',return_value=self.evidence):
                manifest=p.chinese_alignment_batch_input_manifest(self.corpus,self.batch)
            if mutation:
                mutation(manifest)
            actual=p.canonical_payload_sha256(manifest)
            with mock.patch.object(p,'chinese_alignment_batch_input_manifest_sha256',return_value=actual):
                return p.validate_m1_alignment_batch_artifacts(self.corpus,batch=self.batch,rows_by_scope=byscope,
                    receipts={'by_id':{r['receipt_id']:r for r in chain}},producer_receipt_id=chain[0]['receipt_id'],
                    review_receipt_id=chain[1]['receipt_id'],adjudication_receipt_id=chain[2]['receipt_id'],
                    dossier_path=chain[0]['output_path'],subject_sha256=p.chinese_alignment_batch_subject_sha256(self.batch['scope_ids'],byscope))

    def test_current_manifest_passes(self):
        self.assertEqual(self.run_case(),[])

    def test_equal_producer_and_receipt_historical_digest_fails(self):
        errors=self.run_case(receipt_input='F'*64,producer_input='F'*64)
        self.assertIn('M1 producer dossier input_manifest_sha256 must equal the current M1 manifest',errors)
        self.assertIn('M1 producer receipt input_sha256 must equal the current M1 manifest',errors)

    def test_each_unannounced_global_ledger_change_fails(self):
        for index in range(4):
            with self.subTest(index=index):
                errors=self.run_case(lambda m: m['locked_inputs'][index].update(sha256='0'*64))
                self.assertTrue(any('current M1 manifest' in e for e in errors),errors)

    def test_each_neighbor_hash_change_fails(self):
        for field in ['previous_scope','following_scope']:
            with self.subTest(field=field):
                errors=self.run_case(lambda m:m['scope_inputs'][0][field].update(source_critical_sha256='0'*64))
                self.assertTrue(any('current M1 manifest' in e for e in errors),errors)

    def test_paragraph_patch_and_order_changes_fail(self):
        cases=[lambda m:m['scope_inputs'][0]['paragraphs'][0].update(critical_sha256='0'*64),
               lambda m:m['scope_inputs'][0]['paragraphs'][0].update(diplomatic_sha256='0'*64),
               lambda m:m['scope_inputs'][0]['paragraphs'][0]['patch_ids'].append('UNDECLARED'),
               lambda m:m['scope_inputs'][0]['patch_ids'].append('UNDECLARED'),
               lambda m:m['scope_inputs'].reverse()]
        for i,mutate in enumerate(cases):
            with self.subTest(index=i):
                errors=self.run_case(mutate)
                self.assertTrue(any('current M1 manifest' in e for e in errors),errors)

    def test_producer_receipt_divergence_fails(self):
        errors=self.run_case(receipt_input='F'*64)
        self.assertIn('M1 producer dossier input_manifest_sha256 must equal its producer receipt input_sha256',errors)
        self.assertIn('M1 producer receipt input_sha256 must equal the current M1 manifest',errors)


if __name__=='__main__':
    unittest.main()
