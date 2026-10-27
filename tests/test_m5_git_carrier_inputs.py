"""Opt-in check of six paused-M5 historical edges, not complete input locks.

Run with IMMORTAL_CURRENT_READ_INTEGRATION=1. No installation, acceptance,
restoration, global path fallback or modification of the frozen locks occurs.
"""
import builtins
import io
import json
import os
from pathlib import Path
import unittest
from unittest import mock

from scripts import editorial_delta as delta
from scripts import pipeline_governance as governance


ROOT = Path(__file__).resolve().parents[1]
COMMIT = "242df26b1efe6139c420bf3d34b7f1e602ccaccb"
LOCKS = (
    "data/editorial/m5/local-20261025/su070-219-221/input-locks-SU219.json",
    "data/editorial/m5/local-20261025/su219-221/prior-draft/input-locks-SU220.json",
    "data/editorial/m5/local-20261025/su219-221/prior-draft/input-locks-SU221.json",
    "data/nomenclature/batches/attempts/M5-local-naming-20261025/su219-221/chinese/producer/input-locks.json",
    "data/nomenclature/batches/attempts/M5-local-naming-20261025/su219-221/chinese/counter-review/input-locks.json",
    "data/nomenclature/batches/attempts/M5-local-naming-20261025/su219-221/chinese/adjudication/input-locks.json",
)


@unittest.skipUnless(os.environ.get("IMMORTAL_CURRENT_READ_INTEGRATION") == "1",
                     "opt-in paused-M5 historical-carrier read regression")
class PausedM5GitCarrierInputsTests(unittest.TestCase):
    def test_six_original_edges_read_three_git_carriers_without_live_files(self):
        originals = {name: (ROOT / name).read_bytes() for name in LOCKS}
        selected, unique = {}, {}
        for name, raw in originals.items():
            refs = governance.handoff_file_refs(json.loads(raw), kind="inputs")
            selected[name] = [ref for ref in refs if "/current-assets/" in ref["path"]]
            self.assertEqual(len(selected[name]), 1, name)
            for ref in selected[name]:
                self.assertIn("bytes", ref)
                previous = unique.setdefault(ref["path"], ref)
                self.assertEqual((previous["sha256"], previous["bytes"]),
                                 (ref["sha256"], ref["bytes"]))
        self.assertEqual(len(unique), 3)
        self.assertEqual(sum(len(refs) for refs in selected.values()), 6)
        self.assertEqual(sum(ref["bytes"] for ref in unique.values()), 10254775)

        # Before retirement, compare actual original bytes as well. Afterwards
        # the same exact Git commit and frozen SHA/size checks remain mandatory.
        present = {name: (ROOT / name).read_bytes()
                   for name in unique if (ROOT / name).is_file()}
        view = delta.GitPinnedEditorialView(ROOT, [
            {"path": name, "storage_path": name, "sha256": ref["sha256"]}
            for name, ref in unique.items()
        ], commit_oid=COMMIT)
        denied = []

        def block_carrier_open(original):
            def checked(file, *args, **kwargs):
                if isinstance(file, (str, bytes, os.PathLike)):
                    normalized = os.fsdecode(file).replace("\\", "/").casefold()
                    if "/current-assets/" in normalized:
                        denied.append(normalized)
                        raise AssertionError("physical historical-carrier reads are forbidden")
                return original(file, *args, **kwargs)
            return checked

        with mock.patch("builtins.open", block_carrier_open(builtins.open)), \
                mock.patch("io.open", block_carrier_open(io.open)), \
                mock.patch("os.open", block_carrier_open(os.open)):
            # Verify the guard itself, including after physical files disappear.
            with self.assertRaisesRegex(AssertionError, "physical historical"):
                (ROOT / next(iter(unique))).read_bytes()
            denied.clear()
            for name, refs in selected.items():
                with self.subTest(original_lock=name):
                    report = governance.verify_handoff_files(
                        {"inputs": refs}, kind="inputs", workspace_root=ROOT,
                        byte_reader=view.read_bytes)
                    self.assertEqual(report, {"kind": "inputs", "checked_files": 1})
            for name, raw in present.items():
                self.assertEqual(view.read_bytes(name), raw)
            first = next(iter(unique.values()))
            for changed in ({**first, "sha256": "F" * 64},
                            {**first, "bytes": first["bytes"] + 1}):
                with self.assertRaises(ValueError):
                    governance.verify_handoff_files(
                        {"inputs": [changed]}, kind="inputs", workspace_root=ROOT,
                        byte_reader=view.read_bytes)
            with self.assertRaises(delta.EditorialDeltaError):
                view.read_bytes("data/editorial/undeclared-historical-input.json")
            view.verify()
            self.assertEqual(denied, [])
        self.assertEqual(originals, {name: (ROOT / name).read_bytes() for name in LOCKS})


if __name__ == "__main__":
    unittest.main()
