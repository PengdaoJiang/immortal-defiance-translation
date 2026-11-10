"""Pure reads of the real V05 freeze; mutations never leave memory.

No new P/C/A, receipt acceptance, preparation, QA or installation is performed.
The harness supplies the candidate governance and successor modules explicitly.
"""
from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path
import unittest

from scripts import pipeline_governance as governance
import v05_successor_receiver as receiver


ABSENT = object()
# External evidence runner supplies its explicit --repo here before tests run.
ROOT = Path(__file__).resolve().parents[1]
PRODUCER = '/root/continue_m6_reading/produce_v05_volume'
LOCK = 'data/editorial/m6/v05/volume-producer-20261110/output-locks.json'
LOCK_SHA = 'de407859b3507eb1a346a47daadd0502ee845da6676b4d30bd42ed4230f337a1'


class FrozenV05FormatTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = (ROOT / LOCK).read_bytes()
        assert len(cls.raw) == 5565
        assert hashlib.sha256(cls.raw).hexdigest() == LOCK_SHA
        cls.document = json.loads(cls.raw)
        cls.subject = cls.document['candidate']['proposed_candidate_subject_sha256']
        cls.current = cls.document['candidate']['current_installed_subject_sha256']

    def parse(self, document, expected=PRODUCER):
        return governance._parse_dossier_subject_sha256(
            json.dumps(document), suffix='.json', expected_producer_task_id=expected)

    def mutate(self, path, value):
        document = copy.deepcopy(self.document)
        node = document
        for key in path[:-1]:
            node = node[key]
        if value is ABSENT:
            del node[path[-1]]
        else:
            node[path[-1]] = value
        return document

    def reject(self, document):
        self.assertIsNone(self.parse(document))
        with self.assertRaises((RuntimeError, ValueError, KeyError)):
            receiver.producer_freeze_fields(document, governance, PRODUCER)

    def test_real_frozen_bytes_and_successor_fields(self):
        self.assertEqual(self.parse(self.document), self.subject)
        self.assertEqual(self.parse(self.document, None), self.subject)
        self.assertIsNone(self.parse(self.document, '/root/wrong_producer'))
        self.assertEqual(governance.read_dossier_subject_sha256(ROOT / LOCK), self.subject)
        self.assertEqual(receiver.producer_freeze_fields(self.document, governance, PRODUCER), (
            self.document['frozen_at_utc'], self.current, self.subject))
        with self.assertRaises(RuntimeError):
            receiver.producer_freeze_fields(self.document, governance, '/root/wrong_producer')
        for ref in self.document['outputs']:
            raw = (ROOT / ref['path']).read_bytes()
            self.assertEqual(len(raw), ref['bytes'])
            self.assertEqual(hashlib.sha256(raw).hexdigest(), ref['sha256'])
        self.assertEqual((ROOT / LOCK).read_bytes(), self.raw)

    def test_role_stage_schema_status_and_acceptance_tampering(self):
        cases = [
            (('schema_version',), v) for v in (ABSENT, True, 1.0, 2, '1')
        ] + [
            (('role',), v) for v in (ABSENT, 'producer', 'legacy producer', 'counter-reviewer', 'adjudicator')
        ] + [
            (('stage',), v) for v in (ABSENT, 'M5', 'M7')
        ] + [
            (('status',), v) for v in (ABSENT, 'completed', 'first-frozen',
                'completed-and-first-frozen-producer-proposal; independent-whole-volume-C/A-and-formal-reception-pending')
        ] + [
            ((key,), value) for key in ('formal_installation', 'whole_volume_acceptance',
                'M6_acceptance', 'M7_started') for value in (ABSENT, True, 0, 'false')
        ]
        for path, value in cases:
            with self.subTest(path=path, value=value):
                document = self.mutate(path, value)
                document['subject_sha256'] = self.subject
                self.reject(document)

    def test_scope_order_membership_and_kind_are_bound(self):
        scope = self.document['scope']
        cases = [
            (('scope',), v) for v in (ABSENT, None, 'TR-V05', {})
        ] + [
            (('scope', key), value) for key in ('scope_id', 'kind', 'volume_id')
            for value in (ABSENT, None, 'TR-V01', 'V01', 'metadata')
        ] + [
            (('scope', 'source_unit_ids'), value) for value in (
                ABSENT, [], scope['source_unit_ids'][:-1],
                scope['source_unit_ids'][::-1], scope['source_unit_ids'] + ['SU-000457'],
                ['SU-000390'] + scope['source_unit_ids'][1:])
        ]
        for path, value in cases:
            with self.subTest(path=path, value=value):
                self.reject(self.mutate(path, value))
        self.reject(self.mutate(('scope', 'extra'), True))

    def test_actual_producer_outlet_and_full_read_confirmation(self):
        confirmation = self.document['author_confirmation']
        cases = [
            (('producer_task_id',), v) for v in (ABSENT, '', None, '/root/wrong_producer', PRODUCER + ' ')
        ] + [
            (('formal_outlet_task_id',), v) for v in (ABSENT, None, '/root/wrong_outlet')
        ] + [
            (('author_confirmation',), v) for v in (ABSENT, None, {}, '',
                confirmation.replace(PRODUCER, '/root/wrong_producer'),
                confirmation.replace('I read all 4267', 'I sampled 4267'),
                confirmation.replace('personally read back the complete exact four', 'sampled four'),
                confirmation.replace('before this first freeze.', 'after freezing.'),
                confirmation.replace('I confirm these exact bytes', 'I do not confirm these exact bytes'))
        ]
        for path, value in cases:
            with self.subTest(path=path, value=value):
                self.reject(self.mutate(path, value))
        document = copy.deepcopy(self.document)
        document['producer_confirmation'] = {'confirmed_by': PRODUCER}
        self.reject(document)

    def test_unfrozen_forged_or_non_utc_times_are_rejected(self):
        for value in (ABSENT, False, 1, 'true', None):
            with self.subTest(first_freeze=value):
                self.reject(self.mutate(('first_freeze',), value))
        for value in (ABSENT, None, '', 42, 'not-a-date', '2026-11-10T02:47:10',
                '2026-02-30T02:47:10Z', '2026-11-10T02:47:10+01:00',
                '2026-11-10 02:47:10Z', '2026-11-10T02:47:10.123456789Z',
                '2026-11-10T25:47:10Z', '9999-01-01T00:00:00Z'):
            with self.subTest(frozen_at_utc=value):
                self.reject(self.mutate(('frozen_at_utc',), value))
        document = self.mutate(('frozen_at_utc',), '2026-11-10T02:47:10.472048Z')
        self.assertEqual(self.parse(document), self.subject)

    def test_subject_fields_and_equal_or_conflicting_aliases(self):
        for key in ('proposed_candidate_subject_sha256', 'current_installed_subject_sha256'):
            for value in (ABSENT, None, 42, 'a' * 64, 'A' * 63, 'G' * 64):
                with self.subTest(key=key, value=value):
                    self.reject(self.mutate(('candidate', key), value))
        aliases = {'subject_sha256': self.subject, 'candidate_subject_sha256': self.subject,
                   'current_installed_subject_sha256': self.current, 'scope_id': 'TR-V05',
                   'first_frozen_at_utc': self.document['frozen_at_utc'], 'frozen': True}
        document = {**self.document, **aliases}
        self.assertEqual(self.parse(document), self.subject)
        self.assertEqual(receiver.producer_freeze_fields(document, governance, PRODUCER)[2], self.subject)
        for key in aliases:
            for value in (None, False, 'conflict', 'B' * 64):
                with self.subTest(alias=key, value=value):
                    self.reject({**document, key: value})
        for key in ('subject_sha256', 'candidate_subject_sha256'):
            self.reject(self.mutate(('candidate', key), self.subject))
        for candidate in (ABSENT, None, [], {}, {'subject_sha256': self.subject}):
            self.reject(self.mutate(('candidate',), candidate))

    def test_outputs_paths_duplicates_unknown_files_and_aliases(self):
        document = copy.deepcopy(self.document)
        document['output_files'] = copy.deepcopy(document['outputs'])
        self.assertEqual(self.parse(document), self.subject)
        document['output_files'][0]['sha256'] = 'A' * 64
        self.reject(document)
        for value in (ABSENT, [], None, {}, self.document['outputs'][:-1],
                self.document['outputs'] + [self.document['outputs'][0]]):
            with self.subTest(outputs=value):
                self.reject(self.mutate(('outputs',), value))
        for value in ('../outside.md', '/outside.md', 'data/unknown.md'):
            self.reject(self.mutate(('outputs', 0, 'path'), value))
        for value in (True, -1, '10'):
            self.reject(self.mutate(('outputs', 0, 'bytes'), value))

    def test_duplicate_root_and_nested_keys_cannot_downgrade_the_form(self):
        targets = ((self.document, 'role', 'producer'),
                   (self.document, 'candidate', {}),
                   (self.document, 'author_confirmation', ''),
                   (self.document, 'first_freeze', False),
                   (self.document['candidate'], 'proposed_candidate_subject_sha256', 'A' * 64),
                   (self.document['candidate'], 'current_installed_subject_sha256', 'B' * 64),
                   (self.document['scope'], 'scope_id', 'TR-V01'),
                   (self.document['scope'], 'source_unit_ids', []),
                   (self.document['outputs'][0], 'path', 'data/unknown.md'))
        for obj, key, conflict in targets:
            for value in (obj[key], conflict):
                for first in (False, True):
                    with self.subTest(key=key, value=value, first=first):
                        original = json.dumps(obj)
                        duplicate = json.dumps(key) + ': ' + json.dumps(value)
                        replacement = ('{' + duplicate + ', ' + original[1:] if first else
                                       original[:-1] + ', ' + duplicate + '}')
                        raw = json.dumps(self.document).replace(original, replacement, 1)
                        self.assertNotEqual(raw, json.dumps(self.document))
                        self.assertIsNone(governance._parse_dossier_subject_sha256(
                            raw, suffix='.json', expected_producer_task_id=PRODUCER))
                        # Reception Snapshot.doc uses the same duplicate-rejecting
                        # contract as this pure receiver JSON reader.
                        with self.assertRaises(RuntimeError):
                            receiver.js(raw)
        for constant in ('NaN', 'Infinity', '-Infinity'):
            raw = json.dumps(self.document)[:-1] + ', "extra": ' + constant + '}'
            self.assertIsNone(governance._parse_dossier_subject_sha256(raw, suffix='.json'))
            with self.assertRaises(ValueError):
                receiver.js(raw)

    def test_uncontrolled_metadata_keeps_canonical_but_controlled_dialect_cannot_fall_back(self):
        for value in (None, {}, [], 'unknown'):
            document = {'candidate': value, 'author_confirmation': 'unknown',
                        'subject_sha256': self.subject}
            self.assertEqual(self.parse(document), self.subject)
        document = copy.deepcopy(self.document)
        del document['candidate']['proposed_candidate_subject_sha256']
        document['candidate']['candidate_subject_sha256'] = self.subject
        document['subject_sha256'] = self.subject
        self.reject(document)
        self.reject(self.mutate(('unexpected_format',), 'unknown'))
        self.reject(self.mutate(('candidate', 'proposed_subject_sha256'), self.current))

    def test_legacy_v01_successor_fields_are_unchanged(self):
        path = ROOT / 'data/editorial/m6/v01/volume-producer-20261109/output-locks.json'
        raw = path.read_bytes()
        document = json.loads(raw)
        self.assertEqual(receiver.producer_freeze_fields(
            document, governance, document['producer_task_id']), (
                document['first_frozen_at_utc'], document['current_installed_subject_sha256'],
                document['candidate_subject_sha256']))
        self.assertEqual(path.read_bytes(), raw)

    def test_legacy_v02_v03_successor_fields_are_unchanged(self):
        for volume in ('v02', 'v03'):
            with self.subTest(volume=volume):
                path = ROOT / f'data/editorial/m6/{volume}/volume-producer-20261110/output-locks.json'
                raw = path.read_bytes()
                document = json.loads(raw)
                self.assertEqual(receiver.producer_freeze_fields(
                    document, governance, document['producer_task_id']), (
                        document['first_frozen_at_utc'], document['current_installed_subject_sha256'],
                        document['candidate_subject_sha256']))
                self.assertEqual(path.read_bytes(), raw)


if __name__ == '__main__':
    unittest.main()
