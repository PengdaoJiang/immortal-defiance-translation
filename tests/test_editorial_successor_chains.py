"""Mixed historical/native responsibility; no revision application is simulated."""
from __future__ import annotations

import copy
from pathlib import Path
import unittest
from unittest import mock

from scripts import editorial_delta as delta
from scripts import novel_pipeline as pipeline
from tests import test_editorial_delta as revision_fixture
from tests import test_editorial_effective_version as version_fixture


class CurrentSuccessorChainTests(unittest.TestCase):
    def setUp(self):
        self.fx = version_fixture.EditorialEffectiveVersionTests(methodName="runTest")
        self.fx.setUp()
        self.addCleanup(self.fx.doCleanups)
        self.root = self.fx.root
        self.fx.initialize()
        self.store = self.root / "build/frozen-successors"
        delta.freeze_editorial_version(self.root, self.fx.store, self.store)
        self.fx.store = self.store
        self.base = delta.load_editorial_version_inputs(self.root, self.store)
        self.items = self.base["current_view"].read_json("data/editorial/effective-items.json")
        self.legacy = copy.deepcopy(self.base["publication"]["manifest"]["legacy_review_chains"])
        self.entries, self.native_successors, self.receipt_generations = [], [], []
        prior = []
        for number, item in enumerate(self.items["items"], start=1):
            entry, successor, rows = self.native_chain(number, item, prior)
            self.entries.append(entry)
            self.native_successors.append(successor)
            self.receipt_generations.append(rows)
            prior.extend(rows)
        # Manifest declaration order is deliberately not successor order.
        self.entries.reverse()
        self.successors = [self.native_successors[0], self.items["local_successors"][0], self.native_successors[1]]

    def native_chain(self, number, item, prior):
        fx = revision_fixture.EditorialDeltaTests(methodName="runTest")
        fx.setUp()
        self.addCleanup(fx.doCleanups)
        document, rows, _ = fx.revision_fixture()
        item_id = item["item_id"]
        document["scope_id"] = item_id
        document["payload"]["baseline"] = {
            "version_id": self.base["version_id"], "items": {item_id: copy.deepcopy(item["item_record"])}}
        document["payload"]["changes"][0]["record_key"] = item_id
        document["payload"]["changes"][0].pop("reason")  # Application rows keep reasoning in the full conditions/report.
        document["payload"]["conditions"] = {
            "complete": f"Native generation {number}: retain reported voice, uncertainty and every exception.",
            "nested": {"limits": ["No narrator assertion.", "No inferred family expansion."]}}
        for index, row in enumerate(rows):
            row["receipt_id"] = f"RCP-20260901-{(number - 1) * 3 + index + 1:04d}"
            row["task_id"] = f"/root/native_{number}_role_{index}"
            row["scope_id"] = item_id
            row["output_path"] = f"data/editorial/native-{number}/role-{index}.json"
            row["review_of_receipt_id"] = rows[index - 1]["receipt_id"] if index else ""
        for field, row in zip(("producer_receipt_id", "review_receipt_id", "adjudication_receipt_id"), rows):
            document[field] = row["receipt_id"]
        document["dossier_path"] = rows[0]["output_path"]
        subject = delta.revision_subject_sha256(document)
        for index, row in enumerate(rows):
            raw = delta._encoded({"subject_sha256": subject,
                                  "reason": f"Full independent role {index}, generation {number}.",
                                  "conditions": document["payload"]["conditions"]}) + b"\r\n"
            fx.put(row["output_path"], raw)
            row["output_sha256"] = delta._sha(raw)
            if index:
                row["input_sha256"] = rows[index - 1]["output_sha256"]
        fx.write_revision_registry([*prior, *rows])
        path = fx.put(f"data/editorial/native-{number}/revision.json", document)
        chain = delta.read_revision_chain(fx.root, path)
        bindings = []
        for index, ref in enumerate(chain["bindings"]):
            raw = chain["evidence_view"].read_bytes(ref["path"])
            storage = f"build/native-chain-evidence/{number}/{index}.blob"
            target = self.root / storage
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(raw)
            bindings.append({"path": ref["path"], "storage_path": storage, "sha256": delta._sha(raw)})
        entry = {"revision": chain["revision_ref"], "bindings": bindings}
        successor = {"scope": [item_id], "review_chain": {"kind": "editorial-revision-v1", **chain["revision_ref"]}}
        if number == 1:
            successor["item_changes"] = copy.deepcopy(document["payload"]["changes"])
        return entry, successor, rows

    def seal(self, *, successors=None, entries=None, legacy=None):
        effective = copy.deepcopy(self.items)
        effective["local_successors"] = copy.deepcopy(self.successors if successors is None else successors)

        def mutate(manifest, files):
            manifest["legacy_review_chains"] = copy.deepcopy(self.legacy if legacy is None else legacy)
            manifest["revision_chains"] = copy.deepcopy(self.entries if entries is None else entries)
            files["data/editorial/effective-items.json"] = delta._encoded(effective)
        # Mechanical sealing supplies test counterexamples, not literary approval.
        self.fx.seal_invalid_test_version(mutate)
        publication, view, _ = self.fx.pointer_view()
        return {"publication": publication, "current_view": view, "version_id": view.version_id,
                "evidence_view": self.base["evidence_view"], "inputs": {"not_authoritative": True}}

    def test_mixed_order_independent_registry_generations_and_complete_frozen_reports(self):
        loaded = self.seal()
        before = {path: path.read_bytes() for path in self.root.rglob("*") if path.is_file()}
        original_read = Path.read_bytes

        def frozen_only(path):
            self.assertTrue(path.is_relative_to(self.store)
                            or path.is_relative_to(self.root / "build/native-chain-evidence"), path)
            return original_read(path)

        with mock.patch.object(Path, "read_bytes", frozen_only):
            results = delta.read_current_successor_chains(loaded)
        self.assertEqual([row["kind"] for row in results], ["editorial-revision-v1", "legacy", "editorial-revision-v1"])
        self.assertEqual([row["successor"] for row in results], self.successors)
        self.assertEqual(results[1]["locks"], self.legacy[0])
        self.assertNotIn("locks", results[0])
        self.assertEqual(results[1]["chain"]["recorded_task_ids"], list(self.fx.chain.IDS))
        self.assertNotEqual(results[0]["chain"]["registry_ref"]["sha256"], results[2]["chain"]["registry_ref"]["sha256"])
        for number, row in enumerate((results[0], results[2])):
            chain = row["chain"]
            self.assertEqual(chain["receipts"], self.receipt_generations[number])
            self.assertIn("every exception", chain["document"]["payload"]["conditions"]["complete"])
            self.assertEqual(len(chain["reports"]), 3)
            for report in chain["reports"]:
                self.assertEqual(report["text"], chain["evidence_view"].read_text(report["path"]))
            self.assertFalse(chain["publishable"])
        self.assertEqual(before, {path: path.read_bytes() for path in before})

    def test_reviewed_payload_native_entries_need_no_duplicate_current_item_history(self):
        entries = copy.deepcopy(self.entries)
        for entry in entries:
            entry["successor_source"] = "reviewed-payload"
        # Keep the original legacy responsibility, but neither native mirror.
        successors = [copy.deepcopy(self.successors[1])]
        loaded = self.seal(successors=successors, entries=entries)
        results = delta.read_current_successor_chains(loaded)
        self.assertEqual(results[0]["kind"], "legacy")
        self.assertEqual(results[0]["successor"], successors[0])
        native = results[1:]
        self.assertEqual([row["chain"]["revision_ref"] for row in native],
                         [entry["revision"] for entry in entries])
        self.assertEqual(loaded["current_view"].read_json(
            "data/editorial/effective-items.json")["local_successors"], successors)
        for row in native:
            chain, successor = row["chain"], row["successor"]
            payload = chain["document"]["payload"]
            self.assertEqual(row["kind"], "editorial-revision-v1")
            self.assertEqual(successor["scope"], sorted(payload["baseline"]["items"]))
            self.assertEqual(successor["review_chain"], {"kind": "editorial-revision-v1", **chain["revision_ref"]})
            self.assertEqual(successor["item_changes"],
                             delta.validate_revision_application_shape(chain["document"])["item_changes"])
            number = int(chain["revision_ref"]["path"].split("native-")[1].split("/")[0])
            self.assertEqual(chain["receipts"], self.receipt_generations[number - 1])
            self.assertEqual(payload["conditions"], {
                "complete": f"Native generation {number}: retain reported voice, uncertainty and every exception.",
                "nested": {"limits": ["No narrator assertion.", "No inferred family expansion."]}})
            self.assertEqual(len(set(chain["recorded_task_ids"])), 3)
            self.assertEqual(len(chain["reports"]), 3)
            for report in chain["reports"]:
                self.assertEqual(report["text"].encode(), chain["evidence_view"].read_bytes(report["path"]))
            self.assertFalse(chain["formal_acceptance"])
            self.assertFalse(chain["publishable"])

    def test_old_mirror_and_reviewed_payload_native_entries_mix_without_resigning(self):
        entries = copy.deepcopy(self.entries)
        new_ref = {key: self.native_successors[1]["review_chain"][key] for key in ("path", "sha256")}
        next(entry for entry in entries if entry["revision"] == new_ref)["successor_source"] = "reviewed-payload"
        successors = copy.deepcopy(self.successors[:2])
        loaded = self.seal(successors=successors, entries=entries)
        results = delta.read_current_successor_chains(loaded)
        self.assertEqual([row["kind"] for row in results], ["editorial-revision-v1", "legacy", "editorial-revision-v1"])
        self.assertEqual([row["successor"] for row in results[:2]], successors)
        self.assertEqual(results[2]["chain"]["revision_ref"], new_ref)
        self.assertEqual(results[2]["successor"]["scope"], self.native_successors[1]["scope"])
        self.assertNotEqual(results[0]["chain"]["registry_ref"]["sha256"],
                            results[2]["chain"]["registry_ref"]["sha256"])
        for result in (results[0], results[2]):
            for report in result["chain"]["reports"]:
                self.assertEqual(report["text"], result["chain"]["evidence_view"].read_text(report["path"]))
        # The marker is frozen manifest data, not a caller-selected bypass.
        loaded["publication"]["manifest"]["revision_chains"][0]["successor_source"] = "caller-approved"
        again = delta.read_current_successor_chains(loaded)
        self.assertEqual([row["successor"] for row in again], [row["successor"] for row in results])

    def test_reviewed_payload_marker_rejects_duplicate_mirror_and_unknown_values(self):
        for marker in ("reviewed-payload", "accepted", "", None, True):
            entries = copy.deepcopy(self.entries)
            for entry in entries:
                entry["successor_source"] = marker
            # The exact supported marker is still invalid if its native mirror
            # remains; every other marker is invalid even without mirrors.
            successors = self.successors if marker == "reviewed-payload" else [self.successors[1]]
            loaded = self.seal(successors=successors, entries=entries)
            with self.subTest(marker=marker), self.assertRaises(delta.EditorialDeltaError):
                delta.read_current_successor_chains(loaded)

    def test_dangling_duplicate_extra_wrong_reference_and_false_scope_reject(self):
        for defect in ("dangling", "duplicate-entry", "duplicate-successor", "extra-entry", "extra-legacy",
                       "wrong-hash", "wrong-scope", "unknown-item", "unknown-kind", "mixed-shape", "wrong-item-changes"):
            successors, entries, legacy = copy.deepcopy((self.successors, self.entries, self.legacy))
            if defect == "dangling":
                entries.pop()
            elif defect == "duplicate-entry":
                entries.append(copy.deepcopy(entries[0]))
            elif defect == "duplicate-successor":
                successors.append(copy.deepcopy(successors[0]))
            elif defect == "extra-entry":
                successors.pop()
            elif defect == "extra-legacy":
                successors.pop(1)
            elif defect == "wrong-hash":
                successors[0]["review_chain"]["sha256"] = "F" * 64
            elif defect == "wrong-scope":
                successors[0]["scope"] = self.native_successors[1]["scope"]
            elif defect == "unknown-item":
                successors[0]["scope"] = ["NOM-NOT-CURRENT"]
            elif defect == "unknown-kind":
                successors[0]["review_chain"]["kind"] = "accepted"
            elif defect == "wrong-item-changes":
                successors[0]["item_changes"] = []
            else:
                successors[0]["adjudication_text"] = "Caller approval"
            loaded = self.seal(successors=successors, entries=entries, legacy=legacy)
            with self.subTest(defect=defect), self.assertRaises(delta.EditorialDeltaError):
                delta.read_current_successor_chains(loaded)

    def test_old_successor_scope_identity_reports_adjudication_and_field_scope_are_still_exact(self):
        for field in ("scope", "recorded_task_ids", "reports", "adjudication_text", "field_scope"):
            successors = copy.deepcopy(self.successors)
            successors[1][field] = (self.native_successors[1]["scope"] if field == "scope"
                                    else "Caller text" if field == "adjudication_text" else [])
            loaded = self.seal(successors=successors)
            with self.subTest(field=field), self.assertRaisesRegex(delta.EditorialDeltaError, "legacy successor differs"):
                delta.read_current_successor_chains(loaded)

    def test_damaged_native_registry_or_role_never_uses_live_or_other_generation(self):
        loaded = self.seal()
        for name in ("data/governance/task-receipts.tsv", self.receipt_generations[0][0]["output_path"]):
            entry = next(entry for entry in self.entries if entry["revision"] == {
                key: self.native_successors[0]["review_chain"][key] for key in ("path", "sha256")})
            binding = next(row for row in entry["bindings"] if row["path"] == name)
            target = self.root / binding["storage_path"]
            raw = target.read_bytes()
            try:
                target.write_bytes(b"Damaged frozen responsibility")
                with self.subTest(path=name), self.assertRaises(delta.EditorialDeltaError):
                    delta.read_current_successor_chains(loaded)
            finally:
                target.write_bytes(raw)

    def test_caller_mutations_cannot_replace_real_manifest_or_current_successors(self):
        loaded = self.seal()
        loaded["publication"]["manifest"]["revision_chains"] = []
        loaded["inputs"]["effective_items"] = {"local_successors": []}
        result = delta.read_current_successor_chains(loaded)
        result[0]["successor"]["scope"].clear()
        result[0]["chain"]["document"]["payload"]["conditions"].clear()
        again = delta.read_current_successor_chains(loaded)
        self.assertEqual([row["successor"] for row in again], self.successors)
        self.assertTrue(again[0]["chain"]["document"]["payload"]["conditions"])

    def test_pointer_drift_during_chain_read_rejects(self):
        loaded = self.seal()
        read = delta.read_revision_chain

        def drift(*args, **kwargs):
            result = read(*args, **kwargs)
            pointer = self.store / "current.json"
            pointer.write_bytes(pointer.read_bytes() + b" ")
            return result

        with mock.patch.object(delta, "read_revision_chain", side_effect=drift), \
                self.assertRaisesRegex((delta.EditorialDeltaError, pipeline.PipelineError), "pointer changed"):
            delta.read_current_successor_chains(loaded)


if __name__ == "__main__":
    unittest.main()
