"""Pinned current-value reads do not confer literary acceptance."""
from __future__ import annotations

import hashlib
from contextvars import copy_context
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from scripts.editorial_delta import (EditorialDeltaError, PinnedEditorialView, _editorial_read_scope,
                                    _ACTIVE_READ_SCOPE, commit_editorial_pointer)


class PinnedEditorialViewTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()

    def put(self, logical, raw, storage=None):
        storage = storage or logical
        path = self.root / storage
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
        return {"path": logical, "storage_path": storage,
                "sha256": hashlib.sha256(raw).hexdigest().upper()}

    def test_zero_change_exact_bytes_and_absolute_consumer_path(self):
        raw = 'id\tname\r\n1\t空门\r\n'.encode()
        binding = self.put("data/current.tsv", raw)
        view = PinnedEditorialView(self.root, [binding])
        self.assertEqual(view.read_bytes(self.root / binding["path"]), raw)
        view.verify()
        self.assertFalse(hasattr(view, "accepted"))

    def test_explicit_candidate_read_does_not_replace_evidence_read(self):
        old = self.put("data/current.json", b'{"name":"old"}')
        new = self.put("data/current.json", b'{"name":"new"}', "build/version/current.json")
        view = PinnedEditorialView(self.root, [new])
        self.assertEqual(view.read_json(old["path"])["name"], "new")
        self.assertEqual(json.loads((self.root / old["path"]).read_bytes())["name"], "old")

    def test_unknown_member_never_falls_back_to_existing_file(self):
        binding = self.put("data/current.json", b"{}")
        self.put("data/omitted.json", b"{}")
        view = PinnedEditorialView(self.root, [binding])
        with self.assertRaisesRegex(EditorialDeltaError, "undeclared current consumer"):
            view.read_json("data/omitted.json")

    def test_pinned_bytes_survive_drift_but_current_verification_rejects(self):
        binding = self.put("data/current.json", b'{"conditions":["only in dialogue"]}')
        view = PinnedEditorialView(self.root, [binding])
        before = view.read_bytes(binding["path"])
        (self.root / binding["path"]).write_bytes(b'{"conditions":[]}')
        self.assertEqual(view.read_bytes(binding["path"]), before)
        with self.assertRaisesRegex(EditorialDeltaError, "binding changed"):
            view.verify()

    def test_unread_member_is_also_verified(self):
        bindings = [self.put("data/a.json", b"{}"), self.put("data/b.json", b"[]")]
        view = PinnedEditorialView(self.root, bindings)
        view.read_json("data/a.json")
        (self.root / "data/b.json").unlink()
        with self.assertRaisesRegex(EditorialDeltaError, "cannot read bound"):
            view.verify()

    def test_json_results_are_not_shared_mutable_state(self):
        binding = self.put("data/current.json", b'{"conditions":["keep"]}')
        view = PinnedEditorialView(self.root, [binding])
        value = view.read_json(binding["path"])
        value["conditions"].clear()
        self.assertEqual(view.read_json(binding["path"])["conditions"], ["keep"])
        binding["sha256"] = "0" * 64
        view.verify()  # caller mutation cannot rewrite the binding set

    def test_version_depends_on_logical_members_and_bytes_not_storage(self):
        a = self.put("data/current.json", b"{}")
        b = self.put("data/current.json", b"{}", "build/relocated/current.json")
        c = self.put("data/current.json", b"[]", "build/changed/current.json")
        view = PinnedEditorialView(self.root, [a])
        self.assertEqual(view.version_id, PinnedEditorialView(self.root, [b]).version_id)
        self.assertNotEqual(view.version_id, PinnedEditorialView(self.root, [c]).version_id)
        other = self.put("data/other.json", b"{}")
        self.assertNotEqual(view.version_id, PinnedEditorialView(self.root, [a, other]).version_id)

    def test_clone_root_does_not_change_version_or_need_the_original_location(self):
        raw = b'{"conditions":["only in dialogue"],"name":"accepted-name"}'
        binding = self.put("data/current.json", raw)
        original = PinnedEditorialView(self.root, [binding])
        version = original.version_id
        with tempfile.TemporaryDirectory(prefix="other-clone-") as directory:
            clone = Path(directory).resolve()
            target = clone / binding["storage_path"]
            target.parent.mkdir(parents=True)
            target.write_bytes(raw)
            # This isolated fixture has no readable original file to fall back to.
            (self.root / binding["storage_path"]).unlink()
            relocated = PinnedEditorialView(clone, [binding])
            self.assertEqual(relocated.version_id, version)
            self.assertEqual(relocated.read_bytes(binding["path"]), raw)
            relocated.verify()
            target.write_bytes(raw.replace(b"only in dialogue", b"everywhere"))
            with self.assertRaisesRegex(EditorialDeltaError, "binding changed"):
                relocated.verify()

    def test_ambiguous_paths_bad_hash_and_escape_reject(self):
        binding = self.put("data/a.json", b"{}")
        invalid = [
            [], [binding, {**binding, "path": "DATA/A.JSON"}],
            [{**binding, "path": "../outside.json"}],
            [{**binding, "storage_path": "../outside.json"}],
            [{**binding, "sha256": "not-a-hash"}],
        ]
        for rows in invalid:
            with self.subTest(rows=rows), self.assertRaises(EditorialDeltaError):
                PinnedEditorialView(self.root, rows)
        view = PinnedEditorialView(self.root, [binding])
        with self.assertRaises(EditorialDeltaError):
            view.read_bytes(self.root.parent / "outside.json")

    def test_incorrect_initial_hash_and_duplicate_json_keys_reject(self):
        binding = self.put("data/a.json", b'{"a":1,"a":2}')
        view = PinnedEditorialView(self.root, [binding])
        with self.assertRaisesRegex(EditorialDeltaError, "duplicate JSON key"):
            view.read_json(binding["path"])
        bad = PinnedEditorialView(self.root, [{**binding, "sha256": "0" * 64}])
        with self.assertRaisesRegex(EditorialDeltaError, "binding changed"):
            bad.read_bytes(binding["path"])

    def test_jsonl_preserves_complete_record_and_rejects_blank_row(self):
        raw = b'{"association":{"source_key_sha256":"key"},"raw_source":{"a":1},"current_projection":{"conditions":["keep"]}}\r\n'
        binding = self.put("data/uses.jsonl", raw)
        view = PinnedEditorialView(self.root, [binding])
        self.assertEqual(view.read_jsonl(binding["path"]), [json.loads(raw)])
        blank = self.put("data/bad.jsonl", raw + b"\n")
        with self.assertRaisesRegex(EditorialDeltaError, "blank row"):
            PinnedEditorialView(self.root, [blank]).read_jsonl(blank["path"])

    def test_request_scope_coalesces_bytes_not_logical_responsibility(self):
        binding = self.put("data/current.json", b'{"conditions":["keep"]}')
        current = PinnedEditorialView(self.root, [binding])
        historical = PinnedEditorialView(self.root, [{**binding, "path": "data/historical.json"}])
        original, reads = PinnedEditorialView._read_bound, []

        def physical(view, logical):
            reads.append((view._root, *view._entries[logical]))
            return original(view, logical)

        with mock.patch.object(PinnedEditorialView, "_read_bound", physical):
            with _editorial_read_scope(self.root):
                first = current.read_json("data/current.json")
                first["conditions"].clear()
                self.assertEqual(historical.read_json("data/historical.json"), {"conditions": ["keep"]})
                for _ in range(8):
                    current.verify()
                    historical.verify()
                self.assertEqual(len(reads), 1)
            self.assertEqual(len(reads), 2)  # first read + final independent physical check
            current.verify()  # Outside the scope the original eager contract remains.
            self.assertEqual(len(reads), 3)
        self.assertNotEqual(current.version_id, historical.version_id)

    def test_scope_final_check_includes_unread_members(self):
        bindings = [self.put("data/a.json", b"{}"), self.put("data/b.json", b"[]")]
        view = PinnedEditorialView(self.root, bindings)
        with self.assertRaisesRegex(EditorialDeltaError, "cannot read bound"):
            with _editorial_read_scope(self.root):
                view.read_json("data/a.json")
                view.verify()
                (self.root / "data/b.json").unlink()
        self.assertIsNone(_ACTIVE_READ_SCOPE.get())

    def test_scope_rejects_same_size_same_timestamp_drift(self):
        binding = self.put("data/current.json", b'{"scope":"local"}')
        path = self.root / binding["path"]
        before = path.stat()
        view = PinnedEditorialView(self.root, [binding])
        with self.assertRaisesRegex(EditorialDeltaError, "binding changed"):
            with _editorial_read_scope(self.root):
                self.assertEqual(view.read_json(binding["path"]), {"scope": "local"})
                path.write_bytes(b'{"scope":"world"}')
                os.utime(path, ns=(before.st_atime_ns, before.st_mtime_ns))
                # Pinned bytes remain internally consistent, not silently refreshed.
                self.assertEqual(view.read_json(binding["path"]), {"scope": "local"})
                view.verify()

    def test_scope_does_not_reuse_bytes_from_previous_request_or_view_cache(self):
        binding = self.put("data/current.json", b"{}")
        view = PinnedEditorialView(self.root, [binding])
        view.read_bytes(binding["path"])  # Populate the legacy per-view cache too.
        with _editorial_read_scope(self.root):
            self.assertEqual(view.read_bytes(binding["path"]), b"{}")
        (self.root / binding["path"]).write_bytes(b"[]")
        with self.assertRaisesRegex(EditorialDeltaError, "binding changed"):
            with _editorial_read_scope(self.root):
                view.read_bytes(binding["path"])

    def test_scope_exception_resets_request_state(self):
        binding = self.put("data/current.json", b"{}")
        view = PinnedEditorialView(self.root, [binding])
        with self.assertRaisesRegex(RuntimeError, "discard result"):
            with _editorial_read_scope(self.root):
                view.read_bytes(binding["path"])
                raise RuntimeError("discard result")
        self.assertIsNone(_ACTIVE_READ_SCOPE.get())
        with _editorial_read_scope(self.root):
            view.verify()

    def test_scope_different_hash_at_same_storage_is_not_a_cache_hit(self):
        binding = self.put("data/current.json", b"{}")
        current = PinnedEditorialView(self.root, [binding])
        wrong = PinnedEditorialView(self.root, [{**binding, "sha256": "0" * 64}])
        with self.assertRaisesRegex(EditorialDeltaError, "binding changed"):
            with _editorial_read_scope(self.root):
                current.read_bytes(binding["path"])
                wrong.read_bytes(binding["path"])

    def test_inherited_context_cannot_defer_checks_after_scope_closed(self):
        binding = self.put("data/current.json", b"{}")
        view = PinnedEditorialView(self.root, [binding])
        with _editorial_read_scope(self.root):
            inherited = copy_context()
            view.read_bytes(binding["path"])
        (self.root / binding["path"]).write_bytes(b"[]")
        with self.assertRaisesRegex(EditorialDeltaError, "closed"):
            inherited.run(view.verify)

    def test_scope_cannot_be_inherited_by_another_thread_or_async_task(self):
        import asyncio
        from concurrent.futures import ThreadPoolExecutor
        binding = self.put("data/current.json", b"{}")
        view = PinnedEditorialView(self.root, [binding])
        with _editorial_read_scope(self.root), ThreadPoolExecutor(max_workers=1) as executor:
            inherited = copy_context()
            with self.assertRaisesRegex(EditorialDeltaError, "another execution context"):
                executor.submit(inherited.run, view.verify).result()

        async def child():
            view.verify()

        async def parent():
            with _editorial_read_scope(self.root):
                with self.assertRaisesRegex(EditorialDeltaError, "another execution context"):
                    await asyncio.create_task(child())
        asyncio.run(parent())

    def test_scope_cannot_commit_before_deferred_checks(self):
        with _editorial_read_scope(self.root):
            with self.assertRaisesRegex(EditorialDeltaError, "cannot publish"):
                commit_editorial_pointer(self.root, self.root / "build/store", {}, None)
        self.assertFalse((self.root / "build").exists())


if __name__ == "__main__":
    unittest.main()
