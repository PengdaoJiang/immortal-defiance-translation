from __future__ import annotations

import hashlib
import importlib.util
import sys
import tempfile
import types
import unittest
from dataclasses import replace
from pathlib import Path
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (
    ROOT
    / "build"
    / "staging"
    / "m2-repair-20260828-candidate"
    / "finalize_adjudications.py"
)
CANDIDATE_ROOT = SCRIPT.parent
sys.path.insert(0, str(CANDIDATE_ROOT))
import recall_projection_loader as projection_loader  # noqa: E402
import project_producers as producer_publisher  # noqa: E402
projection_implementation = projection_loader._implementation


TEST_PROJECTION_LOCK = projection_loader.producer_adoption_root_lock()
STRICT_VALIDATE_PRODUCER_ADOPTION = (
    projection_implementation.validate_producer_adoption
)
SPEC = importlib.util.spec_from_file_location("m2_finalize_adjudications", SCRIPT)
assert SPEC is not None and SPEC.loader is not None
module = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = module
SPEC.loader.exec_module(module)


class FinalizeAdjudicationTests(unittest.TestCase):
    def test_receipt_plan_freezes_existing_new_and_project_mappings(self) -> None:
        receipt_plan = module.receipt_plan
        frozen = receipt_plan.LOCKED_BATCH_SPECS
        self.assertEqual(len(frozen), 303)
        canonical = "".join(
            "\t".join((spec.scope_id, *receipt_plan.receipt_ids(spec))) + "\n"
            for spec in frozen
        ).encode("utf-8")
        self.assertEqual(
            hashlib.sha256(canonical).hexdigest().upper(),
            "68B5985E0F97E8CA8BC25AD64E99F946A3AEC413782F813BB3FBEC448A240693",
        )
        frozen_ids = [
            receipt_id
            for spec in frozen
            for receipt_id in receipt_plan.receipt_ids(spec)
        ]
        self.assertEqual(
            frozen_ids,
            [f"RCP-20260828-{number:04d}" for number in range(1, 910)],
        )

        expected_new = {
            "M2-N0-V06-07": (
                "RCP-20260828-0913",
                "RCP-20260828-0914",
                "RCP-20260828-0915",
            ),
            "M2-N0-V11-14": (
                "RCP-20260828-0916",
                "RCP-20260828-0917",
                "RCP-20260828-0918",
            ),
            "M2-N0-V12-09": (
                "RCP-20260828-0919",
                "RCP-20260828-0920",
                "RCP-20260828-0921",
            ),
        }
        self.assertEqual(
            {
                spec.scope_id: receipt_plan.receipt_ids(spec)
                for spec in receipt_plan.NEW_N0_BATCH_SPECS
            },
            expected_new,
        )
        self.assertEqual(
            receipt_plan.receipt_ids(receipt_plan.PROJECT_SPEC),
            (
                "RCP-20260828-0910",
                "RCP-20260828-0911",
                "RCP-20260828-0912",
            ),
        )

        target_specs = receipt_plan.batch_specs_for_required_scopes(
            (
                *(spec.scope_id for spec in frozen),
                *expected_new,
            )
        )
        self.assertEqual(len(target_specs), 306)
        self.assertEqual(
            sum(spec.scope_id.startswith("M2-N0-") for spec in target_specs),
            139,
        )
        self.assertEqual(
            sum(spec.scope_id.startswith("M2-N1-") for spec in target_specs),
            167,
        )
        self.assertEqual(target_specs[-3:], receipt_plan.NEW_N0_BATCH_SPECS)
        self.assertEqual(
            len({spec.scope_id for spec in target_specs}),
            len(target_specs),
        )
        batch_ids = {
            receipt_id
            for spec in target_specs
            for receipt_id in receipt_plan.receipt_ids(spec)
        }
        project_ids = set(receipt_plan.receipt_ids(receipt_plan.PROJECT_SPEC))
        self.assertFalse(batch_ids & project_ids)
        self.assertEqual(
            batch_ids | project_ids,
            {f"RCP-20260828-{number:04d}" for number in range(1, 922)},
        )
        issuance_order = (*target_specs, receipt_plan.PROJECT_SPEC)
        self.assertIs(issuance_order[-1], receipt_plan.PROJECT_SPEC)
        self.assertLess(
            max(receipt_plan.receipt_number(value) for value in project_ids),
            min(
                receipt_plan.receipt_number(value)
                for spec in receipt_plan.NEW_N0_BATCH_SPECS
                for value in receipt_plan.receipt_ids(spec)
            ),
        )
        with self.assertRaisesRegex(RuntimeError, "exact frozen extension"):
            receipt_plan.batch_specs_for_required_scopes(
                (
                    *(spec.scope_id for spec in frozen),
                    receipt_plan.NEW_N0_BATCH_SPECS[0].scope_id,
                )
            )
        with self.assertRaisesRegex(RuntimeError, "exact frozen extension"):
            receipt_plan.batch_specs_for_required_scopes(
                (*(spec.scope_id for spec in frozen), "M2-N0-V99-99")
            )
        receipt_plan.validate_recall_batch_specs()

    def test_producer_publisher_scopes_morphology_lock_to_n1(self) -> None:
        adoption_lock = dict(TEST_PROJECTION_LOCK)
        n0 = {
            "literary_ledger_path": producer_publisher.N0_LEDGER.relative_to(
                producer_publisher.ROOT
            ).as_posix(),
            "literary_ledger_sha256": producer_publisher.sha(
                producer_publisher.N0_LEDGER
            ),
            "recall_projection_root_lock": adoption_lock,
        }
        producer_publisher.ledger_lock(
            n0, kind="N0", batch_id="M2-N0-TEST", adoption_lock=adoption_lock
        )
        n1 = {
            "literary_ledger_path": producer_publisher.N1_LEDGER.relative_to(
                producer_publisher.ROOT
            ).as_posix(),
            "literary_ledger_sha256": producer_publisher.sha(
                producer_publisher.N1_LEDGER
            ),
            "retirement_literary_ledger_path": producer_publisher.RETIREMENT_LEDGER.relative_to(
                producer_publisher.ROOT
            ).as_posix(),
            "retirement_literary_ledger_sha256": producer_publisher.sha(
                producer_publisher.RETIREMENT_LEDGER
            ),
            "morphology_ledger_path": producer_publisher.MORPHOLOGY_LEDGER.relative_to(
                producer_publisher.ROOT
            ).as_posix(),
            "morphology_ledger_sha256": "F" * 64,
            "recall_projection_root_lock": adoption_lock,
        }
        with self.assertRaisesRegex(RuntimeError, "morphology-ledger lock drift"):
            producer_publisher.ledger_lock(
                n1, kind="N1", batch_id="M2-N1-TEST", adoption_lock=adoption_lock
            )

    def locked_batch(
        self, *, conflicts: tuple[object, ...] = (), members: tuple[str, ...] = ("NOM-000001",)
    ) -> object:
        spec = types.SimpleNamespace(
            scope_id="M2-N1-0001",
            producer_receipt_id="RCP-20260828-0001",
            counter_receipt_id="RCP-20260828-0002",
            adjudication_receipt_id="RCP-20260828-0003",
        )
        return module.LockedBatch(
            spec=spec,
            kind="N1",
            producer_path=Path("producer.json"),
            counter_path=Path("counter.json"),
            adjudication_path=Path("adjudication.json"),
            producer={
                "subject_sha256": "A" * 64,
                "recall_projection_root_lock": dict(TEST_PROJECTION_LOCK),
            },
            counter={},
            producer_sha="B" * 64,
            counter_sha="C" * 64,
            member_ids=members,
            producer_records={},
            review_records={},
            conflicts=conflicts,
        )

    def test_exact_index_rejects_duplicate_and_incomplete_membership(self) -> None:
        with self.assertRaisesRegex(RuntimeError, "duplicate NOM-000001"):
            module.exact_index(
                [{"item_id": "NOM-000001"}, {"item_id": "NOM-000001"}],
                "item_id",
                ("NOM-000001",),
                label="records",
            )
        with self.assertRaisesRegex(RuntimeError, "member mismatch"):
            module.exact_index(
                [{"item_id": "NOM-000001"}],
                "item_id",
                ("NOM-000001", "NOM-000002"),
                label="records",
            )

    def test_literary_validator_does_not_classify_prose_tokens(self) -> None:
        # Literary adequacy belongs to the locked Codex review chain.  This
        # helper must not turn vocabulary or repeated wording into a machine
        # acceptance/rejection rule; structural presence is tested elsewhere.
        module.validate_literary(
            "producer沿用global owner后交counter复核。",
            label="rationale",
        )
        module.validate_literary(
            {"counter_recommendation": "accepted", "anchor": "SU-000001-P0001"},
            label="structured",
        )

    def test_receipt_preflight_requires_exact_projection_root_lock(self) -> None:
        receipt_plan = module.receipt_plan
        self.assertEqual(
            receipt_plan.require_recall_projection_root_lock(
                dict(TEST_PROJECTION_LOCK), label="synthetic producer"
            ),
            TEST_PROJECTION_LOCK,
        )
        drifted = dict(TEST_PROJECTION_LOCK)
        drifted["projection_manifest_sha256"] = "F" * 64
        with self.assertRaisesRegex(
            RuntimeError, "recall_projection_root_lock mismatch"
        ):
            receipt_plan.require_recall_projection_root_lock(
                drifted, label="synthetic producer"
            )
        with self.assertRaisesRegex(
            RuntimeError, "recall_projection_root_lock mismatch"
        ):
            receipt_plan.require_recall_projection_root_lock(
                {**TEST_PROJECTION_LOCK, "extra": "not-allowed"},
                label="synthetic adjudication",
            )

    def test_strict_adoption_rejects_partial_schema(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            adoption = Path(temporary) / "adoption.json"
            adoption.write_bytes(b'{"schema_version":1}\n')
            with mock.patch.object(
                projection_implementation, "PRODUCER_ADOPTION_PATH", adoption
            ):
                with self.assertRaisesRegex(ValueError, "schema drift"):
                    STRICT_VALIDATE_PRODUCER_ADOPTION()

    def test_root_decision_locks_dynamic_members_and_blocks_shortcut(self) -> None:
        batch = self.locked_batch(members=("NOM-000001", "NOM-001984"))
        document = module.decision_template((batch,))
        document["batch_decisions"][0].update(
            {
                "adjudicator_reading": "SU-000001-P0001与完整记录相互印证，本包的中文词界和义界可接受。",
                "remaining_uncertainty": "后续若有新的中文见证或校勘改动，本包仍须按变化后的锚重新审理。",
            }
        )
        indexed = module.validate_decisions(document, (batch,))
        self.assertEqual(
            indexed["M2-N1-0001"]["decision"],
            "accept-uncontested-recommendations",
        )
        self.assertEqual(
            module.chain_rows((batch,))[0]["member_ids"],
            ["NOM-000001", "NOM-001984"],
        )

        conflict = module.Conflict("NOM-000001", "rework-required")
        disputed = self.locked_batch(conflicts=(conflict,))
        shortcut = module.decision_template((disputed,))
        shortcut["batch_decisions"][0] = {
            "batch_id": "M2-N1-0001",
            "decision": "accept-uncontested-recommendations",
            "adjudicator_reading": "SU-000001-P0001所见完整称名能够支撑当前中文词界与小说义判断。",
            "remaining_uncertainty": "更早同形书证仍可能改变来源层级，但不改变本次必须处理已记录异议的责任。",
        }
        with self.assertRaisesRegex(RuntimeError, "requires resolve-challenges"):
            module.validate_decisions(shortcut, (disputed,))

    def test_disagreement_requires_exact_substantive_override(self) -> None:
        conflict = module.Conflict("NOM-000001", "rework-required")
        batch = self.locked_batch(conflicts=(conflict,))
        document = module.decision_template((batch,))
        document["batch_decisions"][0].update(
            {
                "adjudicator_reading": "SU-000001-P0001的完整称名、身份回指与后续复现足以支撑独立项目。",
                "remaining_uncertainty": "现有中文材料未穷尽更早同形谱系，来源层级仍随新增合格见证重开。",
            }
        )
        override = document["batch_decisions"][0]["member_decisions"][0]
        override.update(
            {
                "disposition": "accepted",
                "challenge_disposition": "SU-000001-P0001所见完整称名足以排除同形普通用法。",
                "rationale": "SU-000001-P0001的称名、身份和后续回指连续一致，维持独立项目。",
                "remaining_uncertainty": "现有中文锚未解释更早同形谱系；该缺口不改变本书中的指称边界。",
            }
        )
        indexed = module.validate_decisions(document, (batch,))
        self.assertEqual(indexed["M2-N1-0001"]["decision"], "resolve-challenges")

    def test_n1_member_clarification_is_optional_and_refines_only_two_fields(self) -> None:
        batch = self.locked_batch(members=("NOM-000001", "NOM-001984"))
        document = module.decision_template((batch,))
        self.assertNotIn("member_clarifications", document["batch_decisions"][0])
        document["batch_decisions"][0].update(
            {
                "adjudicator_reading": "SU-000001-P0001中的全称与回指足以维持本包的中文义界。",
                "remaining_uncertainty": "新增中文见证仍可能细化来源层级，但不改变当前词条的边界。",
                "member_clarifications": [
                    {
                        "member_id": "NOM-001984",
                        "rationale": "该条目的当前中文语境可由完整称名和连续回指共同支撑。",
                        "remaining_uncertainty": "更早同形材料尚未穷尽，来源说明仍随新见证重开。",
                    }
                ],
            }
        )
        indexed = module.validate_decisions(document, (batch,))
        self.assertEqual(
            module.clarifications_for(indexed["M2-N1-0001"])["NOM-001984"]["rationale"],
            "该条目的当前中文语境可由完整称名和连续回指共同支撑。",
        )

        source = {
            "item_subject_sha256": "D" * 64,
            "morphology": "此词由稳定的中文构词成分组成。",
            "morphology_rationale": "现有中文上下文保留其构词层次。",
            "novel_sense": "它在本书中指向一个稳定的叙事对象。",
            "counterexamples": "不把同形普通用法并入本条。",
            "upstream_or_no_source": {"disposition": "no-upstream", "rationale": "未见独立上游条目。"},
            "uncertainty_confidence": "来源层级仍保留开放空间。",
        }
        review = {
            "recommendation": "accepted",
            "counter_reading": "复核未见会改变当前中文边界的反证。",
            "remaining_uncertainty": "新增合格中文见证可重开来源判断。",
        }
        assembled_batch = replace(
            batch,
            member_ids=("NOM-001984",),
            producer_records={"NOM-001984": source},
            review_records={"NOM-001984": review},
        )
        state = types.SimpleNamespace(origins={"NOM-001984": ()})
        baseline = module.n1_member(assembled_batch, "NOM-001984", state, None, None)
        clarification = module.clarifications_for(indexed["M2-N1-0001"])["NOM-001984"]
        refined = module.n1_member(
            assembled_batch, "NOM-001984", state, None, clarification
        )
        self.assertEqual(
            {key for key in baseline if baseline[key] != refined[key]},
            {"rationale", "remaining_uncertainty"},
        )
        self.assertEqual(refined["accepted_findings"], baseline["accepted_findings"])
        self.assertEqual(refined["item_subject_sha256"], baseline["item_subject_sha256"])
        self.assertEqual(refined["source_disposition"], baseline["source_disposition"])

    def test_member_clarifications_reject_invalid_members_and_schema(self) -> None:
        def document_for(batch: object) -> dict[str, object]:
            document = module.decision_template((batch,))
            document["batch_decisions"][0].update(
                {
                    "adjudicator_reading": "SU-000001-P0001中的完整称名足以支撑当前中文判断。",
                    "remaining_uncertainty": "新增中文见证仍可能细化来源层级。",
                }
            )
            return document

        valid = {
            "member_id": "NOM-000001",
            "rationale": "完整称名与后续回指共同支撑当前中文义界。",
            "remaining_uncertainty": "来源层级仍可随着新中文见证细化。",
        }
        batch = self.locked_batch(members=("NOM-000001", "NOM-001984"))

        duplicate = document_for(batch)
        duplicate["batch_decisions"][0]["member_clarifications"] = [valid, dict(valid)]
        with self.assertRaisesRegex(RuntimeError, "duplicate NOM-000001"):
            module.validate_decisions(duplicate, (batch,))

        unknown = document_for(batch)
        unknown["batch_decisions"][0]["member_clarifications"] = [
            {**valid, "member_id": "NOM-999999"}
        ]
        with self.assertRaisesRegex(RuntimeError, "unknown active N1 member"):
            module.validate_decisions(unknown, (batch,))

        retired_batch = replace(
            batch, retirement_proposals=({"item_id": "NOM-000099"},)
        )
        retirement = document_for(retired_batch)
        retirement["batch_decisions"][0]["member_clarifications"] = [
            {**valid, "member_id": "NOM-000099"}
        ]
        with self.assertRaisesRegex(RuntimeError, "retirement ID"):
            module.validate_decisions(retirement, (retired_batch,))

        extra_key = document_for(batch)
        extra_key["batch_decisions"][0]["member_clarifications"] = [
            {**valid, "disposition": "accepted"}
        ]
        with self.assertRaisesRegex(RuntimeError, "schema drift"):
            module.validate_decisions(extra_key, (batch,))

        missing_text = document_for(batch)
        missing_text["batch_decisions"][0]["member_clarifications"] = [
            {**valid, "rationale": ""}
        ]
        with self.assertRaisesRegex(RuntimeError, "rationale is absent"):
            module.validate_decisions(missing_text, (batch,))

        n0 = replace(batch, kind="N0", member_ids=("V01-S1",))
        n0_document = document_for(n0)
        n0_document["batch_decisions"][0]["member_clarifications"] = [valid]
        with self.assertRaisesRegex(RuntimeError, "only available to active N1 members"):
            module.validate_decisions(n0_document, (n0,))

    def test_member_clarification_cannot_overlap_conflict_override(self) -> None:
        conflict = module.Conflict("NOM-000001", "rework-required")
        batch = self.locked_batch(conflicts=(conflict,))
        document = module.decision_template((batch,))
        document["batch_decisions"][0].update(
            {
                "adjudicator_reading": "SU-000001-P0001中的完整称名支撑根裁决维持当前边界。",
                "remaining_uncertainty": "新增中文见证仍可能调整来源层级。",
                "member_clarifications": [
                    {
                        "member_id": "NOM-000001",
                        "rationale": "此条目的中文称名与回指仍可独立成立。",
                        "remaining_uncertainty": "来源层级仍随新中文见证重开。",
                    }
                ],
            }
        )
        document["batch_decisions"][0]["member_decisions"][0].update(
            {
                "disposition": "accepted",
                "challenge_disposition": "完整称名足以回应已记录的异议。",
                "rationale": "称名、身份与后续回指连续一致。",
                "remaining_uncertainty": "更早同形谱系尚待新的中文见证。",
            }
        )
        with self.assertRaisesRegex(RuntimeError, "overlap"):
            module.validate_decisions(document, (batch,))


if __name__ == "__main__":
    unittest.main()
