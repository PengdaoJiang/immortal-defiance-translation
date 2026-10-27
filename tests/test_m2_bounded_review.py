"""Bounded-review contracts; synthetic task IDs never represent acceptance."""
import copy
import json
import unittest
from unittest import mock
import test_m2_external_route as fixtures
import test_m2_external_foundation as foundation_fixtures

p = fixtures.p


class BoundedReviewTests(unittest.TestCase):
    setUp = fixtures.ExternalRouteTests.setUp

    def project(self, review_records, adjudication_records=None):
        report = self.fx.validate()
        self.assertTrue(report['valid'], report['errors'])
        document = self.fx.project(report)
        rows = self.fx.receipts[-3:]
        if adjudication_records is None:
            adjudication_records = [dict(row, disposition='accepted') for row in review_records]
        for index, (key, records) in enumerate((('group_reviews', review_records), ('group_adjudications', adjudication_records)), 1):
            row = rows[index]
            path = self.fx.root / row['output_path']
            artifact = p.load_json(path)
            artifact[key] = records
            artifact['producer_output_sha256' if index == 1 else 'review_output_sha256'] = rows[index-1]['output_sha256']
            row['input_sha256'] = rows[index-1]['output_sha256']
            self.fx.write(path, artifact)
            row['output_sha256'] = p.sha256_bytes(path.read_bytes())
        self.fx.tsv(self.fx.registry, p.TASK_RECEIPT_HEADER, self.fx.receipts)
        return p.validate_m2_nomenclature_snapshot(report, self.fx.critical, snapshot_path=self.fx.snapshot, receipt_path=self.fx.registry)

    def record(self, group=None, **fields):
        group = group or self.fx.group
        return dict(group_id=group['group_id'], record_sha256=p.canonical_payload_sha256(group), disposition='pass', **fields)

    def test_unchecked_negative_omitted_and_partial_negative_scope(self):
        for records in ([], [self.record(checked_input_ids=['TP-001'])]):
            with self.subTest(records=records):
                self.fx.receipts = []
                result = self.project(records)
                self.assertTrue(result['complete'], result['errors'])

    def test_every_positive_group_and_input_needs_review(self):
        for mode in ('reuse', 'new-research'):
            self.fx.receipts = []
            self.fx.add_external(mode)
            for records in ([], [self.record(checked_input_ids=['TP-001'])]):
                with self.subTest(mode=mode, records=records):
                    self.fx.receipts = self.fx.receipts[:3]
                    result = self.project(records)
                    self.assertFalse(result['complete'])
                    self.assertIn('coverage', '\n'.join(result['errors']))

    def test_checked_negative_needs_exact_adjudication_scope(self):
        checked = self.record(checked_input_ids=['TP-001'])
        for adjudication in ([], [dict(checked, disposition='accepted', checked_input_ids=['item:NOM-000001'])]):
            with self.subTest(adjudication=adjudication):
                self.fx.receipts = []
                result = self.project([checked], adjudication)
                self.assertFalse(result['complete'])
                self.assertIn('coverage', '\n'.join(result['errors']))

    def test_identity_change_cannot_use_negative_exemption(self):
        for change in ('declared', 'kind'):
            with self.subTest(change=change):
                self.fx.receipts = []
                if change == 'declared':
                    self.fx.group['identity_change'] = True
                else:
                    self.fx.group['identity_change'] = False
                    self.fx.item['kind'] = 'ordinary-noun'
                self.fx.sync()
                self.assertFalse(self.project([])['complete'])
                self.fx.receipts = []
                result = self.project([self.record()])
                self.assertTrue(result['complete'], result['errors'])

    def test_historical_merge_cannot_use_negative_exemption(self):
        other = dict(self.fx.item, item_id='NOM-000002', zh_form='王林')
        self.fx.item['research_status'] = 'deprecated'
        self.fx.tables['items'].append(other)
        new_group = dict(copy.deepcopy(self.fx.group), group_id='M2-SCREEN-002', input_ids=['item:NOM-000002'], item_ids=['NOM-000002'])
        self.fx.group.update(mode='historical-exit', item_ids=[], destination='NOM-000002', identity_change=False)
        self.fx.screening['dispositions'].append(new_group)
        self.fx.sync()
        self.assertFalse(self.project([])['complete'])
        self.fx.receipts = []
        result = self.project([self.record()])
        self.assertTrue(result['complete'], result['errors'])

    def test_group_and_sample_missing_duplicate_unknown_hash_are_rejected(self):
        record = self.record()
        for records in ([record, record], [dict(record, group_id='M2-SCREEN-UNKNOWN')],
                        [dict(record, record_sha256='0'*64)],
                        [dict(record, checked_input_ids=[])],
                        [dict(record, checked_input_ids=['TP-001', 'TP-001'])],
                        [dict(record, checked_input_ids=['TP-999'])]):
            with self.subTest(records=records):
                self.fx.receipts = []
                self.assertFalse(self.project(records)['complete'])

    def test_mixed_pool_keeps_positive_complete_and_negative_unlisted(self):
        self.fx.add_external()
        negative = dict(copy.deepcopy(self.fx.group), group_id='M2-SCREEN-002', input_ids=['TP-001'], mode='no-additional-external', item_ids=[], required_claim_ids=[])
        self.fx.group['input_ids'] = ['item:NOM-000001']
        self.fx.screening['dispositions'].append(negative)
        self.fx.sync()
        result = self.project([self.record()])
        self.assertTrue(result['complete'], result['errors'])

    def test_unchanged_historical_exit_may_be_unlisted(self):
        historical = dict(self.fx.item, item_id='NOM-000002', zh_form='王林', research_status='deprecated')
        for index in range(2):
            path = self.fx.root/self.fx.locks[index]['path']
            self.fx.tsv(path, p.NOMENCLATURE_TABLE_SCHEMAS['items'], [self.fx.item, historical])
            self.fx.locks[index].update(self.fx.ref(path))
        self.fx.tables['items'].append(historical)
        history_group = dict(copy.deepcopy(self.fx.group), group_id='M2-SCREEN-HISTORY', input_ids=['item:NOM-000002'],
                             mode='historical-exit', item_ids=[], local_anchors=[], destination='retained-history')
        self.fx.screening['dispositions'].append(history_group)
        self.fx.sync()
        result = self.project([])
        self.assertTrue(result['complete'], result['errors'])

    def test_fingerprint_tracks_current_screening_not_historical_compatibility_tree(self):
        # Keep every read and generated test file under the fixture root.
        empty = self.fx.root/'empty.json'
        self.fx.write(empty, {})
        config = {key:'absent.txt' for key in ('cleaning_log_path','source_path','patches_path')}
        compatibility = self.fx.root/'data/governance/incidents/M0-M2-EXTERNAL-COMPATIBILITY-20261003.json'
        readable = self.fx.root/'technical.md'
        readable.write_text('initial', encoding='utf-8')
        technical = self.fx.root/'technical.json'
        self.fx.write(technical, {'readable_evidence': self.fx.ref(readable)})
        self.fx.write(compatibility, {'technical_evidence':[{'artifact':self.fx.ref(technical)}]})
        with mock.patch.object(p,'GATE_PATH',empty), mock.patch.object(p,'DELIVERY_GATE_PATH',empty), mock.patch.object(p,'LOCAL_MASTER_CHECKSUMS_PATH',empty):
            for target in (self.fx.nom/'input-dispositions.json', self.fx.root/'tp.json'):
                with self.subTest(path=target.name):
                    before = p.build_input_fingerprint(config)
                    original = target.read_bytes()
                    target.write_bytes(original + b' ')
                    self.assertNotEqual(before, p.build_input_fingerprint(config))
                    target.unlink()
                    self.assertNotEqual(before, p.build_input_fingerprint(config))
                    target.write_bytes(original)
            before = p.build_input_fingerprint(config)
            for target in (readable, technical, compatibility):
                original = target.read_bytes()
                target.write_bytes(original + b' ')
                self.assertEqual(before, p.build_input_fingerprint(config))
                target.unlink()
                self.assertEqual(before, p.build_input_fingerprint(config))
                target.write_bytes(original)


class PolicyCompatibilityTests(unittest.TestCase):
    setUp = fixtures.ExternalRouteTests.setUp
    foundation = foundation_fixtures.ExternalFoundationTests.foundation
    compatibility = foundation_fixtures.ExternalFoundationTests.compatibility

    def policy(self):
        self.foundation()
        relative = 'data/editorial/history/M0-M2-EXTERNAL-COMPATIBILITY-20261003-C8CDA1AE412E330DEA90633D1596D8227765236F74C2BB85245C825A96489E8F.json'
        old_path = foundation_fixtures.CANDIDATE/relative
        destination = self.fx.root/relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(old_path.read_bytes())
        old = p.load_json(old_path)
        for row in old['technical_evidence']:
            source = foundation_fixtures.PROJECT/row['artifact']['path']
            target = self.fx.root/row['artifact']['path']
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(source.read_bytes())
            readable_ref = p.load_json(source)['readable_evidence']
            readable = self.fx.root/readable_ref['path']
            readable.write_bytes((foundation_fixtures.PROJECT/readable_ref['path']).read_bytes())
        # Preserve actual fixed prior identity; only new technical records are synthetic.
        self.compat['before_milestones'] = old['before_milestones']
        before = self.fx.root/old['before_milestones']['path']
        before.parent.mkdir(parents=True, exist_ok=True)
        before.write_bytes((foundation_fixtures.PROJECT/old['before_milestones']['path']).read_bytes())
        self.compat['policy_predecessor'] = self.fx.ref(destination)
        subject = p.canonical_payload_sha256({k:v for k,v in self.compat.items() if k not in {'technical_evidence','notes'}})
        for index,row in enumerate(self.compat['technical_evidence']):
            path = self.fx.root/row['artifact']['path']
            doc = p.load_json(path)
            doc['subject_sha256'] = subject
            if index:
                doc['producer_output_sha256'] = self.compat['technical_evidence'][0]['artifact']['sha256']
            self.fx.write(path,doc)
            row['artifact'] = self.fx.ref(path)
        self.fx.write(self.compat_path,self.compat)

    def test_policy_update_keeps_prior_proof_and_both_technical_chains(self):
        self.policy()
        result = self.compatibility()
        self.assertTrue(result['valid'],result['errors'])
        self.assertFalse(result['new_literary_acceptance'])
        self.assertFalse(result['m1_re_signed'])
        self.assertEqual(self.fx.receipts,self.historical_receipts)

    def test_policy_missing_new_c_and_prior_drift_are_rejected(self):
        self.policy()
        original = copy.deepcopy(self.compat)
        self.compat['technical_evidence'] = self.compat['technical_evidence'][:1]
        self.fx.write(self.compat_path,self.compat)
        with self.assertRaisesRegex(p.PipelineError,'technical evidence'):
            self.compatibility()
        self.fx.write(self.compat_path,original)
        prior_path = self.fx.root/original['policy_predecessor']['path']
        prior_path.write_bytes(prior_path.read_bytes()+b' ')
        with self.assertRaisesRegex(p.PipelineError,'drifted'):
            self.compatibility()

    def test_policy_prior_technical_evidence_drift_is_rejected(self):
        self.policy()
        old = p.load_json(self.fx.root/self.compat['policy_predecessor']['path'])
        ref = old['technical_evidence'][1]['artifact']
        path = self.fx.root/ref['path']
        path.write_bytes(path.read_bytes()+b' ')
        with self.assertRaisesRegex(p.PipelineError,'drifted'):
            self.compatibility()


if __name__ == '__main__':
    unittest.main()
