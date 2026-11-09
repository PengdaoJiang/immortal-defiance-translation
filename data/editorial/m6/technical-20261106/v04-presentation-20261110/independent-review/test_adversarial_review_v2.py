"""Bounded follow-up: exact-blob policy and retained successor adversarial checks."""
import copy
import hashlib
import importlib.util
import json
import pathlib
import sys
import unittest
HERE = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('baseline_review', HERE / 'test_adversarial_review.py')
baseline = importlib.util.module_from_spec(spec)
spec.loader.exec_module(baseline)
b = baseline.b
SuccessorAdversarial = baseline.SuccessorAdversarial


def blob(raw):
    return hashlib.sha1(f'blob {len(raw)}\0'.encode() + raw).hexdigest()


class NativePolicyV2(unittest.TestCase):
    def setUp(self):
        self.document = {'schema_version': 1, 'source_unit_id': 'SU-000001',
                         'source_critical_sha256': 'A' * 64, 'status': 'draft',
                         'segments': [{'target_segment_id': 'SU-000001-T0001',
                                       'source_paragraph_ids': ['SU-000001-P0001'], 'en': 'AAAA'}]}
        self.raw = b.canonical(self.document)
        self.oid = blob(self.raw)
    def policy(self, document, raw, oid=None, projection=None, paths=()):
        oid = self.oid if oid is None else oid
        return b.projection_policy(oid, oid if projection is None else projection, paths,
                                   unit_document=document, unit_bytes=raw)
    def test_old_missing_partial_document_gap_closed(self):
        for document in (None, [], {}, {'segments': []}, {'segments': None}, {'segments': [None]}):
            with self.subTest(document=document):
                self.assertFalse(self.policy(document,self.raw)['native_projection_available'])
                raw=b.canonical(document)
                self.assertFalse(self.policy(document,raw,blob(raw))['native_projection_available'])
    def test_exact_selected_control(self):
        result = self.policy(self.document,self.raw)
        self.assertTrue(result['native_projection_available'])
        self.assertIsNone(result['reason'])
    def test_unrelated_valid_same_length_unit_and_raw(self):
        unrelated=copy.deepcopy(self.document); unrelated['segments'][0]['en']='BBBB'
        other=b.canonical(unrelated)
        self.assertEqual(len(other),len(self.raw)); self.assertNotEqual(blob(other),self.oid)
        self.assertFalse(self.policy(unrelated,self.raw)['native_projection_available'])
        self.assertFalse(self.policy(unrelated,other)['native_projection_available'])
        self.assertFalse(self.policy(self.document,other,blob(other))['native_projection_available'])
        # A newly and explicitly selected other document is legitimately available.
        self.assertTrue(self.policy(unrelated,other,blob(other))['native_projection_available'])
    def test_identical_semantics_wrong_selected_byte_version(self):
        other=json.dumps(self.document,ensure_ascii=False,indent=2).encode()
        self.assertNotEqual(blob(other),self.oid)
        self.assertFalse(self.policy(self.document,other)['native_projection_available'])
        self.assertTrue(self.policy(self.document,other,blob(other))['native_projection_available'])
    def test_malformed_nonfinite_duplicate_and_unicode_raw_fail_unavailable(self):
        malformed=[b'{broken',b'[]',b'null',b'NaN',b'{"schema_version":1,"schema_version":1}',b'\xff']
        for raw in malformed:
            with self.subTest(raw=raw):
                self.assertFalse(self.policy(self.document,raw,blob(raw))['native_projection_available'])
    def test_invalid_shapes_in_selected_exact_raw(self):
        mutations=[lambda d:d.update(schema_version=True),lambda d:d.update(segments=[]),
                   lambda d:d.update(source_critical_sha256='a'*64),lambda d:d.update(extra=True),
                   lambda d:d['segments'][0].update(en=False),lambda d:d['segments'][0].update(notes=False),
                   lambda d:d['segments'][0].update(source_paragraph_ids=['SU-000002-P0001']),
                   lambda d:d['segments'][0].update(target_segment_id='SU-000001-T0002')]
        for mutation in mutations:
            document=copy.deepcopy(self.document);mutation(document);raw=b.canonical(document)
            self.assertFalse(self.policy(document,raw,blob(raw))['native_projection_available'])
    def test_presentation_present_even_invalid_is_unavailable(self):
        for carrier in (None,{},False,{'spans':[]}):
            document=copy.deepcopy(self.document);document['segments'][0]['presentation']=carrier
            raw=b.canonical(document)
            result=self.policy(document,raw,blob(raw))
            self.assertFalse(result['native_projection_available'])
            self.assertEqual(result['reason'],'native_presentation_carrier_not_supported')
    def test_no_bytes_or_projection_identity_or_pending_path_shortcut(self):
        for paths in (['/segments/0/en'],False,None,{},''):
            self.assertFalse(self.policy(self.document,self.raw,paths=paths)['native_projection_available'])
        self.assertFalse(self.policy(self.document,None)['native_projection_available'])
        self.assertFalse(self.policy(self.document,self.raw,projection='0'*40)['native_projection_available'])
        self.assertFalse(self.policy(self.document,self.raw,oid='same',projection='same')['native_projection_available'])


if __name__=='__main__': unittest.main(verbosity=2)
