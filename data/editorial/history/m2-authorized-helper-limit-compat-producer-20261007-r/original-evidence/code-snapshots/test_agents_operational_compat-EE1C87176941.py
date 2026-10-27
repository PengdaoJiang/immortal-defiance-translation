"""Exact byte boundary for the one authorized legacy AGENTS successor."""

from __future__ import annotations

import hashlib
import importlib.util
import unittest
from pathlib import Path


JOB = Path(__file__).resolve().parents[1]
PROJECT = Path(r".")
REVIEWED_AFTER = PROJECT / "build/cli-construction/legacy-assets-core-compat-20261004-a/job-01/candidate/after/AGENTS.md"
LIVE_AGENTS = PROJECT / "AGENTS.md"
MODULE_PATH = JOB / "candidate/m2_recovery_successor.py"
SPEC = importlib.util.spec_from_file_location("m2_recovery_successor_candidate", MODULE_PATH)
assert SPEC is not None and SPEC.loader is not None
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class AuthorizedAgentsCompatibilityTests(unittest.TestCase):
    def setUp(self):
        self.reviewed = REVIEWED_AFTER.read_bytes()
        self.live = LIVE_AGENTS.read_bytes()

    def test_locked_pre_reviewed_successor_still_matches(self):
        self.assertEqual(hashlib.sha256(self.reviewed).hexdigest().upper(), "8DE8BF93BDF59AEE9A98BFC83B8EF8EB185C1EC67D4BBA843FFE98D274411FB5")
        self.assertTrue(MODULE._legacy_live_target_matches("AGENTS.md", self.reviewed, self.reviewed))

    def test_exact_authorized_operational_successor_matches(self):
        self.assertEqual(hashlib.sha256(self.live).hexdigest().upper(), "6BC8D9B1797D3D1E103A7297526D8BE58E6FA67D3B415C62B67251969B72985F")
        projected = MODULE._legacy_authorized_agents_operational_successor(self.reviewed)
        self.assertEqual(projected, self.live)
        self.assertTrue(MODULE._legacy_live_target_matches("AGENTS.md", self.reviewed, self.live))

    def test_unrelated_byte_drift_and_other_paths_are_rejected(self):
        drifted = self.live.replace(b"TP is completed translation-oriented", b"TP is completed translation-oriented!", 1)
        self.assertNotEqual(drifted, self.live)
        self.assertFalse(MODULE._legacy_live_target_matches("AGENTS.md", self.reviewed, drifted))
        self.assertFalse(MODULE._legacy_live_target_matches("docs/editorial/codex-governance.md", self.reviewed, self.live))


if __name__ == "__main__":
    unittest.main()
