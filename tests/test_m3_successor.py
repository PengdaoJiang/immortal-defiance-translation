"""Offline local-successor regressions. No corpus build or formal installation."""
from __future__ import annotations

import copy
import io
import json
from contextlib import redirect_stdout
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from scripts import novel_pipeline as p


class M3PredecessorCliTests(unittest.TestCase):
    def test_explicit_git_predecessor_reaches_the_actual_assembler(self):
        commit = "a" * 40
        args = p.build_parser().parse_args([
            "m3-assemble", "--m2-predecessor-commit", commit,
        ])
        result = {"approved_renderings": 1, "accepted_m3_batches": 1,
                  "formal_write_count": 0}
        with mock.patch.object(p, "assemble_m3_naming_system", return_value=result) as assemble:
            with redirect_stdout(io.StringIO()):
                self.assertEqual(args.func(args), 0)
        self.assertEqual(assemble.call_args.kwargs["predecessor_commit_oid"], commit)

    def test_unspecified_git_predecessor_is_not_fabricated(self):
        args = p.build_parser().parse_args(["m3-assemble"])
        result = {"approved_renderings": 1, "accepted_m3_batches": 1,
                  "formal_write_count": 0}
        with mock.patch.object(p, "assemble_m3_naming_system", return_value=result) as assemble:
            with redirect_stdout(io.StringIO()):
                self.assertEqual(args.func(args), 0)
        self.assertNotIn("predecessor_commit_oid", assemble.call_args.kwargs)


def chain(serial: int, stage: str, scope: str) -> list[dict[str, str]]:
    rows = []
    for offset, role in enumerate(("producer", "counter-reviewer", "adjudicator")):
        row = dict.fromkeys(p.TASK_RECEIPT_HEADER, "")
        row.update(receipt_id=f"RCP-20261018-{serial + offset:04d}",
                   task_id=f"/root/fixture_{role}", role=role, stage=stage,
                   scope_id=scope, input_sha256="A" * 64, output_sha256="A" * 64,
                   output_path=f"data/fixture/{serial + offset}.md",
                   review_of_receipt_id=rows[-1]["receipt_id"] if rows else "",
                   context_policy="full-context",
                   status="accepted" if offset == 2 else "completed",
                   created_at="2026-10-18T00:00:00Z", notes="fixture")
        rows.append(row)
    return rows


def control(rows: list[dict[str, str]], status: str) -> dict:
    return {"status": status, **dict(zip(
        ("producer_receipt_id", "review_receipt_id", "adjudication_receipt_id"),
        [r["receipt_id"] for r in rows], strict=True))}


class M3SuccessorTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="m3-successor-offline-")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.official = self.root / "official.tsv"
        self.candidate = self.root / "candidate.tsv"
        self.upstream = chain(10, "M2", "PROJECT")
        self.changed = chain(20, "M3", "M3-N2N4-A")
        self.inherited = chain(30, "M3", "M3-N2N4-B")
        self.project = chain(40, "M3", "PROJECT")
        self.pilot = chain(50, "M4", "PROJECT-M4-PILOT")
        self.style = chain(60, "M4", "PROJECT-M4-STYLE")
        self.incoming = chain(70, "M3", "M3-N2N4-A")
        self.rows = [*self.upstream, *self.changed, *self.inherited,
                     *self.project, *self.pilot, *self.style]
        self.official.write_text(p._tsv_rows_text(p.TASK_RECEIPT_HEADER, self.rows), encoding="utf-8")
        self.successor = copy.deepcopy(self.rows)
        close = {r["receipt_id"] for r in [*self.changed, *self.project, *self.pilot, *self.style]}
        for row in self.successor:
            if row["receipt_id"] in close:
                row.update(status="superseded", notes="Closed for authorized local successor")
        self.successor.extend(copy.deepcopy(self.incoming))

    def prepare(self):
        self.candidate.write_text(p._tsv_rows_text(p.TASK_RECEIPT_HEADER, self.successor), encoding="utf-8")
        return p._prepare_m3_successor_registry(
            self.candidate, registry_path=self.official,
            snapshot=control(self.project, "captured"),
            pilot=control(self.pilot, "approved"), style=control(self.style, "frozen"))

    def test_changed_package_only_incoming_and_unchanged_chain_preserved(self):
        original = self.official.read_bytes()
        text, incoming, scopes = self.prepare()
        self.assertEqual(incoming, self.incoming)
        self.assertEqual(scopes, {"M3-N2N4-A"})
        self.assertIn(p._tsv_rows_text(p.TASK_RECEIPT_HEADER, self.inherited).split("\n", 1)[1], text)
        self.assertEqual(self.official.read_bytes(), original)

    def test_provenance_cannot_change(self):
        for field in ("task_id", "input_sha256", "output_path", "created_at"):
            with self.subTest(field=field):
                saved = self.successor[3][field]
                self.successor[3][field] = "different"
                with self.assertRaisesRegex(p.PipelineError, "provenance"):
                    self.prepare()
                self.successor[3][field] = saved

    def test_unchanged_notes_cannot_change(self):
        self.successor[6]["notes"] = "unrelated edit"
        with self.assertRaisesRegex(p.PipelineError, "dependent-chain"):
            self.prepare()

    def test_upstream_lifecycle_cannot_change(self):
        self.successor[0].update(status="stale", notes="invalid upstream closure")
        with self.assertRaisesRegex(p.PipelineError, "dependent-chain"):
            self.prepare()

    def test_partial_chain_closure_is_rejected(self):
        self.successor[4] = copy.deepcopy(self.rows[4])
        with self.assertRaisesRegex(p.PipelineError, "close exactly"):
            self.prepare()

    def test_unrelated_package_closure_is_rejected(self):
        self.successor[6].update(status="stale", notes="unrelated package")
        with self.assertRaisesRegex(p.PipelineError, "dependent-chain"):
            self.prepare()

    def test_reordered_and_recycled_rows_are_rejected(self):
        self.successor[0], self.successor[1] = self.successor[1], self.successor[0]
        with self.assertRaisesRegex(p.PipelineError, "row order"):
            self.prepare()
        self.successor[0], self.successor[1] = self.successor[1], self.successor[0]
        self.successor[-1]["receipt_id"] = self.rows[0]["receipt_id"]
        with self.assertRaisesRegex(p.PipelineError, "recycled"):
            self.prepare()

    def test_project_cannot_be_appended_with_packages(self):
        self.successor.extend(chain(80, "M3", "PROJECT"))
        with self.assertRaisesRegex(p.PipelineError, "PROJECT follows"):
            self.prepare()

    def test_current_project_binding_must_match(self):
        self.prepare()
        with self.assertRaisesRegex(p.PipelineError, "snapshot does not identify"):
            p._prepare_m3_successor_registry(
                self.candidate, registry_path=self.official,
                snapshot=control(self.changed, "captured"),
                pilot=control(self.pilot, "approved"), style=control(self.style, "frozen"))

    def test_archive_and_invalidation_preserve_old_bytes_and_upstream(self):
        paths = {name: self.root / f"{name}.json" for name in (
            "M3_NAMING_SNAPSHOT_PATH", "PILOT_APPROVAL_PATH", "STYLE_FREEZE_PATH", "GATE_PATH")}
        documents = [control(self.project, "captured"), control(self.pilot, "approved"),
                     control(self.style, "frozen"),
                     {"editorial_decisions": {"full_text_alignment_completed": True,
                      "chinese_nomenclature_research_completed": True,
                      "english_naming_system_approved": True, "pilot_translation_approved": True,
                      "style_guide_frozen": True}, "artifact_locks": {"old": "untouched"}}]
        originals = {path: (json.dumps(doc, indent=4) + "\r\n").encode()
                     for path, doc in zip(paths.values(), documents, strict=True)}
        with mock.patch.multiple(p, **paths):
            payloads = p._m3_successor_control_payloads(originals)
            for path, old in list(originals.items())[:3]:
                archive = path.parent / "history" / f"{path.stem}-{p.sha256_bytes(old)}.json"
                self.assertEqual(payloads[archive], old)
                self.assertEqual(json.loads(payloads[path]), {**json.loads(old), "status": "stale"})
            gate = json.loads(payloads[paths["GATE_PATH"]])
            self.assertTrue(gate["editorial_decisions"]["full_text_alignment_completed"])
            self.assertTrue(gate["editorial_decisions"]["chinese_nomenclature_research_completed"])
            self.assertFalse(gate["editorial_decisions"]["english_naming_system_approved"])
            self.assertFalse(gate["editorial_decisions"]["pilot_translation_approved"])
            self.assertFalse(gate["editorial_decisions"]["style_guide_frozen"])
            self.assertEqual(gate["artifact_locks"], {"old": "untouched"})
            archive.parent.mkdir()
            archive.write_bytes(b"collision")
            with self.assertRaisesRegex(p.PipelineError, "archive collision"):
                p._m3_successor_control_payloads(originals)


class M3StaleSnapshotTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="m3-stale-offline-")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.path = self.root / "m3.json"
        self.old = chain(100, "M3", "PROJECT")
        self.new = chain(200, "M3", "PROJECT")
        self.original_document = {**control(self.old, "captured"), "notes": "prior exact facts"}
        self.original_raw = (json.dumps(self.original_document, ensure_ascii=False, indent=4) + "\r\n").encode()
        self.existing = {**self.original_document, "status": "stale"}
        self.path.write_text(json.dumps(self.existing), encoding="utf-8")
        self.path.parent.joinpath("history").mkdir()
        self.archive = self.path.parent / "history" / f"{self.path.stem}-{p.sha256_bytes(self.original_raw)}.json"
        self.archive.write_bytes(self.original_raw)
        for row in self.old:
            row["status"] = "superseded"
        by_id = {r["receipt_id"]: r for r in [*self.old, *self.new]}
        self.new_document = {**control(self.new, "captured"), "notes": "new exact facts"}
        patches = [
            mock.patch.object(p, "ROOT", self.root),
            mock.patch.object(p, "validate_task_receipts", return_value={"valid": True, "by_id": by_id}),
            mock.patch.object(p, "validate_receipt_chain", return_value=[]),
            mock.patch.object(p, "m3_naming_snapshot_document", return_value=self.new_document),
            mock.patch.object(p, "validate_m3_naming_snapshot", return_value={"valid": True, "complete": True, "errors": []}),
        ]
        for patch in patches:
            patch.start()
            self.addCleanup(patch.stop)
        self.report = {"valid": True, "english_naming_complete": True, "canonical_promotion_complete": True}

    def capture(self, **kwargs):
        return p.capture_m3_naming_snapshot(
            self.report, "A" * 64, output_path=self.path,
            captured_at="2026-10-18T01:00:00Z", **kwargs)

    def test_stale_requires_explicit_option(self):
        before = self.path.read_bytes()
        with self.assertRaisesRegex(p.PipelineError, "status 'stale'"):
            self.capture()
        self.assertEqual(self.path.read_bytes(), before)

    def test_exact_archived_stale_successor_can_capture(self):
        stale_raw = self.path.read_bytes()
        report = self.capture(replace_stale=True)
        self.assertTrue(report["complete"])
        self.assertEqual(json.loads(self.path.read_bytes()), self.new_document)
        self.assertEqual(self.archive.read_bytes(), self.original_raw)
        stale_archive = self.path.parent / "history" / f"{self.path.stem}-{p.sha256_bytes(stale_raw)}.json"
        self.assertEqual(stale_archive.read_bytes(), stale_raw)

    def test_wrong_old_stage_and_role_are_rejected(self):
        for field, value in (("stage", "M0"), ("scope_id", "elsewhere"), ("role", "counter-reviewer")):
            with self.subTest(field=field):
                saved = self.old[0][field]
                self.old[0][field] = value
                with self.assertRaisesRegex(p.PipelineError, "closed old chain"):
                    self.capture(replace_stale=True)
                self.old[0][field] = saved

    def test_misordered_old_control_and_broken_edge_are_rejected(self):
        saved = self.existing.copy()
        self.existing["producer_receipt_id"], self.existing["review_receipt_id"] = (
            self.existing["review_receipt_id"], self.existing["producer_receipt_id"])
        self.path.write_text(json.dumps(self.existing), encoding="utf-8")
        with self.assertRaisesRegex(p.PipelineError, "closed old chain"):
            self.capture(replace_stale=True)
        self.path.write_text(json.dumps(saved), encoding="utf-8")
        self.old[1]["review_of_receipt_id"] = self.old[2]["receipt_id"]
        with self.assertRaisesRegex(p.PipelineError, "closed old chain"):
            self.capture(replace_stale=True)

    def test_missing_or_tampered_archive_is_rejected(self):
        before = self.path.read_bytes()
        self.archive.write_bytes(b"{}")
        with self.assertRaisesRegex(p.PipelineError, "captured predecessor archive"):
            self.capture(replace_stale=True)
        self.assertEqual(self.path.read_bytes(), before)

    def test_option_cannot_override_invalid_captured_snapshot(self):
        self.path.write_bytes(self.original_raw)
        with mock.patch.object(p, "validate_m3_naming_snapshot", return_value={"complete": False}):
            with self.assertRaisesRegex(p.PipelineError, "invalid or stale captured"):
                self.capture(replace_stale=True)
        self.assertEqual(self.path.read_bytes(), self.original_raw)

    def test_old_unclosed_chain_is_rejected(self):
        self.old[0]["status"] = "completed"
        with self.assertRaisesRegex(p.PipelineError, "closed old chain"):
            self.capture(replace_stale=True)

    def test_reused_project_reference_is_rejected(self):
        self.existing["producer_receipt_id"] = self.new[0]["receipt_id"]
        self.path.write_text(json.dumps(self.existing), encoding="utf-8")
        with self.assertRaisesRegex(p.PipelineError, "closed old chain"):
            self.capture(replace_stale=True)


if __name__ == "__main__":
    unittest.main()
