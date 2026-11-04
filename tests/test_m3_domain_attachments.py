"""Bounded selected M3 attachment reads, not literary acceptance."""
from pathlib import Path
import os
import subprocess
import tempfile
import unittest
from unittest import mock

from scripts import novel_pipeline as p
from scripts import project_paths


class SelectedDomainAttachmentTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="m3-domain-attachment-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        patch = mock.patch.object(p, "ROOT", p.Path(self.root))
        patch.start()
        self.addCleanup(patch.stop)
        patch = mock.patch.object(project_paths, "_load_index", create=True,
                                  side_effect=AssertionError("global compatibility forbidden"))
        self.compat = patch.start()
        self.addCleanup(patch.stop)
        self.raw = b"exact frozen literary original\n"
        self.sha = p.sha256_bytes(self.raw)
        self.ref = {"path": "build/retired-job/producer.md", "sha256": self.sha}

    def write(self, relative, raw=None):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(self.raw if raw is None else raw)
        return p.Path(path)

    def test_current_signed_formal_attachment_reads_exact_original(self):
        target = self.write("data/nomenclature/batches/attempts/local/original.md")
        path, raw = p._m3_selected_domain_evidence(self.ref, attachments=[{
            "formal_target_path": target.relative_to(self.root).as_posix(), "sha256": self.sha,
        }])
        self.assertEqual((path, raw), (target, self.raw))
        self.compat.assert_not_called()

    def test_direct_domain_and_role_same_name_original(self):
        target = self.write("data/nomenclature/batches/attempts/local/producer.md")
        direct = {**self.ref, "path": target.relative_to(self.root).as_posix()}
        self.assertEqual(p._m3_selected_domain_evidence(direct)[1], self.raw)
        self.assertEqual(p._m3_selected_domain_evidence(self.ref,
            owner_path=target.parent / "counter-review.json")[0], target)

    def test_unlisted_same_bytes_and_drifted_or_unsigned_target_are_rejected(self):
        target = self.write("data/nomenclature/batches/attempts/unrelated/producer.md")
        with self.assertRaises(p.PipelineError):
            p._m3_selected_domain_evidence(self.ref)
        with self.assertRaises(p.PipelineError):
            p._m3_selected_domain_evidence(self.ref, attachments=[{
                "formal_target_path": target.relative_to(self.root).as_posix(), "sha256": "A" * 64,
            }])
        target.write_bytes(b"different newer original")
        with self.assertRaises(p.PipelineError):
            p._m3_selected_domain_evidence(self.ref, attachments=[{
                "formal_target_path": target.relative_to(self.root).as_posix(), "sha256": self.sha,
            }])

    def test_unsafe_or_temporary_target_and_wrong_signed_size_are_rejected(self):
        target = self.write("data/nomenclature/batches/attempts/local/producer.md")
        for name in ("../outside.md", "build/retired-job/producer.md", "data/archive/producer.md"):
            with self.subTest(name=name), self.assertRaises(p.PipelineError):
                p._m3_selected_domain_evidence(self.ref, attachments=[{
                    "formal_target_path": name, "sha256": self.sha,
                }])
        with self.assertRaises(p.PipelineError):
            p._m3_selected_domain_evidence({**self.ref, "bytes": len(self.raw) + 1},
                owner_path=target.parent / "counter-review.json")

    def test_explicit_git_original_is_exact_and_never_restored(self):
        original = self.write(self.ref["path"])
        environment = {key: value for key, value in os.environ.items()
                       if not key.upper().startswith("GIT_")}
        def git(*arguments):
            return subprocess.run(["git", "-c", "core.autocrlf=false", "-c", f"core.attributesFile={os.devnull}", "-C", str(self.root), *arguments],
                env=environment, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout
        git("init", "-q")
        git("add", "build/retired-job/producer.md")
        git("-c", "user.name=fixture", "-c", "user.email=fixture@example.invalid",
            "commit", "-qm", "signed original")
        revision = git("rev-parse", "HEAD").decode().strip()
        original.unlink()
        _, raw = p._m3_selected_domain_evidence(self.ref, predecessor_commit_oid=revision)
        self.assertEqual(raw, self.raw)
        self.assertFalse(original.exists())
        self.compat.assert_not_called()
        for ref, commit in (({**self.ref, "sha256": "A" * 64}, revision), (self.ref, "HEAD")):
            with self.subTest(ref=ref, commit=commit), self.assertRaises(p.PipelineError):
                p._m3_selected_domain_evidence(ref, predecessor_commit_oid=commit)
        with self.assertRaises(p.PipelineError):
            p._m3_selected_domain_evidence(self.ref, attachments=[{
                "formal_target_path": "../outside.md", "sha256": self.sha,
            }], predecessor_commit_oid=revision)

    def test_inherited_metadata_only_exports_existing_declarations_and_live_assets(self):
        asset = self.write("data/nomenclature/batches/attempts/current/actual-use.jsonl")
        logical = asset.relative_to(self.root).as_posix()
        declaration = {"producer_task_id": "/root/original_P", "conditions": "retained original limit"}
        producer = {"item_records": [
            {"item_id": name, "item_subject_sha256": name + "-M3", "m2_item_subject_sha256": name + "-M2",
             "selected_rendering_id": name + "-REND", "actual_uses": {"current_use_asset": logical},
             "n4_system_review": {"promotion_representation": declaration} if name == "one" else {}}
            for name in ("one", "two")], "attachments": [
                {"formal_target_path": logical, "sha256": self.sha, "bytes": len(self.raw)},
                {"formal_target_path": "data/old/missing-historical-input.json", "sha256": "A" * 64, "bytes": 1},
            ]}
        kwargs = dict(item_ids=["one", "two"], item_subjects={x: x + "-M3" for x in ("one", "two")},
            m2_item_subjects={x: x + "-M2" for x in ("one", "two")},
            renderings_by_item={x: [{"status": "approved", "rendering_id": x + "-REND"}] for x in ("one", "two")},
            precedents_by_item={x: [] for x in ("one", "two")}, source_metadata={})
        result = p._m3_inherited_scope_metadata(producer, **kwargs)
        self.assertEqual(result["promotion_representations"], {"one": declaration})
        self.assertEqual(result["pinyin_source_routes"], {})
        self.assertEqual(result["inherited_item_count"], 2)
        self.assertEqual(result["current_use_attachment_count"], 1)
        self.assertFalse(result["historical_literary_validation_repeated"])
        asset.write_bytes(b"changed current actual use")
        with self.assertRaises(p.PipelineError):
            p._m3_inherited_scope_metadata(producer, **kwargs)


if __name__ == "__main__":
    unittest.main()
