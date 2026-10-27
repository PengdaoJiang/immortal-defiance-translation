from __future__ import annotations

import copy
import importlib.util
import inspect
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from test_termbase import TEST_AREA as JOB_ROOT
from test_termbase import WORKSPACE_ROOT, pipeline


JOB_DATA = JOB_ROOT / "data"
JOB_DATA.mkdir(parents=True, exist_ok=True)
tempfile.tempdir = str(JOB_ROOT)


def _load_readonly_test_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


nomenclature_tests = _load_readonly_test_module(
    "legacy_g_existing_nomenclature_tests",
    WORKSPACE_ROOT / "tests" / "test_nomenclature.py",
)
nomenclature_tests.pipeline = pipeline
nomenclature_tests.ROOT = JOB_ROOT


class CandidateNomenclatureTests(nomenclature_tests.NomenclatureTests):
    @classmethod
    def setUpClass(cls):
        previous_root = pipeline.ROOT
        pipeline.ROOT = WORKSPACE_ROOT
        try:
            super().setUpClass()
        finally:
            pipeline.ROOT = previous_root

    def run(self, result=None):
        previous_root = pipeline.ROOT
        pipeline.ROOT = JOB_ROOT
        try:
            return super().run(result)
        finally:
            pipeline.ROOT = previous_root

    def test_candidate_termbase_directory_controls_owner_compatibility(self):
        previous_root = pipeline.ROOT
        pipeline.ROOT = WORKSPACE_ROOT
        try:
            return super().test_candidate_termbase_directory_controls_owner_compatibility()
        finally:
            pipeline.ROOT = previous_root

governance_tests = _load_readonly_test_module(
    "legacy_g_existing_governance_tests",
    WORKSPACE_ROOT / "tests" / "test_codex_governance.py",
)
governance_tests.pipeline = pipeline
governance_tests.ROOT = JOB_ROOT


def _promotion_fixture():
    entity_item = {
        field: "" for field in pipeline.NOMENCLATURE_TABLE_SCHEMAS["items"]
    }
    entity_item.update(
        item_id="NOM-000001",
        zh_form="铁柱",
        kind="name",
        first_source_unit="SU-000001",
        context_anchor="SU-000001-P0001",
        depth="B",
        cultural_density="low",
        recurrence_scope="local",
        mistranslation_risk="medium",
        source_status="clean",
        research_status="approved",
        canonical_owner_id="ENT-0001",
        notes="item note",
    )
    term_item = {
        field: "" for field in pipeline.NOMENCLATURE_TABLE_SCHEMAS["items"]
    }
    term_item.update(
        item_id="NOM-000002",
        zh_form="凝气期",
        kind="cultivation-stage",
        first_source_unit="SU-000017",
        context_anchor="SU-000017-P0001",
        depth="A",
        cultural_density="medium",
        recurrence_scope="whole-book",
        mistranslation_risk="high",
        source_status="clean",
        research_status="approved",
        canonical_owner_id="TERM-0001",
        notes="term item note",
    )
    tables = {name: [] for name in pipeline.NOMENCLATURE_TABLE_SCHEMAS}
    tables["items"] = [entity_item, term_item]
    termbase = {name: [] for name in pipeline.TERMBASE_TABLE_SCHEMAS}
    termbase["entities"] = [
        {
            "entity_id": "ENT-0001",
            "zh_canonical": "王林",
            "pinyin": "Wang Lin",
            "category": "person",
            "en_preferred": "Wang Lin",
            "status": "approved",
            "first_source_unit": "SU-000001",
            "description": "protagonist",
            "notes": "owner note",
        },
        {
            "entity_id": "ENT-0002",
            "zh_canonical": "李慕婉",
            "pinyin": "Li Muwan",
            "category": "person",
            "en_preferred": "Li Muwan",
            "status": "approved",
            "first_source_unit": "SU-000115",
            "description": "person",
            "notes": "second owner",
        },
    ]
    termbase["terms"] = [
        {
            "term_id": "TERM-0001",
            "zh": "凝气",
            "pinyin": "ningqi",
            "category": "cultivation-stage",
            "en_preferred": "Qi Condensation",
            "en_forbidden": "",
            "status": "approved",
            "first_source_unit": "SU-000017",
            "definition_or_scope": "fixture definition",
            "evidence": "fixture evidence",
            "notes": "term note",
        }
    ]
    termbase["aliases"] = [
        {
            "alias_id": "ALIAS-0001",
            "entity_id": "ENT-0001",
            "relation_type": "nickname",
            "zh_alias": "铁柱",
            "en_alias": "Iron Pillar",
            "valid_from_unit": "SU-000001",
            "valid_to_unit": "",
            "status": "approved",
            "notes": "nickname note",
        }
    ]
    termbase["relations"] = [
        {
            "relation_id": "REL-0001",
            "subject_entity_id": "ENT-0001",
            "relation_type": "assumed_identity",
            "object_entity_id": "ENT-0002",
            "valid_from_unit": "SU-000106",
            "valid_to_unit": "",
            "status": "approved",
            "evidence_or_note": "relation note",
        }
    ]
    termbase["term-variants"] = [
        {
            "term_variant_id": "TERMVAR-0001",
            "term_id": "TERM-0001",
            "zh_variant": "凝气期",
            "relation_type": "explicit-realm-form",
            "first_source_unit": "SU-000017",
            "status": "approved",
            "notes": "variant note",
        }
    ]
    owners = {row["item_id"]: row for row in tables["items"]}
    return owners, tables, termbase


def _m3_item_sha(item_id, owners, tables, termbase):
    return pipeline.nomenclature_item_subject_sha256(
        item_id,
        "M3",
        item_owners=owners,
        tables=tables,
        termbase_tables=termbase,
    )


class GConsumerCompatibilityTests(unittest.TestCase):
    def test_m3_subject_changes_for_current_owner_english_identity_and_notes(self):
        owners, tables, termbase = _promotion_fixture()
        entity_id = "NOM-000001"
        term_id = "NOM-000002"
        baseline_entity = _m3_item_sha(entity_id, owners, tables, termbase)
        baseline_term = _m3_item_sha(term_id, owners, tables, termbase)

        mutations = {
            "owner assignment": lambda o, t: o[entity_id].update(
                canonical_owner_id="ENT-0002"
            ),
            "owner English": lambda o, t: t["entities"][0].update(
                en_preferred="Wang Lin (changed)"
            ),
            "owner notes": lambda o, t: t["entities"][0].update(
                notes="changed owner note"
            ),
            "alias English": lambda o, t: t["aliases"][0].update(
                en_alias="Iron Column"
            ),
            "alias notes": lambda o, t: t["aliases"][0].update(
                notes="changed alias note"
            ),
            "relation evidence": lambda o, t: t["relations"][0].update(
                evidence_or_note="changed relation evidence"
            ),
        }
        for label, mutate in mutations.items():
            with self.subTest(field=label):
                changed_owners = copy.deepcopy(owners)
                changed_tables = copy.deepcopy(tables)
                changed_termbase = copy.deepcopy(termbase)
                mutate(changed_owners, changed_termbase)
                self.assertNotEqual(
                    baseline_entity,
                    _m3_item_sha(
                        entity_id, changed_owners, changed_tables, changed_termbase
                    ),
                )

        changed_termbase = copy.deepcopy(termbase)
        changed_termbase["terms"][0]["en_preferred"] = "Condensed Qi"
        self.assertNotEqual(
            baseline_term,
            _m3_item_sha(term_id, owners, tables, changed_termbase),
        )
        changed_termbase = copy.deepcopy(termbase)
        changed_termbase["terms"][0]["notes"] = "changed term note"
        self.assertNotEqual(
            baseline_term,
            _m3_item_sha(term_id, owners, tables, changed_termbase),
        )
        changed_termbase = copy.deepcopy(termbase)
        changed_termbase["term-variants"][0]["notes"] = "changed variant note"
        self.assertNotEqual(
            baseline_term,
            _m3_item_sha(term_id, owners, tables, changed_termbase),
        )

    def test_legacy_candidate_rows_do_not_enter_m3_subject(self):
        owners, tables, termbase = _promotion_fixture()
        baseline = _m3_item_sha("NOM-000001", owners, tables, termbase)
        with_legacy = copy.deepcopy(termbase)
        with_legacy["candidates"] = [
            {"candidate_id": "TERM-0001", "en_working": "historical spelling"}
        ]
        with_legacy["candidate-links"] = [
            {"candidate_id": "TERM-0001", "notes": "historical note"}
        ]
        first = _m3_item_sha("NOM-000001", owners, tables, with_legacy)
        with_legacy["candidates"][0]["en_working"] = "different historical spelling"
        with_legacy["candidate-links"][0]["notes"] = "different historical note"
        second = _m3_item_sha("NOM-000001", owners, tables, with_legacy)
        self.assertEqual(baseline, first)
        self.assertEqual(first, second)

    def test_m3_input_and_output_projection_drift_rejects_stale_artifacts(self):
        owners, tables, termbase = _promotion_fixture()
        item_id = "NOM-000002"
        batch = {"batch_id": "M3-N2N4-FIXTURE", "item_ids": [item_id]}
        with tempfile.TemporaryDirectory(dir=JOB_ROOT) as temporary:
            snapshot_path = Path(temporary) / "m2-snapshot.json"
            snapshot_path.write_text(
                json.dumps(
                    {
                        "schema_version": 1,
                        "status": "captured",
                        "chinese_projection_sha256": "A" * 64,
                    }
                )
                + "\n",
                encoding="utf-8",
            )
            old_input = pipeline.m3_n2n4_batch_input_manifest_sha256(
                batch["batch_id"],
                batch["item_ids"],
                item_owners=owners,
                tables=tables,
                m2_snapshot_path=snapshot_path,
            )
            old_m2_item = pipeline.nomenclature_item_subject_sha256(
                item_id, "M2", item_owners=owners, tables=tables
            )
            old_m3_item = _m3_item_sha(item_id, owners, tables, termbase)
            old_batch_subject = pipeline.m3_n2n4_batch_subject_sha256(
                batch["item_ids"],
                item_owners=owners,
                tables=tables,
                research_source_metadata={},
                termbase_tables=termbase,
            )

            producer = {
                "schema_version": 1,
                "dossier_type": "m3-n2-n4-naming-batch",
                "stage": "M3",
                "batch_id": batch["batch_id"],
                "input_manifest_sha256": old_input,
                "subject_sha256": old_batch_subject,
                "item_records": [
                    {
                        "item_id": item_id,
                        "m2_item_subject_sha256": old_m2_item,
                        "item_subject_sha256": old_m3_item,
                    }
                ],
            }
            review = {
                "schema_version": 1,
                "dossier_type": "m3-n2-n4-naming-counter-review",
                "stage": "M3",
                "batch_id": batch["batch_id"],
                "producer_receipt_id": "RCP-20261004-9001",
                "producer_output_sha256": "B" * 64,
                "subject_sha256": old_batch_subject,
                "item_reviews": [
                    {"item_id": item_id, "item_subject_sha256": old_m3_item}
                ],
            }
            adjudication = {
                "schema_version": 1,
                "dossier_type": "m3-n2-n4-naming-adjudication",
                "stage": "M3",
                "batch_id": batch["batch_id"],
                "producer_receipt_id": "RCP-20261004-9001",
                "review_receipt_id": "RCP-20261004-9002",
                "review_output_sha256": "C" * 64,
                "subject_sha256": old_batch_subject,
                "disposition": "accepted",
                "item_adjudications": [
                    {
                        "item_id": item_id,
                        "item_subject_sha256": old_m3_item,
                        "selected_rendering_id": None,
                    }
                ],
            }
            receipts = {
                "by_id": {
                    "RCP-20261004-9001": {
                        "input_sha256": old_input,
                        "output_path": "data/nomenclature/batches/producer.json",
                        "output_sha256": "B" * 64,
                    },
                    "RCP-20261004-9002": {
                        "output_path": "data/nomenclature/batches/review.json",
                        "output_sha256": "C" * 64,
                    },
                    "RCP-20261004-9003": {
                        "output_path": "data/nomenclature/batches/adjudication.json",
                        "output_sha256": "D" * 64,
                    },
                }
            }

            def read_artifact(_path, *, label):
                if "producer" in label:
                    return copy.deepcopy(producer), []
                if "counter-review" in label:
                    return copy.deepcopy(review), []
                return copy.deepcopy(adjudication), []

            def validate_current(subject, current_termbase, input_hash):
                receipts["by_id"]["RCP-20261004-9001"]["input_sha256"] = input_hash
                return pipeline.validate_m3_n2n4_batch_artifacts(
                    batch=batch,
                    item_owners=owners,
                    tables=tables,
                    research_source_metadata={},
                    termbase_tables=current_termbase,
                    receipts=receipts,
                    producer_receipt_id="RCP-20261004-9001",
                    review_receipt_id="RCP-20261004-9002",
                    adjudication_receipt_id="RCP-20261004-9003",
                    dossier_path=receipts["by_id"]["RCP-20261004-9001"]["output_path"],
                    subject_sha256=subject,
                    m2_snapshot_path=snapshot_path,
                )

            with mock.patch.object(
                pipeline, "_read_m1_json_artifact", side_effect=read_artifact
            ):
                drifted_termbase = copy.deepcopy(termbase)
                drifted_termbase["terms"][0]["en_preferred"] = "Condensed Qi"
                current_subject = pipeline.m3_n2n4_batch_subject_sha256(
                    batch["item_ids"],
                    item_owners=owners,
                    tables=tables,
                    research_source_metadata={},
                    termbase_tables=drifted_termbase,
                )
                output_result = validate_current(
                    current_subject, drifted_termbase, old_input
                )
                self.assertIn(
                    "item_subject_sha256 has drifted",
                    "\n".join(output_result["errors"]),
                )

                snapshot_path.write_text(
                    json.dumps(
                        {
                            "schema_version": 1,
                            "status": "captured",
                            "chinese_projection_sha256": "A" * 64,
                            "notes": "new snapshot bytes",
                        }
                    )
                    + "\n",
                    encoding="utf-8",
                )
                input_result = validate_current(
                    old_batch_subject,
                    termbase,
                    old_input,
                )
            self.assertIn(
                "producer input_sha256 does not match the current M2-bound M3 manifest",
                "\n".join(input_result["errors"]),
            )

    def test_current_m1_or_m2_nonacceptance_still_blocks_m3(self):
        required = (
            "local_source_structure_policy_accepted",
            "target_language_confirmed",
            "intended_use_confirmed",
            "full_text_alignment_completed",
            "chinese_nomenclature_research_completed",
        )
        for rejected_decision in (
            "full_text_alignment_completed",
            "chinese_nomenclature_research_completed",
        ):
            with self.subTest(decision=rejected_decision):
                decisions = {name: True for name in required}
                decisions[rejected_decision] = False
                with (
                    mock.patch.object(
                        pipeline,
                        "_current_corpus_for_assembly",
                        return_value=(None, None, None, None, object(), "A" * 64),
                    ),
                    mock.patch.object(
                        pipeline,
                        "validate_nomenclature",
                        return_value={"valid": True},
                    ),
                    mock.patch.object(
                        pipeline,
                        "validate_m2_nomenclature_snapshot",
                        return_value={"complete": True},
                    ),
                    mock.patch.object(pipeline, "load_json", return_value={}),
                    mock.patch.object(
                        pipeline, "validate_editorial_decisions", return_value=decisions
                    ),
                    mock.patch.object(
                        pipeline,
                        "validate_gate_artifact_locks",
                        return_value={"verified": {name: True for name in required}},
                    ),
                    mock.patch.object(
                        pipeline,
                        "validate_chinese_alignment",
                        return_value={"valid": True, "complete_for_translation": True},
                    ),
                    mock.patch.object(
                        pipeline, "validate_task_receipts", return_value={"valid": True}
                    ),
                    mock.patch(
                        "scripts.m2_recovery_successor.m0_external_route_compatibility",
                        return_value={"valid": True},
                    ),
                ):
                    with self.assertRaisesRegex(
                        pipeline.PipelineError,
                        "requires independently accepted current M1 and M2",
                    ):
                        pipeline.require_m2_external_acceptance_for_m3(
                            pipeline.M2_NOMENCLATURE_SNAPSHOT_PATH
                        )

    def test_seed_table_restriction_is_only_external_v2_english_history(self):
        source = inspect.getsource(pipeline.validate_nomenclature)
        self.assertIn('("entities", "terms")', source)
        self.assertIn("if external_route and v2_english_history", source)
        self.assertIn("else TERMBASE_TABLE_SCHEMAS", source)

    def test_m3_write_package_does_not_require_legacy_manifest(self):
        source = inspect.getsource(pipeline.assemble_m3_naming_system)
        self.assertNotIn("corpus-manifest.json", source)
        self.assertNotIn("TERMBASE_MANIFEST_PATH", source)
        self.assertIn("for table_name in TERMBASE_TABLE_SCHEMAS", source)
        self.assertIn("accepted_batch_ids != expected_batch_ids", source)
        self.assertIn('candidate_report["accepted_m3_batches"]', source)
        self.assertIn("_atomic_replace_file_set(payloads, verify=verify_formal_projection)", source)


class ExistingDistinctTaskGuardTests(unittest.TestCase):
    def test_same_task_for_production_review_adjudication_is_rejected(self):
        original_root = pipeline.ROOT
        try:
            pipeline.ROOT = JOB_ROOT
            case = governance_tests.CodexGovernanceTests(
                "test_one_codex_task_cannot_fill_all_three_chain_roles"
            )
            result = unittest.TestResult()
            case.run(result)
            self.assertTrue(
                result.wasSuccessful(),
                f"errors={result.errors}; failures={result.failures}",
            )
        finally:
            pipeline.ROOT = original_root


def load_tests(loader, standard_tests, pattern):
    suite = unittest.TestSuite()
    for name in (
        "test_m2_subject_excludes_later_canonical_owner_but_m3_includes_it",
        "test_m3_research_packages_follow_explicit_dossier_membership",
        "test_m3_subject_locks_status_source_metadata_and_owner_promotion",
        "test_m3_json_contract_checks_membership_not_literary_templates",
        "test_candidate_termbase_directory_controls_owner_compatibility",
        "test_m3_snapshot_not_started_capture_and_projection_drift",
        "test_m3_snapshot_missing_project_chain_does_not_write",
        "test_m3_batch_receipts_cannot_bypass_atomic_table_assembly",
        "test_m3_project_receipt_merge_is_exact_and_post_assembly_preflighted",
    ):
        suite.addTest(CandidateNomenclatureTests(name))
    suite.addTests(loader.loadTestsFromTestCase(GConsumerCompatibilityTests))
    suite.addTests(loader.loadTestsFromTestCase(ExistingDistinctTaskGuardTests))
    return suite
