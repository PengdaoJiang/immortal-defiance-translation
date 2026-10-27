"""Frozen baseline controls still pass the real registry and P/C/A validators."""
from __future__ import annotations

import copy
from pathlib import Path
import unittest
from unittest import mock

from scripts import editorial_delta as delta
from scripts import pipeline_governance as governance
from tests import test_editorial_accepted_controls as fixture


class FrozenEditorialControlsTests(unittest.TestCase):
    def setUp(self):
        self.fx = fixture.AcceptedEditorialControlsTests(methodName="runTest")
        self.fx.setUp()
        self.addCleanup(self.fx.doCleanups)
        self.root = self.fx.root
        self.direct = self.fx.read()
        self.originals = {row["path"]: (self.root / row["storage_path"]).read_bytes()
                          for row in self.direct["bindings"]}
        self.counter = 0

    def frozen(self, overrides=None):
        self.counter += 1
        bindings = []
        for index, (name, raw) in enumerate({**self.originals, **(overrides or {})}.items()):
            storage = f"build/frozen-controls-{self.counter}/{index:03d}.blob"
            path = self.root / storage
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(raw)
            bindings.append({"path": name, "storage_path": storage, "sha256": delta._sha(raw)})
        return delta.PinnedEditorialView(self.root, bindings), bindings

    def read(self, view):
        return delta.read_accepted_editorial_controls(self.root, evidence_view=view)

    def test_frozen_controls_have_no_external_reads_even_inside_live_receipt_context(self):
        view, bindings = self.frozen()
        allowed = {self.root / row["storage_path"] for row in bindings}
        original = Path.read_bytes
        reads = []

        def frozen_only(path):
            self.assertIn(path, allowed, f"old physical evidence was consulted: {path}")
            reads.append(path)
            return original(path)

        with mock.patch.object(Path, "read_bytes", frozen_only), mock.patch.object(
                Path, "read_text", side_effect=AssertionError("unbound text read")):
            with governance.receipt_validation_context():
                result = self.read(view)
                result["evidence_view"].verify()
        self.assertEqual(set(reads), allowed)
        self.assertEqual(result["controls"], self.direct["controls"])
        self.assertEqual(result["chains"], self.direct["chains"])
        self.assertEqual(result["version_id"], self.direct["version_id"])
        self.assertEqual(len(result["chains"]), 4)
        self.assertTrue(result["chain_accepted"])
        self.assertFalse(result["new_acceptance"])
        self.assertFalse(result["publishable"])
        self.assertEqual(result["bindings"], bindings)
        self.assertIn("current semantic table bindings", result["pending"])

    def test_frozen_missing_control_registry_or_role_never_falls_back_to_existing_original(self):
        view, bindings = self.frozen()
        names = ["data/editorial/pilot-approval.json", "data/governance/task-receipts.tsv",
                 *(row["output_path"] for row in self.fx.workspace._rows[:3])]
        for name in names:
            with self.subTest(missing=name):
                self.assertTrue((self.root / name).is_file())
                partial = delta.PinnedEditorialView(self.root, [row for row in bindings if row["path"] != name])
                with self.assertRaisesRegex(delta.EditorialDeltaError, "undeclared"):
                    self.read(partial)

    def test_frozen_final_verification_rejects_cached_control_registry_and_role_drift(self):
        names = ["data/editorial/m2-chinese-nomenclature-snapshot.json", "data/governance/task-receipts.tsv",
                 *(row["output_path"] for row in self.fx.workspace._rows[:3])]
        for name in names:
            with self.subTest(drift=name):
                view, bindings = self.frozen()
                view.read_bytes(name)
                path = self.root / next(row["storage_path"] for row in bindings if row["path"] == name)
                path.write_bytes(path.read_bytes() + b" ")
                with self.assertRaisesRegex(delta.EditorialDeltaError, "binding changed"):
                    self.read(view)

    def test_rehashed_unreviewed_control_cannot_inherit_an_accepted_boolean(self):
        name = "data/editorial/pilot-approval.json"
        document = copy.deepcopy(self.fx.documents["pilot"])
        document["samples"][0]["target_segments"][0]["en"] = "Unreviewed current wording."
        view, _ = self.frozen({name: delta._encoded(document)})
        with self.assertRaisesRegex(delta.EditorialDeltaError, "governed payload"):
            self.read(view)

    def test_frozen_registry_still_checks_task_identity_edges_and_output_hashes(self):
        original_rows = copy.deepcopy(self.fx.workspace._rows)
        registry = "data/governance/task-receipts.tsv"
        for mutation in ("task", "edge", "hash"):
            with self.subTest(mutation=mutation):
                self.fx.workspace._rows[:] = copy.deepcopy(original_rows)
                rows = self.fx.workspace._rows
                if mutation == "task":
                    rows[2]["task_id"] = rows[0]["task_id"]
                elif mutation == "edge":
                    rows[1]["input_sha256"] = "0" * 64
                else:
                    rows[0]["output_sha256"] = "0" * 64
                self.fx.workspace._write_registry()
                view, _ = self.frozen({registry: self.fx.registry.read_bytes()})
                with self.assertRaises(delta.EditorialDeltaError):
                    self.read(view)

    def test_true_frozen_chains_still_require_cross_control_dependencies(self):
        self.fx.documents["style"]["style_guide_sha256"] = "F" * 64
        self.fx.resign_fixture("style")
        updated = {name: (self.root / name).read_bytes() for name in self.originals}
        view, _ = self.frozen(updated)
        with self.assertRaisesRegex(delta.EditorialDeltaError, "style/pilot guide"):
            self.read(view)

    def test_old_direct_path_behavior_remains_compatible_and_wrong_view_root_rejects(self):
        self.assertEqual(self.fx.read()["controls"], self.direct["controls"])
        view, _ = self.frozen()
        other_root = self.root / "different-clone"
        other_root.mkdir()
        with self.assertRaisesRegex(delta.EditorialDeltaError, "requested project root"):
            delta.read_accepted_editorial_controls(other_root, evidence_view=view)


if __name__ == "__main__":
    unittest.main()
