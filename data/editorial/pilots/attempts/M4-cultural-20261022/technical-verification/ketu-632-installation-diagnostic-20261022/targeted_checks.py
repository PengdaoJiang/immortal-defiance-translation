"""Checks for a one-value exact M0 matcher patch; never installs anything.

The candidate module is substituted only in this private test process for the
standard gate and permission imports. No validator return is mocked.
"""
from __future__ import annotations
import hashlib
import importlib.util
import io
import json
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode = True
BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[4]
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as p
from scripts import m2_recovery_successor as before

spec = importlib.util.spec_from_file_location("private_m0_candidate", BASE / "m2_recovery_successor.py")
candidate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(candidate)
sha = lambda raw: hashlib.sha256(raw).hexdigest().upper()
BA0 = "BA0C2ADEC5B97B7E117DE69FF13FD537B9F92A804ED4C5DFE3153928B8BDD930"
PROTECTED = [ROOT / "AGENTS.md", p.TASK_RECEIPTS_PATH, p.GATE_PATH,
             p.M2_NOMENCLATURE_SNAPSHOT_PATH, p.M3_NAMING_SNAPSHOT_PATH,
             p.PILOT_APPROVAL_PATH, p.STYLE_FREEZE_PATH, ROOT / "data/editorial/milestones.json",
             ROOT / "scripts/m2_recovery_successor.py", ROOT / "scripts/novel_pipeline.py",
             ROOT / "translation/en/units/SU-000002.json", ROOT / "translation/en/units/SU-000003.json"]
START = {path.relative_to(ROOT).as_posix(): sha(path.read_bytes()) for path in PROTECTED}
OUTCOMES = {}


def m5_rows():
    import csv
    with (ROOT / "data/alignment/status.tsv").open(encoding="utf-8-sig", newline="") as stream:
        return [row for row in csv.DictReader(stream, delimiter="\t")
                if row.get("source_unit_id") in {"SU-000002", "SU-000003"}]


M5_START = m5_rows()


class ExactRoutePatchChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.live = (ROOT / "AGENTS.md").read_bytes()
        if sha(cls.live) != BA0:
            raise AssertionError("current authorized AGENTS drifted")
        evidence = p.load_json(ROOT / "data/governance/incidents/M0-M2-LEGACY-ASSETS-COMPATIBILITY-20261004.json")
        row = next(row for row in evidence["file_transitions"] if row["path"] == "AGENTS.md")
        cls.reviewed = (ROOT / row["candidate_copy"]).read_bytes()
        cls.receipts = p.validate_task_receipts()
        if not cls.receipts["valid"]:
            raise AssertionError(cls.receipts["errors"])

    def test_exact_new_and_prior_versions(self):
        self.assertFalse(before._legacy_live_target_matches("AGENTS.md", self.reviewed, self.live))
        self.assertTrue(candidate._legacy_live_target_matches("AGENTS.md", self.reviewed, self.live))
        dispatch = before._legacy_authorized_agents_dispatch_successor(self.reviewed)
        self.assertEqual(sha(dispatch), "94026F6BECFB6150A1D9569C35EB06D28E7B05BB70D47D13F924BCD940012EB1")
        f7 = (ROOT / "build/native-construction/root-cultural-transfer-correction-20261018/before/AGENTS.md").read_bytes()
        self.assertEqual(sha(f7), "F7BFAC6D768D1E8A4BB10FC0DE45C91FD0CC117682955C7961867C4B771B3D9A")
        cultural = f7
        delta = ROOT / "build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/rules-v2/rules-exact-deltas.json"
        for operation in p.load_json(delta)["operations"]:
            if operation["path"] == "AGENTS.md":
                old, new = operation["before"].encode(), operation["after"].encode()
                self.assertEqual(cultural.count(old), 1)
                cultural = cultural.replace(old, new, 1)
        self.assertEqual(sha(cultural), "68D65327F7B1600D34AFD80BA55469C57191C9C64DA4D8A28A92509F03A07E66")
        for value in (self.reviewed, before._legacy_authorized_agents_operational_successor(self.reviewed), dispatch, f7, cultural):
            self.assertTrue(candidate._legacy_live_target_matches("AGENTS.md", self.reviewed, value))

    def test_unauthorized_mutations_wrong_path_and_predecessor_rejected(self):
        one_byte = bytes([self.live[0] ^ 1]) + self.live[1:]
        values = (one_byte, self.live + b"\n", b"\xef\xbb\xbf" + self.live,
                  self.live.replace(b"Never edit", b"May edit"),
                  self.live.replace(b"M6\xe2\x80\x93M7 production", b"M7 production"))
        for value in values:
            self.assertNotEqual(value, self.live)
            self.assertFalse(candidate._legacy_live_target_matches("AGENTS.md", self.reviewed, value))
        for path in ("docs/editorial/codex-governance.md", "data/editorial/milestones.json", "./AGENTS.md"):
            self.assertFalse(candidate._legacy_live_target_matches(path, self.reviewed, self.live))
        self.assertFalse(candidate._legacy_live_target_matches("AGENTS.md", self.reviewed + b"\n", self.live))

    def test_real_before_and_candidate_m0(self):
        with self.assertRaisesRegex(p.PipelineError, "live target differs.*AGENTS.md") as caught:
            before.m0_external_route_compatibility(p, None, self.receipts)
        OUTCOMES["before_m0_error"] = str(caught.exception)
        result = candidate.m0_external_route_compatibility(p, None, self.receipts)
        self.assertTrue(result["valid"])
        for flag in ("new_literary_acceptance", "m1_re_signed", "receipt_input_rewritten"):
            self.assertIs(result[flag], False)
        OUTCOMES["candidate_m0"] = result

    def test_real_standard_gate_and_english_permission(self):
        gate = p.load_json(p.GATE_PATH)
        decisions = p.validate_editorial_decisions(gate)
        old_locks = p.validate_gate_artifact_locks(gate, decisions)
        self.assertFalse(old_locks["verified"]["local_source_structure_policy_accepted"])
        self.assertFalse(p._m2_external_english_permission(p.M2_NOMENCLATURE_SNAPSHOT_PATH, p.TASK_RECEIPTS_PATH))
        with mock.patch.dict(sys.modules, {"scripts.m2_recovery_successor": candidate, "m2_recovery_successor": candidate}):
            locks = p.validate_gate_artifact_locks(gate, decisions)
            permission = p._m2_external_english_permission(p.M2_NOMENCLATURE_SNAPSHOT_PATH, p.TASK_RECEIPTS_PATH)
        self.assertTrue(locks["verified"]["local_source_structure_policy_accepted"])
        for key in ("chinese_nomenclature_research_completed", "english_naming_system_approved", "pilot_translation_approved", "style_guide_frozen"):
            self.assertTrue(locks["verified"][key])
        self.assertTrue(permission)
        OUTCOMES["before_gate"] = old_locks
        OUTCOMES["candidate_gate"] = locks
        OUTCOMES["candidate_english_permission"] = permission


if __name__ == "__main__":
    stream = io.StringIO()
    result = unittest.TextTestRunner(stream=stream, verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(ExactRoutePatchChecks))
    after = {path.relative_to(ROOT).as_posix(): sha(path.read_bytes()) for path in PROTECTED}
    data = {"tests_run": result.testsRun,
            "failures": [{"test": str(t), "traceback": text} for t, text in result.failures],
            "errors": [{"test": str(t), "traceback": text} for t, text in result.errors],
            "outcomes": OUTCOMES, "protected_before": START, "protected_after": after,
            "protected_files_unchanged": START == after,
            "m5_status_rows_before": M5_START, "m5_status_rows_after": m5_rows()}
    (BASE / "targeted-results.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (BASE / "targeted-tests.log").write_text(stream.getvalue(), encoding="utf-8")
    print(stream.getvalue())
    print(json.dumps({"tests_run": result.testsRun, "failures": len(result.failures), "errors": len(result.errors), "protected_files_unchanged": START == after}))
