"""Opt-in exact historical reads after retirement, not current-stage admission.

These tests neither install nor accept literary work. The explicit Git view
reads a historical version; it is not a fallback for a changed current table.
Run with IMMORTAL_CURRENT_READ_INTEGRATION=1 when checking these selected reads.
"""
import builtins
from contextlib import contextmanager
import io
import json
import os
from pathlib import Path
import unittest
from unittest import mock

from scripts import editorial_delta as delta
from scripts import pipeline_governance as governance


ROOT = Path(__file__).resolve().parents[1]
COMMIT = "a8cd685ea9a1ddde81716b18ee4ff2c9c371b436"
M2_COMMIT = "e237f01bb8ce60911514b29dbae5487f9e495177"
DISCOVERY = "data/nomenclature/discovery/"
LEDGERS = tuple(DISCOVERY + name for name in (
    "m2-candidate-universe-v1.jsonl",
    "m2-global-counter-review-v1.jsonl",
    "m2-global-counter-review-v2.jsonl",
    "m2-global-counter-review-v3.jsonl",
    "m2-curated-a-raw-dispositions-v1.jsonl",
    "m2-curated-b-raw-dispositions-v1.jsonl",
    "m2-curated-c-raw-dispositions-v1.jsonl",
    "m2-scope-recall-v1.jsonl",
    "m2-global-items-v1.jsonl",
    "m3-system-rendering-production-v1.jsonl",
))
MAP_ORIGINAL = (DISCOVERY + "attempts/m2-ketu-successor-20261018/original-evidence/"
                "original-lock-and-validation/PROJECT-old-C-A-exact-inheritance-map-56297AB6045C.jsonl")
ORIGINS_COPY = (DISCOVERY + "attempts/m2-next-locals-successor-20261025/"
                "locked-inputs/chinese-origins-31B2645E3DC7.tsv")
CANDIDATES = (*LEDGERS, MAP_ORIGINAL, ORIGINS_COPY)
KETU_LOCK = DISCOVERY + "attempts/m2-ketu-successor-20261018/counter-input-locks.json"
M5_LOCKS = (
    "data/editorial/pilots/attempts/M4-20261018/m5-canyunguo-local-chinese-20261024/input-locks.json",
    "data/editorial/pilots/attempts/M4-20261018/m5-new16-m2-project-counter-20261024/input-locks.json",
    "data/editorial/pilots/attempts/M4-20261018/m5-su26-local-interfaces-20261022/input-locks.json",
    "data/editorial/m5/local-20261024/canyunguo-local-chinese/original-evidence/m4-bilingual-counter-20261018/input-locks.json",
    "data/editorial/m5/local-20261022/su26-local-interfaces/original-evidence/m4-bilingual-counter-20261018/input-locks.json",
    "data/editorial/m5/local-20261024/v03k/original-evidence/m3-final-four-repairs-c-20261018/input-locks-SU167.json",
    "data/editorial/m5/local-20261022/su26-local-interfaces/original-evidence/m3-final-four-repairs-c-20261018/input-locks.json",
    "data/editorial/m5/local-20261024/su191-193/original-evidence/m4-bilingual-counter-20261018/input-locks-SU192.json",
    "data/editorial/m5/local-20261024/su191-193/original-evidence/m4-bilingual-counter-20261018/input-locks-SU191.json",
    "data/editorial/m5/local-20261023/v02af/original-evidence/m4-bilingual-counter-20261018/input-locks-SU119.json",
)


def _normalized(path):
    return os.path.normcase(os.path.abspath(os.fsdecode(path)))


@contextmanager
def missing_candidates():
    """No moves/deletes: deny all twelve physical files, even if present."""
    absolute = {_normalized(ROOT / name) for name in CANDIDATES}
    denied = []
    native_is_file = Path.is_file

    def is_file(path):
        return False if _normalized(path) in absolute else native_is_file(path)

    def block(original):
        def checked(path, *args, **kwargs):
            if isinstance(path, (str, bytes, os.PathLike)) and _normalized(path) in absolute:
                denied.append(str(path))
                raise AssertionError("retirement-candidate physical read forbidden")
            return original(path, *args, **kwargs)
        return checked

    with mock.patch.object(Path, "is_file", is_file), \
            mock.patch("builtins.open", block(builtins.open)), \
            mock.patch("io.open", block(io.open)), \
            mock.patch("os.open", block(os.open)):
        yield denied


@unittest.skipUnless(os.environ.get("IMMORTAL_CURRENT_READ_INTEGRATION") == "1",
                     "opt-in selected historical-lock read checks")
class M2GitHistoryInputsTests(unittest.TestCase):
    def test_m2_locked_dossier_reads_explicit_git_original_not_build_or_current_table(self):
        lock_path = ROOT / (DISCOVERY + "attempts/m2-next-locals-successor-20261025/"
                            "candidate-output-locks.json")
        lock_bytes = lock_path.read_bytes()
        refs = [ref for ref in json.loads(lock_bytes)["files"]
                if ref["path"].endswith("/nomenclature/dossiers.tsv")]
        self.assertEqual(len(refs), 1)
        ref = refs[0]
        self.assertTrue(ref["path"].startswith("build/"))  # Frozen provenance label.
        self.assertEqual(ref["bytes"], 5616408)
        self.assertEqual(ref["sha256"],
                         "78D1A9BB10BAE34B2BBA1C5D6DF00F7B50A2404FF3920F46EDB497500BB1C047")
        formal = "data/nomenclature/dossiers.tsv"
        denied_paths = {_normalized(ROOT / name) for name in (formal, ref["path"])}

        def block(original):
            def checked(path, *args, **kwargs):
                if isinstance(path, (str, bytes, os.PathLike)):
                    self.assertNotIn(_normalized(path), denied_paths)
                return original(path, *args, **kwargs)
            return checked

        with mock.patch("builtins.open", block(builtins.open)), \
                mock.patch("io.open", block(io.open)), mock.patch("os.open", block(os.open)):
            # The existing reader verifies the full original before selecting a line.
            result = delta.read_evidence_selection(
                ROOT, formal, ref["sha256"], commit_oid=M2_COMMIT, line_1_based=1)
        self.assertEqual(result["source"],
                         {"path": formal, "sha256": ref["sha256"], "commit": M2_COMMIT})
        self.assertEqual(result["content"].split("\t"), [
            "dossier_id", "item_id", "stage", "research_batch_id", "dossier_path",
            "producer_receipt_id", "review_receipt_id", "adjudication_receipt_id", "status", "notes"])
        self.assertEqual(lock_path.read_bytes(), lock_bytes)

    def test_fifteen_m5_edges_and_ketu_map_use_exact_git_originals(self):
        originals = {name: (ROOT / name).read_bytes() for name in (*M5_LOCKS, KETU_LOCK)}
        selected, bindings = {}, {}
        for name, raw in originals.items():
            refs = governance.handoff_file_refs(json.loads(raw), kind="inputs")
            selected[name] = [ref for ref in refs if ref["path"] in LEDGERS or
                              ref["path"].endswith("/PROJECT-old-C-A-exact-inheritance-map.jsonl")]
            self.assertTrue(selected[name], name)
            for ref in selected[name]:
                storage = MAP_ORIGINAL if ref["path"].endswith(
                    "/PROJECT-old-C-A-exact-inheritance-map.jsonl") else ref["path"]
                binding = {"path": ref["path"], "storage_path": storage, "sha256": ref["sha256"]}
                self.assertEqual(bindings.setdefault(ref["path"], binding), binding)
        self.assertEqual(sum(len(selected[name]) for name in M5_LOCKS), 15)
        self.assertEqual(len(selected[KETU_LOCK]), 1)
        self.assertEqual(len(bindings), 5)
        present = {binding["path"]: (ROOT / binding["storage_path"]).read_bytes()
                   for binding in bindings.values() if (ROOT / binding["storage_path"]).is_file()}
        view = delta.GitPinnedEditorialView(ROOT, list(bindings.values()), commit_oid=COMMIT)
        with missing_candidates() as denied:
            for name, refs in selected.items():
                with self.subTest(original_lock=name):
                    report = governance.verify_handoff_files(
                        {"inputs": refs}, kind="inputs", workspace_root=ROOT,
                        byte_reader=view.read_bytes)
                    self.assertEqual(report["checked_files"], len(refs))
            for name, raw in present.items():
                self.assertEqual(view.read_bytes(name), raw)
            first = selected[M5_LOCKS[0]][0]
            for changed in ({**first, "sha256": "F" * 64},
                            {**first, "bytes": len(view.read_bytes(first["path"])) + 1}):
                with self.assertRaises(ValueError):
                    governance.verify_handoff_files(
                        {"inputs": [changed]}, kind="inputs", workspace_root=ROOT,
                        byte_reader=view.read_bytes)
            with self.assertRaises(delta.EditorialDeltaError):
                view.read_bytes("data/nomenclature/discovery/undeclared-history.jsonl")
            view.verify()
            self.assertEqual(denied, [])
        self.assertEqual(originals, {name: (ROOT / name).read_bytes() for name in originals})


if __name__ == "__main__":
    unittest.main()
