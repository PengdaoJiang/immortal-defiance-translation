"""Independent bounded review probes. Synthetic roles do not confer acceptance."""
import copy
import pathlib
import sys
import unittest
ROOT = pathlib.Path(__file__).resolve().parents[6]
sys.path[:0] = [str(ROOT), str(ROOT / 'scripts/optimized_translation')]
import mainline_bridge as b
import test_presentation as upstream


class SuccessorAdversarial(upstream.SuccessorTests):
    # Reuse setup/bind only, not inherited tests, so each case reaches the altered
    # frozen role after refreshing every affected direct lock edge.
    def rebind(self, path, value):
        old = self.s.evidence(path)
        new = self.s.put(path, value)
        def replace(obj):
            if isinstance(obj, dict):
                if all(obj.get(k) == old[k] for k in ('path', 'bytes', 'sha256')):
                    return copy.deepcopy(new)
                return {k: replace(v) for k, v in obj.items()}
            if isinstance(obj, list): return [replace(v) for v in obj]
            return obj
        # P-input -> P-root -> C-input -> C-root -> A-input, dependency order.
        order = ['fixture/P/input-locks.json', 'fixture/P/output-locks.json',
                 'fixture/C/input-locks.json', 'fixture/C/output-locks.json',
                 'fixture/A/input-locks.json']
        for other in order:
            if other == path: continue
            before = self.s.doc(other)
            after = replace(before)
            if before != after:
                self.rebind(other, after)
        self.a = replace(self.a)
        return new

    def test_counter_identity_alias_conflict(self):
        path = 'fixture/C/output-locks.json'; obj = self.s.doc(path)
        obj['task_id'] = '/root/some_other_counter'
        self.rebind(path, obj)
        with self.assertRaises(b.Rejected): self.bind()

    def test_producer_identity_alias_conflict(self):
        path = 'fixture/P/output-locks.json'; obj = self.s.doc(path)
        obj['task_id'] = '/root/some_other_producer'
        self.rebind(path, obj)
        with self.assertRaises(b.Rejected): self.bind()

    def test_C_false_instead_of_empty_pending(self):
        path = 'fixture/C/output-locks.json'; obj = self.s.doc(path)
        obj['pending_requirements'] = False
        self.rebind(path, obj)
        with self.assertRaises(b.Rejected): self.bind()

    def test_A_false_instead_of_empty_pending(self):
        self.a['pending_requirements'] = False
        with self.assertRaises(b.Rejected): self.bind()

    def test_float_zero_limit_rejected(self):
        self.a['extra_English_edits'] = 0.0
        with self.assertRaises(b.Rejected): self.bind()

    def test_false_A_output_size_rejected(self):
        self.a['outputs'][1]['bytes'] = False
        with self.assertRaises(b.Rejected): self.bind()

    def test_missing_C_selected_P_edge_despite_nested_mention(self):
        path = 'fixture/C/input-locks.json'; obj = self.s.doc(path)
        root = self.a['producer_output_lock']
        obj['selected_direct_inputs'] = [r for r in obj['selected_direct_inputs'] if r['path'] != root['path']]
        obj['incidental_mention'] = root
        self.rebind(path, obj)
        with self.assertRaises(b.Rejected): self.bind()

    def test_C_explicit_input_freeze_mismatch(self):
        path = 'fixture/C/output-locks.json'; obj = self.s.doc(path)
        obj['input_freeze_ref'] = dict(self.a['producer_output_lock'], sha256='0'*64)
        self.rebind(path, obj)
        with self.assertRaises(b.Rejected): self.bind()

    def test_duplicate_selected_direct_input(self):
        path = 'fixture/P/input-locks.json'; obj = self.s.doc(path)
        obj['selected_direct_inputs'].append(copy.deepcopy(obj['selected_direct_inputs'][0]))
        self.rebind(path, obj)
        with self.assertRaises(b.Rejected): self.bind()

    def test_changed_additional_visual_evidence_rejected(self):
        screenshot = self.s.put('fixture/screenshot.png', b'visual fixture')
        path = 'fixture/P/input-locks.json'; obj = self.s.doc(path)
        obj['selected_direct_inputs'].append(screenshot)
        self.rebind(path, obj)
        self.s.data[screenshot['path']] = b'changed visual fixture'
        with self.assertRaises(b.Rejected): self.bind()

    def test_rebinding_harness_valid_control(self):
        path = 'fixture/P/report.md'
        self.rebind(path, b'New independently locked fixture reasoning')
        self.bind()


# Do not rerun inherited cases: baseline has already passed separately.
for name in list(upstream.SuccessorTests.__dict__):
    if name.startswith('test_') and name not in SuccessorAdversarial.__dict__:
        setattr(SuccessorAdversarial, name, None)


class NativePolicyGap(unittest.TestCase):
    @unittest.expectedFailure
    def test_missing_domain_document_must_not_make_native_available(self):
        self.assertFalse(b.projection_policy('same','same',unit_document={})['native_projection_available'])

    @unittest.expectedFailure
    def test_empty_segment_projection_must_not_make_native_available(self):
        self.assertFalse(b.projection_policy('same','same',unit_document={'segments':[]})['native_projection_available'])


if __name__ == '__main__': unittest.main(verbosity=2)
