"""Test scoped dispatch and unchanged original evaluator statement semantics."""
import ast
import sys
import subprocess
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as p, m5_bounded_freeze as b

class Sentinel(Exception): pass
class DispatchTests(unittest.TestCase):
    def test_m5_alternate_evidence_uses_original_run_build(self):
        with patch.object(p, 'run_build', side_effect=Sentinel) as call:
            with self.assertRaises(Sentinel):
                p.command_freeze_stage(SimpleNamespace(stage='M5', m3_evidence_commit='abc123'))
            call.assert_called_once_with(quiet=True, m3_evidence_commit_oid='abc123')
    def test_m6_default_uses_bounded_not_global(self):
        with patch.object(b, 'prepare_m6', side_effect=Sentinel) as prepared, patch.object(p, 'run_build') as global_build:
            with self.assertRaises(Sentinel):
                p.command_freeze_stage(SimpleNamespace(stage='M6', m3_evidence_commit=None))
            prepared.assert_called_once(); global_build.assert_not_called()
    def test_m6_alternate_evidence_keeps_explicit_global_route(self):
        with patch.object(p, 'run_build', side_effect=Sentinel) as call:
            with self.assertRaises(Sentinel):
                p.command_freeze_stage(SimpleNamespace(stage='M6', m3_evidence_commit='abc123'))
            call.assert_called_once_with(quiet=True, m3_evidence_commit_oid='abc123')
    def test_m5_default_uses_bounded_not_global(self):
        with patch.object(b, 'prepare', side_effect=Sentinel) as prepared, patch.object(p, 'run_build') as global_build:
            with self.assertRaises(Sentinel):
                p.command_freeze_stage(SimpleNamespace(stage='M5', m3_evidence_commit=None))
            prepared.assert_called_once(); global_build.assert_not_called()
    def test_extracted_m5_original_statements_unchanged(self):
        baseline = ROOT.parent/'baseline/scripts/novel_pipeline.py'
        if baseline.is_file():
            original_source = baseline.read_text(encoding='utf-8')
        else:
            try:
                original_source = subprocess.check_output(
                    ["git", "-C", str(ROOT), "show", "f26565635bd34db32db4b5543f86ccb5627872df:scripts/novel_pipeline.py"],
                    stderr=subprocess.DEVNULL, text=True, encoding='utf-8')
            except (OSError, subprocess.CalledProcessError):
                self.skipTest("Exact f265656 M5 evaluator baseline is not available in Git")
        old = ast.parse(original_source)
        new = ast.parse((ROOT/'scripts/novel_pipeline.py').read_text(encoding='utf-8'))
        original = next(n for n in old.body if isinstance(n, ast.FunctionDef) and n.name=='evaluate_milestones')
        extracted = next(n for n in new.body if isinstance(n, ast.FunctionDef) and n.name=='_evaluate_m5_stage')
        def assign_name(n):
            if isinstance(n, ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0], ast.Name): return n.targets[0].id
        start=next(i for i,n in enumerate(original.body) if assign_name(n)=='draft_machine_facts')
        end=next(i for i,n in enumerate(original.body) if assign_name(n)=='bilingual_machine_facts')
        permitted = ast.parse('if stable_historical_progress and m5_historical and m5_snapshot["complete"]:\n'
                              '    totals = m5_snapshot["replayed_totals"]\n').body[0]
        permitted_dump = ast.dump(permitted, include_attributes=False)
        current = [ast.dump(n, include_attributes=False) for n in extracted.body[1:-1]]
        self.assertEqual(current.count(permitted_dump), 1)
        current.remove(permitted_dump)
        self.assertEqual([ast.dump(n, include_attributes=False) for n in original.body[start:end]], current)

class StatusRaceTests(unittest.TestCase):
    def test_approval_read_is_exact_guarded_bytes_and_drift_rejected(self):
        import json
        import tempfile
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp); (root/'translation/en/units').mkdir(parents=True)
            approval=root/'approval.json'; approval.write_bytes(('{"version":"old"}').encode('utf-8'))
            snapshot=root/'snapshot.json'; snapshot.write_bytes(('{"status":"not-started"}').encode('utf-8'))
            gate=root/'gate.json'; gate.write_bytes(('{}').encode('utf-8'))
            delivery_path=root/'delivery.json'; delivery_path.write_bytes(('{}').encode('utf-8'))
            archive=root/'archive.zip'
            with patch.object(p,'ROOT',root), patch.object(p,'FULL_DRAFT_APPROVAL_PATH',approval), \
                 patch.object(p,'M5_TARGET_SNAPSHOT_PATH',snapshot), patch.object(p,'M5_TARGET_ARCHIVE_PATH',archive), \
                 patch.object(p,'GATE_PATH',gate), patch.object(p,'DELIVERY_GATE_PATH',delivery_path):
                guard=b.ReadGuard(p); guard.record_units(); seen=[]; original=guard.add
                def racing_add(name, expected=None):
                    raw=original(name,expected)
                    if name=='approval.json': approval.write_bytes(('{"version":"new"}').encode('utf-8'))
                    return raw
                guard.add=racing_add
                prepared=SimpleNamespace(guard=guard,upstream_row={'state':'accepted','evidence_digest':'F'*64},critical='A'*64,
                    corpus=SimpleNamespace(),translation={'metadata':{}},issues={})
                gate_locks={'verified':{},'states':{}}
                delivery={'decisions':{},'artifact_locks':gate_locks}
                with patch.object(b,'prepare',return_value=prepared), \
                     patch.object(b,'_watch_receipts',side_effect=lambda pp,gg,doc:seen.append(doc)), \
                     patch.object(p,'load_json',return_value={'artifact_locks':{}}), \
                     patch.object(p,'validate_editorial_decisions',return_value={}), \
                     patch.object(p,'validate_gate_artifact_locks',return_value=gate_locks), \
                     patch.object(p,'validate_delivery_gate',return_value=delivery), \
                     patch.object(p,'validate_milestone_contract',return_value={'milestones':[]}), \
                     patch.object(p,'validate_translation_volume_plan',return_value={}), \
                     patch.object(p,'build_translation_volume_rollup',return_value={'totals':{}}), \
                     patch.object(p,'_evaluate_m5_stage',return_value=({'state':'in_progress'},{},{})):
                    with self.assertRaises(p.PipelineError): p._command_bounded_m5_status()
                self.assertEqual(seen,[{'version':'old'}])


if __name__ == '__main__':
    unittest.main()
