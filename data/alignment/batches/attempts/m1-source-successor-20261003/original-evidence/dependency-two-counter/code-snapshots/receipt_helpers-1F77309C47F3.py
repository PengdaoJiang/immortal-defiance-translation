from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class ReceiptChain:
    producer_receipt_id: str
    review_receipt_id: str
    adjudication_receipt_id: str
    dossier_path: str

    def artifact_fields(self) -> dict[str, str]:
        return {
            "producer_receipt_id": self.producer_receipt_id,
            "review_receipt_id": self.review_receipt_id,
            "adjudication_receipt_id": self.adjudication_receipt_id,
            "dossier_path": self.dossier_path,
        }

    def producer_fields(self) -> dict[str, str | None]:
        return {
            "producer_receipt_id": self.producer_receipt_id,
            "review_receipt_id": None,
            "adjudication_receipt_id": None,
            "dossier_path": self.dossier_path,
        }


@dataclass(frozen=True)
class ProducerReceipt:
    producer_receipt_id: str
    dossier_path: str

    def artifact_fields(self) -> dict[str, str | None]:
        return {
            "producer_receipt_id": self.producer_receipt_id,
            "review_receipt_id": None,
            "adjudication_receipt_id": None,
            "dossier_path": self.dossier_path,
        }


class ReceiptWorkspace:
    """Build real, hash-bound Codex receipt chains below a temporary ROOT."""

    def __init__(self, pipeline: Any, root: Path) -> None:
        self.pipeline = pipeline
        self.root = root
        self.registry_path = root / "data" / "governance" / "task-receipts.tsv"
        self.registry_path.parent.mkdir(parents=True, exist_ok=True)
        self._rows: list[dict[str, str]] = []
        self._next_receipt = 1
        self._write_registry()

    def add_accepted_chain(
        self,
        *,
        stage: str,
        scope_id: str,
        subject_sha256: str,
        label: str,
    ) -> ReceiptChain:
        receipt_ids = [self._new_receipt_id() for _ in range(3)]
        producer_id, review_id, adjudication_id = receipt_ids
        safe_label = "".join(
            character.lower()
            if character.isascii() and character.isalnum()
            else "_"
            for character in label
        ).strip("_")
        dossier_dir = self.root / "data" / "governance" / "dossiers"
        dossier_dir.mkdir(parents=True, exist_ok=True)
        producer_path = dossier_dir / f"{safe_label}_producer.md"
        review_path = dossier_dir / f"{safe_label}_counter_review.md"
        adjudication_path = dossier_dir / f"{safe_label}_adjudication.md"
        producer_path.write_text(
            "# Producer dossier\n\n"
            f"subject_sha256: {subject_sha256}\n\n"
            "This substantive synthetic dossier records the governed literary "
            "payload, its source alignment, and the reasoning required for the "
            "test acceptance boundary.\n",
            encoding="utf-8",
        )
        review_path.write_text(
            "# Counter-review findings\n\n"
            f"Upstream producer receipt: {producer_id}\n\n"
            "This independent synthetic counter-review challenges completeness, "
            "semantic fidelity, continuity, and the claimed literary disposition "
            "before acceptance.\n",
            encoding="utf-8",
        )
        adjudication_path.write_text(
            "# Adjudication\n\n"
            f"Producer receipt: {producer_id}\n"
            f"Counter-review receipt: {review_id}\n"
            "Disposition: accepted\n\n"
            "This synthetic adjudication considers the governed artifact and the "
            "counter-findings, then records an accepted disposition with reasons.\n",
            encoding="utf-8",
        )
        producer_relative = producer_path.relative_to(self.root).as_posix()
        review_relative = review_path.relative_to(self.root).as_posix()
        adjudication_relative = adjudication_path.relative_to(self.root).as_posix()
        producer_hash = self.pipeline.sha256_bytes(producer_path.read_bytes())
        review_hash = self.pipeline.sha256_bytes(review_path.read_bytes())
        adjudication_hash = self.pipeline.sha256_bytes(
            adjudication_path.read_bytes()
        )
        self._rows.extend(
            [
                {
                    "receipt_id": producer_id,
                    "task_id": f"/root/test_{safe_label}_producer",
                    "role": "producer",
                    "stage": stage,
                    "scope_id": scope_id,
                    "input_sha256": "A" * 64,
                    "output_path": producer_relative,
                    "output_sha256": producer_hash,
                    "review_of_receipt_id": "",
                    "context_policy": "full-context",
                    "status": "completed",
                    "created_at": "2026-08-09T00:00:00Z",
                    "notes": "synthetic producer evidence",
                },
                {
                    "receipt_id": review_id,
                    "task_id": f"/root/test_{safe_label}_counter_reviewer",
                    "role": "counter-reviewer",
                    "stage": stage,
                    "scope_id": scope_id,
                    "input_sha256": producer_hash,
                    "output_path": review_relative,
                    "output_sha256": review_hash,
                    "review_of_receipt_id": producer_id,
                    "context_policy": "isolated-context",
                    "status": "completed",
                    "created_at": "2026-08-09T00:01:00Z",
                    "notes": "synthetic counter-review evidence",
                },
                {
                    "receipt_id": adjudication_id,
                    "task_id": f"/root/test_{safe_label}_adjudicator",
                    "role": "adjudicator",
                    "stage": stage,
                    "scope_id": scope_id,
                    "input_sha256": review_hash,
                    "output_path": adjudication_relative,
                    "output_sha256": adjudication_hash,
                    "review_of_receipt_id": review_id,
                    "context_policy": "full-context",
                    "status": "accepted",
                    "created_at": "2026-08-09T00:02:00Z",
                    "notes": "synthetic accepted adjudication",
                },
            ]
        )
        self._write_registry()
        return ReceiptChain(
            producer_receipt_id=producer_id,
            review_receipt_id=review_id,
            adjudication_receipt_id=adjudication_id,
            dossier_path=producer_relative,
        )

    def add_producer(
        self,
        *,
        stage: str,
        scope_id: str,
        subject_sha256: str,
        label: str,
    ) -> ProducerReceipt:
        receipt_id = self._new_receipt_id()
        safe_label = "".join(
            character.lower()
            if character.isascii() and character.isalnum()
            else "_"
            for character in label
        ).strip("_")
        dossier_dir = self.root / "data" / "governance" / "dossiers"
        dossier_dir.mkdir(parents=True, exist_ok=True)
        producer_path = dossier_dir / f"{safe_label}_producer.md"
        producer_path.write_text(
            "# Producer dossier\n\n"
            f"subject_sha256: {subject_sha256}\n\n"
            "This substantive synthetic dossier records the continuous literary "
            "work package, exact source coverage, and production judgments.\n",
            encoding="utf-8",
        )
        producer_relative = producer_path.relative_to(self.root).as_posix()
        self._rows.append(
            {
                "receipt_id": receipt_id,
                "task_id": f"/root/test_{safe_label}_producer",
                "role": "producer",
                "stage": stage,
                "scope_id": scope_id,
                "input_sha256": "A" * 64,
                "output_path": producer_relative,
                "output_sha256": self.pipeline.sha256_bytes(
                    producer_path.read_bytes()
                ),
                "review_of_receipt_id": "",
                "context_policy": "full-context",
                "status": "completed",
                "created_at": "2026-08-09T00:00:00Z",
                "notes": "synthetic package producer evidence",
            }
        )
        self._write_registry()
        return ProducerReceipt(receipt_id, producer_relative)

    def _new_receipt_id(self) -> str:
        receipt_id = f"RCP-20260809-{self._next_receipt:04d}"
        self._next_receipt += 1
        return receipt_id

    def _write_registry(self) -> None:
        header = self.pipeline.TASK_RECEIPT_HEADER
        lines = ["\t".join(header)]
        lines.extend("\t".join(row[field] for field in header) for row in self._rows)
        self.registry_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
