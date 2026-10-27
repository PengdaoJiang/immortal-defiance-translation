"""Candidate-only tests; synthetic task IDs exist only in temporary test fixtures."""
from __future__ import annotations

import copy
import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path


CANDIDATE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as pipeline  # noqa: E402

spec = importlib.util.spec_from_file_location("candidate_m2_recovery_successor", ROOT / "build/cli-construction/legacy-assets-core-compat-20261004-a/job-01/candidate/m2_recovery_successor.py")
successor = importlib.util.module_from_spec(spec)
assert spec and spec.loader
spec.loader.exec_module(successor)


def digest(raw: bytes) -> str:
    return pipeline.sha256_bytes(raw)


def canonical(value: object) -> str:
    return pipeline.canonical_payload_sha256(value)


def write_json(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


class LegacyAssetCompatibilityTests(unittest.TestCase):
    def setUp(self) -> None:
        self.base = json.loads((CANDIDATE / "compatibility-candidate.json").read_text(encoding="utf-8"))
        self.receipts = pipeline.validate_task_receipts()

    def finalized_fixture(self, folder: Path) -> Path:
        """Build test-only P/C records so runtime mechanics can be exercised."""
        manifest = copy.deepcopy(self.base)
        for index, transition in enumerate(manifest["file_transitions"]):
            source = ROOT / transition["candidate_copy"]
            isolated = folder / f"after-{index}-{source.name}"
            isolated.write_bytes(source.read_bytes())
            transition["candidate_copy"] = isolated.relative_to(ROOT).as_posix()
        readable = folder / "synthetic-readable.md"
        readable.write_text("Synthetic test evidence only; not a Codex task artifact or acceptance.", encoding="utf-8")
        readable_ref = {"path": readable.relative_to(ROOT).as_posix(), "sha256": digest(readable.read_bytes())}
        subject = canonical({key: value for key, value in manifest.items() if key not in {"technical_evidence", "notes"}})
        producer_id = "11111111-1111-4111-8111-111111111111"
        reviewer_id = "22222222-2222-4222-8222-222222222222"
        producer = {"task_id": producer_id, "subject_sha256": subject, "readable_evidence": readable_ref}
        producer_path = folder / "synthetic-producer.json"
        write_json(producer_path, producer)
        producer_hash = digest(producer_path.read_bytes())
        review = {"task_id": reviewer_id, "subject_sha256": subject,
                  "producer_output_sha256": producer_hash,
                  "disposition": "verified-technical-only", "readable_evidence": readable_ref}
        review_path = folder / "synthetic-review.json"
        write_json(review_path, review)
        manifest["technical_evidence"] = [
            {"task_id": producer_id, "artifact": {"path": producer_path.relative_to(ROOT).as_posix(), "sha256": producer_hash}},
            {"task_id": reviewer_id, "artifact": {"path": review_path.relative_to(ROOT).as_posix(), "sha256": digest(review_path.read_bytes())}},
        ]
        out = folder / "compatibility-finalized-fixture.json"
        write_json(out, manifest)
        return out

    def with_fixture(self, callback):
        fixture_root = CANDIDATE / "test-fixtures"
        fixture_root.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(prefix="legacy-compat-", dir=fixture_root) as temp:
            return callback(Path(temp))

    def test_exact_seven_edits_are_rebuilt_and_candidate_stays_pending(self) -> None:
        result = successor.validate_legacy_asset_successor(
            pipeline, CANDIDATE / "compatibility-candidate.json", self.receipts,
            require_technical_review=False,
        )
        self.assertFalse(result["valid"])
        self.assertTrue(result["pending_technical_review"])
        self.assertFalse(result["new_literary_acceptance"])
        self.assertEqual({row["path"] for row in result["transitions"]}, {
            "AGENTS.md", "docs/editorial/codex-governance.md", "data/editorial/milestones.json"})
        with self.assertRaisesRegex(pipeline.PipelineError, "live target differs"):
            successor.validate_legacy_asset_successor(
                pipeline, CANDIDATE / "compatibility-candidate.json", self.receipts,
                verify_live=True, require_technical_review=False,
            )

    def test_valid_exact_successor_inherits_without_new_literary_acceptance(self) -> None:
        def run(folder: Path):
            path = self.finalized_fixture(folder)
            result = successor.validate_legacy_asset_successor(pipeline, path, self.receipts)
            self.assertTrue(result["valid"])
            self.assertFalse(result["new_literary_acceptance"])
            self.assertFalse(result["m1_re_signed"])
            self.assertFalse(result["receipt_input_rewritten"])
        self.with_fixture(run)

    def test_additional_governance_rule_is_rejected(self) -> None:
        def run(folder: Path):
            path = self.finalized_fixture(folder)
            manifest = json.loads(path.read_text(encoding="utf-8"))
            row = next(x for x in manifest["file_transitions"] if x["path"] == "docs/editorial/codex-governance.md")
            target = ROOT / row["candidate_copy"]
            target.write_bytes(target.read_bytes() + b"\nUnauthorized extra rule.\n")
            row["after_sha256"] = digest(target.read_bytes())
            write_json(path, manifest)
            with self.assertRaisesRegex(pipeline.PipelineError, "unreviewed byte change"):
                successor.validate_legacy_asset_successor(pipeline, path, self.receipts)
        self.with_fixture(run)

    def test_non_m2_milestone_change_is_rejected(self) -> None:
        def run(folder: Path):
            path = self.finalized_fixture(folder)
            manifest = json.loads(path.read_text(encoding="utf-8"))
            row = next(x for x in manifest["file_transitions"] if x["path"] == "data/editorial/milestones.json")
            target = ROOT / row["candidate_copy"]
            document = json.loads(target.read_text(encoding="utf-8"))
            document["milestones"][1]["title_zh"] += "未授权"
            write_json(target, document)
            row["after_sha256"] = digest(target.read_bytes())
            write_json(path, manifest)
            with self.assertRaisesRegex(pipeline.PipelineError, "unreviewed byte change"):
                successor.validate_legacy_asset_successor(pipeline, path, self.receipts)
        self.with_fixture(run)

    def test_dag_change_is_rejected(self) -> None:
        def run(folder: Path):
            path = self.finalized_fixture(folder)
            manifest = json.loads(path.read_text(encoding="utf-8"))
            row = next(x for x in manifest["file_transitions"] if x["path"] == "data/editorial/milestones.json")
            target = ROOT / row["candidate_copy"]
            document = json.loads(target.read_text(encoding="utf-8"))
            document["milestones"][3]["depends_on"] = ["M2"]
            write_json(target, document)
            row["after_sha256"] = digest(target.read_bytes())
            write_json(path, manifest)
            with self.assertRaisesRegex(pipeline.PipelineError, "unreviewed byte change"):
                successor.validate_legacy_asset_successor(pipeline, path, self.receipts)
        self.with_fixture(run)

    def test_source_or_receipt_path_is_rejected(self) -> None:
        def run(folder: Path):
            for forbidden in ("仙逆.txt", "data/governance/task-receipts.tsv"):
                path = self.finalized_fixture(folder)
                manifest = json.loads(path.read_text(encoding="utf-8"))
                manifest["file_transitions"][0]["path"] = forbidden
                write_json(path, manifest)
                with self.subTest(path=forbidden), self.assertRaises(pipeline.PipelineError):
                    successor.validate_legacy_asset_successor(pipeline, path, self.receipts)
        self.with_fixture(run)

    def test_non_m2_foundation_field_is_rejected(self) -> None:
        def run(folder: Path):
            path = self.finalized_fixture(folder)
            manifest = json.loads(path.read_text(encoding="utf-8"))
            manifest["current_payload"]["target_language"] = "fr"
            write_json(path, manifest)
            with self.assertRaisesRegex(pipeline.PipelineError, "non-authorized foundation field"):
                successor.validate_legacy_asset_successor(pipeline, path, self.receipts)
        self.with_fixture(run)

    def test_wrong_new_technical_artifact_lock_is_rejected(self) -> None:
        def run(folder: Path):
            path = self.finalized_fixture(folder)
            manifest = json.loads(path.read_text(encoding="utf-8"))
            manifest["technical_evidence"][1]["artifact"]["sha256"] = "0" * 64
            write_json(path, manifest)
            with self.assertRaisesRegex(pipeline.PipelineError, "technical artifact lock"):
                successor.validate_legacy_asset_successor(pipeline, path, self.receipts)
        self.with_fixture(run)


if __name__ == "__main__":
    unittest.main()
