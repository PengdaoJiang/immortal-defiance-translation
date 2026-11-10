"""Shared-reader selector regressions; no P/C/A or receiver execution.

This file can live directly in repository tests/. External evidence runners
must supply their explicit repository root as this module's ROOT value.
"""
import copy
import json
from pathlib import Path
import unittest

from scripts import pipeline_governance as candidate

ROOT = Path(__file__).resolve().parents[1]

SUBJECT = 'A' * 64
PRODUCER = '/root/continue_m6_reading/produce_v05_volume'
WHOLE_ROLE = 'actual whole-volume literary producer'
NEW_STATUS = ('frozen Producer proposal; independent whole-volume counter-review and '
              'adjudication pending; not installed or accepted')


def parse(module, doc, expected=None):
    return module._parse_dossier_subject_sha256(json.dumps(doc), suffix='.json',
                                              expected_producer_task_id=expected)


def retained(volume):
    date = '20261109' if volume == 'v01' else '20261110'
    return json.loads((ROOT / f'data/editorial/m6/{volume}/volume-producer-{date}/output-locks.json').read_bytes())


class SelectorRegressionTests(unittest.TestCase):
    def test_exact_ten_independent_review_cases_keep_their_expected_subjects(self):
        cases = [('canonical baseline', {'subject_sha256': SUBJECT})]
        cases.extend((f'canonical + ordinary {key}', {'subject_sha256': SUBJECT, key: value})
                     for key, value in (
                         ('author_confirmation', 'I confirm this bounded dossier.'),
                         ('first_freeze', True), ('frozen_at_utc', '2026-11-09T12:00:00Z'),
                         ('candidate', {'current_installed_subject_sha256': 'B' * 64}),
                         ('candidate', {'proposed_candidate_subject_sha256': 'B' * 64})))
        v01 = retained('v01')
        cases.append(('real V01 unchanged', v01))
        cases.extend((f'real V01 in-memory + {key}', {**v01, key: value}) for key, value in (
            ('author_confirmation', 'Additional ordinary note.'), ('first_freeze', True),
            ('frozen_at_utc', v01['first_frozen_at_utc'])))
        self.assertEqual(len(cases), 10)
        for name, doc in cases:
            with self.subTest(case=name):
                expected = doc.get('subject_sha256', doc.get('candidate_subject_sha256'))
                self.assertEqual(parse(candidate, doc), expected)

    def test_ordinary_metadata_preserves_shared_reader_contract_across_old_shapes(self):
        legacy = {'stage': 'M6', 'scope_id': 'TR-META', 'role': 'producer', 'frozen': True,
                  'producer_confirmation': 'Existing old confirmation.',
                  'candidate_subject_sha256': SUBJECT,
                  'outputs': [{'path': 'data/old.md', 'sha256': 'B' * 64}]}
        bases = [({'subject_sha256': SUBJECT}, None), (legacy, '/root/receipt'),
                 *((retained(volume), None) for volume in ('v01', 'v02', 'v03'))]
        extras = [
            *({key: value} for key in ('author_confirmation', 'first_freeze', 'frozen_at_utc')
              for value in (None, False, True, 'ordinary metadata', {}, [])),
            *({'candidate': value} for value in (
                {'current_installed_subject_sha256': 'B' * 64},
                {'proposed_candidate_subject_sha256': 'B' * 64},
                {'current_installed_subject_sha256': 'B' * 64,
                 'proposed_candidate_subject_sha256': 'C' * 64})),
            {'author_confirmation': 'ordinary', 'first_freeze': True,
             'frozen_at_utc': '2026-11-09T12:00:00Z'},
        ]
        for index, (base, expected) in enumerate(bases):
            for extra in extras:
                with self.subTest(base=index, extra=extra):
                    doc = {**base, **extra}
                    subject = base.get('subject_sha256', base.get('candidate_subject_sha256'))
                    self.assertEqual(parse(candidate, doc, expected), subject)

    def test_v05_scope_alone_does_not_reserve_ordinary_canonical_metadata(self):
        scope = {'scope_id': 'TR-V05', 'kind': 'volume', 'volume_id': 'V05'}
        for role in (None, 'producer', 'ordinary dossier'):
            for extra in (
                    {'author_confirmation': 'ordinary'}, {'first_freeze': True},
                    {'frozen_at_utc': '2026-11-09T12:00:00Z'},
                    {'candidate': {'current_installed_subject_sha256': 'B' * 64,
                                   'proposed_candidate_subject_sha256': 'C' * 64}}):
                doc = {'subject_sha256': SUBJECT, 'scope': scope, **extra}
                if role is not None:
                    doc['role'] = role
                with self.subTest(role=role, extra=extra):
                    self.assertEqual(parse(candidate, doc), SUBJECT)

    def test_controlled_new_format_cannot_fall_back_when_selector_fields_are_removed(self):
        real = retained('v05')
        subject = real['candidate']['proposed_candidate_subject_sha256']
        cases = [
            ('without status', ('status',)),
            ('without candidate', ('candidate',)),
            ('without status and candidate', ('status', 'candidate')),
            ('without actual producer', ('producer_task_id',)),
            ('without author', ('author_confirmation',)),
            ('without scope', ('scope',)),
            ('without role', ('role',)),
        ]
        for name, removed in cases:
            doc = copy.deepcopy(real)
            for key in removed:
                del doc[key]
            # Canonical and old aliases cannot turn a damaged identified new
            # freeze into a legacy success.
            doc['subject_sha256'] = doc['candidate_subject_sha256'] = subject
            doc['frozen'] = True
            with self.subTest(case=name):
                self.assertIsNone(parse(candidate, doc, PRODUCER))
        for role, producer in (('producer', '/root/wrong'), ('legacy producer', '/root/wrong')):
            doc = {**real, 'role': role, 'producer_task_id': producer,
                   'subject_sha256': subject, 'candidate_subject_sha256': subject,
                   'frozen': True, 'producer_confirmation': 'Legacy-looking fallback.'}
            self.assertIsNone(parse(candidate, doc, PRODUCER))
        # Unique new status plus the retained scope is still controlled when
        # both author and actual identity are wrong, even after role tampering.
        doc = {**real, 'role': 'producer', 'producer_task_id': '/root/wrong',
               'author_confirmation': 'wrong', 'subject_sha256': subject,
               'candidate_subject_sha256': subject, 'frozen': True,
               'producer_confirmation': 'Legacy-looking fallback.'}
        self.assertIsNone(parse(candidate, doc, PRODUCER))

    def test_raw_controlled_markers_cannot_be_duplicate_downgraded(self):
        real = retained('v05')
        real['subject_sha256'] = real['candidate']['proposed_candidate_subject_sha256']
        for key, replacement in (
                ('status', 'completed-and-first-frozen-producer-proposal; '
                 'independent-whole-volume-C/A-and-formal-reception-pending'),
                ('producer_task_id', '/root/wrong'),
                ('author_confirmation', 'ordinary metadata'),
                ('role', 'producer')):
            for first in (False, True):
                raw = json.dumps(real)
                duplicate = json.dumps(key) + ': ' + json.dumps(replacement)
                raw = ('{' + duplicate + ', ' + raw[1:] if first else
                       raw[:-1] + ', ' + duplicate + '}')
                with self.subTest(key=key, first=first):
                    self.assertIsNone(candidate._parse_dossier_subject_sha256(
                        raw, suffix='.json', expected_producer_task_id=PRODUCER))
