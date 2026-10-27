"""Exact M0 route compatibility review; private results, no formal writes.

Only the formal AGENTS read_bytes view is replaced in candidate simulations.
Every other read and the complete compatibility validator remain real.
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
from scripts import m2_recovery_successor as current

IMPLEMENTATION = ROOT / "build/native-construction/root-cultural-transfer-correction-20261018/rules-compatibility-implementation"
OLD_PATH = IMPLEMENTATION / "before/m2_recovery_successor.py"
DELTA_PATH = ROOT / "build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/rules-v2/rules-exact-deltas.json"
M4_PATH = ROOT / "build/native-construction/root-cultural-transfer-correction-20261018/before/AGENTS.md"
AGENTS_PATH = ROOT / "AGENTS.md"
EXPECTED_M4 = "F7BFAC6D768D1E8A4BB10FC0DE45C91FD0CC117682955C7961867C4B771B3D9A"
EXPECTED_NEW = "68D65327F7B1600D34AFD80BA55469C57191C9C64DA4D8A28A92509F03A07E66"
READ_BYTES = Path.read_bytes
READ_TEXT = Path.read_text
READ_SET: set[Path] = set()
OUTCOMES: dict = {}
PROTECTED = [AGENTS_PATH, p.TASK_RECEIPTS_PATH, p.M2_NOMENCLATURE_SNAPSHOT_PATH,
             p.M3_NAMING_SNAPSHOT_PATH, p.PILOT_APPROVAL_PATH, p.STYLE_FREEZE_PATH,
             p.GATE_PATH, ROOT / "scripts/novel_pipeline.py", ROOT / "scripts/m2_recovery_successor.py"]
BEFORE = {str(path.relative_to(ROOT)): hashlib.sha256(READ_BYTES(path)).hexdigest().upper() for path in PROTECTED}


def sha(raw):
    return hashlib.sha256(raw).hexdigest().upper()


def traced_bytes(path):
    READ_SET.add(path.resolve())
    return READ_BYTES(path)


def traced_text(path, *args, **kwargs):
    READ_SET.add(path.resolve())
    return READ_TEXT(path, *args, **kwargs)


spec = importlib.util.spec_from_file_location("independent_pre_cultural_route", OLD_PATH)
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)


class ExactCompatibilityChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with mock.patch.object(Path, "read_bytes", traced_bytes), mock.patch.object(Path, "read_text", traced_text):
            cls.m4 = M4_PATH.read_bytes()
            if sha(cls.m4) != EXPECTED_M4 or AGENTS_PATH.read_bytes() != cls.m4:
                raise AssertionError("formal/current M4 prestate drifted")
            delta_raw = DELTA_PATH.read_bytes()
            if sha(delta_raw) != "405B78ABE14AF8D2149DF670629DB45C58E1172219E6746EE010B05C1D1280D7":
                raise AssertionError("rules delta drifted")
            operations = [row for row in json.loads(delta_raw)["operations"] if row["path"] == "AGENTS.md"]
            if len(operations) != 2:
                raise AssertionError("AGENTS operation scope drifted")
            cls.rebuilt = cls.m4
            for operation in operations:
                before, after = operation["before"].encode("utf-8"), operation["after"].encode("utf-8")
                if cls.rebuilt.count(before) != 1:
                    raise AssertionError("delta before is not exact and unique")
                cls.rebuilt = cls.rebuilt.replace(before, after, 1)
            evidence = p.load_json(ROOT / "data/governance/incidents/M0-M2-LEGACY-ASSETS-COMPATIBILITY-20261004.json")
            cls.reviewed = (ROOT / next(x for x in evidence["file_transitions"] if x["path"] == "AGENTS.md")["candidate_copy"]).read_bytes()
            cls.receipts = p.validate_task_receipts()
            if not cls.receipts["valid"]:
                raise AssertionError(cls.receipts["errors"])
            # The real M0 audit is built once. It is not an M2 acceptance reuse proof.
            cls.audit = current._legacy_rebuild_audit(p)
        OUTCOMES["reconstruction"] = {"operations": len(operations), "old_sha256": sha(cls.m4),
                                      "candidate_sha256": sha(cls.rebuilt), "candidate_bytes": len(cls.rebuilt)}

    def full_check(self, module, *, candidate=None):
        def view(path):
            READ_SET.add(path.resolve())
            if candidate is not None and path.resolve() == AGENTS_PATH.resolve():
                return candidate
            return READ_BYTES(path)
        with mock.patch.object(Path, "read_bytes", view), mock.patch.object(Path, "read_text", traced_text):
            return module.m0_external_route_compatibility(p, self.audit, self.receipts)

    def assert_technical_only(self, result):
        self.assertTrue(result["valid"])
        for key in ("new_literary_acceptance", "m1_re_signed", "receipt_input_rewritten"):
            self.assertIs(result[key], False)

    def test_reconstructed_hash_and_all_prior_versions(self):
        self.assertEqual(sha(self.rebuilt), EXPECTED_NEW)
        dispatch = current._legacy_authorized_agents_dispatch_successor(self.reviewed)
        self.assertEqual(sha(dispatch), "94026F6BECFB6150A1D9569C35EB06D28E7B05BB70D47D13F924BCD940012EB1")
        versions = [self.reviewed, current._legacy_authorized_agents_operational_successor(self.reviewed), dispatch, self.m4]
        for raw in versions:
            with self.subTest(sha256=sha(raw)):
                self.assertTrue(current._legacy_live_target_matches("AGENTS.md", self.reviewed, raw))
                self.assertTrue(old._legacy_live_target_matches("AGENTS.md", self.reviewed, raw))
        self.assertFalse(old._legacy_live_target_matches("AGENTS.md", self.reviewed, self.rebuilt))
        self.assertTrue(current._legacy_live_target_matches("AGENTS.md", self.reviewed, self.rebuilt))

    def test_additional_byte_and_semantic_edits_fail_closed(self):
        cases = [self.rebuilt + b"\n", b"\xef\xbb\xbf" + self.rebuilt,
                 self.rebuilt.replace(b"\n", b"\r\n"),
                 self.rebuilt.replace(b"M5\xe2\x80\x93M7 production", b"M6\xe2\x80\x93M7 production"),
                 self.rebuilt.replace(b"Never edit", b"May edit"),
                 self.rebuilt.replace(b"not permission for unreviewed global replacement", b"permission for unreviewed global replacement")]
        for raw in cases:
            with self.subTest(sha256=sha(raw)):
                self.assertNotEqual(raw, self.rebuilt)
                self.assertFalse(current._legacy_live_target_matches("AGENTS.md", self.reviewed, raw))

    def test_wrong_path_and_drifted_predecessor_fail_closed(self):
        for path in ("docs/editorial/codex-governance.md", "data/editorial/milestones.json", "./AGENTS.md", "agents.md"):
            with self.subTest(path=path):
                self.assertFalse(current._legacy_live_target_matches(path, self.reviewed, self.rebuilt))
        for prior in (self.reviewed + b"\n", self.reviewed.replace(b"Never edit", b"May edit")):
            self.assertNotEqual(prior, self.reviewed)
            self.assertFalse(current._legacy_live_target_matches("AGENTS.md", prior, self.rebuilt))

    def test_full_current_formal_m0_compatibility(self):
        result = self.full_check(current)
        self.assert_technical_only(result)
        OUTCOMES["actual_current_m0"] = result

    def test_full_old_module_rejects_candidate(self):
        with self.assertRaisesRegex(p.PipelineError, "live target differs.*AGENTS.md") as caught:
            self.full_check(old, candidate=self.rebuilt)
        OUTCOMES["old_module_simulated_candidate_rejection"] = str(caught.exception)

    def test_full_new_module_accepts_exact_candidate_view_only(self):
        result = self.full_check(current, candidate=self.rebuilt)
        self.assert_technical_only(result)
        OUTCOMES["simulated_exact_candidate_m0"] = result

    def test_full_new_module_rejects_extra_byte_candidate(self):
        with self.assertRaisesRegex(p.PipelineError, "live target differs.*AGENTS.md") as caught:
            self.full_check(current, candidate=self.rebuilt + b"\n")
        OUTCOMES["simulated_extra_byte_rejection"] = str(caught.exception)


if __name__ == "__main__":
    stream = io.StringIO()
    result = unittest.TextTestRunner(stream=stream, verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(ExactCompatibilityChecks))
    after = {str(path.relative_to(ROOT)): sha(READ_BYTES(path)) for path in PROTECTED}
    data = {"tests_run": result.testsRun,
            "failures": [{"test": str(test), "traceback": trace} for test, trace in result.failures],
            "errors": [{"test": str(test), "traceback": trace} for test, trace in result.errors],
            "outcomes": OUTCOMES, "formal_before": BEFORE, "formal_after": after,
            "protected_formal_files_unchanged": BEFORE == after,
            "observed_real_read_paths": sorted(path.relative_to(ROOT).as_posix() for path in READ_SET if path.is_relative_to(ROOT))}
    (BASE / "independent-results.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (BASE / "independent-tests.log").write_text(stream.getvalue(), encoding="utf-8")
    print(stream.getvalue())
    print(json.dumps({"tests_run": result.testsRun, "failures": len(result.failures), "errors": len(result.errors),
                      "protected_formal_files_unchanged": BEFORE == after, "outcomes": list(OUTCOMES)}, ensure_ascii=False))
