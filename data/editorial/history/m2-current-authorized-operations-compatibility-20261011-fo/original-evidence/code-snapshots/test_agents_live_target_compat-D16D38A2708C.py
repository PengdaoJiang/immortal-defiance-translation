"""Focused, read-only regression tests for the M2 AGENTS live-target matcher."""
from __future__ import annotations

import hashlib
import importlib.util
import sys
import unittest
from pathlib import Path

JOB = Path(__file__).resolve().parents[1]
ROOT = next(parent for parent in JOB.parents if (parent / "scripts" / "m2_recovery_successor.py").is_file())
REVIEWED = ROOT / "build/cli-construction/legacy-assets-core-compat-20261004-a/job-01/candidate/after/AGENTS.md"
LIVE = ROOT / "AGENTS.md"
EXPECTED_REVIEWED_SHA256 = "8DE8BF93BDF59AEE9A98BFC83B8EF8EB185C1EC67D4BBA843FFE98D274411FB5"
EXPECTED_LIVE_SHA256 = "94026F6BECFB6150A1D9569C35EB06D28E7B05BB70D47D13F924BCD940012EB1"

spec = importlib.util.spec_from_file_location(
    "m2_recovery_successor_isolated",
    JOB / "candidate" / "m2_recovery_successor_isolated.py",
)
assert spec is not None and spec.loader is not None
compat = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = compat
spec.loader.exec_module(compat)


def sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest().upper()


def section(text: str, heading: str) -> str:
    start = text.index(heading)
    end = text.find("\n## ", start + len(heading))
    return text[start:] if end < 0 else text[start:end]


class AgentsLiveTargetCompatibilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.reviewed = REVIEWED.read_bytes()
        cls.live = LIVE.read_bytes()

    def test_fixture_locks_and_exact_current_authorized_bytes(self):
        self.assertEqual(sha256(self.reviewed), EXPECTED_REVIEWED_SHA256)
        self.assertEqual(sha256(self.live), EXPECTED_LIVE_SHA256)
        self.assertEqual(
            compat._legacy_authorized_agents_dispatch_successor(self.reviewed), self.live
        )
        self.assertTrue(compat._legacy_live_target_matches("AGENTS.md", self.reviewed, self.live))

    def test_locked_and_older_exact_legal_successors_still_match(self):
        self.assertTrue(compat._legacy_live_target_matches("AGENTS.md", self.reviewed, self.reviewed))
        old_legal = compat._legacy_authorized_agents_operational_successor(self.reviewed)
        self.assertIsNotNone(old_legal)
        self.assertTrue(compat._legacy_live_target_matches("AGENTS.md", self.reviewed, old_legal))

    def test_only_agents_accepts_the_current_operational_successor(self):
        self.assertFalse(
            compat._legacy_live_target_matches("docs/other.md", self.reviewed, self.live)
        )

    def test_baseline_language_source_and_responsibility_changes_are_rejected(self):
        cases = (
            ("clean baseline", "仙逆.txt` is the immutable", "仙逆-copy.txt` is the immutable"),
            ("English target", "English is the user-confirmed target language.", "Japanese is the user-confirmed target language."),
            ("source ban", "platform catalogs for metadata", "optional platform catalogs for metadata"),
            ("three real identities", "three distinct Codex task IDs", "two distinct Codex task IDs"),
            ("M1/M2 stage order", "after M1 and M2 independently pass.", "without M1 and M2 passing."),
            ("M4 boundary", "M4/TP5, pilot translation and full translation are not authorized.", "M4/TP5, pilot translation and full translation are authorized."),
            ("authorized helper count", "At most sixteen construction helpers", "At most seventeen construction helpers"),
        )
        for label, old, new in cases:
            with self.subTest(label=label):
                old_bytes, new_bytes = old.encode("utf-8"), new.encode("utf-8")
                self.assertEqual(self.live.count(old_bytes), 1)
                changed = self.live.replace(old_bytes, new_bytes, 1)
                self.assertFalse(compat._legacy_live_target_matches("AGENTS.md", self.reviewed, changed))
        self.assertFalse(
            compat._legacy_live_target_matches("AGENTS.md", self.reviewed, self.live + b"\nUNAUTHORIZED")
        )

    def test_protected_policy_sections_are_byte_identical(self):
        reviewed_text = self.reviewed.decode("utf-8")
        live_text = self.live.decode("utf-8")
        self.assertEqual(
            reviewed_text[:reviewed_text.index("## Current construction route")],
            live_text[:live_text.index("## Current construction route")],
        )
        route_heading = "## Current construction route — 2026-10-04\n"
        route_start_a = reviewed_text.index(route_heading) + len(route_heading)
        route_start_b = live_text.index(route_heading) + len(route_heading)
        self.assertEqual(
            reviewed_text[route_start_a:reviewed_text.index("\n\n", route_start_a)],
            live_text[route_start_b:live_text.index("\n\n", route_start_b)],
        )
        for heading in (
            "## Codex-only editorial responsibility",
            "## Non-negotiable source rules",
            "## Translation rules",
            "## Operational rules",
        ):
            with self.subTest(section=heading):
                self.assertEqual(section(reviewed_text, heading), section(live_text, heading))

    def test_duplicate_missing_or_already_present_old_segment_is_rejected(self):
        old = compat._LEGACY_AUTHORIZED_AGENTS_DISPATCH_OLD
        new = compat._LEGACY_AUTHORIZED_AGENTS_DISPATCH_NEW
        self.assertEqual(self.reviewed.count(old), 1)
        duplicate = self.reviewed + b"\n\n" + old
        self.assertIsNone(compat._legacy_authorized_agents_dispatch_successor(duplicate))
        self.assertFalse(compat._legacy_live_target_matches("AGENTS.md", duplicate, self.live))
        missing = self.reviewed.replace(old, b"", 1)
        self.assertIsNone(compat._legacy_authorized_agents_dispatch_successor(missing))
        self.assertFalse(compat._legacy_live_target_matches("AGENTS.md", missing, self.live))
        already_present = self.reviewed + b"\n\n" + new
        self.assertIsNone(compat._legacy_authorized_agents_dispatch_successor(already_present))

        old_sentence = compat._LEGACY_AUTHORIZED_AGENTS_OPERATIONAL_OLD
        self.assertEqual(self.reviewed.count(old_sentence), 1)
        self.assertIsNone(
            compat._legacy_authorized_agents_operational_successor(self.reviewed + b"\n" + old_sentence)
        )
        self.assertIsNone(
            compat._legacy_authorized_agents_operational_successor(self.reviewed.replace(old_sentence, b"", 1))
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
