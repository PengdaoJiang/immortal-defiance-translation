"""Latest accepted-scope inheritance in disposable fixtures, not literary approval."""
from contextlib import ExitStack
import copy
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest import mock

from scripts import novel_pipeline as p
from scripts import project_paths
from tests.test_m3_successor import chain


class RecentScopeTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="m3-recent-inheritance-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        stack = ExitStack()
        self.addCleanup(stack.close)
        old_root = p.ROOT
        names = ("TASK_RECEIPTS_PATH", "RESEARCH_SOURCES_PATH", "NOMENCLATURE_MANIFEST_PATH",
                 "N0_INVENTORY_COVERAGE_PATH", "M2_NOMENCLATURE_SNAPSHOT_PATH", "M3_NAMING_SNAPSHOT_PATH",
                 "PILOT_APPROVAL_PATH", "STYLE_FREEZE_PATH", "GATE_PATH", "TERMBASE_MANIFEST_PATH",
                 "NOMENCLATURE_DIR", "TERMBASE_DIR")
        values = {name: p.Path(self.root / getattr(p, name).relative_to(old_root)) for name in names}
        stack.enter_context(mock.patch.multiple(p, ROOT=p.Path(self.root), **values))
        self.batch = "M3-N2N4-FIXTURE"
        self.package_chain = chain(100, "M3", self.batch)
        self.project_chain = chain(200, "M3", "PROJECT")
        for row in [*self.package_chain, *self.project_chain]:
            row["task_id"] = row["task_id"].replace("-", "_")
        self.project_chain[0]["output_path"] = "data/fixture/project-producer.json"
        self.tables = {name: [] for name in p.NOMENCLATURE_TABLE_SCHEMAS}
        self.terms = {name: [] for name in p.TERMBASE_TABLE_SCHEMAS}
        item = dict.fromkeys(p.NOMENCLATURE_TABLE_SCHEMAS["items"], "")
        item.update(item_id="NOM-000001", zh_form="一", research_status="naming-complete")
        self.tables["items"] = [item]
        dossier = dict.fromkeys(p.NOMENCLATURE_TABLE_SCHEMAS["dossiers"], "")
        dossier.update(item_id=item["item_id"], stage="M3", status="accepted", research_batch_id=self.batch)
        for field, row in zip(("producer_receipt_id", "review_receipt_id", "adjudication_receipt_id"), self.package_chain):
            dossier[field] = row["receipt_id"]
        self.package_chain[0]["output_path"] = "data/fixture/package-producer.json"
        dossier["dossier_path"] = self.package_chain[0]["output_path"]
        self.tables["dossiers"] = [dossier]
        owners = {item["item_id"]: item}
        subject = p.m3_n2n4_batch_subject_sha256([item["item_id"]], item_owners=owners,
            tables=self.tables, research_source_metadata={}, termbase_tables=self.terms)
        self.producer = {"subject_sha256": subject, "scope": self.batch,
                         "unchanged_literary_limits": "fixture original"}
        self.originals = {path: b"unused frozen fixture\n" for path in p._m2_successor_formal_paths()}
        self.old_m2 = {"status": "captured", "source_critical_sha256": "C" * 64}
        self.originals[p.M2_NOMENCLATURE_SNAPSHOT_PATH] = self.encoded(self.old_m2)
        self.old_m3 = {"status": "captured", "source_critical_sha256": "C" * 64,
            "m2_snapshot_sha256": p.sha256_bytes(self.originals[p.M2_NOMENCLATURE_SNAPSHOT_PATH]),
            "english_projection_sha256": "E" * 64, "batch_count": 1,
            "dossier_path": self.project_chain[0]["output_path"],
            **dict(zip(("producer_receipt_id", "review_receipt_id", "adjudication_receipt_id"),
                       [row["receipt_id"] for row in self.project_chain]))}
        self.freeze_chain(self.package_chain, self.producer)
        self.freeze_chain(self.project_chain, {"subject_sha256": p.governed_subject_sha256(self.old_m3)})
        self.originals[p.M3_NAMING_SNAPSHOT_PATH] = self.encoded(self.old_m3)
        self.originals[p.TASK_RECEIPTS_PATH] = p._tsv_rows_text(p.TASK_RECEIPT_HEADER,
            [*self.package_chain, *self.project_chain]).encode()
        for family, directory, schemas in ((self.tables, p.NOMENCLATURE_DIR, p.NOMENCLATURE_TABLE_SCHEMAS),
                                            (self.terms, p.TERMBASE_DIR, p.TERMBASE_TABLE_SCHEMAS)):
            for name, header in schemas.items():
                self.originals[directory / f"{name}.tsv"] = p._tsv_rows_text(header, family[name]).encode()
        self.originals[p.RESEARCH_SOURCES_PATH] = p._tsv_rows_text(p.RESEARCH_SOURCE_HEADER, []).encode()
        self.screening = {"dispositions": [{"group_id": "G1", "item_ids": [item["item_id"]],
                                             "required_claim_ids": []}]}
        screening_raw = self.encoded(self.screening)
        screening_ref = {"path": "build/frozen/input-dispositions.json", "sha256": p.sha256_bytes(screening_raw)}
        self.originals[p.NOMENCLATURE_MANIFEST_PATH] = self.encoded({"screening_evidence": screening_ref})
        for path, raw in self.originals.items():
            self.write(path, raw)
        self.snapshot = {"status": "captured", "source_critical_sha256": "C" * 64,
            "prior_snapshot": {"sha256": self.old_m3["m2_snapshot_sha256"]},
            "dossier_path": "data/nomenclature/discovery/attempts/current/producer.json"}
        self.write(p.M2_NOMENCLATURE_SNAPSHOT_PATH, self.encoded(self.snapshot))
        self.current_screening = self.root / "data/nomenclature/discovery/attempts/current/inputs" / (
            f"input-dispositions-{screening_ref['sha256'][:12]}.json")
        self.write(self.current_screening, screening_raw)
        self.write(self.root / screening_ref["path"], screening_raw)
        environment = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}
        git = lambda *args: subprocess.run(["git", "-c", "core.autocrlf=false", "-c", f"core.attributesFile={os.devnull}", "-C", str(self.root), *args], env=environment,
            check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout
        git("init", "-q")
        git("add", "build/frozen/input-dispositions.json")
        git("-c", "user.name=fixture", "-c", "user.email=fixture@example.invalid", "commit", "-qm", "frozen screening")
        self.commit = git("rev-parse", "HEAD").decode().strip()
        (self.root / screening_ref["path"]).unlink()
        self.item_inputs = [{"item_id": item["item_id"], "m2_item_subject_sha256":
            p.nomenclature_item_subject_sha256(item["item_id"], "M2", item_owners=owners, tables=self.tables)}]
        # The scope consumer must receive the actual M2 P's complete signed
        # predecessor bytes, not just a dictionary with the expected paths.
        self.current_m2_row = chain(300, "M2", "PROJECT")[0]
        self.current_m2_row["output_path"] = self.snapshot["dossier_path"]
        self.snapshot["producer_receipt_id"] = self.current_m2_row["receipt_id"]
        manifest = {"accepted_successor": {"predecessor_files": [
            {"formal_path": path.relative_to(p.ROOT).as_posix(),
             "path": f"build/old-predecessor/{index}.bin", "sha256": p.sha256_bytes(raw)}
            for index, (path, raw) in enumerate(self.originals.items())]}}
        manifest_raw = self.encoded(manifest)
        manifest_path = self.root / "data/nomenclature/discovery/attempts/current/input-manifest.json"
        self.write(manifest_path, manifest_raw)
        p_raw = self.encoded({"input_manifest": {"path": "build/old-current/input-manifest.json",
                                                "sha256": p.sha256_bytes(manifest_raw)}})
        self.current_m2_row.update(input_sha256=p.sha256_bytes(manifest_raw), output_sha256=p.sha256_bytes(p_raw))
        self.write(self.root / self.snapshot["dossier_path"], p_raw)
        self.write(p.M2_NOMENCLATURE_SNAPSHOT_PATH, self.encoded(self.snapshot))
        self.write(p.TASK_RECEIPTS_PATH, p._tsv_rows_text(p.TASK_RECEIPT_HEADER,
            [*self.package_chain, *self.project_chain, self.current_m2_row]).encode())
        self.compat = stack.enter_context(mock.patch.object(project_paths, "_load_index", create=True, side_effect=AssertionError("compat disabled")))
        self.old_replay = stack.enter_context(mock.patch.object(p, "_m3_locked_input_manifest", side_effect=AssertionError("old tree replay")))

    @staticmethod
    def encoded(value):
        return (json.dumps(value, ensure_ascii=False) + "\n").encode()

    @staticmethod
    def write(path, raw):
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)

    def freeze_chain(self, rows, producer):
        for index, row in enumerate(rows):
            if index:
                row["input_sha256"] = rows[index - 1]["output_sha256"]
            raw = self.encoded(producer if index == 0 else {"reason": "fixture independent review", "role": row["role"]})
            self.write(self.root / row["output_path"], raw)
            row["output_sha256"] = p.sha256_bytes(raw)

    def read(self, **overrides):
        args = dict(producer=self.producer, producer_receipt=self.package_chain[0],
            review_receipt=self.package_chain[1], adjudication_receipt=self.package_chain[2],
            batch_id=self.batch, item_inputs=self.item_inputs, receipts={}, snapshot_path=p.M2_NOMENCLATURE_SNAPSHOT_PATH,
            tables=self.tables, research_source_metadata={}, accepted_m3_predecessor=self.originals,
            changed_scopes=set(), termbase_tables=self.terms, predecessor_commit_oid=self.commit)
        args.update(overrides)
        return p._m3_inherited_m2_input_sha256(**args)

    def test_latest_accepted_scope_inherits_without_old_tree_or_global_table(self):
        self.assertEqual(self.read(), self.package_chain[0]["input_sha256"])
        self.compat.assert_not_called()
        self.old_replay.assert_not_called()

    def test_changed_scope_and_missing_context_cannot_inherit(self):
        for kwargs in ({"changed_scopes": {self.batch}}, {"changed_scopes": None},
                       {"termbase_tables": None}, {"predecessor_commit_oid": None}):
            with self.subTest(kwargs=kwargs), self.assertRaises(p.PipelineError):
                self.read(**kwargs)

    def test_same_shape_predecessor_bytes_must_match_current_signed_m2_p(self):
        different = dict(self.originals)
        different[p.GATE_PATH] = b"different supplied old gate"
        with self.assertRaisesRegex(p.PipelineError, "exact locks"):
            self.read(accepted_m3_predecessor=different)

    def test_extracted_english_projection_is_the_original_pure_formula(self):
        owners = {row["item_id"]: row for row in self.tables["items"]}
        digest = p.sha256_bytes(self.originals[p.M2_NOMENCLATURE_SNAPSHOT_PATH])
        expected = p.canonical_payload_sha256({"schema_version": 1,
            "source_critical_sha256": "C" * 64, "m2_snapshot_sha256": digest,
            "items": [{"item_id": key, "item_subject_sha256": p.nomenclature_item_subject_sha256(
                key, "M3", item_owners=owners, tables=self.tables, research_source_metadata={},
                termbase_tables=self.terms)} for key in sorted(owners)],
            "accepted_batches": [self.batch]})
        def projected(source="C" * 64):
            return p._nomenclature_english_projection_sha256(source, digest,
                item_owners=owners, tables=self.tables, research_source_metadata={},
                termbase_tables=self.terms, accepted_batches=[self.batch, self.batch])
        self.assertEqual(projected(), expected)
        self.assertNotEqual(projected("D" * 64), expected)

    def test_changed_pca_identity_or_output_is_rejected(self):
        changed = {**self.package_chain[1], "task_id": "/root/other"}
        with self.assertRaisesRegex(p.PipelineError, "unchanged package P/C/A"):
            self.read(review_receipt=changed)
        self.write(self.root / self.project_chain[1]["output_path"], b"changed PROJECT review")
        with self.assertRaises((p.PipelineError, ValueError)):
            self.read()

    def test_source_scope_and_chinese_subject_changes_rejected(self):
        self.snapshot["source_critical_sha256"] = "D" * 64
        self.write(p.M2_NOMENCLATURE_SNAPSHOT_PATH, self.encoded(self.snapshot))
        with self.assertRaisesRegex(p.PipelineError, "source/M2 predecessor"):
            self.read()
        self.snapshot["source_critical_sha256"] = "C" * 64
        self.write(p.M2_NOMENCLATURE_SNAPSHOT_PATH, self.encoded(self.snapshot))
        with self.assertRaisesRegex(p.PipelineError, "complete package scope"):
            self.read(item_inputs=[])
        with self.assertRaisesRegex(p.PipelineError, "Chinese item inputs"):
            self.read(item_inputs=[{**self.item_inputs[0], "m2_item_subject_sha256": "F" * 64}])

    def test_changed_english_projection_and_shared_group_are_rejected(self):
        changed = copy.deepcopy(self.tables)
        changed["items"][0]["canonical_owner_id"] = "TERM-000001"
        with self.assertRaisesRegex(p.PipelineError, "literary projection"):
            self.read(tables=changed)
        self.screening["dispositions"][0]["new_shared_condition"] = "changed"
        raw = self.encoded(self.screening)
        ref = {"path": "build/frozen/input-dispositions.json", "sha256": p.sha256_bytes(raw)}
        self.write(p.NOMENCLATURE_MANIFEST_PATH, self.encoded({"screening_evidence": ref}))
        self.write(self.current_screening.with_name(f"input-dispositions-{ref['sha256'][:12]}.json"), raw)
        with self.assertRaisesRegex(p.PipelineError, "screening dependencies"):
            self.read()


if __name__ == "__main__":
    unittest.main()
