"""Finite batch mechanics only: no literary acceptance or formal installation."""
from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from scripts import editorial_delta as delta


def sha(raw):
    return hashlib.sha256(raw).hexdigest().upper()


class EditorialDeltaTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        (self.root / "build").mkdir()
        (self.root / "data").mkdir()
        self.output = self.root / "build/out"

    def put(self, path, value):
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(value if isinstance(value, bytes) else json.dumps(value, ensure_ascii=False).encode("utf-8"))
        return target

    def packet(self, rows, name="fields.json"):
        return self.put("build/" + name, {"field_changes": rows})

    def json_change(self, pointer="/a", before="old", after="new", **extra):
        path = self.root / "data/object.json"
        return {"document": "data/object.json", "document_sha256": sha(path.read_bytes()),
                "pointer": pointer, "before": before, "after": after, **extra}

    def prepare(self, fields=(), uses=(), **kwargs):
        return delta.prepare_editorial_delta(self.root, fields, uses, self.output, **kwargs)

    def assert_unpublished(self):
        self.assertFalse(self.output.exists())
        self.assertFalse(list((self.root / "build").glob(".editorial-delta-*")))
        self.assertFalse(list((self.root / "build").glob("*.editorial-delta.lock")))

    def test_mixed_batch_deduplicates_and_preserves_jsonl_bytes(self):
        self.put("data/object.json", {"a": "old", "nested": {"x": 1}})
        table = self.put("data/terms.tsv", b"id\tname\r\n1\tOld\r\n2\tKeep\r\n")
        first = b' { "id": 1, "name": "keep" } \r\n'
        second = b'{"id":2,"name":"old"}\n'
        last = b'{"id":3,"name":"untouched"}'
        asset = self.put("data/uses.jsonl", first + second + last)
        fields = [self.json_change(), {"table": "data/terms.tsv", "table_sha256": sha(table.read_bytes()), "row_key": {"id": "1"},
                  "field": "name", "before": "Old", "after": "New"},
                  self.json_change("/nested/added", None, "yes", before_is_absent=True)]
        p = self.packet(fields + [fields[0]])
        use = {"current_asset": "data/uses.jsonl", "current_line_1_based": 2,
               "raw_record_sha256": sha(second.rstrip(b"\n")),
               "operations": [{"op": "replace", "pointer": "/name", "before": "old", "after": "new"}]}
        u = self.put("build/uses.jsonl", json.dumps(use).encode() + b"\n")
        originals = {path: path.read_bytes() for path in [table, asset, self.root / "data/object.json", p, u]}
        report = self.prepare([p], [u])
        self.assertEqual(report["duplicates_removed"], 1)
        self.assertEqual(report["unique_operations"], 4)
        self.assertFalse(report["formal_acceptance"])
        self.assertEqual((self.output / "candidate/data/terms.tsv").read_bytes(), b"id\tname\r\n1\tNew\r\n2\tKeep\r\n")
        result = (self.output / "candidate/data/uses.jsonl").read_bytes()
        self.assertTrue(result.startswith(first))
        self.assertTrue(result.endswith(last))
        self.assertEqual(json.loads(result.splitlines()[1])["name"], "new")
        self.assertEqual(json.loads((self.output / "candidate/data/object.json").read_bytes())["nested"]["added"], "yes")
        for target, raw in originals.items():
            self.assertEqual(target.read_bytes(), raw)

    def test_same_before_is_required_not_chained_after(self):
        self.put("data/object.json", {"a": "old"})
        p = self.packet([self.json_change(), self.json_change(before="new", after="newer")])
        with self.assertRaisesRegex(delta.EditorialDeltaError, "before mismatch"):
            self.prepare([p])
        self.assert_unpublished()

    def test_conflicts_across_packets_and_ancestor_operations(self):
        self.put("data/object.json", {"a": "old", "nested": {"x": 1}})
        cases = [
            ([self.json_change()], [self.json_change(after="other")]),
            ([self.json_change("/nested", {"x": 1}, {"x": 2})], [self.json_change("/nested/x", 1, 2)]),
        ]
        for left, right in cases:
            with self.subTest(left=left):
                with self.assertRaisesRegex(delta.EditorialDeltaError, "conflicting"):
                    self.prepare([self.packet(left), self.packet(right, "other.json")])
                self.assert_unpublished()

    def test_tsv_selectors_always_use_original_row_keys(self):
        table = self.put("data/terms.tsv", b"id\tname\n1\told\n")
        common = {"table": "data/terms.tsv", "table_sha256": sha(table.read_bytes()), "row_key": {"id": "1"}}
        rows = [{**common, "field": "id", "before": "1", "after": "2"},
                {**common, "field": "name", "before": "old", "after": "new"}]
        self.prepare([self.packet(rows)])
        self.assertEqual((self.output / "candidate/data/terms.tsv").read_bytes(), b"id\tname\n2\tnew\n")

    def test_nonunique_tsv_row_is_rejected(self):
        table = self.put("data/terms.tsv", b"id\tname\n1\tx\n1\tx\n")
        p = self.packet([{"table": "data/terms.tsv", "table_sha256": sha(table.read_bytes()), "row_key": {"id": "1"}, "field": "name", "before": "x", "after": "y"}])
        with self.assertRaisesRegex(delta.EditorialDeltaError, "exactly one"):
            self.prepare([p])
        self.assert_unpublished()

    def test_document_missing_or_wrong_hash_is_rejected(self):
        self.put("data/object.json", {"a": "old"})
        row = self.json_change()
        for kind in ["missing", "wrong"]:
            changed = dict(row)
            if kind == "missing":
                del changed["document_sha256"]
            else:
                changed["document_sha256"] = "0" * 64
            with self.subTest(kind=kind), self.assertRaises(delta.EditorialDeltaError):
                self.prepare([self.packet([changed])])
            self.assert_unpublished()

    def test_legacy_document_can_use_explicit_baseline_lock(self):
        target = self.put("data/object.json", {"a": "old"})
        row = self.json_change()
        del row["document_sha256"]
        self.prepare([self.packet([row])], baseline_hashes={"data/object.json": sha(target.read_bytes())})
        self.assertEqual(json.loads((self.output / "candidate/data/object.json").read_bytes())["a"], "new")

    def test_current_use_provenance_requires_current_file_lock(self):
        source_hash = "A" * 64
        value = {"raw_source": {"raw_record_sha256": source_hash}, "current_projection": {"name": "old"}}
        asset = self.put("data/current.jsonl", json.dumps(value).encode() + b"\r\n")
        row = {"current_asset": "data/current.jsonl", "current_line_1_based": 1, "raw_record_sha256": source_hash,
               "operations": [{"op": "replace", "pointer": "/current_projection/name", "before": "old", "after": "new"}]}
        packet = self.put("build/use.jsonl", json.dumps(row).encode())
        with self.assertRaisesRegex(delta.EditorialDeltaError, "missing baseline"):
            self.prepare(uses=[packet])
        self.assert_unpublished()
        self.prepare(uses=[packet], baseline_hashes={"data/current.jsonl": sha(asset.read_bytes())})
        new = json.loads((self.output / "candidate/data/current.jsonl").read_bytes())
        self.assertEqual(new["raw_source"], value["raw_source"])

    def test_jsonl_hash_or_line_drift_is_rejected(self):
        raw = b'{"a":"old"}\n'
        self.put("data/uses.jsonl", raw)
        row = {"current_asset": "data/uses.jsonl", "current_line_1_based": 1, "raw_record_sha256": sha(raw.rstrip(b"\n")),
               "operations": [{"op": "replace", "pointer": "/a", "before": "old", "after": "new"}]}
        for key, val in [("raw_record_sha256", "0" * 64), ("current_line_1_based", 2), ("current_line_1_based", True)]:
            with self.subTest(key=key, value=val), self.assertRaises(delta.EditorialDeltaError):
                packet = self.put("build/use.jsonl", json.dumps({**row, key: val}).encode())
                self.prepare(uses=[packet])
            self.assert_unpublished()

    def test_invalid_operations_pointers_and_types_are_rejected(self):
        self.put("data/object.json", {"a": "old", "array": [1], "flag": True, "nullable": None})
        bad = [self.json_change(op="remove"), self.json_change(pointer="/a~2b"),
               self.json_change("/array/01", 1, 2), self.json_change("/array/1", None, 2, before_is_absent=True),
               self.json_change("/nullable", None, "x", before_is_absent=True), self.json_change("/flag", 1, False)]
        for row in bad:
            with self.subTest(pointer=row["pointer"]), self.assertRaises(delta.EditorialDeltaError):
                self.prepare([self.packet([row])])
            self.assert_unpublished()

    def test_paths_source_and_output_overwrite_are_rejected(self):
        self.put("data/object.json", {"a": "old"})
        for name in ["../escape.json", "/escape.json", "C:\\escape.json", "data/../x.json", "data/x.json:stream",
                     "仙逆.txt", "build/zh-critical.json", "data/editorial/patches.json", "build/manifests/paragraphs.jsonl"]:
            row = {**self.json_change(), "document": name}
            with self.subTest(name=name), self.assertRaises(delta.EditorialDeltaError):
                self.prepare([self.packet([row])])
            self.assert_unpublished()
        self.output.mkdir()
        sentinel = self.output / "keep"
        sentinel.write_bytes(b"unchanged")
        with self.assertRaisesRegex(delta.EditorialDeltaError, "already exists"):
            self.prepare([self.packet([self.json_change()])])
        self.assertEqual(sentinel.read_bytes(), b"unchanged")

    def test_output_must_be_inside_build(self):
        with self.assertRaises(delta.EditorialDeltaError):
            delta.prepare_editorial_delta(self.root, [], [], self.root / "data/out")
        with self.assertRaises(delta.EditorialDeltaError):
            delta.prepare_editorial_delta(self.root, [], [], self.root / "build/../data/out")

    def test_absolute_paths_obey_the_same_alias_and_stream_rules(self):
        for relative in ["build/out:stream", "build/CON", "build/NUL.json", "build/out.", "build/out ", "build/alias./out"]:
            absolute = self.root / relative
            with self.subTest(path=relative, role="output"), self.assertRaisesRegex(delta.EditorialDeltaError, "invalid|ambiguous"):
                delta.prepare_editorial_delta(self.root, [], [], absolute)
            with self.subTest(path=relative, role="input"), self.assertRaisesRegex(delta.EditorialDeltaError, "invalid|ambiguous"):
                self.prepare([absolute])
            self.assert_unpublished()

    def test_failure_during_candidate_write_leaves_no_partial_publication(self):
        self.put("data/object.json", {"a": "old"})
        p = self.packet([self.json_change()])
        with mock.patch.object(Path, "write_bytes", side_effect=OSError("simulated disk error")):
            with self.assertRaises(OSError):
                self.prepare([p])
        self.assert_unpublished()
        self.assertEqual(json.loads((self.root / "data/object.json").read_bytes())["a"], "old")

    def test_publish_failure_cleans_staging_and_owned_lock(self):
        target = self.put("data/object.json", {"a": "old"})
        p = self.packet([self.json_change()])
        originals = {path: path.read_bytes() for path in [target, p]}
        with mock.patch.object(delta.os, "rename", side_effect=OSError("simulated rename failure")):
            with self.assertRaises(OSError):
                self.prepare([p])
        self.assert_unpublished()
        for path, raw in originals.items():
            self.assertEqual(path.read_bytes(), raw)

    def test_packet_order_does_not_change_candidate_or_summary_bytes(self):
        self.put("data/object.json", {"a": "old"})
        raw = b'{"existing":1}\n'
        self.put("data/uses.jsonl", raw)
        fields, uses = [], []
        for index, key in enumerate(["z", "b"]):
            # Equal duplicate objects deliberately use different member orders.
            after = {"z": 2, "a": 1} if index == 0 else {"a": 1, "z": 2}
            fields.append(self.packet([
                self.json_change("/" + key, None, after, before_is_absent=True),
                self.json_change("/shared", None, after, before_is_absent=True),
            ], f"fields-{index}.json"))
            row = {"current_asset": "data/uses.jsonl", "current_line_1_based": 1,
                   "raw_record_sha256": sha(raw.rstrip(b"\n")), "operations": [
                       {"op": "add", "pointer": "/" + key, "before": None, "after": after},
                       {"op": "add", "pointer": "/shared", "before": None, "after": after},
                   ]}
            uses.append(self.put(f"build/uses-{index}.jsonl", json.dumps(row).encode()))
        original_inputs = {path: path.read_bytes() for path in fields + uses}
        self.prepare(fields, uses)
        second = self.root / "build/reversed"
        delta.prepare_editorial_delta(self.root, list(reversed(fields)), list(reversed(uses)), second)
        first_tree = {path.relative_to(self.output): path.read_bytes() for path in self.output.rglob("*") if path.is_file()}
        second_tree = {path.relative_to(second): path.read_bytes() for path in second.rglob("*") if path.is_file()}
        self.assertEqual(first_tree, second_tree)
        self.assertEqual(json.loads(first_tree[Path("candidate/data/object.json")]),
                         {"a": "old", "b": {"a": 1, "z": 2}, "shared": {"a": 1, "z": 2}, "z": {"a": 1, "z": 2}})
        for path, original in original_inputs.items():
            self.assertEqual(path.read_bytes(), original)

    def test_tsv_requires_whole_file_lock_even_when_before_matches(self):
        raw = b"id\tname\n1\told\n2\tuntouched\n"
        table = self.put("data/terms.tsv", raw)
        row = {"table": "data/terms.tsv", "row_key": {"id": "1"}, "field": "name", "before": "old", "after": "new"}
        for lock in [None, "0" * 64]:
            changed = dict(row)
            if lock is not None:
                changed["table_sha256"] = lock
            with self.subTest(lock=lock), self.assertRaisesRegex(delta.EditorialDeltaError, "SHA256"):
                self.prepare([self.packet([changed])])
            self.assert_unpublished()
        table.write_bytes(raw.replace(b"untouched", b"drifted"))
        with self.assertRaisesRegex(delta.EditorialDeltaError, "SHA256 mismatch"):
            self.prepare([self.packet([row])], baseline_hashes={"data/terms.tsv": sha(raw)})
        self.assert_unpublished()
        current = table.read_bytes()
        self.prepare([self.packet([row])], baseline_hashes={"data/terms.tsv": sha(current)})
        self.assertEqual(table.read_bytes(), current)

    def test_tsv_and_jsonl_conflicts_publish_nothing(self):
        table = self.put("data/terms.tsv", b"id\tname\n1\told\n")
        row = {"table": "data/terms.tsv", "table_sha256": sha(table.read_bytes()), "row_key": {"id": "1"},
               "field": "name", "before": "old", "after": "new"}
        with self.assertRaisesRegex(delta.EditorialDeltaError, "conflicting"):
            self.prepare([self.packet([row, {**row, "after": "other"}])])
        self.assert_unpublished()
        raw = b'{"nested":{"a":"old"}}\n'
        asset = self.put("data/uses.jsonl", raw)
        use = {"current_asset": "data/uses.jsonl", "current_line_1_based": 1, "raw_record_sha256": sha(raw.rstrip(b"\n")),
               "operations": [{"op": "replace", "pointer": "/nested", "before": {"a": "old"}, "after": {}},
                              {"op": "replace", "pointer": "/nested/a", "before": "old", "after": "new"}]}
        with self.assertRaisesRegex(delta.EditorialDeltaError, "conflicting"):
            self.prepare(uses=[self.put("build/use.jsonl", json.dumps(use).encode())])
        self.assert_unpublished()
        self.assertEqual(asset.read_bytes(), raw)

    def test_preexisting_lock_is_not_removed(self):
        self.put("data/object.json", {"a": "old"})
        p = self.packet([self.json_change()])
        lock = self.output.with_name(self.output.name + ".editorial-delta.lock")
        lock.write_bytes(b"owned by another preparer")
        with self.assertRaises(FileExistsError):
            self.prepare([p])
        self.assertFalse(self.output.exists())
        self.assertEqual(lock.read_bytes(), b"owned by another preparer")
        self.assertFalse(list((self.root / "build").glob(".editorial-delta-*")))

    def test_symlink_component_is_rejected(self):
        self.put("data/object.json", {"a": "old"})
        p = self.packet([self.json_change()])
        # Exercise the guard without requiring Windows symlink privileges.
        with mock.patch.object(Path, "is_symlink", lambda path: path == self.root / "data"):
            with self.assertRaisesRegex(delta.EditorialDeltaError, "symlink/junction"):
                self.prepare([p])
        self.assert_unpublished()

    def test_nonempty_unsupported_extensions_fail_closed(self):
        self.put("data/object.json", {"a": "old"})
        for name in ["cross_asset_mirrors", "new_rendering_records", "new_local_rendering_records"]:
            packet = self.put("build/fields.json", {"field_changes": [self.json_change()], name: [{"anything": 1}]})
            with self.subTest(name=name), self.assertRaisesRegex(delta.EditorialDeltaError, name):
                self.prepare([packet])
            self.assert_unpublished()
        raw = b'{"a":"old"}\n'
        self.put("data/uses.jsonl", raw)
        use = {"current_asset": "data/uses.jsonl", "current_line_1_based": 1, "raw_record_sha256": sha(raw.rstrip(b"\n")),
               "operations": [{"op": "replace", "pointer": "/a", "before": "old", "after": "new"}],
               "cross_asset_mirrors": [{"current_asset": "data/mirror.jsonl"}]}
        with self.assertRaisesRegex(delta.EditorialDeltaError, "cross_asset_mirrors"):
            self.prepare(uses=[self.put("build/use.jsonl", json.dumps(use).encode())])
        self.assert_unpublished()

    def test_empty_extensions_are_allowed_but_scope_is_explicit(self):
        self.put("data/object.json", {"a": "old"})
        packet = self.put("build/fields.json", {"field_changes": [self.json_change()], "new_rendering_records": []})
        report = self.prepare([packet])
        self.assertFalse(report["scope"]["complete_editorial_handoff"])
        self.assertEqual(report["scope"]["prepared"], ["field_changes", "current-use primary operations",
                                                       "current-carrier JSONL exact-pointer operations"])
        self.assertIn("carrier string edits", report["scope"]["unsupported"])

    def test_each_target_is_read_once(self):
        target = self.put("data/object.json", {"a": "old", "b": 1})
        p = self.packet([self.json_change(), self.json_change("/b", 1, 2)])
        original = Path.read_bytes
        reads = []
        def reading(path):
            reads.append(path)
            return original(path)
        with mock.patch.object(Path, "read_bytes", reading):
            self.prepare([p])
        self.assertEqual(reads.count(target), 1)

    def test_duplicate_json_keys_are_rejected(self):
        self.put("data/object.json", b'{"a":"old","a":"other"}')
        p = self.packet([self.json_change()])
        with self.assertRaisesRegex(delta.EditorialDeltaError, "duplicate JSON key"):
            self.prepare([p])
        self.assert_unpublished()

    def frozen_bundle(self):
        baseline = self.put("data/object.json", {"a": "old"})
        uses = self.put("data/uses.jsonl", b'{"a":"old"}\n{"a":"old"}\n')
        bundle = self.root / "build/frozen"
        prefix = "build/frozen/"
        condition = "Complete unchanged condition; not a summary. " * 20
        self.put(prefix + "proposal.json", {"items": [{"item_id": "NOM-1", "conditions": condition}], "extra": [True, None, 1, "1"]})
        self.put(prefix + "exact-field-deltas.json", {
            "field_changes": [{"document": "data/object.json", "pointer": "/a", "before": "old", "after": "new"}],
            "new_rendering_records": [{"local_key": "LOCAL-1", "english_form": "New", "status": "proposed", "complete_conditions": condition}]})
        use = {"current_asset": "data/uses.jsonl", "current_line_1_based": 1, "source_key_sha256": "A" * 64,
               "raw_record_sha256": sha(b'{"a":"old"}'), "operations": [{"op": "replace", "pointer": "/a", "before": "old", "after": "new"}],
               "conditions": condition, "cross_asset_mirrors": [{"current_asset": "data/uses.jsonl", "current_line_1_based": 2,
                                                               "operation": "same exact operations, not a new occurrence"}]}
        self.put(prefix + "current-use-deltas.jsonl", json.dumps(use).encode() + b"\r\n")
        self.put(prefix + "source-bound-constructions.json", {"literal_bindings": [{"conditions": condition}], "derived_constructions": [],
                  "additional_exact_constructions": [], "new_emptiness_grade_units": [{"conditions": condition}]})
        self.put(prefix + "current-carrier-deltas.json", {"records": [{"asset": "data/object.json", "operations": [
            {"op": "replace-string-occurrence", "pointer": "/current_content_utf8", "line_1_based": 59,
             "before": condition, "after": "Full new condition", "expected_occurrences": 1}]}]})
        self.put(prefix + "handoff.md", b"# Frozen\r\nNo acceptance.\n")
        lock = self.put(prefix + "input-locks.json", {"files": [{"path": path.relative_to(self.root).as_posix(), "sha256": sha(path.read_bytes())}
                                                                  for path in [baseline, uses]]})
        self.put(prefix + "output-locks.json", {"input_lock": {"path": lock.relative_to(self.root).as_posix(), "sha256": sha(lock.read_bytes())},
                  "files": [{"path": path.relative_to(self.root).as_posix(), "sha256": sha(path.read_bytes()), "bytes": path.stat().st_size}
                            for path in sorted(bundle.iterdir())]})
        return bundle

    def test_lossless_pool_preserves_types_layout_and_every_byte(self):
        samples = {
            "sample.json": b'\xef\xbb\xbf { "n": [-0, 1.00, 1e+0], "a": [true,null,"1"], "b": [true,null,"1"], "escaped": "\\u4e2d" }\r\n',
            "sample.jsonl": (' {"text":"line\u2028separator"}\r\n\n{"a":false}').encode("utf-8"),
        }
        pool, files = delta._LosslessPool(), []
        for name, raw in samples.items():
            ref, _, _ = pool.file(raw, Path(name).suffix)
            files.append({"path": name, "ref": ref, "bytes": len(raw), "sha256": sha(raw)})
        view = {"files": files, "nodes": pool.nodes}
        for name, raw in samples.items():
            self.assertEqual(delta.replay_normalized_file(view, name), raw)
        self.assertEqual(sum(node.get("lexeme") == "true" for node in pool.nodes.values()), 1)
        self.assertTrue({"boolean", "null", "number", "string", "array", "object"} <= {node["type"] for node in pool.nodes.values()})
        node = next(node for node in pool.nodes.values() if node.get("lexeme") == "true")
        node["type"] = "number"
        with self.assertRaisesRegex(delta.EditorialDeltaError, "node SHA256"):
            delta.replay_normalized_file(view, "sample.json")

    def test_frozen_bundle_normalizes_completely_and_reproducibly(self):
        bundle = self.frozen_bundle()
        originals = {path: path.read_bytes() for path in self.root.rglob("*") if path.is_file()}
        result = delta.normalize_bundle(self.root, bundle, self.output)
        self.assertEqual(result["counts"], {"proposal_items": 1, "primary_uses": 1, "mirror_aliases": 1,
                         "constructions": 2, "carrier_records": 1, "table_fields": 0, "legacy_projections": 1, "pending_renderings": 1})
        self.assertFalse(result["formal_acceptance"])
        self.assertFalse(result["materialized_current_view"])
        view = json.loads((self.output / "bundle-view.json").read_bytes())
        self.assertEqual(result["files_roundtripped"], len(list(bundle.iterdir())))
        for path in bundle.iterdir():
            self.assertEqual(delta.replay_normalized_file(view, path.relative_to(self.root).as_posix()), originals[path])
        second = self.root / "build/second"
        delta.normalize_bundle(self.root, bundle, second)
        for name in ["bundle-view.json", "summary.json"]:
            self.assertEqual((self.output / name).read_bytes(), (second / name).read_bytes())
        for path, raw in originals.items():
            self.assertEqual(path.read_bytes(), raw)

    def test_normalize_rejects_input_drift_output_drift_and_unlocked_files(self):
        bundle = self.frozen_bundle()
        baseline = self.root / "data/object.json"
        original = baseline.read_bytes()
        baseline.write_bytes(b'{"a":"drifted"}')
        with self.assertRaisesRegex(delta.EditorialDeltaError, "SHA256"):
            delta.normalize_bundle(self.root, bundle, self.output)
        self.assert_unpublished()
        baseline.write_bytes(original)
        proposal = bundle / "proposal.json"
        original = proposal.read_bytes()
        proposal.write_bytes(b'{"items":[]}')
        with self.assertRaisesRegex(delta.EditorialDeltaError, "SHA256"):
            delta.normalize_bundle(self.root, bundle, self.output)
        self.assert_unpublished()
        proposal.write_bytes(original)
        (bundle / "unlocked.md").write_bytes(b"Not frozen")
        with self.assertRaisesRegex(delta.EditorialDeltaError, "unlocked"):
            delta.normalize_bundle(self.root, bundle, self.output)
        self.assert_unpublished()

    def test_normalize_publish_failure_has_no_partial_output(self):
        bundle = self.frozen_bundle()
        with mock.patch.object(delta.os, "rename", side_effect=OSError("simulated failure")):
            with self.assertRaises(OSError):
                delta.normalize_bundle(self.root, bundle, self.output)
        self.assert_unpublished()

    def test_normalize_rejects_escape_in_lock_and_overwrite(self):
        bundle = self.frozen_bundle()
        lock_path = bundle / "output-locks.json"
        lock = json.loads(lock_path.read_bytes())
        lock["files"][0]["path"] = "../escape.json"
        lock_path.write_bytes(json.dumps(lock).encode())
        with self.assertRaises(delta.EditorialDeltaError):
            delta.normalize_bundle(self.root, bundle, self.output)
        self.assert_unpublished()
        self.output.mkdir()
        with self.assertRaises(delta.EditorialDeltaError):
            delta.normalize_bundle(self.root, bundle, self.output)

    def effective_lock(self, **payload):
        # Isolated argument locks only; these are not project acceptance receipts.
        raw = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
        return {**payload, "sha256": sha(raw)}

    def effective_fixture(self):
        objects = {name: self.effective_lock(record_key=name,
                   content={"english": "Shared form", "reason": "Full reason for " + name,
                            "conditions": {"limit": "reported, conditional", "speaker": "character estimate"},
                            "voice": ["uncertain", "not omniscient"]}, responsibility_refs=[{"opaque_existing_ref": name}])
                   for name in ["NOM-1", "NOM-2", "SOURCE-1", "SOURCE-2", "VIEW-1"]}
        edges = [self.effective_lock(source_key=source, source_sha256=objects[source]["sha256"],
                                    consumer_key=consumer, consumer_sha256=objects[consumer]["sha256"])
                 for source, consumer in [("NOM-1", "SOURCE-1"), ("SOURCE-1", "VIEW-1"), ("NOM-2", "SOURCE-2")]]
        alias = self.effective_lock(alias_key="physical-mirror-1", record_key="SOURCE-1", before_sha256=objects["SOURCE-1"]["sha256"],
                    carrier={"asset": "historical/example.jsonl", "line": 8,
                             "complete_original_record": {"raw": "Original full record", "conditions": "Unabridged", "voice": "reported"}})
        revision = self.effective_lock(record_key="NOM-1", before_sha256=objects["NOM-1"]["sha256"],
                      operations=[{"op": "replace", "pointer": "/conditions/limit", "before": "reported, conditional", "after": "reported, narrower condition"}],
                      evidence_refs=[{"opaque_candidate_ref": "isolated-fixture-not-a-receipt"}])
        return objects, edges, [alias], revision

    def test_effective_condition_change_hits_only_explicit_consumers(self):
        objects, edges, aliases, revision = self.effective_fixture()
        before = copy.deepcopy((objects, edges, aliases, revision))
        result = delta.resolve_effective_state(list(objects.values()), [revision], edges, aliases)
        self.assertEqual(result["changed_keys"], ["NOM-1"])
        self.assertEqual(result["affected_consumers"], ["SOURCE-1", "VIEW-1"])
        self.assertEqual(result["affected_aliases"], ["physical-mirror-1"])
        self.assertEqual(result["aliases"], aliases)
        self.assertEqual(result["objects"]["NOM-1"]["effective_content"]["english"], "Shared form")
        for key in ["reason", "voice"]:
            self.assertEqual(result["objects"]["NOM-1"]["effective_content"][key], objects["NOM-1"]["content"][key])
        self.assertEqual(result["objects"]["NOM-1"]["responsibility_scope"], "baseline-only")
        self.assertEqual(result["objects"]["SOURCE-1"]["responsibility_refs"], objects["SOURCE-1"]["responsibility_refs"])
        self.assertTrue(result["objects"]["SOURCE-1"]["dependency_stale"])
        self.assertEqual(result["objects"]["SOURCE-1"]["responsibility_scope"], "baseline-only")
        self.assertEqual(result["inherited_keys"], ["NOM-2", "SOURCE-2"])
        self.assertFalse(result["objects"]["NOM-2"]["dependency_stale"])
        self.assertFalse(result["objects"]["SOURCE-2"]["dependency_stale"])
        self.assertFalse(result["formal_acceptance"])
        self.assertFalse(result["publishable"])
        self.assertEqual((objects, edges, aliases, revision), before)

    def test_effective_noop_inherits_responsibility_without_resigning(self):
        objects, edges, aliases, revision = self.effective_fixture()
        revision = self.effective_lock(**{**{k: v for k, v in revision.items() if k != "sha256"},
                   "operations": [{"op": "replace", "pointer": "/english", "before": "Shared form", "after": "Shared form"}],
                   "evidence_refs": [{"unvalidated_new_ref": "must not replace responsibility"}]})
        result = delta.resolve_effective_state(list(objects.values()), [revision], edges, aliases)
        self.assertEqual(result["changed_keys"], [])
        self.assertEqual(result["affected_consumers"], [])
        self.assertEqual(result["affected_aliases"], [])
        self.assertEqual(result["objects"]["NOM-1"]["candidate_revision_locks"], [])
        self.assertEqual(result["objects"]["NOM-1"]["responsibility_refs"], objects["NOM-1"]["responsibility_refs"])
        self.assertEqual(result["objects"]["NOM-1"]["responsibility_scope"], "inherited-unchanged-content")
        forbidden = self.effective_lock(**{**{k: v for k, v in revision.items() if k != "sha256"}, "responsibility_refs": ["new"]})
        with self.assertRaisesRegex(delta.EditorialDeltaError, "unsupported"):
            delta.resolve_effective_state(list(objects.values()), [forbidden], edges, aliases)

    def test_effective_rejects_conflicting_and_chained_revisions(self):
        objects, edges, aliases, revision = self.effective_fixture()
        for operation in [
            {"op": "replace", "pointer": "/conditions/limit", "before": "reported, conditional", "after": "contradiction"},
            {"op": "replace", "pointer": "/conditions", "before": objects["NOM-1"]["content"]["conditions"], "after": {}},
            {"op": "replace", "pointer": "/conditions/limit", "before": "reported, narrower condition", "after": "chained"},
        ]:
            other = self.effective_lock(record_key="NOM-1", before_sha256=objects["NOM-1"]["sha256"], operations=[operation], evidence_refs=[])
            with self.subTest(operation=operation), self.assertRaises(delta.EditorialDeltaError):
                delta.resolve_effective_state(list(objects.values()), [revision, other], edges, aliases)

    def test_effective_rejects_unknown_consumers_and_old_versions(self):
        objects, edges, aliases, revision = self.effective_fixture()
        for field, value in [("consumer_key", "UNKNOWN"), ("source_key", "UNKNOWN"),
                             ("source_sha256", "0" * 64), ("consumer_sha256", "0" * 64)]:
            broken = self.effective_lock(**{**{k: v for k, v in edges[0].items() if k != "sha256"}, field: value})
            with self.subTest(field=field), self.assertRaises(delta.EditorialDeltaError):
                delta.resolve_effective_state(list(objects.values()), [revision], [broken], aliases)
        stale = self.effective_lock(**{**{k: v for k, v in revision.items() if k != "sha256"}, "before_sha256": "0" * 64})
        with self.assertRaisesRegex(delta.EditorialDeltaError, "old/mismatched"):
            delta.resolve_effective_state(list(objects.values()), [stale], edges, aliases)
        unknown = self.effective_lock(**{**{k: v for k, v in aliases[0].items() if k != "sha256"}, "record_key": "UNKNOWN"})
        with self.assertRaisesRegex(delta.EditorialDeltaError, "unknown object"):
            delta.resolve_effective_state(list(objects.values()), [revision], edges, [unknown])

    def test_effective_all_input_classes_require_exact_locks(self):
        objects, edges, aliases, revision = self.effective_fixture()
        inputs = [list(objects.values()), [revision], edges, aliases]
        for index in range(4):
            broken = copy.deepcopy(inputs)
            broken[index][0]["sha256"] = "0" * 64
            with self.subTest(input_class=index), self.assertRaisesRegex(delta.EditorialDeltaError, "SHA256"):
                delta.resolve_effective_state(*broken)

    def test_effective_batch_order_is_reproducible_and_duplicate_ops_are_safe(self):
        objects, edges, aliases, revision = self.effective_fixture()
        other = self.effective_lock(record_key="NOM-1", before_sha256=objects["NOM-1"]["sha256"],
                    operations=[{"op": "add", "pointer": "/new_condition", "before": None, "after": {"z": 2, "a": 1}}], evidence_refs=[])
        first = delta.resolve_effective_state(list(objects.values()), [revision, other, revision], edges, aliases)
        second = delta.resolve_effective_state(list(reversed(list(objects.values()))), [other, revision, revision], list(reversed(edges)), aliases)
        self.assertEqual(first, second)
        self.assertEqual(len(first["objects"]["NOM-1"]["candidate_revision_locks"]), 2)

    def test_effective_missing_governance_never_becomes_publishable(self):
        baseline = self.effective_lock(record_key="NOM-isolated", content={"reason": "Full reason", "conditions": ["not accepted"]}, responsibility_refs=[])
        result = delta.resolve_effective_state([baseline], [], [])
        self.assertEqual(result["objects"]["NOM-isolated"]["responsibility_refs"], [])
        self.assertTrue(result["governance_adapter_required"])
        self.assertFalse(result["publishable"])
        self.assertFalse(result["formal_acceptance"])

    def write_revision_registry(self, rows):
        header = delta._governance.TASK_RECEIPT_HEADER
        text = "\t".join(header) + "\n" + "".join("\t".join(row[key] for key in header) + "\n" for row in rows)
        self.put("data/governance/task-receipts.tsv", text.encode("utf-8"))

    def revision_fixture(self, stage="M3"):
        # Synthetic temporary files exercise real validators, not real acceptance.
        baseline = self.put("data/editorial/baseline.json", {"name": "Old", "conditions": "Reported, not omniscient"})
        baseline_ref = {"path": "data/editorial/baseline.json", "sha256": sha(baseline.read_bytes())}
        manifest = self.put("data/editorial/input.json", {"files": [baseline_ref], "scope_id": "NOM-000001"})
        manifest_ref = {"path": "data/editorial/input.json", "sha256": sha(manifest.read_bytes())}
        document = {
            "schema": "editorial-revision-v1", "stage": stage, "scope_id": "NOM-000001",
            "input_manifest": manifest_ref, "evidence_files": [manifest_ref, baseline_ref],
            "payload": {"baseline": {"NOM-000001": {"name": "Old", "responsibility_refs": ["opaque-old-reference"]}},
                        "changes": [{"record_key": "NOM-000001", "pointer": "/name", "before": "Old", "after": "New", "reason": "Complete reason"}],
                        "conditions": {"voice": "Reported, not omniscient", "status": "conditional", "producer_receipt_id": "nested data is retained"},
                        "consumers": [{"source_key": "existing-source-key", "before": {"name": "Old"}, "after": {"name": "New"}}]},
            "producer_receipt_id": "RCP-20260901-0001", "review_receipt_id": "RCP-20260901-0002",
            "adjudication_receipt_id": "RCP-20260901-0003", "dossier_path": "data/editorial/producer.json",
        }
        subject = delta.revision_subject_sha256(document)
        artifacts = [self.put(f"data/editorial/{name}.json", {"subject_sha256": subject, "reason": "Isolated synthetic governance fixture: " + name})
                     for name in ["producer", "review", "adjudication"]]
        rows = []
        for index, (role, artifact) in enumerate(zip(["producer", "counter-reviewer", "adjudicator"], artifacts)):
            rows.append({"receipt_id": f"RCP-20260901-000{index + 1}", "task_id": f"/root/isolated_test_role_{index}",
                         "role": role, "stage": stage, "scope_id": document["scope_id"],
                         "input_sha256": manifest_ref["sha256"] if index == 0 else sha(artifacts[index - 1].read_bytes()),
                         "output_path": artifact.relative_to(self.root).as_posix(), "output_sha256": sha(artifact.read_bytes()),
                         "review_of_receipt_id": "" if index == 0 else rows[-1]["receipt_id"],
                         "context_policy": "full-context", "status": "accepted" if index == 2 else "completed",
                         "created_at": f"2026-09-01T00:00:0{index}Z", "notes": "Synthetic isolated test only; no real acceptance"})
        self.write_revision_registry(rows)
        path = self.put("data/editorial/revision.json", document)
        return document, rows, path

    def test_revision_chain_uses_real_registry_and_never_grants_publication(self):
        for stage in ["M2", "M3", "M4"]:
            document, _, path = self.revision_fixture(stage)
            before = {item: item.read_bytes() for item in self.root.rglob("*") if item.is_file()}
            report = delta.validate_revision_chain(self.root, path)
            with self.subTest(stage=stage):
                self.assertTrue(report["chain_accepted"], report["errors"])
                self.assertEqual(report["errors"], [])
                self.assertEqual(report["subject_sha256"], delta.revision_subject_sha256(document))
                self.assertFalse(report["formal_acceptance"])
                self.assertFalse(report["publishable"])
                self.assertEqual({item: item.read_bytes() for item in self.root.rglob("*") if item.is_file()}, before)

    def test_revision_subject_retains_nested_keys_and_rejects_payload_drift(self):
        document, _, path = self.revision_fixture()
        original = delta.revision_subject_sha256(document)
        for key in ["status", "producer_receipt_id", "captured_at", "evidence_receipt_id"]:
            changed = copy.deepcopy(document)
            changed["payload"]["conditions"][key] = "Changed nested condition or responsibility data"
            with self.subTest(key=key):
                self.assertNotEqual(delta.revision_subject_sha256(changed), original)
                self.put(path.relative_to(self.root), changed)
                report = delta.validate_revision_chain(self.root, path)
                self.assertFalse(report["chain_accepted"])
                self.assertTrue(any("subject_sha256" in error for error in report["errors"]))
        changed = {**document, "producer_receipt_id": "RCP-20260901-9999"}
        self.assertEqual(delta.revision_subject_sha256(changed), original)
        self.put(path.relative_to(self.root), changed)
        self.assertFalse(delta.validate_revision_chain(self.root, path)["chain_accepted"])

    def test_revision_chain_rejects_evidence_and_input_manifest_drift(self):
        for filename in ["baseline.json", "input.json"]:
            _, _, path = self.revision_fixture()
            self.put("data/editorial/" + filename, {"drift": True})
            with self.subTest(file=filename):
                report = delta.validate_revision_chain(self.root, path)
                self.assertFalse(report["chain_accepted"])
                self.assertTrue(any("evidence SHA256" in error for error in report["errors"]))
        document, _, path = self.revision_fixture()
        document["evidence_files"] = document["evidence_files"][1:]
        self.put(path.relative_to(self.root), document)
        self.assertIn("input_manifest must be bound by evidence_files", delta.validate_revision_chain(self.root, path)["errors"])

    def test_revision_chain_rejects_missing_review_or_adjudication(self):
        for count in [1, 2]:
            _, rows, path = self.revision_fixture()
            self.write_revision_registry(rows[:count])
            with self.subTest(receipts=count):
                report = delta.validate_revision_chain(self.root, path)
                self.assertFalse(report["chain_accepted"])
                self.assertTrue(report["errors"])

    def test_revision_chain_rejects_identity_scope_and_p_input_mismatch(self):
        for case in ["same-identity", "wrong-scope", "wrong-p-input"]:
            _, rows, path = self.revision_fixture()
            if case == "same-identity":
                rows[1]["task_id"] = rows[0]["task_id"]
            elif case == "wrong-scope":
                for row in rows:
                    row["scope_id"] = "NOM-000002"
            else:
                rows[0]["input_sha256"] = "0" * 64
            self.write_revision_registry(rows)
            with self.subTest(case=case):
                self.assertTrue(delta._governance.validate_task_receipts(workspace_root=self.root)["valid"])
                report = delta.validate_revision_chain(self.root, path)
                self.assertFalse(report["chain_accepted"])
                self.assertTrue(report["errors"])

    def test_revision_chain_rejects_conflicting_producer_subject(self):
        _, rows, path = self.revision_fixture()
        producer = self.put("data/editorial/producer.json", {"subject_sha256": "0" * 64, "reason": "Wrong subject fixture"})
        rows[0]["output_sha256"] = sha(producer.read_bytes())
        rows[1]["input_sha256"] = rows[0]["output_sha256"]
        self.write_revision_registry(rows)
        self.assertTrue(delta._governance.validate_task_receipts(workspace_root=self.root)["valid"])
        report = delta.validate_revision_chain(self.root, path)
        self.assertFalse(report["chain_accepted"])
        self.assertTrue(any("subject_sha256" in error for error in report["errors"]))

    def test_revision_chain_rejects_duplicate_keys_in_all_selected_json_dossiers(self):
        for index in range(3):
            for nested in [False, True]:
                for conflicting in [False, True]:
                    document, rows, path = self.revision_fixture()
                    subject = delta.revision_subject_sha256(document)
                    if nested:
                        first = "different" if conflicting else "same"
                        raw = ('{"subject_sha256":"' + subject + '","reason":'
                               '{"condition":"' + first + '","condition":"same"}}').encode()
                    else:
                        first = "0" * 64 if conflicting else subject
                        raw = ('{"subject_sha256":"' + first + '","subject_sha256":"' + subject + '"}').encode()
                    self.put(rows[index]["output_path"], raw)
                    rows[index]["output_sha256"] = sha(raw)
                    if index < 2:
                        rows[index + 1]["input_sha256"] = sha(raw)
                    self.write_revision_registry(rows)
                    with self.subTest(role=rows[index]["role"], nested=nested, conflicting=conflicting):
                        # The old global parser is intentionally unchanged.
                        legacy = delta._governance.validate_task_receipts(workspace_root=self.root)
                        self.assertTrue(legacy["valid"], legacy["errors"])
                        report = delta.validate_revision_chain(self.root, path)
                        self.assertFalse(report["chain_accepted"])
                        self.assertFalse(report["formal_acceptance"])
                        self.assertFalse(report["publishable"])
                        self.assertTrue(any("duplicate JSON key" in error and rows[index]["receipt_id"] in error
                                            for error in report["errors"]), report["errors"])

    def test_revision_chain_rejects_unknown_schema_keys_and_unsafe_evidence(self):
        document, _, path = self.revision_fixture()
        cases = [dict(document, valid=True), dict(document, schema="editorial-revision-v2"), dict(document, stage="M5"),
                 dict(document, scope_id=" "), dict(document, payload={**document["payload"], "unknown": {}}),
                 dict(document, evidence_files=[{"path": "../escape.json", "sha256": "0" * 64}]),
                 dict(document, evidence_files=[{**document["input_manifest"], "unchecked": True}])]
        for changed in cases:
            self.put(path.relative_to(self.root), changed)
            report = delta.validate_revision_chain(self.root, path)
            self.assertFalse(report["chain_accepted"])
            self.assertTrue(report["errors"])


if __name__ == "__main__":
    unittest.main()
