"""Latest accepted-scope inheritance in disposable fixtures, not literary approval."""
from contextlib import ExitStack
import copy
import json
import os
from pathlib import Path, PurePosixPath
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from scripts import editorial_delta as delta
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


@unittest.skipUnless(os.environ.get("IMMORTAL_CURRENT_READ_INTEGRATION") == "1",
                     "opt-in portability regression for the 20261025 paused state")
class Paused20261025CloneReadTests(unittest.TestCase):
    """One bounded clone check, not a new gate or a future construction rule.

    Run explicitly in the selected clone with Python -B. No model, literary
    review, installation, original-machine fallback or repository writes.
    """

    def test_current_domain_originals_and_signed_predecessor_read_in_clone(self):
        root = Path(__file__).resolve().parents[1]
        self.assertEqual(p.ROOT.resolve(), root)
        historical_commit = "242df26b1efe6139c420bf3d34b7f1e602ccaccb"
        historical_relative = (
            "data/nomenclature/batches/attempts/"
            "M3-N2N4-20261011-0080.next-locals-20261025.producer.json")
        historical_target = root / historical_relative
        active = [True]
        runtime_roots = {Path(sys.prefix).resolve(), Path(sys.base_prefix).resolve()}

        def audit(event, args):
            if not active[0]:
                return
            if event == "open" and isinstance(args[0], (str, bytes, os.PathLike)):
                if os.fsdecode(args[0]).casefold() == os.devnull.casefold():
                    return  # subprocess.DEVNULL is the exact platform null device.
                path = Path(os.path.abspath(os.fsdecode(args[0]))).resolve(strict=False)
                if path == historical_target:
                    raise AssertionError("physical retired producer read forbidden")
                name = path.as_posix().casefold()
                if name.endswith("/legacy-path-bindings.json") or "/archive/build-retirement/" in name:
                    raise AssertionError("retired global path lookup was consulted")
                if not path.is_relative_to(root) and not any(path.is_relative_to(base) for base in runtime_roots):
                    raise AssertionError(f"read escaped the selected clone/runtime: {path}")
                mode, flags = args[1], args[2]
                writing = (isinstance(mode, str) and any(flag in mode for flag in "wax+")) or (
                    isinstance(flags, int) and flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND))
                if writing and path.is_relative_to(root):
                    raise AssertionError(f"read-only clone check attempted a write: {path}")
            elif event in {"os.mkdir", "os.remove", "os.rmdir", "os.rename", "os.link", "os.symlink"}:
                raise AssertionError(f"read-only clone check attempted {event}")
            elif event == "subprocess.Popen":
                command = args[1]
                prefix = ["git", "--no-replace-objects", "-C", str(root)]
                if isinstance(command, str):  # Windows audits the converted command line.
                    rendered = subprocess.list2cmdline(prefix) + " "
                    verb = command[len(rendered):].split(" ", 1)[0] if command.startswith(rendered) else None
                else:
                    verb = command[4] if isinstance(command, (list, tuple)) and list(command[:4]) == prefix and len(command) > 4 else None
                if verb not in {"cat-file", "rev-parse", "merge-base", "ls-tree"}:
                    raise AssertionError("clone check only permits its read-only Git queries")

        sys.addaudithook(audit)
        try:
            base = root / "data/nomenclature/batches/attempts"
            roles = [base / "M5-local-naming-20261025" / scope / language / role
                     for scope in ("su219-221", "su220-six-addresses", "su220-purple-palace")
                     for language in ("chinese", "english")
                     for role in ("producer", "counter-review", "adjudication")
                     if (scope, language, role) != ("su219-221", "english", "adjudication")]
            roles += [base / "M3-N2N4-M5-NEXT-LOCALS-20261025/handoff",
                      base / "M3-N2N4-M5-NEXT-LOCALS-20261025/counter-review",
                      base / "M3-N2N4-20261011-0080.next-locals-20261025/counter-review"]
            selected, checked = set(), 0
            for folder in roles:
                lock_path = folder / "output-locks.json"
                document = json.loads(lock_path.read_text(encoding="utf-8-sig"))
                refs = p._pipeline_governance.handoff_file_refs(document, kind="outputs")
                names = [PurePosixPath(ref["path"].replace("\\", "/")) for ref in refs]
                common = names[0].parent
                while any(not name.is_relative_to(common) for name in names):
                    common = common.parent
                mapping = {}
                options = {"domain_directory": folder}
                if folder.name == "handoff":
                    rows = json.loads((folder / "archive-mapping.json").read_text(encoding="utf-8-sig"))["mapping"]
                    self.assertEqual(len(rows), 8)
                    self.assertEqual(len({row["source"]["path"] for row in rows}), 8)
                    for row in rows:
                        self.assertIn(row["source"], refs)
                    mapping = {row["source"]["path"]: root / row["target_path"] for row in rows}
                    bindings = [
                        {"path": ref["path"], "sha256": ref["sha256"],
                         "storage_path": mapping.get(ref["path"],
                             folder / str(name.relative_to(common))).relative_to(root).as_posix()}
                        for ref, name in zip(refs, names)]
                    historical_bindings = [row for row in bindings
                                           if row["storage_path"] == historical_relative]
                    self.assertEqual(len(historical_bindings), 1)
                    historical_view = delta.GitPinnedEditorialView(
                        root, historical_bindings, commit_oid=historical_commit)
                    current_view = delta.PinnedEditorialView(
                        root, [row for row in bindings if row not in historical_bindings])

                    def read_output(name):
                        if name in historical_view.paths:
                            return historical_view.read_bytes(name)
                        return current_view.read_bytes(name)

                    options = {"byte_reader": read_output}
                result = p._pipeline_governance.verify_handoff_files(document, kind="outputs",
                    workspace_root=root, **options)
                if folder.name == "handoff":
                    historical_view.verify()
                    current_view.verify()
                checked += result["checked_files"]
                selected.add(lock_path)
                selected.update(mapping.get(ref["path"], folder / str(name.relative_to(common)))
                                for ref, name in zip(refs, names))
            self.assertEqual((len(roles), checked), (20, 81))

            source_lock = base / "M5-local-naming-20261025/su220-six-addresses/chinese/producer/input-locks.json"
            source_refs = p._pipeline_governance.handoff_file_refs(
                json.loads(source_lock.read_text(encoding="utf-8-sig")), kind="inputs")
            for old_name, stem, suffix in (("build/zh-critical.txt", "zh-critical", ".txt"),
                                          ("build/manifests/paragraphs.jsonl", "paragraphs", ".jsonl"),
                                          ("build/manifests/source-units.jsonl", "source-units", ".jsonl")):
                matches = [ref for ref in source_refs if ref["path"] == old_name]
                self.assertEqual(len(matches), 1)
                ref = matches[0]
                target = root / "data/source/history" / f"{stem}-{ref['sha256'][:12]}{suffix}"
                p._m2_domain_original_bytes(ref, [target])
                selected.add(target)
            for relative, digest, size in (
                ("data/nomenclature/discovery/attempts/m2-source-version-history/locked-inputs/name-analysis-5B8ADC8149FA.tsv",
                 "5B8ADC8149FA224BADDD03A299099B3EDD22AA168D1FD33606DBA09FED9790D7", 828377),
                ("data/nomenclature/batches/attempts/M3-final-20261013-evidence/review-inputs/names-titles-1070-source-handoff/item-handoffs.jsonl",
                 "E2F9B6B373C16F9CC830D53FB8DC1D143F20CEB0E6819B600BD90128B803DDB3", 7924126),
            ):
                target = root / relative
                p._m2_domain_original_bytes({"path": relative, "sha256": digest, "bytes": size}, [target])
                selected.add(target)
            # All 106 frozen originals still match their exact committed bytes:
            # 105 retained current files plus the one explicitly pinned retired
            # producer. Runtime code is deliberately allowed to improve.
            self.assertEqual(len(selected), 106)
            self.assertFalse(historical_target.exists())
            environment = {key: value for key, value in os.environ.items() if not key.upper().startswith("GIT_")}
            environment.update(GIT_NO_LAZY_FETCH="1", GIT_TERMINAL_PROMPT="0")

            def git(*args):
                return subprocess.run(["git", "--no-replace-objects", "-C", str(root), *args],
                    stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                    env=environment, check=True, timeout=30).stdout

            revision = "ce592febedd70fd88947b8b4da36a708eea02119"
            git("merge-base", "--is-ancestor", revision, "HEAD")
            for path in sorted(selected):
                relative = path.relative_to(root).as_posix()
                if path == historical_target:
                    logical = historical_view.paths[0]
                    self.assertEqual(git("cat-file", "blob", f"{historical_commit}:{relative}"),
                                     historical_view.read_bytes(logical), relative)
                else:
                    self.assertEqual(git("cat-file", "blob", f"HEAD:{relative}"), path.read_bytes(), relative)
            guard = p.require_m2_external_acceptance_for_m3(p.M2_NOMENCLATURE_SNAPSHOT_PATH)
            self.assertTrue(guard["valid"] and guard["chinese_research_complete"])
            self.assertEqual(guard["validation_scope"], "accepted-current-m2-inheritance")
            # This existing preflight checks exact post-M2 controls, all 24
            # signed predecessors, and the complete old English projection.
            predecessor = p._m3_post_m2_successor_prestate(predecessor_commit_oid=revision)
            self.assertEqual(set(predecessor), set(p._m2_successor_formal_paths()))
            self.assertEqual(len(predecessor), 24)
        finally:
            active[0] = False


if __name__ == "__main__":
    unittest.main()
