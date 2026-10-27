from __future__ import annotations

import copy
import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "scripts" / "novel_pipeline.py"
SPEC = importlib.util.spec_from_file_location("novel_pipeline", MODULE_PATH)
assert SPEC and SPEC.loader
pipeline = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = pipeline
SPEC.loader.exec_module(pipeline)


class CodexGovernanceTests(unittest.TestCase):
    def _write_registry(
        self,
        directory: Path,
        rows: list[dict[str, str]],
    ) -> Path:
        path = directory / "task-receipts.tsv"
        lines = ["\t".join(pipeline.TASK_RECEIPT_HEADER)]
        lines.extend(
            "\t".join(row[field] for field in pipeline.TASK_RECEIPT_HEADER)
            for row in rows
        )
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return path

    def _valid_chain(
        self,
        directory: Path,
        *,
        subject_sha256: str = "A" * 64,
    ) -> tuple[list[dict[str, str]], dict[str, str]]:
        producer_id = "RCP-20260809-0001"
        reviewer_id = "RCP-20260809-0002"
        adjudicator_id = "RCP-20260809-0003"
        producer_path = directory / "producer.md"
        reviewer_path = directory / "counter-review.md"
        adjudicator_path = directory / "adjudication.md"
        producer_path.write_text(
            "\n".join(
                (
                    "# Locked literary production dossier",
                    f"subject_sha256: `{subject_sha256}`",
                    "This substantive producer artifact records the governed literary "
                    "payload, evidence, reasoning, and all material uncertainties.",
                )
            )
            + "\n",
            encoding="utf-8",
        )
        reviewer_path.write_text(
            "\n".join(
                (
                    "# Isolated counter-review",
                    f"Upstream producer receipt: {producer_id}",
                    "This substantive counter-review tests the locked production "
                    "artifact independently and records all adverse findings.",
                )
            )
            + "\n",
            encoding="utf-8",
        )
        adjudicator_path.write_text(
            "\n".join(
                (
                    "# Full-context adjudication",
                    f"Producer receipt: {producer_id}",
                    f"Counter-review receipt: {reviewer_id}",
                    "Disposition: accepted. This substantive adjudication reconciles "
                    "the production dossier and every counter-review finding.",
                )
            )
            + "\n",
            encoding="utf-8",
        )
        paths = [producer_path, reviewer_path, adjudicator_path]
        hashes = [pipeline.sha256_bytes(path.read_bytes()) for path in paths]
        relative_paths = [path.relative_to(ROOT).as_posix() for path in paths]
        rows = [
            {
                "receipt_id": producer_id,
                "task_id": "/root/governance_fixture_producer",
                "role": "producer",
                "stage": "M1",
                "scope_id": "PT-000001",
                "input_sha256": "0" * 64,
                "output_path": relative_paths[0],
                "output_sha256": hashes[0],
                "review_of_receipt_id": "",
                "context_policy": "full-context",
                "status": "completed",
                "created_at": "2026-08-09T00:00:00Z",
                "notes": "fixture producer",
            },
            {
                "receipt_id": reviewer_id,
                "task_id": "/root/governance_fixture_counter_review",
                "role": "counter-reviewer",
                "stage": "M1",
                "scope_id": "PT-000001",
                "input_sha256": hashes[0],
                "output_path": relative_paths[1],
                "output_sha256": hashes[1],
                "review_of_receipt_id": producer_id,
                "context_policy": "isolated-context",
                "status": "completed",
                "created_at": "2026-08-09T00:01:00Z",
                "notes": "fixture counter-review",
            },
            {
                "receipt_id": adjudicator_id,
                "task_id": "/root/governance_fixture_adjudicator",
                "role": "adjudicator",
                "stage": "M1",
                "scope_id": "PT-000001",
                "input_sha256": hashes[1],
                "output_path": relative_paths[2],
                "output_sha256": hashes[2],
                "review_of_receipt_id": reviewer_id,
                "context_policy": "full-context",
                "status": "accepted",
                "created_at": "2026-08-09T00:02:00Z",
                "notes": "fixture adjudication",
            },
        ]
        chain = {
            "producer_receipt_id": producer_id,
            "review_receipt_id": reviewer_id,
            "adjudication_receipt_id": adjudicator_id,
            "dossier_path": relative_paths[0],
            "subject_sha256": subject_sha256,
        }
        return rows, chain

    def _chain_errors(
        self,
        receipts: dict[str, object],
        chain: dict[str, str],
        **updates: str,
    ) -> list[str]:
        arguments = {
            **chain,
            "stage": "M1",
            "scope_id": "PT-000001",
            **updates,
        }
        return pipeline.validate_receipt_chain(receipts, **arguments)

    def test_valid_receipt_chain_is_hash_bound_and_accepted(self) -> None:
        with tempfile.TemporaryDirectory(
            prefix=".test-governance-",
            dir=ROOT / "data",
        ) as temporary:
            directory = Path(temporary)
            rows, chain = self._valid_chain(directory)
            receipts = pipeline.validate_task_receipts(
                self._write_registry(directory, rows)
            )

            self.assertTrue(receipts["valid"], receipts["errors"])
            self.assertEqual(self._chain_errors(receipts, chain), [])

    def test_producer_may_honestly_declare_isolated_context(self) -> None:
        with tempfile.TemporaryDirectory(
            prefix=".test-governance-", dir=ROOT / "data",
        ) as temporary:
            directory = Path(temporary)
            rows, chain = self._valid_chain(directory)
            rows[0]["context_policy"] = "isolated-context"
            receipts = pipeline.validate_task_receipts(
                self._write_registry(directory, rows)
            )
            self.assertTrue(receipts["valid"], receipts["errors"])
            self.assertEqual(self._chain_errors(receipts, chain), [])

    def test_producer_cannot_claim_blind_or_unknown_context(self) -> None:
        for context in ("blind-review", "unknown"):
            with self.subTest(context=context), tempfile.TemporaryDirectory(
                prefix=".test-governance-", dir=ROOT / "data",
            ) as temporary:
                directory = Path(temporary)
                rows, _ = self._valid_chain(directory)
                rows[0]["context_policy"] = context
                receipts = pipeline.validate_task_receipts(
                    self._write_registry(directory, rows)
                )
                self.assertFalse(receipts["valid"])
                self.assertTrue(any(
                    "producer must use full or isolated context" in error
                    for error in receipts["errors"]
                ))

    def test_isolated_producer_does_not_relax_adjudicator_context(self) -> None:
        with tempfile.TemporaryDirectory(
            prefix=".test-governance-", dir=ROOT / "data",
        ) as temporary:
            directory = Path(temporary)
            rows, _ = self._valid_chain(directory)
            rows[0]["context_policy"] = "isolated-context"
            rows[2]["context_policy"] = "isolated-context"
            receipts = pipeline.validate_task_receipts(
                self._write_registry(directory, rows)
            )
            self.assertFalse(receipts["valid"])
            self.assertTrue(any(
                "adjudicator must reconcile with full-context" in error
                for error in receipts["errors"]
            ))

    def test_counter_review_may_honestly_declare_full_context(self) -> None:
        with tempfile.TemporaryDirectory(
            prefix=".test-governance-",
            dir=ROOT / "data",
        ) as temporary:
            directory = Path(temporary)
            rows, chain = self._valid_chain(directory)
            rows[1]["context_policy"] = "full-context"
            receipts = pipeline.validate_task_receipts(
                self._write_registry(directory, rows)
            )

            self.assertTrue(receipts["valid"], receipts["errors"])
            self.assertEqual(self._chain_errors(receipts, chain), [])

    def test_registry_edges_do_not_force_machine_fields_into_literary_prose(self) -> None:
        with tempfile.TemporaryDirectory(
            prefix=".test-governance-",
            dir=ROOT / "data",
        ) as temporary:
            directory = Path(temporary)
            rows, chain = self._valid_chain(directory)
            reviewer_path = ROOT / rows[1]["output_path"]
            adjudicator_path = ROOT / rows[2]["output_path"]
            reviewer_path.write_text(
                "# Independent review\n\nNo material defect found.\n",
                encoding="utf-8",
            )
            rows[1]["output_sha256"] = pipeline.sha256_bytes(
                reviewer_path.read_bytes()
            )
            rows[2]["input_sha256"] = rows[1]["output_sha256"]
            adjudicator_path.write_text(
                "# Adjudication\n\nAccepted on the literary evidence.\n",
                encoding="utf-8",
            )
            rows[2]["output_sha256"] = pipeline.sha256_bytes(
                adjudicator_path.read_bytes()
            )

            receipts = pipeline.validate_task_receipts(
                self._write_registry(directory, rows)
            )

            self.assertTrue(receipts["valid"], receipts["errors"])
            self.assertEqual(self._chain_errors(receipts, chain), [])

    def test_lifecycle_closed_chain_does_not_rewrite_accepted_dossier(self) -> None:
        with tempfile.TemporaryDirectory(
            prefix=".test-governance-",
            dir=ROOT / "data",
        ) as temporary:
            directory = Path(temporary)
            rows, _ = self._valid_chain(directory)
            for row in rows:
                row["status"] = "stale"
                row["notes"] = "Stale after a later upstream omission was established."
            receipts = pipeline.validate_task_receipts(
                self._write_registry(directory, rows)
            )

            self.assertTrue(receipts["valid"], receipts["errors"])
            self.assertNotIn(
                "output does not record disposition stale",
                "\n".join(receipts["errors"]),
            )

    def test_partial_lifecycle_transition_invalidates_the_registry(self) -> None:
        with tempfile.TemporaryDirectory(
            prefix=".test-governance-",
            dir=ROOT / "data",
        ) as temporary:
            directory = Path(temporary)
            rows, _ = self._valid_chain(directory)
            rows[0]["status"] = "stale"
            rows[0]["notes"] = "Stale after an established upstream omission."
            receipts = pipeline.validate_task_receipts(
                self._write_registry(directory, rows)
            )

            self.assertFalse(receipts["valid"])
            self.assertIn(
                "lifecycle status must agree across receipt edge",
                "\n".join(receipts["errors"]),
            )

    def test_receipt_chronology_and_future_evidence_are_enforced(self) -> None:
        with tempfile.TemporaryDirectory(
            prefix=".test-governance-",
            dir=ROOT / "data",
        ) as temporary:
            directory = Path(temporary)
            rows, _ = self._valid_chain(directory)
            rows[0]["created_at"] = "2099-01-01T00:02:00Z"
            rows[1]["created_at"] = "2099-01-01T00:01:00Z"
            rows[2]["created_at"] = "2099-01-01T00:00:00Z"
            receipts = pipeline.validate_task_receipts(
                self._write_registry(directory, rows)
            )

            self.assertFalse(receipts["valid"])
            joined = "\n".join(receipts["errors"])
            self.assertIn("implausibly in the future", joined)
            self.assertIn("predates upstream receipt", joined)

    def test_canonical_task_id_accepts_paths_and_lowercase_runtime_uuids(self) -> None:
        for task_id in (
            "/root",
            "/root/alignment_batch_01",
            "/root/parent_2/counter_review",
            "01a1008c-0e25-7130-90f3-698ce297fe55",
        ):
            with self.subTest(task_id=task_id):
                self.assertTrue(pipeline.is_canonical_codex_task_id(task_id))

    def test_canonical_task_id_rejects_malformed_case_and_whitespace(self) -> None:
        valid_uuid = "01a1008c-0e25-7130-90f3-698ce297fe55"
        for task_id in (
            "",
            "root",
            "/Root",
            "/root/",
            "/root//review",
            "/root/Review",
            "/root/review-task",
            " /root/review",
            "/root/review ",
            "/root/review\n",
            valid_uuid.upper(),
            valid_uuid.replace("-", ""),
            valid_uuid[:-1],
            valid_uuid[:-1] + "g",
            "{" + valid_uuid + "}",
            "urn:uuid:" + valid_uuid,
            " " + valid_uuid,
            valid_uuid + " ",
            valid_uuid + "\n",
        ):
            with self.subTest(task_id=task_id):
                self.assertFalse(pipeline.is_canonical_codex_task_id(task_id))

    def test_uuid_and_mixed_identity_chains_keep_existing_hash_contract(self) -> None:
        uuid_ids = (
            "01a1008c-0e25-7130-90f3-698ce297fe55",
            "01a1008c-0e5d-7dd2-84bb-5586b14d2d81",
            "01a1008c-0e37-7582-aefa-2769afd05b47",
        )
        # These temporary fixtures test syntax and linkage, not runtime provenance.
        for task_ids in (uuid_ids, (uuid_ids[0], "/root/reviewer", uuid_ids[2])):
            with self.subTest(task_ids=task_ids), tempfile.TemporaryDirectory(
                prefix=".test-governance-",
                dir=ROOT / "data",
            ) as temporary:
                directory = Path(temporary)
                rows, chain = self._valid_chain(directory)
                for row, task_id in zip(rows, task_ids, strict=True):
                    row["task_id"] = task_id
                receipts = pipeline.validate_task_receipts(
                    self._write_registry(directory, rows)
                )

                self.assertTrue(receipts["valid"], receipts["errors"])
                self.assertEqual(self._chain_errors(receipts, chain), [])
                self.assertIn(
                    "producer dossier subject_sha256 does not match the governed payload",
                    self._chain_errors(receipts, chain, subject_sha256="B" * 64),
                )

    def test_invented_identity_is_not_a_canonical_codex_task_id(self) -> None:
        with tempfile.TemporaryDirectory(
            prefix=".test-governance-",
            dir=ROOT / "data",
        ) as temporary:
            directory = Path(temporary)
            rows, _ = self._valid_chain(directory)
            rows[0]["task_id"] = "Imaginary Producer"
            receipts = pipeline.validate_task_receipts(
                self._write_registry(directory, rows)
            )

            self.assertFalse(receipts["valid"])
            self.assertIn(
                "task_id must be a canonical /root Codex task path or lowercase UUID",
                "\n".join(receipts["errors"]),
            )

    def test_one_codex_task_cannot_fill_all_three_chain_roles(self) -> None:
        with tempfile.TemporaryDirectory(
            prefix=".test-governance-",
            dir=ROOT / "data",
        ) as temporary:
            directory = Path(temporary)
            rows, chain = self._valid_chain(directory)
            for row in rows:
                row["task_id"] = "/root/governance_fixture_same_task"
            receipts = pipeline.validate_task_receipts(
                self._write_registry(directory, rows)
            )

            self.assertTrue(receipts["valid"], receipts["errors"])
            self.assertIn(
                "production, counter-review, and adjudication require distinct Codex tasks",
                self._chain_errors(receipts, chain),
            )

    def test_duplicate_uuid_cannot_fill_any_two_chain_roles(self) -> None:
        uuid_ids = (
            "01a1008c-0e25-7130-90f3-698ce297fe55",
            "01a1008c-0e5d-7dd2-84bb-5586b14d2d81",
            "01a1008c-0e37-7582-aefa-2769afd05b47",
        )
        for first, second in ((0, 1), (0, 2), (1, 2)):
            with self.subTest(roles=(first, second)), tempfile.TemporaryDirectory(
                prefix=".test-governance-",
                dir=ROOT / "data",
            ) as temporary:
                directory = Path(temporary)
                rows, chain = self._valid_chain(directory)
                for row, task_id in zip(rows, uuid_ids, strict=True):
                    row["task_id"] = task_id
                rows[second]["task_id"] = rows[first]["task_id"]
                receipts = pipeline.validate_task_receipts(
                    self._write_registry(directory, rows)
                )

                self.assertTrue(receipts["valid"], receipts["errors"])
                self.assertIn(
                    "production, counter-review, and adjudication require distinct Codex tasks",
                    self._chain_errors(receipts, chain),
                )

    def test_closed_review_attempt_cannot_gain_a_second_child(self) -> None:
        with tempfile.TemporaryDirectory(
            prefix=".test-governance-",
            dir=ROOT / "data",
        ) as temporary:
            directory = Path(temporary)
            rows, _ = self._valid_chain(directory)
            second_path = directory / "second-adjudication.md"
            second_path.write_text(
                "\n".join(
                    (
                        "# Reused negative-chain adjudication",
                        "Producer receipt: RCP-20260809-0001",
                        "Counter-review receipt: RCP-20260809-0002",
                        "Disposition: rework-required. This second disposition wrongly "
                        "tries to reuse a closed counter-review branch.",
                    )
                )
                + "\n",
                encoding="utf-8",
            )
            rows.append(
                {
                    **copy.deepcopy(rows[2]),
                    "receipt_id": "RCP-20260809-0004",
                    "task_id": "/root/governance_fixture_second_adjudicator",
                    "output_path": second_path.relative_to(ROOT).as_posix(),
                    "output_sha256": pipeline.sha256_bytes(second_path.read_bytes()),
                    "status": "rework-required",
                    "created_at": "2026-08-09T00:03:00Z",
                }
            )
            receipts = pipeline.validate_task_receipts(
                self._write_registry(directory, rows)
            )

            self.assertFalse(receipts["valid"])
            joined = "\n".join(receipts["errors"])
            self.assertIn("has multiple downstream review children", joined)
            self.assertIn("rework requires a new producer and a new chain", joined)

    def test_two_receipts_cannot_claim_the_same_output(self) -> None:
        with tempfile.TemporaryDirectory(
            prefix=".test-governance-",
            dir=ROOT / "data",
        ) as temporary:
            directory = Path(temporary)
            rows, _ = self._valid_chain(directory)
            rows.append(
                {
                    **copy.deepcopy(rows[0]),
                    "receipt_id": "RCP-20260809-0004",
                    "task_id": "/root/governance_fixture_duplicate_output",
                    "created_at": "2026-08-09T00:03:00Z",
                }
            )
            receipts = pipeline.validate_task_receipts(
                self._write_registry(directory, rows)
            )

            self.assertFalse(receipts["valid"])
            self.assertIn(
                "output_path is already owned by receipt RCP-20260809-0001",
                "\n".join(receipts["errors"]),
            )

    def test_subject_payload_drift_invalidates_an_old_dossier(self) -> None:
        with tempfile.TemporaryDirectory(
            prefix=".test-governance-",
            dir=ROOT / "data",
        ) as temporary:
            directory = Path(temporary)
            rows, chain = self._valid_chain(directory)
            receipts = pipeline.validate_task_receipts(
                self._write_registry(directory, rows)
            )

            self.assertTrue(receipts["valid"], receipts["errors"])
            self.assertIn(
                "producer dossier subject_sha256 does not match the governed payload",
                self._chain_errors(
                    receipts,
                    chain,
                    subject_sha256="B" * 64,
                ),
            )

    def test_final_state_without_adjudication_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory(
            prefix=".test-governance-",
            dir=ROOT / "data",
        ) as temporary:
            directory = Path(temporary)
            rows, chain = self._valid_chain(directory)
            receipts = pipeline.validate_task_receipts(
                self._write_registry(directory, rows)
            )

            self.assertIn(
                "producer, counter-review, and adjudication receipts are required",
                self._chain_errors(
                    receipts,
                    chain,
                    adjudication_receipt_id="",
                ),
            )


if __name__ == "__main__":
    unittest.main()
