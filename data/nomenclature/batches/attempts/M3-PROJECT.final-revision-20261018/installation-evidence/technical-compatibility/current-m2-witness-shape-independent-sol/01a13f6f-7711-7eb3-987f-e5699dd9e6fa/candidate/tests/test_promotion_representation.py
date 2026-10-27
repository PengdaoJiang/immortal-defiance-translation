"""Isolated technical fixtures; these identities/receipts are never project evidence.

Exercises validate_nomenclature -> registry/chain -> standard P/C/A artifacts ->
canonical promotion. Schema-1 synthetic M2 input is used for unit tests; no
formal schema-2 M2 guard is mocked, and no project acceptance is claimed.
"""
from __future__ import annotations

import ast
import copy
import csv
import inspect
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

CANDIDATE = Path(__file__).resolve().parents[1]
JOB = CANDIDATE.parent
sys.path.insert(0, str(CANDIDATE))
from scripts import novel_pipeline as p


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_tsv(path, header, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, header, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows({key: row.get(key, "") for key in header} for row in rows)


class Fixture:
    def __init__(self, root, owner_type="TERM", declared=True, literal=False):
        self.root = root
        self.source_metadata = {}
        self.attachments = []
        self.nom = root / "data/nomenclature"
        self.termbase = root / "data/termbase"
        self.snapshot = root / "m2-synthetic-schema1.json"
        self.registry = root / "fixture-receipts.tsv"
        self.ids = ["RCP-20261013-9001", "RCP-20261013-9002", "RCP-20261013-9003"]
        self.paths = ["data/fixture-producer.json", "data/fixture-review.json", "data/fixture-adjudication.json"]
        self.batch = {"batch_id": "M3-N2N4-TEST-ONLY", "item_ids": ["NOM-000001"]}
        self.tables = {name: [] for name in p.NOMENCLATURE_TABLE_SCHEMAS}
        self.terms = {name: [] for name in p.TERMBASE_TABLE_SCHEMAS}
        self.item = {key: "" for key in p.NOMENCLATURE_TABLE_SCHEMAS["items"]}
        self.item.update(item_id="NOM-000001", zh_form="测试长称", kind="artifact",
            first_source_unit="PT-000001", context_anchor="PT-000001-P0001", depth="D",
            cultural_density="low", recurrence_scope="single", mistranslation_risk="low",
            source_status="clean", research_status="approved", canonical_owner_id=f"{owner_type}-0001",
            notes="Explicit synthetic fixture; not project evidence.")
        self.tables["items"] = [self.item]
        self.rendering = {key: "" for key in p.NOMENCLATURE_TABLE_SCHEMAS["rendering-candidates"]}
        self.rendering.update(rendering_id="REND-000001", item_id=self.item["item_id"],
            english_form="the test objects", strategy="semantic-calque", status="approved",
            review_receipt_id=self.ids[1])
        self.tables["rendering-candidates"] = [self.rendering]
        self.owner_table = "terms" if owner_type == "TERM" else "entities"
        self.owner = {key: "" for key in p.TERMBASE_TABLE_SCHEMAS[self.owner_table]}
        self.owner.update({"term_id" if owner_type == "TERM" else "entity_id": f"{owner_type}-0001",
            "zh" if owner_type == "TERM" else "zh_canonical": "测试短称",
            "en_preferred": "Test Object", "status": "approved", "category": "artifact"})
        if literal:
            self.owner["zh" if owner_type == "TERM" else "zh_canonical"] = self.item["zh_form"]
            self.owner["en_preferred"] = self.rendering["english_form"]
        self.terms[self.owner_table] = [self.owner]
        self.declaration = {
            "item_id": self.item["item_id"], "item_zh_form": self.item["zh_form"],
            "canonical_owner_id": self.item["canonical_owner_id"],
            "owner_zh_form": self.owner["zh" if owner_type == "TERM" else "zh_canonical"],
            "owner_english_preferred": self.owner["en_preferred"],
            "selected_rendering_id": self.rendering["rendering_id"],
            "selected_english_form": self.rendering["english_form"],
            "producer_task_id": "/root/test_only_promotion_producer",
            "relation": "Test-only explicitly judged relation outside any fixed enum",
            "literary_reason": "Test-only rationale for full/short forms and grammatical realization.",
            "conditions_and_limits": "Test only. Never transfer this relation to another item.",
            "evidence": [{"path": "docs/fixture-evidence.md", "sha256": ""}],
        }
        evidence = root / "docs/fixture-evidence.md"
        evidence.parent.mkdir(parents=True, exist_ok=True)
        evidence.write_text("Synthetic technical evidence only.\n", encoding="utf-8")
        self.declaration["evidence"][0]["sha256"] = p.sha256_bytes(evidence.read_bytes())
        self.record = {"item_id": self.item["item_id"], "selected_rendering_id": self.rendering["rendering_id"],
            "n4_system_review": {"promotion_representation": self.declaration} if declared else {}}
        write_json(self.snapshot, {"schema_version": 1, "status": "captured", "chinese_projection_sha256": "A" * 64})
        write_json(self.nom / "manifest.json", {
            "schema_version": 1, "source_layer": "zh-critical", "source_critical_sha256": "B" * 64,
            "inventory_frozen": True, "chinese_research_complete": True, "english_naming_complete": False,
            "external_novel_translations": "excluded", "notes": "Synthetic M3 path fixture; no M2 acceptance claim."})
        write_tsv(root / "data/research/sources.tsv", p.RESEARCH_SOURCE_HEADER, [])
        write_tsv(root / "data/editorial/issues.tsv", ("issue_id",), [])
        write_tsv(root / "data/editorial/issue-scopes.tsv", ("issue_id", "scope_id", "relation"), [])
        write_tsv(root / "seed.tsv", p.M2_SEED_OBLIGATION_HEADER, [])
        write_tsv(self.nom / "n0-inventory-coverage.tsv", p.N0_INVENTORY_HEADER, [])
        text = "测试长称测试短称"
        paragraph = p.Paragraph("PT-000001-P0001", "PT-000001", 1, 1, text, text, "B" * 64, "B" * 64, [])
        self.corpus = p.Corpus([], [], [], [paragraph], {})

    def freeze(self):
        owners = {self.item["item_id"]: self.item}
        self.subject = p.m3_n2n4_batch_subject_sha256(self.batch["item_ids"],
            item_owners=owners, tables=self.tables, research_source_metadata=self.source_metadata, termbase_tables=self.terms)
        self.item_subject = p.nomenclature_item_subject_sha256(self.item["item_id"], "M3",
            item_owners=owners, tables=self.tables, research_source_metadata=self.source_metadata, termbase_tables=self.terms)
        self.input_hash = p.m3_n2n4_batch_input_manifest_sha256(self.batch["batch_id"], self.batch["item_ids"],
            item_owners=owners, tables=self.tables, m2_snapshot_path=self.snapshot)
        self.record.update(item_subject_sha256=self.item_subject,
            m2_item_subject_sha256=p.nomenclature_item_subject_sha256(self.item["item_id"], "M2", item_owners=owners, tables=self.tables))
        self.producer = {"schema_version": 1, "dossier_type": "m3-n2-n4-naming-batch", "stage": "M3",
            "batch_id": self.batch["batch_id"], "input_manifest_sha256": self.input_hash,
            "subject_sha256": self.subject, "item_records": [self.record], "attachments": self.attachments}
        write_json(self.root / self.paths[0], self.producer)
        p_hash = p.sha256_bytes((self.root / self.paths[0]).read_bytes())
        self.review = {"schema_version": 1, "dossier_type": "m3-n2-n4-naming-counter-review", "stage": "M3",
            "batch_id": self.batch["batch_id"], "subject_sha256": self.subject,
            "producer_receipt_id": self.ids[0], "producer_output_sha256": p_hash,
            "item_reviews": [{"item_id": self.item["item_id"], "item_subject_sha256": self.item_subject, "recommendation": "accepted"}]}
        write_json(self.root / self.paths[1], self.review)
        c_hash = p.sha256_bytes((self.root / self.paths[1]).read_bytes())
        self.adjudication = {"schema_version": 1, "dossier_type": "m3-n2-n4-naming-adjudication", "stage": "M3",
            "batch_id": self.batch["batch_id"], "subject_sha256": self.subject, "disposition": "accepted",
            "producer_receipt_id": self.ids[0], "review_receipt_id": self.ids[1], "review_output_sha256": c_hash,
            "item_adjudications": [{"item_id": self.item["item_id"], "item_subject_sha256": self.item_subject,
                "disposition": "accepted", "selected_rendering_id": self.rendering["rendering_id"]}]}
        write_json(self.root / self.paths[2], self.adjudication)
        hashes = [p.sha256_bytes((self.root / path).read_bytes()) for path in self.paths]
        self.receipts = []
        for i, role in enumerate(("producer", "counter-reviewer", "adjudicator")):
            self.receipts.append({"receipt_id": self.ids[i], "task_id": f"/root/test_only_promotion_{('producer','counter_reviewer','adjudicator')[i]}",
                "role": role, "stage": "M3", "scope_id": self.batch["batch_id"],
                "input_sha256": self.input_hash if i == 0 else hashes[i - 1], "output_path": self.paths[i],
                "output_sha256": hashes[i], "review_of_receipt_id": "" if i == 0 else self.ids[i - 1],
                "context_policy": "full-context" if i != 1 else "isolated-context",
                "status": "accepted" if i == 2 else "completed", "created_at": f"2026-10-13T00:0{i}:00Z",
                "notes": "Synthetic test fixture, never a real project receipt."})
        self.tables["dossiers"] = [{"dossier_id": "DOS-000001", "item_id": self.item["item_id"], "stage": "M3",
            "research_batch_id": self.batch["batch_id"], "dossier_path": self.paths[0],
            "producer_receipt_id": self.ids[0], "review_receipt_id": self.ids[1], "adjudication_receipt_id": self.ids[2],
            "status": "accepted", "notes": "Synthetic test fixture only."}]
        self.write_tables()
        self.write_registry()

    def write_registry(self):
        write_tsv(self.registry, p.TASK_RECEIPT_HEADER, self.receipts)

    def write_tables(self):
        for name, header in p.NOMENCLATURE_TABLE_SCHEMAS.items():
            write_tsv(self.nom / f"{name}.tsv", header, self.tables[name])
        for name, header in p.TERMBASE_TABLE_SCHEMAS.items():
            write_tsv(self.termbase / f"{name}.tsv", header, self.terms[name])

    def run(self):
        # Only workspace paths are patched. Registry, chain, artifacts,
        # subject hashing and canonical promotion all execute real code.
        with mock.patch.multiple(p, ROOT=self.root, ISSUE_SCOPES_PATH=self.root / "data/editorial/issue-scopes.tsv"):
            return p.validate_nomenclature(self.corpus, "B" * 64, nomenclature_dir=self.nom,
                research_sources_path=self.root / "data/research/sources.tsv", receipt_path=self.registry,
                termbase_dir=self.termbase, m2_seed_path=self.root / "seed.tsv", m2_snapshot_path=self.snapshot)

    def artifacts(self, receipts=None, subject=None):
        with mock.patch.object(p, "ROOT", self.root):
            receipts = receipts or p.validate_task_receipts(self.registry)
            return p.validate_m3_n2n4_batch_artifacts(batch=self.batch,
                item_owners={self.item["item_id"]: self.item}, tables=self.tables, research_source_metadata=self.source_metadata,
                termbase_tables=self.terms, receipts=receipts, producer_receipt_id=self.ids[0],
                review_receipt_id=self.ids[1], adjudication_receipt_id=self.ids[2], dossier_path=self.paths[0],
                subject_sha256=subject or self.subject, m2_snapshot_path=self.snapshot, receipt_path=self.registry)


class PromotionRepresentationTests(unittest.TestCase):
    def fixture(self, **kwargs):
        tmp = tempfile.TemporaryDirectory(prefix="promotion-test-", dir=JOB)
        self.addCleanup(tmp.cleanup)
        return Fixture(Path(tmp.name), **kwargs)

    def assert_blocked(self, fixture, diagnostic=None):
        result = fixture.run()
        self.assertEqual(result["canonical_promotions"], 0, result)
        self.assertFalse(result["accepted_promotion_representations"], result)
        if diagnostic:
            self.assertTrue(any(diagnostic in message for message in result["errors"]), result["errors"])

    def test_accepted_exact_declaration_term_and_entity_through_full_entry(self):
        for owner_type in ("TERM", "ENT"):
            with self.subTest(owner_type=owner_type):
                f = self.fixture(owner_type=owner_type)
                f.freeze()
                artifact_report = f.artifacts()
                self.assertFalse(artifact_report["errors"], artifact_report)
                result = f.run()
                self.assertEqual(result["canonical_promotions"], 1, result)
                self.assertEqual(result["accepted_m3_batches"], 1, result)
                trace = result["accepted_promotion_representations"][f.item["item_id"]]
                self.assertEqual(trace["promotion_representation"], f.declaration)
                self.assertEqual(trace["producer_output_sha256"], f.receipts[0]["output_sha256"])
                self.assertEqual(trace["adjudication_receipt_id"], f.ids[2])
                # Deliberately lacks unrelated M2/N0 chains; this is not a
                # positive acceptance test of the entire synthetic project.
                self.assertFalse(result["valid"])
                self.assertFalse(result["english_naming_complete"])
                self.assertFalse(any("M3-N2N4-TEST-ONLY:" in s for s in result["errors"]), result["errors"])

    def test_original_literal_and_alias_variant_paths_remain(self):
        for owner_type, variant in (("TERM", False), ("ENT", False), ("TERM", True), ("ENT", True)):
            with self.subTest(owner_type=owner_type, variant=variant):
                f = self.fixture(owner_type=owner_type, declared=False, literal=True)
                if variant:
                    f.owner["zh" if owner_type == "TERM" else "zh_canonical"] = "测试短称"
                    if owner_type == "TERM":
                        f.terms["term-variants"] = [{"term_variant_id": "TVAR-0001", "term_id": "TERM-0001",
                            "zh_variant": f.item["zh_form"], "status": "approved"}]
                    else:
                        f.terms["aliases"] = [{"alias_id": "ALIAS-0001", "entity_id": "ENT-0001",
                            "zh_alias": f.item["zh_form"], "en_alias": f.rendering["english_form"], "status": "approved"}]
                f.freeze()
                result = f.run()
                self.assertEqual(result["canonical_promotions"], 1, result)
                self.assertFalse(result["accepted_promotion_representations"])

    def test_no_declaration_case_difference_is_not_inferred(self):
        f = self.fixture(declared=False, literal=True)
        f.owner["en_preferred"] = f.rendering["english_form"].upper()
        f.freeze()
        self.assertEqual(f.run()["accepted_m3_batches"], 1)
        self.assert_blocked(f)

    def test_exact_declared_binding_drift_is_rejected_even_with_fresh_chain(self):
        for field in ("item_id", "item_zh_form", "canonical_owner_id", "owner_zh_form",
                "owner_english_preferred", "selected_rendering_id", "selected_english_form", "producer_task_id"):
            with self.subTest(field=field):
                f = self.fixture()
                f.declaration[field] += "-drift"
                f.freeze()
                self.assert_blocked(f, f"promotion_representation.{field}")

    def test_relation_reason_conditions_and_evidence_cannot_be_omitted(self):
        for field in ("relation", "literary_reason", "conditions_and_limits", "evidence"):
            for value in (None, "", []):
                with self.subTest(field=field, value=value):
                    f = self.fixture()
                    f.declaration[field] = value
                    f.freeze()
                    self.assert_blocked(f, f"promotion_representation.{field}")
            with self.subTest(field=field, missing=True):
                f = self.fixture()
                del f.declaration[field]
                f.freeze()
                self.assert_blocked(f, f"promotion_representation.{field}")

    def test_owner_and_selected_rendering_must_be_approved_and_unambiguous(self):
        for changed in ("owner-status", "rendering-status", "owner-duplicate", "owner-wrong-table", "rendering-duplicate"):
            with self.subTest(changed=changed):
                f = self.fixture()
                if changed == "owner-status": f.owner["status"] = "freeze-candidate"
                elif changed == "rendering-status": f.rendering["status"] = "shortlisted"
                elif changed == "owner-duplicate": f.terms["terms"].append(copy.deepcopy(f.owner))
                elif changed == "owner-wrong-table":
                    f.terms["terms"] = []
                    f.terms["entities"] = [{"entity_id": "TERM-0001", "zh_canonical": "测试短称", "en_preferred": "Test Object", "status": "approved"}]
                else:
                    other = copy.deepcopy(f.rendering); other["rendering_id"] = "REND-000002"
                    f.tables["rendering-candidates"].append(other)
                f.freeze()
                self.assert_blocked(f, "promotion_representation requires one approved")

    def test_table_changes_make_the_old_exact_subject_chain_stale(self):
        for target, field in (("item", "zh_form"), ("item", "canonical_owner_id"),
                ("owner", "zh"), ("owner", "en_preferred"), ("owner", "status"),
                ("rendering", "rendering_id"), ("rendering", "english_form")):
            with self.subTest(target=target, field=field):
                f = self.fixture(); f.freeze()
                getattr(f, target)[field] += "-drift"
                f.write_tables()
                self.assert_blocked(f, "subject_sha256 does not match the governed payload")

    def test_missing_old_nonaccepted_and_nondistinct_chains_do_not_authorize(self):
        for changed in ("missing-C", "missing-A", "same-task", "wrong-scope", "old-P-edge",
                "rework", "unresolved", "stale", "superseded", "producer-draft-bytes"):
            with self.subTest(changed=changed):
                f = self.fixture(); f.freeze()
                if changed == "missing-C": del f.receipts[1]
                elif changed == "missing-A": del f.receipts[2]
                elif changed == "same-task": f.receipts[1]["task_id"] = f.receipts[0]["task_id"]
                elif changed == "wrong-scope": f.receipts[1]["scope_id"] = "M3-N2N4-OLD"
                elif changed == "old-P-edge": f.receipts[1]["input_sha256"] = "0" * 64
                elif changed in ("stale", "superseded"):
                    for receipt in f.receipts: receipt["status"] = changed
                elif changed == "producer-draft-bytes":
                    f.producer["item_records"][0]["n4_system_review"]["promotion_representation"]["conditions_and_limits"] += " Changed successor."
                    write_json(f.root / f.paths[0], f.producer)
                else: f.receipts[2]["status"] = "rework-required" if changed == "rework" else changed
                f.write_registry()
                self.assert_blocked(f)

    def test_draft_or_sibling_dossier_is_not_loaded_as_authority(self):
        f = self.fixture(declared=False); f.freeze()
        draft = copy.deepcopy(f.producer)
        draft["item_records"][0]["n4_system_review"]["promotion_representation"] = f.declaration
        write_json(f.root / "data/unreviewed-draft.json", draft)
        self.assert_blocked(f)
        f.tables["dossiers"][0]["dossier_path"] = "data/unreviewed-draft.json"
        f.write_tables()
        self.assert_blocked(f, "dossier_path must identify")

    def test_cross_item_transplant_is_rejected(self):
        f = self.fixture()
        f.declaration["item_id"] = "NOM-000002"
        f.freeze()
        self.assert_blocked(f, "promotion_representation.item_id")

    def test_locked_evidence_drift_and_escape_are_rejected(self):
        for changed in ("bytes", "missing", "escape", "hash"):
            with self.subTest(changed=changed):
                f = self.fixture()
                if changed == "escape": f.declaration["evidence"][0]["path"] = "../../outside.md"
                if changed == "hash": f.declaration["evidence"][0]["sha256"] = "not-a-hash"
                if changed == "missing": f.declaration["evidence"][0]["path"] = "docs/missing.md"
                f.freeze()
                if changed == "bytes": (f.root / "docs/fixture-evidence.md").write_text("Changed.\n", encoding="utf-8")
                self.assert_blocked(f, "promotion_representation.evidence[0]")

    def test_direct_standard_validator_rechecks_chain_bytes_and_subject(self):
        for changed in ("P", "C", "A", "subject", "hash-edge", "invalid-registry"):
            with self.subTest(changed=changed):
                f = self.fixture(); f.freeze()
                with mock.patch.object(p, "ROOT", f.root):
                    report = p.validate_task_receipts(f.registry)
                self.assertTrue(report["valid"], report)
                subject = None
                if changed in ("P", "C", "A"):
                    path = f.root / f.paths[("P", "C", "A").index(changed)]
                    path.write_bytes(path.read_bytes() + b" \n")
                elif changed == "subject": subject = "0" * 64
                elif changed == "hash-edge": report["by_id"][f.ids[1]]["input_sha256"] = "0" * 64
                else: report["valid"] = False
                result = f.artifacts(report, subject)
                self.assertTrue(result["errors"], result)
                self.assertFalse(result["promotion_representations"], result)

    def test_review_and_adjudication_must_describe_the_exact_successor(self):
        for changed in ("review-P-hash", "review-item-subject", "adjudication-C-hash", "adjudication-item-subject", "adjudication-rendering"):
            with self.subTest(changed=changed):
                f = self.fixture(); f.freeze()
                if changed.startswith("review"):
                    if changed.endswith("P-hash"): f.review["producer_output_sha256"] = "0" * 64
                    else: f.review["item_reviews"][0]["item_subject_sha256"] = "0" * 64
                    write_json(f.root / f.paths[1], f.review)
                    new_hash = p.sha256_bytes((f.root / f.paths[1]).read_bytes())
                    f.receipts[1]["output_sha256"] = new_hash
                    f.receipts[2]["input_sha256"] = new_hash
                    f.adjudication["review_output_sha256"] = new_hash
                elif changed.endswith("C-hash"): f.adjudication["review_output_sha256"] = "0" * 64
                elif changed.endswith("item-subject"): f.adjudication["item_adjudications"][0]["item_subject_sha256"] = "0" * 64
                else: f.adjudication["item_adjudications"][0]["selected_rendering_id"] = "REND-000002"
                write_json(f.root / f.paths[2], f.adjudication)
                f.receipts[2]["output_sha256"] = p.sha256_bytes((f.root / f.paths[2]).read_bytes())
                f.write_registry()
                self.assert_blocked(f)

    def test_untrusted_caller_receipt_dictionary_cannot_override_registry(self):
        f = self.fixture(); f.freeze()
        with mock.patch.object(p, "ROOT", f.root):
            forged_report = p.validate_task_receipts(f.registry)
        # The caller keeps an old accepted dictionary while the actual
        # registry says unresolved. A directly invoked artifact validator
        # must not export a declaration authorized by that caller dictionary.
        f.receipts[2]["status"] = "unresolved"
        f.write_registry()
        result = f.artifacts(forged_report)
        self.assertTrue(any("differs from the actual registry" in s for s in result["errors"]), result)
        self.assertFalse(result["promotion_representations"])
        self.assert_blocked(f)

    def test_unchanged_subject_m2_guard_and_support_modules(self):
        baseline = JOB / "baseline/scripts/novel_pipeline.py"
        trees = [ast.parse(path.read_text(encoding="utf-8")) for path in (baseline, CANDIDATE / "scripts/novel_pipeline.py")]
        for name in ("nomenclature_item_subject_sha256", "m3_item_promotion_projection",
                "m3_n2n4_batch_subject_sha256", "m3_n2n4_batch_input_manifest_sha256", "require_m2_external_acceptance_for_m3"):
            nodes = [next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name) for tree in trees]
            self.assertEqual(ast.dump(nodes[0]), ast.dump(nodes[1]), name)
        for name in ("pipeline_governance.py", "m2_recall_projection.py", "m3_m2_validation_reuse.py", "m2_recovery_successor.py"):
            self.assertEqual((JOB / "baseline/scripts" / name).read_bytes(), (CANDIDATE / "scripts" / name).read_bytes(), name)
        self.assertNotIn("promotion_representation", inspect.signature(p.validate_nomenclature).parameters)

    def test_schema2_input_still_executes_real_guard_and_rejects_missing_acceptance(self):
        f = self.fixture()
        write_json(f.snapshot, {"schema_version": 2, "status": "captured", "chinese_projection_sha256": "A" * 64})
        with mock.patch.object(p, "ROOT", f.root):
            with self.assertRaises(p.PipelineError):
                p.m3_n2n4_batch_input_manifest_sha256(f.batch["batch_id"], f.batch["item_ids"],
                    item_owners={f.item["item_id"]: f.item}, tables=f.tables, m2_snapshot_path=f.snapshot)


if __name__ == "__main__":
    unittest.main(verbosity=2)
