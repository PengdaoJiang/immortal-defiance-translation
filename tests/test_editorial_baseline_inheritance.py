"""Synthetic, real P/C/A chains for zero-change baseline inheritance.

No validation result is mocked and no production file is changed. The imported
fixture module is kept as a module, so its TestCase is not rediscovered here.
"""
from __future__ import annotations

import copy
import csv
import io
import json
from pathlib import Path
import shutil
import unittest

from scripts import editorial_delta as delta
from scripts import novel_pipeline as pipeline
from tests import test_editorial_accepted_controls as controls_fixture


class EditorialBaselineInheritanceTests(unittest.TestCase):
    def setUp(self):
        self.fx = controls_fixture.AcceptedEditorialControlsTests(methodName="runTest")
        self.fx.setUp()
        self.addCleanup(self.fx.doCleanups)
        self.root = self.fx.root
        self.workspace = self.fx.workspace
        self.manifest_name = "data/governance/isolated/project-input.json"
        self.delivery_name = "data/governance/isolated/current18-P-C-A-bindings.json"
        self.attachment_name = "data/nomenclature/isolated/actual-use-current.jsonl"
        self.formal = []
        for family, schemas in (("termbase", pipeline.TERMBASE_TABLE_SCHEMAS),
                                ("nomenclature", pipeline.NOMENCLATURE_TABLE_SCHEMAS)):
            for name, header in schemas.items():
                output = io.StringIO(newline="")
                csv.writer(output, delimiter="\t", lineterminator="\r\n").writerow(header)
                self.formal.append(self.write(f"data/{family}/{name}.tsv", output.getvalue().encode()))
        self.tp_materials_document = {
            "materials": [{"material_id": "TP-ISOLATED", "reason": "Complete synthetic preparation reasoning.",
                           "limits": ["speaker-specific"], "translation_guidance": "Preserve uncertainty."}],
        }
        self.tp_refs = [
            self.write_json("build/translation-preparation/tp4-v2/materials-v2.json", self.tp_materials_document),
            self.write("docs/research/translation-preparation/tp4-materials-v2.md",
                       b"Complete synthetic TP4 preparation text, with conditions and limits.\n"),
            self.write("docs/research/translation-preparation/tp5-outcome-20261018.md",
                       b"Complete synthetic TP5 guide/taste use boundary.\n"),
        ]
        self.screening_document = {
            "schema_version": 2,
            "input_locks": copy.deepcopy(self.tp_refs[:2]),
            "dispositions": [{"item_id": "NOM-000001", "decision": "bounded inheritance",
                              "rationale": "Keep the full Chinese reasoning.",
                              "limits": ["not a doctrine-level equivalence"],
                              "later_translation_guidance": {"voice": "speaker", "condition": "only if addressed"}}],
        }
        self.screening = self.write_json("data/nomenclature/input-dispositions.json", self.screening_document)
        self.naming = self.write_json("data/nomenclature/manifest.json",
                                      {"scope": "isolated", "screening_evidence": self.screening})
        self.termbase = self.write_json("data/termbase/corpus-manifest.json", {"scope": "isolated"})
        self.formal.extend((self.naming, self.termbase))
        self.guide = self.write("docs/editorial/translation-style-guide.md", b"Keep narrator/speaker distinctions.\n")
        self.taste = self.write("docs/editorial/taste-profile.md", b"Preserve deliberate ambiguity.\n")
        self.source = self.write("仙逆.txt", "源字\r\n".encode())
        self.critical = self.write("build/zh-critical.txt", "源字\r\n".encode())
        self.environment = [self.write("AGENTS.md", b"Historical environment notes.\n"),
                            self.write("scripts/isolated-policy.py", b"# Historical code lock\n")]
        self.attachment_document = {
            "association": {"source_key_sha256": "A" * 64},
            "current_projection": {"voice": "speaker", "conditions": ["only when addressed"],
                                   "exceptions": ["narrator is not asserting this"],
                                   "reason": "Preserve the entire local interpretation."},
        }
        attachment = self.write(self.attachment_name, (json.dumps(self.attachment_document) + "\n").encode())
        self.batch_id = "M3-N2N4-ISOLATED"
        self.package_document = {
            "batch_id": self.batch_id,
            "item_records": [{
                "item_id": "NOM-000001", "selected_english_main": "Synthetic Name",
                "rationale": "Full reasoning, not merely a replacement spelling.",
                "conditions": ["address only"], "voice": "character",
                "exceptions": ["do not project onto narration"],
                "actual_uses": {"current_use_asset": self.attachment_name,
                                "scope_limit": "This exact local source only.",
                                "conditional_carrier": {"voice": "character", "condition": "if addressed"}},
            }],
            "attachments": [{"formal_target_path": self.attachment_name,
                             "sha256": attachment["sha256"],
                             "bytes": len((self.root / self.attachment_name).read_bytes())}],
        }
        self.package_chain = self.workspace.add_accepted_chain(
            stage="M3", scope_id=self.batch_id, subject_sha256="B" * 64, label="isolated-package")
        self.package = {"batch_id": self.batch_id, "item_count": 1}
        self.sync_package()
        self.sync_controls()
        self.manifest = {
            "stage": "M3", "scope_id": "PROJECT",
            "subject_sha256": pipeline.governed_subject_sha256(self.fx.documents["m3"]),
            "source_critical_sha256": self.critical["sha256"],
            "formal_projection_locks": copy.deepcopy(self.formal),
            "policy_and_source": [self.source, *self.environment],
            "delivery_evidence": [],
        }
        self.packages = [self.package]
        self.sync_project()
        self.original_files = {
            path.relative_to(self.root).as_posix(): path.read_bytes()
            for path in self.root.rglob("*") if path.is_file()
        }
        self.original_state = copy.deepcopy((self.workspace._rows, self.fx.documents,
                                            self.package_document, self.package, self.manifest, self.packages))

    def write(self, name, raw):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
        return {"path": name, "sha256": self.fx.digest(path)}

    def write_json(self, name, document):
        return self.write(name, json.dumps(document, ensure_ascii=False).encode())

    def row(self, receipt_id):
        return next(row for row in self.workspace._rows if row["receipt_id"] == receipt_id)

    def sync_controls(self):
        for label in ("m2", "m3", "pilot"):
            self.fx.documents[label]["source_critical_sha256"] = self.critical["sha256"]
        self.fx.documents["m2"]["screening_sha256"] = self.screening["sha256"]
        self.fx.resign_fixture("m2")
        self.fx.documents["m3"]["m2_snapshot_sha256"] = self.fx.digest(self.fx.paths["m2"])
        self.fx.resign_fixture("m3")
        for label in ("pilot", "style"):
            self.fx.documents[label].update(nomenclature_manifest_sha256=self.naming["sha256"],
                                            style_guide_sha256=self.guide["sha256"])
        self.fx.resign_fixture("pilot")
        self.fx.documents["style"].update(
            pilot_approval_sha256=self.fx.digest(self.fx.paths["pilot"]),
            termbase_manifest_sha256=self.termbase["sha256"], taste_profile_sha256=self.taste["sha256"],
            notes=f"Use boundary: {self.tp_refs[2]['path']}（{self.tp_refs[2]['sha256']}）")
        self.fx.resign_fixture("style")

    def sync_package(self):
        payload = {key: value for key, value in self.package_document.items() if key != "subject_sha256"}
        subject = delta._sha(delta._encoded(payload))
        self.package_document["subject_sha256"] = subject
        producer = self.row(self.package_chain.producer_receipt_id)
        reviewer = self.row(self.package_chain.review_receipt_id)
        producer["output_path"] = "data/governance/isolated/package-producer.json"
        ref = self.write_json(producer["output_path"], self.package_document)
        producer["output_sha256"] = reviewer["input_sha256"] = ref["sha256"]
        self.package["subject_sha256"] = subject
        for role, receipt_id in (("producer", self.package_chain.producer_receipt_id),
                                 ("counter_reviewer", self.package_chain.review_receipt_id),
                                 ("adjudicator", self.package_chain.adjudication_receipt_id)):
            self.package[role] = copy.deepcopy(self.row(receipt_id))
        self.workspace._write_registry()

    def sync_project(self, *, refresh_delivery=True, declarations=None):
        if refresh_delivery:
            ref = self.write_json(self.delivery_name, {"packages": self.packages})
            self.manifest["delivery_evidence"] = [ref]
        self.manifest["subject_sha256"] = pipeline.governed_subject_sha256(self.fx.documents["m3"])
        manifest_ref = self.write_json(self.manifest_name, self.manifest)
        declarations = [self.manifest_name] if declarations is None else declarations
        raw = ("subject_sha256: " + self.manifest["subject_sha256"] + "\n"
               + "".join("input_manifest: " + name + "\n" for name in declarations)
               + "Synthetic PROJECT producer, exact complete package and formal locks.\n").encode()
        chain = self.fx.chains["m3"]
        producer, reviewer = self.row(chain.producer_receipt_id), self.row(chain.review_receipt_id)
        ref = self.write(producer["output_path"], raw)
        producer["input_sha256"] = manifest_ref["sha256"]
        producer["output_sha256"] = reviewer["input_sha256"] = ref["sha256"]
        self.workspace._write_registry()

    def reset_fixture(self):
        for name, raw in self.original_files.items():
            self.write(name, raw)
        (rows, self.fx.documents, self.package_document, self.package,
         self.manifest, self.packages) = copy.deepcopy(self.original_state)
        self.workspace._rows[:] = rows

    def read(self):
        return delta.read_accepted_editorial_baseline(self.root)

    def test_zero_change_inherits_complete_content_and_original_responsibility(self):
        result = self.read()
        self.assertTrue(result["inherited_acceptance"])
        self.assertFalse(result["new_acceptance"])
        self.assertFalse(result["publishable"])
        self.assertFalse(result["construction_authorized"])
        self.assertEqual(result["item_bindings"][0]["item_record"], self.package_document["item_records"][0])
        self.assertEqual(result["current_view"].read_jsonl(self.attachment_name), [self.attachment_document])
        expected_rows = [self.package[role] for role in ("producer", "counter_reviewer", "adjudicator")]
        self.assertEqual(result["package_responsibilities"][0]["receipts"], expected_rows)
        self.assertEqual(len({row["task_id"] for row in expected_rows}), 3)
        self.assertEqual(result["current_view"].read_json(self.screening["path"]), self.screening_document)
        self.assertEqual(result["current_view"].read_json(self.tp_refs[0]["path"]), self.tp_materials_document)
        for ref in self.tp_refs:
            self.assertEqual(result["current_view"].read_bytes(ref["path"]), self.original_files[ref["path"]])
        self.assertEqual(result["translation_boundary"], {
            "unit_members": [], "metadata_present": False, "unbound_paths": [], "coverage_complete": True})
        for name, raw in self.original_files.items():
            self.assertEqual((self.root / name).read_bytes(), raw)

    def test_formal_attachment_source_control_and_package_hash_drift_reject(self):
        names = ["data/termbase/terms.tsv", self.attachment_name, self.guide["path"], self.taste["path"],
                 self.source["path"], self.critical["path"], self.screening["path"], self.manifest_name,
                 self.package["producer"]["output_path"], self.fx.paths["pilot"].relative_to(self.root).as_posix(),
                 *(ref["path"] for ref in self.tp_refs)]
        for name in names:
            with self.subTest(name=name):
                self.reset_fixture()
                self.write(name, self.original_files[name] + b"drift")
                with self.assertRaises(delta.EditorialDeltaError):
                    self.read()

    def test_missing_duplicate_or_mis_scoped_project_manifest_reject(self):
        for mutation in ("missing-file", "missing-declaration", "duplicate-declaration",
                         "missing-formal", "duplicate-formal", "wrong-scope"):
            with self.subTest(mutation=mutation):
                self.reset_fixture()
                if mutation == "missing-file":
                    (self.root / self.manifest_name).unlink()
                elif mutation == "missing-declaration":
                    self.sync_project(declarations=[])
                elif mutation == "duplicate-declaration":
                    self.sync_project(declarations=[self.manifest_name, self.manifest_name])
                else:
                    if mutation == "missing-formal": self.manifest["formal_projection_locks"] = []
                    if mutation == "duplicate-formal": self.manifest["formal_projection_locks"].append(self.formal[0])
                    if mutation == "wrong-scope": self.manifest["scope_id"] = "OTHER"
                    self.sync_project()
                with self.assertRaises((delta.EditorialDeltaError, FileNotFoundError)):
                    self.read()

    def test_missing_duplicate_package_reference_or_membership_reject(self):
        for mutation in ("missing-reference", "duplicate-reference", "missing-package", "duplicate-package"):
            with self.subTest(mutation=mutation):
                self.reset_fixture()
                if mutation in {"missing-reference", "duplicate-reference"}:
                    refs = self.manifest["delivery_evidence"]
                    self.manifest["delivery_evidence"] = [] if mutation == "missing-reference" else refs * 2
                    self.sync_project(refresh_delivery=False)
                else:
                    self.packages = [] if mutation == "missing-package" else [self.package, self.package]
                    if mutation == "duplicate-package":
                        self.fx.documents["m3"]["batch_count"] = 2
                        self.sync_controls()
                    self.sync_project()
                with self.assertRaises(delta.EditorialDeltaError):
                    self.read()

    def test_package_batch_item_count_and_duplicate_item_mismatch_reject(self):
        for mutation in ("batch", "package-count", "project-count", "duplicate-item"):
            with self.subTest(mutation=mutation):
                self.reset_fixture()
                if mutation == "batch": self.package_document["batch_id"] = "OTHER"
                if mutation == "package-count": self.package["item_count"] = 2
                if mutation == "project-count":
                    self.fx.documents["m3"]["item_count"] = 2
                    self.sync_controls()
                if mutation == "duplicate-item":
                    self.package_document["item_records"] *= 2
                    self.package["item_count"] = 2
                self.sync_package()
                self.sync_project()
                with self.assertRaises(delta.EditorialDeltaError):
                    self.read()

    def test_unadjudicated_package_is_not_inherited(self):
        self.row(self.package_chain.adjudication_receipt_id)["status"] = "rework-required"
        self.sync_package()
        self.sync_project()
        with self.assertRaisesRegex(delta.EditorialDeltaError, "accepted"):
            self.read()

    def test_environment_code_agents_and_cache_changes_do_not_change_literary_version(self):
        before = self.read()
        for ref in self.environment:
            self.write(ref["path"], b"Different environment; historical bytes were not rewritten.\n")
        self.write("build/corpus.sqlite3", b"Not a usable cache; not a literary input.")
        self.write("build/runs/latest.json", b"Not a usable old build report.")
        after = self.read()
        self.assertEqual(before["version_id"], after["version_id"])
        self.assertEqual(before["package_responsibilities"], after["package_responsibilities"])
        evidence_paths = {row["path"] for row in after["evidence_bindings"]}
        self.assertFalse({ref["path"] for ref in self.environment} & evidence_paths)

    def test_clone_after_original_deleted_consumes_without_root_patch(self):
        before = self.read()
        imported_root = pipeline.ROOT
        self.assertNotEqual(imported_root, self.root)
        clone = self.root.with_name("different-clone-root")
        shutil.copytree(self.root, clone)
        # Only this fixture-owned child is removed, never a workspace root.
        self.assertEqual(self.root.name, "original")
        self.assertEqual(self.root.parent, clone.parent)
        shutil.rmtree(self.root)
        after = delta.read_accepted_editorial_baseline(clone)
        self.assertEqual(before["version_id"], after["version_id"])
        self.assertEqual(before["item_bindings"], after["item_bindings"])
        current = pipeline.load_editorial_current_inputs(
            after["current_view"], translation_members=[], metadata_present=False)
        self.assertEqual(current["errors"], [])
        self.assertEqual(current["pilot_approval"], self.fx.documents["pilot"])
        self.assertEqual(current["m2_screening"], self.screening_document)
        self.assertEqual(pipeline.ROOT, imported_root)
        self.assertFalse(self.root.exists())

    def test_unbound_translation_does_not_revoke_old_acceptance_or_gain_coverage(self):
        before = self.read()
        for name in ("translation/en/units/SU-0001.json", "translation/en/units/nested/EXTRA.JSON",
                     "translation/en/metadata.json"):
            with self.subTest(name=name):
                self.write(name, b"{}")
                result = self.read()
                self.assertTrue(result["inherited_acceptance"])
                self.assertFalse(result["publishable"])
                self.assertEqual(result["version_id"], before["version_id"])
                self.assertEqual(result["translation_boundary"]["unbound_paths"], [name])
                self.assertFalse(result["translation_boundary"]["coverage_complete"])
                self.assertNotIn(name, result["current_view"].paths)
                self.assertIn("unbound translation production", result["pending"])
                (self.root / name).unlink()


if __name__ == "__main__":
    unittest.main()
