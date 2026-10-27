"""Synthetic chain fixtures exercise real validators; never project acceptance.

Only paths are redirected. No M2 guard or acceptance/subject function is mocked.
Real P proposals are checked separately without constructing project receipts.
"""
import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from test_promotion_representation import Fixture, JOB, p, write_json, write_tsv


def species_fields(f):
    for old, new in (("owner_zh_form", "canonical_owner_zh"),
                     ("owner_english_preferred", "canonical_owner_english_form"),
                     ("relation", "relation_type"),
                     ("literary_reason", "literary_disposition"),
                     ("conditions_and_limits", "applicability")):
        f.declaration[new] = f.declaration.pop(old)


class CarrierCompatibilityTests(unittest.TestCase):
    def fixture(self, **kwargs):
        tmp = tempfile.TemporaryDirectory(prefix="carrier-test-", dir=JOB)
        self.addCleanup(tmp.cleanup)
        return Fixture(Path(tmp.name), **kwargs)

    def blocked(self, f, diagnostic=None):
        result = f.run()
        self.assertEqual(result["accepted_m3_batches"], 0, result)
        self.assertEqual(result["canonical_promotions"], 0, result)
        if diagnostic:
            self.assertTrue(any(diagnostic in e for e in result["errors"]), result["errors"])

    def structural(self, form=False):
        f = self.fixture(owner_type="ENT" if form else "TERM")
        species_fields(f)
        anchor = f.item["context_anchor"]
        f.declaration.update(representation_kind="Synthetic original P structural expression",
            relation_id="FORM-000001" if form else "TERMVAR-0001", source_anchor=anchor,
            relation_zh_form=f.owner["zh_canonical"] if form else f.item["zh_form"])
        if not form:
            f.declaration["relation_type"] = "explicit-realm-form"
            f.terms["term-variants"] = [{"term_variant_id": "TERMVAR-0001", "term_id": "TERM-0001",
                "zh_variant": f.item["zh_form"], "relation_type": "explicit-realm-form",
                "first_source_unit": f.item["first_source_unit"], "status": "approved", "notes": ""}]
        else:
            f.declaration["relation_type"] = "alias-surface"
            f.tables["forms"] = [{"form_id": "FORM-000001", "item_id": f.item["item_id"],
                "zh_form": f.owner["zh_canonical"], "relation_type": "alias-surface",
                "first_source_unit": f.item["first_source_unit"], "context_anchor": anchor,
                "source_status": "clean", "alignment_issue_ids": "", "notes": "synthetic explicit relation"}]
            f.declaration["conditional_carrier_key"] = {
                "item_id": f.item["item_id"], "form_id": "FORM-000001", "source_anchor": anchor}
            f.carrier = {"item_id": f.item["item_id"], "english_main_lexeme": f.rendering["english_form"],
                "producer_task_id": f.declaration["producer_task_id"], "local_limit": "Synthetic limited use only",
                "conditional_forms": [{"form_id": "FORM-000001", "source_anchor": anchor,
                    "form": f.owner["en_preferred"], "zh_form": f.owner["zh_canonical"],
                    "canonical_owner_id": f.item["canonical_owner_id"], "canonical_zh": f.owner["zh_canonical"],
                    "canonical_english": f.owner["en_preferred"], "condition": "Synthetic exact context only",
                    "relation": "Explicit P relation; do not infer another alias."}]}
            f.record["actual_uses"] = {"conditional_carrier": f.carrier}
            f.carrier_path = f.root / "data/fixture/conditional-forms-and-local-limits.jsonl"
            f.carrier_path.parent.mkdir(parents=True)
            f.carrier_path.write_text(json.dumps(f.carrier, ensure_ascii=False) + "\n", encoding="utf-8")
            f.attachments = [{"formal_target_path": f.carrier_path.relative_to(f.root).as_posix(),
                              "sha256": p.sha256_bytes(f.carrier_path.read_bytes())}]
        return f

    def test_both_original_field_shapes_use_full_accepted_call_path(self):
        for form in (False, True):
            f = self.structural(form); f.freeze()
            result = f.run()
            self.assertEqual(result["accepted_m3_batches"], 1, result)
            self.assertEqual(result["canonical_promotions"], 1, result)
            self.assertEqual(result["accepted_promotion_representations"][f.item["item_id"]]["promotion_representation"], f.declaration)
            self.assertFalse(result["valid"])  # Surrounding M2/N0 intentionally absent.

    def test_conflicting_synonyms_are_rejected_and_equal_synonyms_preserved(self):
        pairs = (("owner_zh_form", "canonical_owner_zh"),
                 ("owner_english_preferred", "canonical_owner_english_form"),
                 ("relation", "relation_type"), ("literary_reason", "literary_disposition"),
                 ("conditions_and_limits", "applicability"))
        for original, alternate in pairs:
            for changed in (False, True):
                with self.subTest(field=original, changed=changed):
                    f = self.fixture()
                    f.declaration[alternate] = f.declaration[original] + (" drift" if changed else "")
                    f.freeze()
                    if changed: self.blocked(f, "conflicts")
                    else: self.assertEqual(f.run()["canonical_promotions"], 1)

    def test_species_wrong_exact_values_are_rejected_with_fresh_chain(self):
        for field in ("canonical_owner_zh", "canonical_owner_english_form", "item_id",
                      "selected_rendering_id", "selected_english_form", "canonical_owner_id", "producer_task_id"):
            with self.subTest(field=field):
                f = self.structural(); f.declaration[field] += "-wrong"; f.freeze(); self.blocked(f)

    def test_termvar_binding_cannot_be_inferred_or_transplanted(self):
        for changed in ("relation-id", "no-id", "wrong-type", "zh", "owner", "anchor", "status", "duplicate"):
            with self.subTest(changed=changed):
                f = self.structural(); row = f.terms["term-variants"][0]
                if changed == "relation-id": f.declaration["relation_id"] = "TERMVAR-0002"
                elif changed == "no-id": del f.declaration["relation_id"]
                elif changed == "wrong-type": row["relation_type"] = "other"
                elif changed == "zh": row["zh_variant"] += "错"
                elif changed == "owner": row["term_id"] = "TERM-0002"
                elif changed == "anchor": f.declaration["source_anchor"] = "PT-000001-P0002"
                elif changed == "status": row["status"] = "freeze-candidate"
                else: f.terms["term-variants"].append(copy.deepcopy(row))
                f.freeze(); self.blocked(f, "relation_id")

    def test_form_binding_carrier_and_locked_attachment_must_all_match(self):
        for changed in ("wrong-item", "wrong-zh", "wrong-anchor", "wrong-type", "no-form", "duplicate-form",
                        "key", "no-carrier", "form-english", "main-english", "carrier-producer", "form-owner",
                        "condition", "limit", "no-attachment", "attachment-bytes", "attachment-hash", "attachment-row"):
            with self.subTest(changed=changed):
                f = self.structural(True); row = f.tables["forms"][0]; cf = f.carrier["conditional_forms"][0]
                if changed == "wrong-item": row["item_id"] = "NOM-000002"
                elif changed == "wrong-zh": row["zh_form"] += "错"
                elif changed == "wrong-anchor": row["context_anchor"] = "PT-000001-P0002"
                elif changed == "wrong-type": row["relation_type"] = "other"
                elif changed == "no-form": f.tables["forms"] = []
                elif changed == "duplicate-form": f.tables["forms"].append(copy.deepcopy(row))
                elif changed == "key": f.declaration["conditional_carrier_key"]["form_id"] = "FORM-000002"
                elif changed == "no-carrier": del f.record["actual_uses"]
                elif changed == "form-english": cf["form"] += "-wrong"
                elif changed == "main-english": f.carrier["english_main_lexeme"] += "-wrong"
                elif changed == "carrier-producer": f.carrier["producer_task_id"] += "-wrong"
                elif changed == "form-owner": cf["canonical_owner_id"] = "ENT-0002"
                elif changed == "condition": cf["condition"] = ""
                elif changed == "limit": f.carrier["local_limit"] = ""
                elif changed == "no-attachment": f.attachments = []
                elif changed == "attachment-hash": f.attachments[0]["sha256"] = "0" * 64
                elif changed == "attachment-row":
                    altered = copy.deepcopy(f.carrier); altered["local_limit"] += " changed but rehashed"
                    f.carrier_path.write_text(json.dumps(altered) + "\n", encoding="utf-8")
                    f.attachments[0]["sha256"] = p.sha256_bytes(f.carrier_path.read_bytes())
                f.freeze()
                if changed == "attachment-bytes": f.carrier_path.write_bytes(f.carrier_path.read_bytes() + b" \n")
                self.blocked(f)

    def test_species_unaccepted_or_old_chain_cannot_authorize(self):
        for form in (False, True):
            for changed in ("unresolved", "old-P", "missing-C"):
                f = self.structural(form); f.freeze()
                if changed == "unresolved": f.receipts[2]["status"] = "unresolved"
                elif changed == "old-P": f.receipts[1]["input_sha256"] = "0" * 64
                else: del f.receipts[1]
                f.write_registry(); self.blocked(f)


class PinyinSourceTests(unittest.TestCase):
    def fixture(self, disposition="proper-name-pinyin-route", evidence_type="analytical-equivalent", language="zh"):
        tmp = tempfile.TemporaryDirectory(prefix="pinyin-test-", dir=JOB)
        self.addCleanup(tmp.cleanup)
        f = Fixture(Path(tmp.name), declared=False, literal=True)
        source = {key: "" for key in p.RESEARCH_SOURCE_HEADER}
        source.update(source_id="SRC-TEST-ORTHOGRAPHY", tier="authoritative-reference", language=language,
            source_kind="institutional-reference", authority_level="institutional", title="Synthetic orthographic standard",
            publisher_or_owner="Synthetic institution", locator="Synthetic locator, not a consulted source",
            accessed_at="2026-10-13", allowed_use="Synthetic spelling support only; not English attestation")
        f.source_metadata = {source["source_id"]: source}
        write_tsv(f.root / "data/research/sources.tsv", p.RESEARCH_SOURCE_HEADER, [source])
        precedent = {key: "" for key in p.NOMENCLATURE_TABLE_SCHEMAS["english-precedents"]}
        precedent.update(precedent_id="ENPR-000001", item_id=f.item["item_id"], domain="linguistics",
            english_form=f.rendering["english_form"], source_id=source["source_id"], locator="Synthetic specific spelling rule",
            evidence_type=evidence_type, status="verified", sense_scope="Spelling support, no attested full fictional name")
        f.tables["english-precedents"] = [precedent]
        f.record["n2_correspondence"] = {"disposition": disposition, "source_ids": [source["source_id"]],
            "justification": "Synthetic P applies surname order and joining only; no individual pronunciation or lexical attestation."}
        return f

    def check_source(self, f, allowed, professional=0, attested=0):
        result = f.run()
        failures = [e for e in result["errors"] if "verified English precedent requires a qualified" in e]
        self.assertEqual(not failures, allowed, result)
        self.assertEqual(result["qualified_professional_english_records"], professional, result)
        self.assertEqual(result["attested_professional_english_forms"], attested, result)
        self.assertFalse(result["valid"])  # Not a whole synthetic project acceptance.
        return result

    def test_accepted_exact_route_allows_zh_without_professional_or_attested_count(self):
        for language in ("zh", "zh-CN"):
            f = self.fixture(language=language); f.freeze()
            artifact = f.artifacts()
            self.assertFalse(artifact["errors"], artifact)
            self.assertEqual(artifact["pinyin_source_routes"][f.item["item_id"]], f.record["n2_correspondence"])
            self.assertEqual(self.check_source(f, True)["accepted_m3_batches"], 1)
            self.assertEqual(f.source_metadata["SRC-TEST-ORTHOGRAPHY"]["language"], language)

    def test_attested_and_ordinary_analytical_zh_still_rejected(self):
        for route, evidence in (("proper-name-pinyin-route", "attested"),
                                ("attested-professional-correspondence", "analytical-equivalent"),
                                ("attested-professional-correspondence", "attested"),
                                ("analytical-equivalent", "analytical-equivalent"),
                                ("no-qualified-correspondence-after-search", "analytical-equivalent")):
            f = self.fixture(disposition=route, evidence_type=evidence); f.freeze(); self.check_source(f, False)

    def test_no_missing_old_wrong_or_nonaccepted_chain_authorizes_zh(self):
        for changed in ("missing-P", "missing-C", "missing-A", "old-P-edge", "same-task", "scope", "unresolved",
                        "rework-required", "superseded", "draft", "row-draft", "source-drift", "precedent-drift", "item-drift"):
            with self.subTest(changed=changed):
                f = self.fixture(); f.freeze()
                if changed.startswith("missing"):
                    del f.receipts[("missing-P", "missing-C", "missing-A").index(changed)]
                elif changed == "old-P-edge": f.receipts[1]["input_sha256"] = "0" * 64
                elif changed == "same-task": f.receipts[1]["task_id"] = f.receipts[0]["task_id"]
                elif changed == "scope": f.receipts[2]["scope_id"] = "M3-N2N4-WRONG"
                elif changed in ("unresolved", "rework-required", "superseded"): f.receipts[2]["status"] = changed
                elif changed == "draft":
                    f.producer["item_records"][0]["n2_correspondence"]["justification"] += " changed"
                    write_json(f.root / f.paths[0], f.producer)
                elif changed == "row-draft":
                    f.tables["dossiers"][0]["status"] = "draft"; f.write_tables()
                elif changed == "source-drift":
                    f.source_metadata["SRC-TEST-ORTHOGRAPHY"]["allowed_use"] += " changed"
                    write_tsv(f.root / "data/research/sources.tsv", p.RESEARCH_SOURCE_HEADER, f.source_metadata.values())
                elif changed == "precedent-drift":
                    f.tables["english-precedents"][0]["locator"] += " changed"; f.write_tables()
                else: f.item["notes"] += " changed"; f.write_tables()
                f.write_registry(); self.check_source(f, False)

    def test_cross_item_or_unlisted_source_cannot_borrow_the_route(self):
        for changed in ("source-unlisted", "item", "record-item", "unknown-source", "missing-source-ids", "justification"):
            with self.subTest(changed=changed):
                f = self.fixture()
                if changed == "source-unlisted": f.record["n2_correspondence"]["source_ids"] = []
                elif changed == "item": f.tables["english-precedents"][0]["item_id"] = "NOM-000002"
                elif changed == "record-item": f.record["item_id"] = "NOM-000002"
                elif changed == "unknown-source": f.tables["english-precedents"][0]["source_id"] = "SRC-TEST-UNKNOWN"
                elif changed == "missing-source-ids": del f.record["n2_correspondence"]["source_ids"]
                else: del f.record["n2_correspondence"]["justification"]
                f.freeze(); self.check_source(f, False)

    def test_metadata_eligibility_is_not_a_source_id_allowlist(self):
        for field, value in (("language", "sa"), ("tier", "scholarly-monograph"),
                             ("source_kind", "dictionary"), ("authority_level", "scholarly")):
            f = self.fixture(); f.source_metadata["SRC-TEST-ORTHOGRAPHY"][field] = value
            write_tsv(f.root / "data/research/sources.tsv", p.RESEARCH_SOURCE_HEADER, f.source_metadata.values())
            f.freeze(); self.check_source(f, False)
        f = self.fixture(); source = f.source_metadata.pop("SRC-TEST-ORTHOGRAPHY")
        source["source_id"] = "SRC-ANOTHER-INSTITUTIONAL-SPELLING"; f.source_metadata[source["source_id"]] = source
        f.tables["english-precedents"][0]["source_id"] = source["source_id"]
        f.record["n2_correspondence"]["source_ids"] = [source["source_id"]]
        write_tsv(f.root / "data/research/sources.tsv", p.RESEARCH_SOURCE_HEADER, [source])
        f.freeze(); self.check_source(f, True)

    def test_valid_item_route_does_not_authorize_a_second_known_item_or_source(self):
        for changed in ("item", "source"):
            f = self.fixture()
            extra = copy.deepcopy(f.tables["english-precedents"][0])
            extra["precedent_id"] = "ENPR-000002"
            if changed == "item":
                item = copy.deepcopy(f.item)
                item.update(item_id="NOM-000002", zh_form="另称", canonical_owner_id="")
                f.tables["items"].append(item)
                extra["item_id"] = item["item_id"]
            else:
                source = copy.deepcopy(f.source_metadata["SRC-TEST-ORTHOGRAPHY"])
                source["source_id"] = "SRC-OTHER-UNBOUND-SPELLING"
                f.source_metadata[source["source_id"]] = source
                extra["source_id"] = source["source_id"]
                write_tsv(f.root / "data/research/sources.tsv", p.RESEARCH_SOURCE_HEADER, f.source_metadata.values())
            f.tables["english-precedents"].append(extra)
            f.freeze()
            result = self.check_source(f, False)
            self.assertEqual(result["accepted_m3_batches"], 1, result)
            self.assertEqual(len([e for e in result["errors"] if "verified English precedent requires a qualified" in e]), 1)

    def test_rehashed_wrong_n2_review_or_adjudication_body_cannot_authorize(self):
        for changed in ("C-P-hash", "C-item", "A-C-hash", "A-item", "A-rendering"):
            f = self.fixture(); f.freeze()
            if changed.startswith("C"):
                if changed == "C-P-hash": f.review["producer_output_sha256"] = "0" * 64
                else: f.review["item_reviews"][0]["item_subject_sha256"] = "0" * 64
                write_json(f.root / f.paths[1], f.review)
                c_hash = p.sha256_bytes((f.root / f.paths[1]).read_bytes())
                f.receipts[1]["output_sha256"] = c_hash; f.receipts[2]["input_sha256"] = c_hash
                f.adjudication["review_output_sha256"] = c_hash
            elif changed == "A-C-hash": f.adjudication["review_output_sha256"] = "0" * 64
            elif changed == "A-item": f.adjudication["item_adjudications"][0]["item_subject_sha256"] = "0" * 64
            else: f.adjudication["item_adjudications"][0]["selected_rendering_id"] = "REND-000002"
            write_json(f.root / f.paths[2], f.adjudication)
            f.receipts[2]["output_sha256"] = p.sha256_bytes((f.root / f.paths[2]).read_bytes())
            f.write_registry(); self.check_source(f, False)

    def test_other_english_professional_counts_and_qualification_are_preserved(self):
        for evidence, count in (("attested", 1), ("analytical-equivalent", 0)):
            f = self.fixture(disposition="analytical-equivalent", language="en", evidence_type=evidence)
            f.freeze(); self.check_source(f, True, professional=1, attested=count)
        for language in ("en", "multilingual"):
            for field, value in (("tier", "search-lead"), ("source_kind", "project-record"), ("authority_level", "project-only")):
                f = self.fixture(language=language)
                f.source_metadata["SRC-TEST-ORTHOGRAPHY"][field] = value
                write_tsv(f.root / "data/research/sources.tsv", p.RESEARCH_SOURCE_HEADER, f.source_metadata.values())
                f.freeze(); self.check_source(f, False)

    def test_direct_validator_rechecks_registry_outputs_and_all_chain_edges_for_n2(self):
        for changed in ("registry", "P", "C", "A", "subject", "C-edge", "A-edge"):
            f = self.fixture(); f.freeze()
            with mock.patch.object(p, "ROOT", f.root): receipt_report = p.validate_task_receipts(f.registry)
            subject = None
            if changed == "registry": f.receipts[2]["status"] = "unresolved"; f.write_registry()
            elif changed in ("P", "C", "A"):
                path = f.root / f.paths[("P", "C", "A").index(changed)]; path.write_bytes(path.read_bytes() + b" \n")
            elif changed == "subject": subject = "0" * 64
            else: receipt_report["by_id"][f.ids[1 if changed == "C-edge" else 2]]["input_sha256"] = "0" * 64
            artifact = f.artifacts(receipt_report, subject)
            self.assertTrue(artifact["errors"], artifact)
            self.assertFalse(artifact["pinyin_source_routes"], artifact)


if __name__ == "__main__":
    unittest.main(verbosity=2)
