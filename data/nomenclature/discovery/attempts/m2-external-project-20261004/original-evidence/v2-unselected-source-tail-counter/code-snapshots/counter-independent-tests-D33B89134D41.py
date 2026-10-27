"""Incremental independent C checks; synthetic fixtures stay below this job.

Load the local P-test copy only for fixtures and the in-memory combined patch.
Do not execute real literary fixtures or validate the actual full pool.
"""
import csv
import hashlib
import importlib.util
import io
import json
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode = True
JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[3]
P_JOB = ROOT / 'build/cli-construction/resume-m2-v2-unselected-source-tail-20261004-l/job-01'
spec = importlib.util.spec_from_file_location('local_tail_tests', JOB / 'test-source-tail.py')
t = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = t
spec.loader.exec_module(t)
p = t.p


def protected():
    values = t.protected()
    manifest = json.loads((P_JOB / 'sha256.json').read_text(encoding='utf-8'))
    for name in [*manifest['files'], 'sha256.json', 'prompt.txt', 'request.json', 'stdout.jsonl', 'stderr.log', 'result.md']:
        path = P_JOB / name
        values[path.relative_to(ROOT).as_posix()] = t.sha(path)
    return values


BEFORE = protected()


class IndependentTailTests(t.TailTests):
    def require_invalid(self, text=None):
        self.fx.sync()
        report = self.fx.validate()
        self.assertFalse(report['valid'], report['errors'])
        if text:
            self.assertIn(text, '\n'.join(report['errors']))
        return report

    def test_c_nom_claim_wrong_item(self):
        self.prepare_inherited()
        self.fx.tables['chinese-origins'][0]['item_id'] = 'NOM-999999'
        self.require_invalid('required cultural evidence is absent or not attached')

    def test_c_selected_status_not_supported(self):
        self.prepare_inherited()
        self.fx.tables['chinese-origins'][0]['status'] = 'superseded'
        self.require_invalid('required cultural evidence is absent or not attached')

    def test_c_member_claims_cannot_drop_selected(self):
        _, member = self.prepare_inherited()
        member['claim_ids'] = []
        self.require_invalid('inherited claim membership differs')

    def test_c_member_input_redirect(self):
        _, member = self.tp()
        member['input_ids'] = ['item:NOM-000001']
        self.require_invalid('input membership differs')

    def test_c_tp_false_negative_mode(self):
        group, _ = self.tp()
        group['mode'] = 'no-additional-external'
        self.require_invalid('only valid for adopted external claims')

    def test_c_tp_without_chain(self):
        group, _ = self.prepare_transaction('tp')
        del group['inherited_chain']
        self.resync_group()
        with self.assertRaisesRegex(p.PipelineError, 'complete current Chinese evidence'):
            self.assemble()

    def test_c_pca_predecessor_locks_and_distinct_ids(self):
        cases = [('counter_review', 'locks_producer_sha256'),
                 ('adjudication', 'locks_counter_review_sha256')]
        for role, field in cases:
            with self.subTest(role=role):
                group, _ = self.prepare_inherited()
                group['inherited_chain'][role][field] = '0' * 64
                self.require_invalid('does not lock')
        group, _ = self.prepare_inherited()
        chain = group['inherited_chain']
        chain['adjudication']['task_id'] = chain['producer']['task_id']
        self.require_invalid('three distinct task_id')

    def test_c_each_pca_artifact_lock(self):
        for role in ('producer', 'counter_review', 'adjudication'):
            with self.subTest(role=role):
                group, _ = self.prepare_inherited()
                path = self.fx.root / group['inherited_chain'][role]['artifact']['path']
                path.write_bytes(path.read_bytes() + b' C fixture drift')
                self.require_invalid()

    def test_c_complete_false_negative_rewrite_stales_project(self):
        group, _ = self.prepare_transaction()
        group.update(mode='no-additional-external', required_claim_ids=[])
        del group['inherited_chain']
        self.resync_group()
        self.mutate_sources(lambda rows: rows.pop())
        # Historical source is now legitimately outside current known-source
        # checking, but the changed disposition cannot reuse the old PROJECT.
        with self.assertRaisesRegex(p.PipelineError, 'subject_sha256|complete screening'):
            self.assemble()

    def test_c_project_checked_input_omission(self):
        group, _ = self.prepare_inherited()
        report = self.fx.validate()
        record = dict(group_id=group['group_id'], record_sha256=p.canonical_payload_sha256(group),
                      checked_input_ids=[], disposition='pass')
        snap = self.project_with_reviews(report, [record])
        self.assertFalse(snap['complete'])
        self.assertIn('coverage', '\n'.join(snap['errors']))

    def test_c_nominherited_selected_missing_source(self):
        self.fx.add_external('new-research')
        self.fx.source_rows = []
        self.require_invalid("unknown source_id 'SRC-TEST-CULTURE'")

    def legacy_equivalence(self, missing):
        self.fx.add_external()
        self.fx.manifest.pop('acceptance_profile')
        self.fx.manifest.pop('screening_evidence')
        self.fx.manifest['schema_version'] = 1
        if missing:
            self.fx.source_rows = []
        self.fx.sync()
        manifest = p.load_json(self.fx.nom / 'manifest.json')
        manifest.pop('screening_evidence')
        self.fx.write(self.fx.nom / 'manifest.json', manifest)
        with mock.patch.object(p, 'validate_nomenclature', t.frozen_validate):
            before = self.fx.validate()
        after = self.fx.validate()
        self.assertEqual(before, after)
        if missing:
            self.assertIn("unknown source_id 'SRC-TEST-CULTURE'", '\n'.join(after['errors']))
        else:
            self.assertNotIn('unknown source_id', '\n'.join(after['errors']))

    def test_c_non_v2_known_source_full_report_equal(self):
        self.legacy_equivalence(False)

    def test_c_non_v2_unknown_source_full_report_equal(self):
        self.legacy_equivalence(True)

    def test_c_historical_field_changes_all_stale_subject(self):
        prepare = self.prepare_inherited
        def prepare_history():
            group, member = prepare()
            history = self.unknown_history()
            history[0]['evidence_receipt_id'] = 'SYNTHETIC-OLD-RECEIPT'
            self.fx.sync()
            return group, member
        with mock.patch.object(self, 'prepare_inherited', side_effect=prepare_history):
            self.prepare_transaction()
        self.assertTrue(self.assemble()['snapshot_complete'])
        path = self.candidate / 'nomenclature/chinese-origins.tsv'
        original = path.read_bytes()
        changes = dict(source_id='SRC-HISTORY-CHANGED', status='superseded',
                       claim_text='合成历史字段变更', evidence_receipt_id='SYNTHETIC-OTHER-RECEIPT')
        for field, value in changes.items():
            with self.subTest(field=field):
                rows = list(csv.DictReader(io.StringIO(original.decode('utf-8')), delimiter='\t'))
                rows[-1][field] = value
                self.fx.tsv(path, p.NOMENCLATURE_TABLE_SCHEMAS['chinese-origins'], rows)
                with self.assertRaisesRegex(p.PipelineError, 'subject_sha256'):
                    self.assemble()
        path.write_bytes(original)
        self.assertTrue(self.assemble()['snapshot_complete'])


class IndependentRealProjection(unittest.TestCase):
    def test_c_recompute_tail_without_prior_audit_selection(self):
        projection = json.loads((JOB / 'source-tail-projection.json').read_text(encoding='utf-8'))
        draft = ROOT / 'build/cli-construction/root-m2-combined-20261004-m'
        # Keep only permitted historical fields. No historical prose or receipt
        # text is emitted or used as a current research interpretation.
        with (draft / 'nomenclature/chinese-origins.tsv').open(encoding='utf-8', newline='') as stream:
            claims = [{key: row[key] for key in ('claim_id','item_id','source_id','status')}
                      for row in csv.DictReader(stream, delimiter='\t')]
        by_claim = {row['claim_id']: row for row in claims}
        groups = json.loads((draft / 'nomenclature/input-dispositions.json').read_text(encoding='utf-8'))['dispositions']
        selected_claims = {key for group in groups for key in group['required_claim_ids']}
        selected_sources = {by_claim[key]['source_id'] for key in selected_claims}
        selected_sources.update(claim['source_id'] for group in groups
            for member in group.get('inherited_chain', {}).get('members', [])
            for claim in member['external_claims'])
        raw = (draft / 'research/sources.tsv').read_bytes()
        # Independent raw record slicing; line_num tracks CSV multiline cells.
        lines = raw.splitlines(keepends=True)
        parser = csv.reader(io.StringIO(raw.decode('utf-8'), newline=''), delimiter='\t')
        records = []
        start = 0
        for values in parser:
            records.append((values, b''.join(lines[start:parser.line_num])))
            start = parser.line_num
        self.assertEqual(b''.join(record for _, record in records), raw)
        column = records[0][0].index('source_id')
        formal = (ROOT / 'data/research/sources.tsv').read_bytes()
        formal_values = list(csv.reader(io.StringIO(formal.decode('utf-8'), newline=''), delimiter='\t'))
        self.assertEqual(len(formal_values), 75)
        self.assertEqual([values for values, _ in records[:75]], formal_values)
        self.assertEqual(b''.join(record for _, record in records[:75]), formal)
        appended = records[75:]
        unselected = [(values, record) for values, record in appended if values[column] not in selected_sources]
        self.assertEqual(len(unselected), 17)
        ids = {values[column] for values, _ in unselected}
        self.assertEqual(ids, {row['source_id'] for row in projection['removals']})
        self.assertFalse(ids & selected_sources)
        self.assertFalse(ids & {values[column] for values in formal_values[1:]})
        observed = []
        for deletion in projection['removals']:
            key = deletion['source_id']
            record = next(record for values, record in unselected if values[column] == key)
            self.assertEqual(hashlib.sha256(record).hexdigest().upper(), deletion['before_raw_record_sha256'])
            refs = [row for row in claims if row['source_id'] == key]
            self.assertEqual([{k: row[k] for k in ('claim_id','item_id','status')} for row in refs], deletion['historical_references'])
            self.assertTrue(all(row['claim_id'] not in selected_claims for row in refs))
            observed.extend(refs)
        self.assertEqual(sum(row['status']=='supported' for row in observed), 16)
        self.assertEqual(sum(row['status']=='superseded' for row in observed), 2)
        after = b''.join(record for values, record in records if values[column] not in ids)
        self.assertEqual(hashlib.sha256(after).hexdigest().upper(), projection['candidate_sources_sha256'])
        self.assertTrue(after.startswith(formal))
        self.assertEqual(len(records)-1-17, 823)
        self.assertEqual(t.sha(draft / 'nomenclature/chinese-origins.tsv'), projection['input_hashes']['build/cli-construction/root-m2-combined-20261004-m/nomenclature/chinese-origins.tsv'])


def main():
    suite = unittest.TestSuite()
    loader = unittest.defaultTestLoader
    for name in loader.getTestCaseNames(IndependentTailTests):
        if name.startswith('test_c_'):
            suite.addTest(IndependentTailTests(name))
    suite.addTests(loader.loadTestsFromTestCase(IndependentRealProjection))
    log = io.StringIO()
    result = unittest.TextTestRunner(stream=log, verbosity=2).run(suite)
    after = protected()
    summary = dict(tests_run=result.testsRun, failures=len(result.failures), errors=len(result.errors),
                   successful=result.wasSuccessful(), protected_inputs_unchanged=BEFORE==after,
                   protected_before=BEFORE, protected_after=after, log=log.getvalue(),
                   limits='Independent C synthetic boundary checks and ID/item/source/status-only real projection. No actual full-pool validation, installation or acceptance.')
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0 if result.wasSuccessful() and BEFORE==after else 1


if __name__ == '__main__':
    raise SystemExit(main())
