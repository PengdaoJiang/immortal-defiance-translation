"""Exact M2 predecessor reads in disposable Git/domain fixtures; no installation."""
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
from scripts import m3_m2_validation_reuse as reuse


class DomainSuccessorReadTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="m2-domain-successor-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.package = self.root / "data/nomenclature/discovery/attempts/local"
        self.package.mkdir(parents=True)
        self.candidate = self.root / "build/retired-job/candidate-root"
        self.formal = [self.root / "data/nomenclature/items.tsv", self.root / "data/editorial/prior.json"]
        self.before = {}
        for index, path in enumerate(self.formal):
            path.parent.mkdir(parents=True, exist_ok=True)
            self.before[path] = f"old predecessor {index}\n".encode()
            path.write_bytes(self.before[path])
        environment = {key: value for key, value in os.environ.items() if not key.upper().startswith("GIT_")}
        self.git = lambda *args: subprocess.run(
            ["git", "-c", "core.autocrlf=false", "-c", f"core.attributesFile={os.devnull}", "-C", str(self.root), *args], env=environment, check=True,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout
        self.git("init", "-q")
        self.git("add", "data")
        self.git("-c", "user.name=fixture", "-c", "user.email=fixture@example.invalid",
                 "commit", "-qm", "exact prior state")
        self.commit = self.git("rev-parse", "HEAD").decode().strip()
        stack = ExitStack()
        self.addCleanup(stack.close)
        stack.enter_context(mock.patch.object(p, "ROOT", p.Path(self.root)))
        stack.enter_context(mock.patch.object(p, "NOMENCLATURE_TABLE_SCHEMAS", {"items": (), "name-analysis": ()}))
        stack.enter_context(mock.patch.object(p, "_m2_successor_formal_paths", return_value=[p.Path(x) for x in self.formal]))
        self.compat = stack.enter_context(mock.patch.object(project_paths, "_load_index", create=True, side_effect=AssertionError("compat disabled")))
        self.doc = {"status": "captured", "chinese_projection_sha256": "A" * 64, "screening_sha256": "B" * 64}
        self.expected = {}
        files = []
        for index, relative in enumerate(("nomenclature/manifest.json", "nomenclature/n0-inventory-coverage.tsv",
                                           "research/sources.tsv", "nomenclature/items.tsv", "nomenclature/name-analysis.tsv")):
            logical = self.candidate / relative
            raw = f"signed candidate {index}\n".encode()
            self.expected[p.Path(logical)] = raw
            files.append({"path": logical.relative_to(self.root).as_posix(),
                          "sha256": p.sha256_bytes(raw), "bytes": len(raw)})
            formal = self.root / "data" / relative
            formal.parent.mkdir(parents=True, exist_ok=True)
            formal.write_bytes(raw)
            if formal.stem == "name-analysis":
                retained = self.package / "locked-inputs" / f"name-analysis-{p.sha256_bytes(raw)[:12]}.tsv"
                retained.parent.mkdir()
                retained.write_bytes(raw)
                formal.write_bytes(b"later accepted English fields\n")
        self.manifest = {
            "stage": "M2", "scope_id": "PROJECT", "subject_sha256": p.governed_subject_sha256(self.doc),
            "chinese_projection_sha256": "A" * 64, "screening_sha256": "B" * 64,
            "candidate_files": files,
            "accepted_successor": {"preserved_name_english_fields": list(p.M2_NAME_ENGLISH_FIELDS),
                "predecessor_files": [{"formal_path": path.relative_to(self.root).as_posix(),
                    "path": f"build/missing-before/{index}.bin", "sha256": p.sha256_bytes(raw)}
                    for index, (path, raw) in enumerate(self.before.items())]},
        }
        self.locks = {"files": copy.deepcopy(files)}
        self.freeze()

    def freeze(self):
        def save(name, document):
            path = self.package / name
            raw = (json.dumps(document) + "\n").encode()
            path.write_bytes(raw)
            return {"path": f"build/missing-job/{name}", "sha256": p.sha256_bytes(raw), "bytes": len(raw)}
        manifest = save("PROJECT-input-manifest.json", self.manifest)
        locks = save("candidate-output-locks.json", self.locks)
        dossier = {"task_id": "/root/fixture-producer", "subject_sha256": p.governed_subject_sha256(self.doc),
                   "candidate_root": self.candidate.relative_to(self.root).as_posix(),
                   "input_manifest": manifest, "candidate_output_locks": locks}
        output = save("producer.json", dossier)
        self.row = {"task_id": dossier["task_id"], "input_sha256": manifest["sha256"],
                    "output_path": (self.package / "producer.json").relative_to(self.root).as_posix(),
                    "output_sha256": output["sha256"]}

    def read(self, **kwargs):
        return p._m2_signed_successor_inputs(self.row, self.doc, p.Path(self.candidate),
            predecessor_commit_oid=kwargs.pop("predecessor_commit_oid", self.commit), **kwargs)

    def test_complete_prestate_and_domain_candidates_without_build_or_index(self):
        before, candidate = self.read()
        self.assertEqual(before, self.before)
        self.assertEqual(candidate, self.expected)
        self.compat.assert_not_called()
        self.assertFalse((self.root / "build").exists())

    def test_wrong_commit_or_signed_predecessor_hash_cannot_use_live_bytes(self):
        for invalid in ("HEAD", "0" * 40):
            with self.subTest(invalid=invalid), self.assertRaises(p.PipelineError):
                self.read(predecessor_commit_oid=invalid)
        self.manifest["accepted_successor"]["predecessor_files"][0]["sha256"] = p.sha256_bytes(
            self.formal[0].read_bytes())
        self.freeze()
        with self.assertRaisesRegex(p.PipelineError, "Git predecessor"):
            self.read()

    def test_missing_duplicate_and_unexpected_formal_predecessors_rejected(self):
        original = copy.deepcopy(self.manifest)
        for mode in ("missing", "duplicate", "unexpected"):
            self.manifest = copy.deepcopy(original)
            rows = self.manifest["accepted_successor"]["predecessor_files"]
            if mode == "missing":
                rows.pop()
            elif mode == "duplicate":
                rows.append(copy.deepcopy(rows[0]))
            else:
                rows[0]["formal_path"] = "data/editorial/other.json"
            self.freeze()
            with self.subTest(mode=mode), self.assertRaises(p.PipelineError):
                self.read()

    def test_wrong_attachment_sha_and_candidate_size_fail(self):
        (self.package / "PROJECT-input-manifest.json").write_bytes(b"changed")
        with self.assertRaisesRegex(p.PipelineError, "missing or drifted"):
            self.read()
        self.manifest["candidate_files"][0]["bytes"] += 1
        self.freeze()
        with self.assertRaisesRegex(p.PipelineError, "byte count"):
            self.read()

    def test_retained_input_not_replaced_by_current_or_legacy_tree(self):
        retained = next((self.package / "locked-inputs").iterdir())
        retained.write_bytes(b"wrong retained version")
        with self.assertRaisesRegex(p.PipelineError, "missing or drifted"):
            self.read()
        self.compat.assert_not_called()

    def test_explicit_candidate_binding_cannot_authorize_wrong_bytes_or_build_storage(self):
        choices = {path: self.root / "data" / path.relative_to(self.candidate) for path in self.expected}
        with self.assertRaisesRegex(p.PipelineError, "missing or drifted"):
            self.read(candidate_paths=choices)
        first = next(iter(choices))
        choices[first] = self.root / "build/unsigned.bin"
        with self.assertRaisesRegex(p.PipelineError, "subject-domain"):
            self.read(candidate_paths=choices)

    def test_explicit_signed_storage_is_not_replaced_by_another_same_byte_file(self):
        first = self.manifest["candidate_files"][0]
        declared = self.package / "explicit-input.json"
        declared.write_bytes(self.expected[p.Path(self.root / first["path"])])
        first["storage_path"] = declared.relative_to(self.root).as_posix()
        self.freeze()
        choices = {path: self.root / "data" / path.relative_to(self.candidate) for path in self.expected}
        with self.assertRaisesRegex(p.PipelineError, "P-signed original"):
            self.read(candidate_paths=choices)

    def test_domain_original_remains_in_the_existing_guard_read_set(self):
        path = self.package / "PROJECT-input-manifest.json"
        raw = path.read_bytes()
        ref = {"path": "build/old/PROJECT-input-manifest.json", "sha256": p.sha256_bytes(raw), "bytes": len(raw)}
        with reuse.M3M2GuardReadSet() as observed:
            self.assertEqual(p._m2_domain_original_bytes(ref, [p.Path(path)])[1], raw)
        frozen = observed.freeze()
        self.assertEqual({key for key, _ in frozen.dependencies}, {os.path.normcase(str(path))})
        reuse.assert_m3_m2_guard_dependencies_unchanged(frozen)
        path.write_bytes(b"changed retained original")
        with self.assertRaises(reuse.M3M2AcceptanceReuseError):
            reuse.assert_m3_m2_guard_dependencies_unchanged(frozen)
        self.compat.assert_not_called()


if __name__ == "__main__":
    unittest.main()
