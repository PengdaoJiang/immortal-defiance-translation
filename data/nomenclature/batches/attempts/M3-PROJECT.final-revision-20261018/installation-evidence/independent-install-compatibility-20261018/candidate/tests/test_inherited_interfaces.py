"""Synthetic protocol tests only; never real project receipts or M2 proof."""
import copy
import json
import tempfile
import unittest
from pathlib import Path

from test_promotion_representation import Fixture, JOB, p, write_json
import test_literary_carrier_compatibility as old_tests


def refresh(f):
    write_json(f.root / f.paths[0], f.producer)
    ph = p.sha256_bytes((f.root / f.paths[0]).read_bytes())
    f.review['producer_output_sha256'] = ph
    write_json(f.root / f.paths[1], f.review)
    ch = p.sha256_bytes((f.root / f.paths[1]).read_bytes())
    f.adjudication['review_output_sha256'] = ch
    write_json(f.root / f.paths[2], f.adjudication)
    ah = p.sha256_bytes((f.root / f.paths[2]).read_bytes())
    for index, digest in enumerate((ph, ch, ah)):
        f.receipts[index]['output_sha256'] = digest
        if index:
            f.receipts[index]['input_sha256'] = (ph, ch)[index - 1]
    f.write_registry()


def inherit(f, *, pinyin=False):
    current = f.receipts[0]['task_id']
    old_author = current if pinyin else '/root/test_only_historical_producer'
    if not pinyin:
        f.declaration['producer_task_id'] = old_author
        if hasattr(f, 'carrier'):
            f.carrier['producer_task_id'] = old_author
            f.carrier_path.write_text(json.dumps(f.carrier) + '\n', encoding='utf-8')
            f.attachments[0]['sha256'] = p.sha256_bytes(f.carrier_path.read_bytes())
    f.prior_path = f.root / 'data/test-only-historical-P.json'
    f.prior = copy.deepcopy(f.producer)
    f.prior['producer_task_id'] = old_author
    write_json(f.prior_path, f.prior)
    f.old_receipt = copy.deepcopy(f.receipts[0])
    f.old_receipt.update(receipt_id='RCP-20261013-8999', task_id=old_author,
        output_path=f.prior_path.relative_to(f.root).as_posix(), output_sha256=p.sha256_bytes(f.prior_path.read_bytes()),
        created_at='2026-10-13T00:00:00Z', notes='Synthetic historical P only; not project evidence.')
    f.receipts.append(f.old_receipt)
    f.producer.update(producer_task_id=current, context_policy='full-context',
        current_producer_confirmation={'confirmed': True, 'exact_unsigned_input_sha256': f.old_receipt['output_sha256']},
        final_binding_and_inheritance={
            'unchanged_valid_literary_reasoning_and_all_voice_conditions_directly_inherited': True,
            'actual_prior_P': {'path': f.old_receipt['output_path'], 'sha256': f.old_receipt['output_sha256'], 'bytes': f.prior_path.stat().st_size},
            'actual_prior_receipts_not_new_signatures': [copy.deepcopy(f.old_receipt)],
        })
    f.review['item_reviews'][0].update(reason='Synthetic current C explicitly adopts this exact inherited item and its conditions.', current_P_pointer='/item_records/0')
    f.adjudication['item_adjudications'][0].update(reason='Synthetic current A explicitly adopts the current P and C exact carrier.', current_P_pointer='/item_records/0', current_C_pointer='/item_reviews/0')
    refresh(f)
    return f


def refreeze_prior(f):
    write_json(f.prior_path, f.prior)
    digest = p.sha256_bytes(f.prior_path.read_bytes())
    f.old_receipt['output_sha256'] = digest
    f.producer['final_binding_and_inheritance']['actual_prior_P']['sha256'] = digest
    f.producer['final_binding_and_inheritance']['actual_prior_P']['bytes'] = f.prior_path.stat().st_size
    f.producer['final_binding_and_inheritance']['actual_prior_receipts_not_new_signatures'] = [copy.deepcopy(f.old_receipt)]


class InheritedInterfaceTests(unittest.TestCase):
    def fixture(self, **kwargs):
        tmp = tempfile.TemporaryDirectory(prefix='inherited-interface-test-', dir=JOB)
        self.addCleanup(tmp.cleanup)
        return Fixture(Path(tmp.name), **kwargs)

    def legacy(self, form=False):
        f = old_tests.CarrierCompatibilityTests.structural(self, True) if form else self.fixture()
        f.freeze()
        return inherit(f)

    def structured(self):
        f = old_tests.PinyinSourceTests.fixture(self)
        n2 = f.record['n2_correspondence']
        del n2['justification']
        source = next(iter(f.source_metadata.values()))
        enpr = f.tables['english-precedents'][0]
        n2['source_applications'] = [{
            'producer_task_id': '/root/test_only_promotion_producer', 'item_id': f.item['item_id'],
            'precedent_id': enpr['precedent_id'], 'english_form': enpr['english_form'], 'source_id': source['source_id'],
            'source_language': source['language'], 'source_kind': source['source_kind'], 'accessed_at': source['accessed_at'],
            'existing_evidence_type': 'analytical-equivalent', 'N2_disposition': 'proper-name-pinyin-route',
            'retain_source_ids': n2['source_ids'][:], 'ENPR_row_unchanged': True,
            'source_role': 'Synthetic spelling standard only.', 'application': 'Synthetic explicit surname order/spacing application.',
            'not_claimed': 'No professional English lexical or full-name attestation.', 'source_locator': 'Synthetic exact standard section.',
            'access_claim': 'Synthetic inherited access only, no external visit.',
        }]
        f.freeze()
        return inherit(f, pinyin=True)

    def blocked(self, f):
        result = f.run()
        self.assertEqual(result['accepted_m3_batches'], 0, result)
        self.assertFalse(result['accepted_promotion_representations'], result)
        self.assertFalse(f.artifacts().get('pinyin_source_routes'), result)
        return result

    def test_exact_historical_author_and_form_carrier_remain_unmodified(self):
        for form in (False, True):
            f = self.legacy(form)
            before = copy.deepcopy(f.record)
            result = f.run()
            self.assertEqual(result['accepted_m3_batches'], 1, result)
            self.assertEqual(result['canonical_promotions'], 1, result)
            self.assertEqual(f.record, before)
            self.assertEqual(result['accepted_promotion_representations'][f.item['item_id']]['promotion_representation']['producer_task_id'], f.old_receipt['task_id'])
            self.assertFalse(result['valid'])  # Missing unrelated M2/N0 test context.

    def test_structured_application_accepted_unchanged_without_english_attestation(self):
        f = self.structured()
        before = copy.deepcopy(f.record['n2_correspondence'])
        result = f.run()
        self.assertEqual(result['accepted_m3_batches'], 1, result)
        self.assertIn(f.item['item_id'], f.artifacts()['pinyin_source_routes'])
        self.assertEqual(f.record['n2_correspondence'], before)
        self.assertEqual(result['qualified_professional_english_records'], 0)
        self.assertEqual(result['attested_professional_english_forms'], 0)
        self.assertFalse(result['valid'])

    def test_arbitrary_old_or_current_author_is_not_a_history_allowlist(self):
        for kind in ('unregistered', 'different-prior-author', 'root-author', 'current-P-author'):
            f = self.legacy()
            if kind == 'unregistered': f.receipts.remove(f.old_receipt)
            elif kind == 'different-prior-author': f.declaration['producer_task_id'] = '/root/test_only_unrelated_old_author'
            elif kind == 'root-author':
                f.prior['producer_task_id'] = '/root/test_only_unrelated_old_author'; refreeze_prior(f)
            else: f.producer['producer_task_id'] = '/root/test_only_wrong_current_author'
            refresh(f)
            self.blocked(f)

    def test_missing_explicit_inheritance_or_exact_locked_prior_is_rejected(self):
        for kind in ('no-confirmation', 'no-flag', 'no-history-row', 'hash', 'bytes', 'scope', 'item', 'REND'):
            f = self.legacy()
            binding = f.producer['final_binding_and_inheritance']
            if kind == 'no-confirmation': del f.producer['current_producer_confirmation']
            elif kind == 'no-flag': binding['unchanged_valid_literary_reasoning_and_all_voice_conditions_directly_inherited'] = False
            elif kind == 'no-history-row': binding['actual_prior_receipts_not_new_signatures'] = []
            elif kind == 'hash': binding['actual_prior_P']['sha256'] = '0' * 64
            elif kind == 'bytes': f.prior_path.write_bytes(f.prior_path.read_bytes() + b'\n')
            else:
                if kind == 'scope': f.prior['batch_id'] = 'M3-N2N4-OTHER-TEST-ONLY'
                elif kind == 'item': f.prior['item_records'][0]['item_id'] = 'NOM-999999'
                else: f.prior['item_records'][0]['selected_rendering_id'] = 'REND-999999'
                refreeze_prior(f)
            refresh(f)
            self.blocked(f)

    def test_rehashed_changed_declaration_or_conditional_carrier_not_inherited(self):
        for kind in ('declaration', 'conditional', 'malformed-use'):
            f = self.legacy(form=kind == 'conditional')
            if kind == 'declaration': f.declaration['conditions_and_limits'] += ' Changed current text.'
            elif kind == 'conditional':
                f.carrier['local_limit'] += ' Changed current conditions.'
                f.carrier_path.write_text(json.dumps(f.carrier) + '\n', encoding='utf-8')
                f.attachments[0]['sha256'] = p.sha256_bytes(f.carrier_path.read_bytes())
            else: f.record['actual_uses'] = 'not an object'
            refresh(f)
            self.blocked(f)

    def test_same_historical_identity_cannot_escape_current_chain_or_dispositions(self):
        for kind in ('C-reason', 'A-reason', 'C-pointer', 'A-pointer', 'A-disposition', 'A-status', 'missing-C', 'same-identity'):
            f = self.legacy()
            if kind == 'C-reason': f.review['item_reviews'][0]['reason'] = ''
            elif kind == 'A-reason': f.adjudication['item_adjudications'][0]['reason'] = ''
            elif kind == 'C-pointer': f.review['item_reviews'][0]['current_P_pointer'] = '/item_records/1'
            elif kind == 'A-pointer': f.adjudication['item_adjudications'][0]['current_C_pointer'] = '/item_reviews/1'
            elif kind == 'A-disposition': f.adjudication['item_adjudications'][0]['disposition'] = 'rework-required'
            elif kind == 'A-status': f.receipts[2]['status'] = 'rework-required'
            elif kind == 'same-identity': f.receipts[2]['task_id'] = f.receipts[0]['task_id']
            refresh(f)
            if kind == 'missing-C':
                del f.receipts[1]; f.write_registry()
            self.blocked(f)

    def test_caller_forged_historical_receipt_cannot_override_actual_registry(self):
        f = self.legacy()
        actual = p.validate_task_receipts(f.registry)
        forged = copy.deepcopy(actual)
        forged['by_id'][f.old_receipt['receipt_id']]['task_id'] = '/root/test_only_fake_history'
        report = f.artifacts(receipts=forged)
        self.assertTrue(report['errors'])
        self.assertFalse(report['promotion_representations'])

    def test_nonempty_array_without_explicit_application_never_authorizes(self):
        for key in ('source_role', 'application', 'not_claimed', 'source_locator', 'access_claim'):
            f = self.structured()
            # Even a fully rehashed inherited/current test chain does not make
            # a missing application/limit into evidence.
            f.record['n2_correspondence']['source_applications'][0][key] = ''
            f.prior['item_records'][0]['n2_correspondence'] = copy.deepcopy(f.record['n2_correspondence'])
            refreeze_prior(f); refresh(f)
            self.blocked(f)

    def test_structured_tuple_author_source_and_ENPR_transplants_rejected(self):
        fields = ('item_id', 'producer_task_id', 'precedent_id', 'english_form', 'source_id', 'source_language', 'source_kind', 'accessed_at', 'existing_evidence_type', 'N2_disposition')
        for key in fields:
            f = self.structured()
            f.record['n2_correspondence']['source_applications'][0][key] += '-wrong'
            f.prior['item_records'][0]['n2_correspondence'] = copy.deepcopy(f.record['n2_correspondence'])
            refreeze_prior(f); refresh(f)
            self.blocked(f)

    def test_structured_arrays_require_exact_source_set_not_duplicates_or_scalars(self):
        for kind in ('empty', 'scalar', 'duplicate', 'retained', 'unchanged-claim'):
            f = self.structured()
            apps = f.record['n2_correspondence']['source_applications']
            if kind == 'empty': apps.clear()
            elif kind == 'scalar': apps[0] = 'Not an application object'
            elif kind == 'duplicate': apps.append(copy.deepcopy(apps[0]))
            elif kind == 'retained': apps[0]['retain_source_ids'] = ['SRC-UNRELATED']
            else: apps[0]['ENPR_row_unchanged'] = False
            f.prior['item_records'][0]['n2_correspondence'] = copy.deepcopy(f.record['n2_correspondence'])
            refreeze_prior(f); refresh(f)
            self.blocked(f)


if __name__ == '__main__':
    unittest.main(verbosity=2)
