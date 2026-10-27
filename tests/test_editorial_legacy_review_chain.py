"""Synthetic native lock-file chains; recorded IDs are not runtime authentication.

Every lock and report is a real temporary file; no validator result is mocked.
Fixture dispositions do not claim real acceptance or identity authentication.
"""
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


class EditorialLegacyReviewChainTests(unittest.TestCase):
    IDS = ("/root/isolated_legacy_producer", "12345678-1234-5678-9abc-123456789abc",
           "/root/isolated_legacy_adjudicator")
    SCOPE = ["NOM-ISOLATED-1", "NOM-ISOLATED-2"]

    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="legacy-review-chain-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.build_chain()

    def put(self, name, raw):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
        return {"path": name, "sha256": sha(raw), "bytes": len(raw)}

    def build_chain(self, mutate=None, replacements=None):
        """Re-lock only temporary fixtures, consistently from P through A."""
        self.documents, self.role_files, self.upstream = {}, {}, {}

        def emit(label, name, document):
            if mutate is not None:
                mutate(label, document)
            if replacements is not None and label in replacements:
                document = copy.deepcopy(replacements[label])
            self.documents[label] = copy.deepcopy(document)
            return self.put(name, json.dumps(document, ensure_ascii=False).encode())

        source = self.put("data/isolated/source-evidence.json", b'{"condition":"speaker only"}')
        p_input = emit("p-input", "build/isolated-p/input-locks.json", {"files": [source]})
        p_report = self.put("build/isolated-p/producer.md",
                            "# Synthetic P\nFull rationale, conditions, speaker and exception remain.\n".encode())
        payload = self.put("build/isolated-p/exact-field-deltas.jsonl",
                           b'{"item_id":"NOM-ISOLATED-1","before":"old","after":"new"}\n')
        self.role_files["p"] = [p_input, p_report, payload]
        p_lock = emit("p-lock", "build/isolated-p/output-locks.json", {
            "producer_task_id": self.IDS[0], "files": copy.deepcopy(self.role_files["p"])})
        self.upstream["p"] = [p_lock, *self.documents["p-lock"].get("files", self.documents["p-lock"].get("outputs", []))] if isinstance(
            self.documents["p-lock"], dict) else [p_lock, *self.role_files["p"]]

        c_input = emit("c-input", "build/isolated-c/input-locks.json", {
            "producer_task_id": self.documents["p-lock"].get("producer_task_id", self.documents["p-lock"].get("task_id")) if isinstance(
                self.documents["p-lock"], dict) else self.IDS[0],
            "producer_output_sha256": p_report["sha256"], "files": copy.deepcopy(self.upstream["p"])})
        c_report = self.put("build/isolated-c/counter-review.md",
                            b"# Synthetic C\nC-BN-01: accept only under the full recorded condition.\n")
        self.role_files["c"] = [c_input, c_report]
        c_lock = emit("c-lock", "build/isolated-c/output-locks.json", {
            "counter_task_id": self.IDS[1], "files": copy.deepcopy(self.role_files["c"])})
        self.upstream["c"] = [c_lock, *self.documents["c-lock"].get("files", self.documents["c-lock"].get("outputs", []))] if isinstance(
            self.documents["c-lock"], dict) else [c_lock, *self.role_files["c"]]

        a_input = emit("a-input", "build/isolated-a/input-locks.json", {
            "scope": list(self.SCOPE), "files": copy.deepcopy(self.upstream["p"] + self.upstream["c"])})
        a_report = self.put("build/isolated-a/adjudication.md",
                            b"# Synthetic A\nC-BN-01 retained in full. Scope, exceptions and voice are binding.\n")
        self.role_files["a"] = [a_input, a_report]
        a_lock = emit("a-lock", "build/isolated-a/output-locks.json", {
            "task_id": self.IDS[2], "role": "final-adjudicator", "context_policy": "full-context",
            "disposition": "accepted", "author_confirmed_exact_bytes": True,
            "files": copy.deepcopy(self.role_files["a"])})
        self.locks = [p_lock, c_lock, a_lock]

    def read(self):
        return delta.read_legacy_locked_review_chain(self.root, *self.locks)

    def relocated_evidence(self):
        original = self.read()
        bindings = []
        for number, ref in enumerate(original["bindings"]):
            storage = f"build/frozen-chain/{number:04d}.blob"
            frozen = self.put(storage, (self.root / ref["path"]).read_bytes())
            bindings.append({"path": ref["path"], "storage_path": storage, "sha256": frozen["sha256"]})
        return original, bindings

    def test_frozen_chain_reads_relocated_evidence_without_original_paths(self):
        original, bindings = self.relocated_evidence()
        view = delta.PinnedEditorialView(self.root, bindings)
        original_paths = {self.root / row["path"] for row in bindings}
        reader = Path.read_bytes
        def confined(path):
            if path in original_paths:
                raise AssertionError("must not read the historical physical location")
            return reader(path)
        with mock.patch.object(Path, "read_bytes", confined):
            result = delta.read_legacy_locked_review_chain(self.root, *self.locks, evidence_view=view)
        for field in ("recorded_task_ids", "scope", "reports", "producer_outputs", "producer_input_files"):
            self.assertEqual(result[field], original[field])
        self.assertEqual(result["evidence_view"].version_id, original["evidence_view"].version_id)
        self.assertEqual(result["bindings"], bindings)
        self.assertFalse(result["formal_acceptance"])

    def test_explicit_evidence_has_no_fallback_to_intact_original(self):
        _, bindings = self.relocated_evidence()
        with self.assertRaisesRegex(delta.EditorialDeltaError, "undeclared"):
            delta.read_legacy_locked_review_chain(self.root, *self.locks,
                evidence_view=delta.PinnedEditorialView(self.root, bindings[1:]))

    def test_relocated_chain_retains_original_locks_and_checks_cached_byte_drift(self):
        _, bindings = self.relocated_evidence()
        for field in ("wrong-bound-content", "drift-after-cache"):
            with self.subTest(field=field):
                binding = bindings[0]
                path = self.root / binding["storage_path"]
                raw = path.read_bytes()
                try:
                    view = delta.PinnedEditorialView(self.root, bindings)
                    view.read_bytes(binding["path"])
                    path.write_bytes(raw + b" ")
                    if field == "wrong-bound-content":
                        replacement = [{**row, "sha256": sha(raw + b" ")} if row is binding else row for row in bindings]
                        view = delta.PinnedEditorialView(self.root, replacement)
                    with self.assertRaises(delta.EditorialDeltaError):
                        delta.read_legacy_locked_review_chain(self.root, *self.locks, evidence_view=view)
                finally:
                    path.write_bytes(raw)

    def test_exact_chain_retains_complete_reports_and_never_grants_new_acceptance(self):
        originals = {p.relative_to(self.root).as_posix(): p.read_bytes()
                     for p in self.root.rglob("*") if p.is_file()}
        result = self.read()
        self.assertTrue(result["chain_locked"])
        self.assertEqual(result["reported_disposition"], "accepted")
        self.assertEqual(result["recorded_task_ids"], list(self.IDS))
        self.assertEqual(len(set(result["recorded_task_ids"])), 3)
        self.assertEqual(result["scope"], self.SCOPE)
        for key in ("new_acceptance", "formal_acceptance", "publishable"):
            self.assertIs(result[key], False)
        self.assertNotIn("runtime_identity_authenticated", result)
        expected_paths = {ref["path"] for ref in self.locks}
        expected_paths.update(ref["path"] for files in self.role_files.values() for ref in files)
        self.assertEqual({ref["path"] for ref in result["bindings"]}, expected_paths)
        self.assertEqual(result["producer_outputs"], self.role_files["p"])
        self.assertEqual(result["producer_input_files"], self.documents["p-input"]["files"])
        for report in result["reports"]:
            self.assertEqual(result["evidence_view"].read_bytes(report["path"]), originals[report["path"]])
        self.assertIn("C-BN-01 retained in full", result["evidence_view"].read_text(result["reports"][2]["path"]))
        result["reports"][0]["sha256"] = "0" * 64
        result["scope"].clear()
        self.assertEqual(self.read()["scope"], self.SCOPE)
        for name, raw in originals.items():
            self.assertEqual((self.root / name).read_bytes(), raw)

    def test_every_output_lock_input_lock_report_and_payload_rejects_byte_drift_or_absence(self):
        names = [ref["path"] for ref in self.read()["bindings"]]
        for name in names:
            path = self.root / name
            original = path.read_bytes()
            for missing in (False, True):
                with self.subTest(name=name, missing=missing):
                    if missing:
                        path.unlink()
                    else:
                        path.write_bytes(original + b"drift")
                    with self.assertRaises(delta.EditorialDeltaError):
                        self.read()
                    path.write_bytes(original)

    def test_c_must_lock_every_p_output_and_a_must_lock_every_p_and_c_output(self):
        edges = [("c-input", copy.deepcopy(self.upstream["p"])),
                 ("a-input", copy.deepcopy(self.upstream["p"] + self.upstream["c"]))]
        for label, upstream in edges:
            for ref in upstream:
                for mutation in ("missing", "wrong-hash"):
                    def mutate(current, document):
                        if current == label:
                            if mutation == "missing":
                                document["files"] = [r for r in document["files"] if r["path"] != ref["path"]]
                            else:
                                next(r for r in document["files"] if r["path"] == ref["path"])["sha256"] = "0" * 64
                    self.build_chain(mutate)
                    with self.subTest(child=label, path=ref["path"], mutation=mutation):
                        with self.assertRaisesRegex(delta.EditorialDeltaError, "exact upstream output"):
                            self.read()

    def test_c_producer_identity_and_producer_report_hash_are_both_bound(self):
        for field, value in (("producer_task_id", "/root/not_the_producer"),
                             ("producer_output_sha256", "0" * 64)):
            def mutate(label, document):
                if label == "c-input":
                    document[field] = value
            self.build_chain(mutate)
            with self.subTest(field=field), self.assertRaisesRegex(delta.EditorialDeltaError, "producer binding differs"):
                self.read()

    def test_recorded_ids_require_canonical_syntax_and_three_distinct_roles(self):
        for label, field in (("p-lock", "producer_task_id"), ("c-lock", "counter_task_id"), ("a-lock", "task_id")):
            for invalid in ("literary producer", "/root/UpperCase", "12345678-1234-5678-9ABC-123456789ABC", None):
                def mutate(current, document):
                    if current == label:
                        document[field] = invalid
                self.build_chain(mutate)
                with self.subTest(label=label, invalid=invalid), self.assertRaisesRegex(delta.EditorialDeltaError, "canonical|recorded identity"):
                    self.read()
        for left, right in ((0, 1), (0, 2), (1, 2)):
            label, field = (("p-lock", "producer_task_id"), ("c-lock", "counter_task_id"), ("a-lock", "task_id"))[right]
            def mutate(current, document):
                if current == label:
                    document[field] = self.IDS[left]
            self.build_chain(mutate)
            with self.subTest(pair=(left, right)), self.assertRaisesRegex(delta.EditorialDeltaError, "three distinct"):
                self.read()

    def test_duplicate_and_case_alias_file_bindings_are_rejected_in_each_role(self):
        for label in ("p-lock", "p-input", "c-lock", "c-input", "a-lock", "a-input"):
            for alias in (False, True):
                def mutate(current, document):
                    if current == label:
                        duplicate = copy.deepcopy(document["files"][0])
                        if alias:
                            duplicate["path"] = duplicate["path"].upper()
                        document["files"].append(duplicate)
                self.build_chain(mutate)
                with self.subTest(label=label, alias=alias), self.assertRaisesRegex(delta.EditorialDeltaError, "duplicate"):
                    self.read()

    def test_output_byte_counts_hashes_and_required_report_members_are_checked(self):
        for label in ("p-lock", "c-lock", "a-lock"):
            for mutation in ("wrong-hash", "wrong-bytes", "boolean-bytes", "no-report"):
                def mutate(current, document):
                    if current == label:
                        ref = next(r for r in document["files"] if r["path"].endswith(".md"))
                        if mutation == "wrong-hash": ref["sha256"] = "0" * 64
                        if mutation == "wrong-bytes": ref["bytes"] += 1
                        if mutation == "boolean-bytes": ref["bytes"] = True
                        if mutation == "no-report": document["files"].remove(ref)
                self.build_chain(mutate)
                with self.subTest(label=label, mutation=mutation), self.assertRaises(delta.EditorialDeltaError):
                    self.read()

    def test_final_disposition_requires_exact_frozen_full_context_author_confirmation(self):
        cases = {"role": "reviewer", "context_policy": "summary-only", "disposition": "rework-required",
                 "author_confirmed_exact_bytes": 1}
        for field, value in cases.items():
            def mutate(label, document):
                if label == "a-lock": document[field] = value
            self.build_chain(mutate)
            with self.subTest(field=field), self.assertRaisesRegex(delta.EditorialDeltaError, "frozen accepted"):
                self.read()

    def test_scope_requires_unique_nonempty_item_id_strings(self):
        for scope in ([], [self.SCOPE[0], self.SCOPE[0]], [123], [None], [""], ["   "]):
            def mutate(label, document):
                if label == "a-input": document["scope"] = scope
            self.build_chain(mutate)
            with self.subTest(scope=scope), self.assertRaises(delta.EditorialDeltaError):
                self.read()

    def test_nonobject_role_and_input_documents_fail_as_validation_errors(self):
        for label in ("p-lock", "c-lock", "a-lock", "p-input", "c-input", "a-input"):
            for value in ([], None):
                self.build_chain(replacements={label: value})
                with self.subTest(label=label, value=value), self.assertRaises(delta.EditorialDeltaError):
                    self.read()

    def test_duplicate_json_keys_are_rejected_in_selected_role_locks(self):
        for index, field in enumerate(("producer_task_id", "counter_task_id", "task_id")):
            self.build_chain()
            ref = self.locks[index]
            path = self.root / ref["path"]
            original = path.read_bytes()
            raw = ("{" + json.dumps(field) + ":" + json.dumps(self.IDS[index]) + ",").encode() + original[1:]
            self.locks[index] = self.put(ref["path"], raw)
            with self.subTest(role=index), self.assertRaisesRegex(delta.EditorialDeltaError, "duplicate JSON key"):
                self.read()

    def test_observed_role_identity_aliases_preserve_same_identity_and_reject_conflicts(self):
        variants = (("p-lock", "producer_task_id", "task_id", 0),
                    ("c-lock", "counter_task_id", "task_id", 1),
                    ("c-lock", "counter_task_id", "counter_reviewer_task_id", 1),
                    ("a-lock", "task_id", "adjudicator_task_id", 2))
        for label, original, alias, index in variants:
            for mode in ("alias-only", "same", "conflict"):
                def mutate(current, document):
                    if current == label:
                        document[alias] = "/root/conflicting_identity" if mode == "conflict" else self.IDS[index]
                        if mode == "alias-only": del document[original]
                self.build_chain(mutate)
                with self.subTest(label=label, alias=alias, mode=mode):
                    if mode == "conflict":
                        with self.assertRaisesRegex(delta.EditorialDeltaError, "conflicting recorded identity"):
                            self.read()
                    else:
                        self.assertEqual(self.read()["recorded_task_ids"], list(self.IDS))

    def test_optional_parent_metadata_is_not_required_but_contradictory_duplicates_reject(self):
        def optional(label, document):
            if label == "c-input":
                document.pop("producer_task_id")
                document.pop("producer_output_sha256")
            if label == "a-lock":
                document.update(producer_task_id=self.IDS[0], counter_reviewer_task_id=self.IDS[1])
        self.build_chain(optional)
        self.assertTrue(self.read()["chain_locked"])
        for label, field in (("a-lock", "producer_task_id"), ("a-lock", "counter_reviewer_task_id"),
                             ("c-input", "task_id"), ("a-input", "task_id")):
            def mutate(current, document):
                if current == label: document[field] = "/root/contradictory_duplicate"
            self.build_chain(mutate)
            with self.subTest(label=label, field=field), self.assertRaisesRegex(delta.EditorialDeltaError, "binding differs|identity differs"):
                self.read()

    def test_files_outputs_and_counter_input_filename_aliases_are_finite_and_unambiguous(self):
        for basename in ("counter-input-locks.json", "m3-counter-input-locks.json"):
            def mutate(label, document):
                if label == "c-lock":
                    ref = next(row for row in document["files"] if row["path"].endswith("input-locks.json"))
                    name = str(Path(ref["path"]).with_name(basename)).replace("\\", "/")
                    ref.update(self.put(name, (self.root / ref["path"]).read_bytes()))
                    document["outputs"] = document.pop("files")
                if label == "a-lock":
                    document["outputs"] = document.pop("files")
            self.build_chain(mutate)
            with self.subTest(basename=basename):
                self.assertTrue(self.read()["chain_locked"])
        for conflicting in (False, True):
            def mutate(label, document):
                if label == "c-lock":
                    document["outputs"] = copy.deepcopy(list(reversed(document["files"])))
                    if conflicting: document["outputs"][0]["sha256"] = "0" * 64
            self.build_chain(mutate)
            with self.subTest(conflicting=conflicting):
                if conflicting:
                    with self.assertRaisesRegex(delta.EditorialDeltaError, "conflicting files/outputs"):
                        self.read()
                else:
                    self.assertTrue(self.read()["chain_locked"])
        def ambiguous(label, document):
            if label == "c-lock":
                ref = document["files"][0]
                document["files"].append(self.put("build/isolated-c/counter-input-locks.json",
                                                  (self.root / ref["path"]).read_bytes()))
        self.build_chain(ambiguous)
        with self.assertRaisesRegex(delta.EditorialDeltaError, "one exact"):
            self.read()

    def test_observed_frozen_adjudication_profiles_use_structured_metadata_not_prose(self):
        profiles = (
            {"role": "adjudicator", "status": "accepted", "frozen_at_utc": "2026-10-18T11:09:25.6347771Z"},
            {"adjudicator_task_id": self.IDS[2], "disposition": "accepted",
             "status": "completed and author-frozen", "frozen_at_utc": "2026-10-18T10:33:06Z"},
            {"role": "adjudicator", "disposition": "accepted", "frozen_at_utc": "2026-10-18T11:28:39Z"},
            {"role": "actual independent final A", "disposition": "accepted", "author_confirmed_exact_bytes": True},
            {"adjudicator_task_id": self.IDS[2], "disposition": "accepted", "author_confirmed_exact_bytes": True},
        )
        for profile in profiles:
            def mutate(label, document):
                if label == "a-lock":
                    for field in ("role", "disposition", "author_confirmed_exact_bytes"):
                        document.pop(field)
                    document.update(profile)
            self.build_chain(mutate)
            with self.subTest(profile=profile):
                self.assertEqual(self.read()["reported_disposition"], "accepted")
        invalid = (
            {}, {"frozen_at_utc": "not a time"}, {"frozen_at_utc": "2026-10-18T11:09:25"},
            {"frozen_at_utc": "2026-10-18T11:09:25Z", "status": "rework-required"},
            {"frozen_at_utc": "2026-10-18T11:09:25Z", "author_confirmed_exact_bytes": False},
            {"frozen_at_utc": "2026-10-18T11:09:25Z", "disposition": "pending"},
            {"frozen_at_utc": "2026-10-18T11:09:25Z", "frozen_at": "2026-10-19T11:09:25Z"},
        )
        for values in invalid:
            def mutate(label, document):
                if label == "a-lock":
                    document.pop("author_confirmed_exact_bytes")
                    document["author_confirmation"] = "accepted; I confirm all exact bytes"
                    document.update(values)
            self.build_chain(mutate)
            with self.subTest(values=values), self.assertRaisesRegex(delta.EditorialDeltaError, "frozen accepted"):
                self.read()

    def test_all_historical_input_files_are_not_reopened(self):
        absent = {"path": "data/isolated/no-longer-current-policy.md", "sha256": "B" * 64}
        def mutate(label, document):
            if label.endswith("-input"): document["files"].append(copy.deepcopy(absent))
        self.build_chain(mutate)
        (self.root / "data/isolated/source-evidence.json").unlink()
        result = self.read()
        self.assertTrue(result["chain_locked"])
        self.assertIn(absent, result["producer_input_files"])
        self.assertNotIn(absent["path"], result["evidence_view"].paths)
        self.assertNotIn("data/isolated/source-evidence.json", result["evidence_view"].paths)

    def test_named_additional_inputs_complete_edges_without_reopening_historical_inputs(self):
        absent = {"path": "data/isolated/unread-extra-evidence.md", "sha256": "C" * 64}
        def mutate(label, document):
            if label == "c-input":
                parent_lock = document["files"].pop(0)
                document["additional_inputs"] = [parent_lock, absent]
        self.build_chain(mutate)
        result = self.read()
        self.assertTrue(result["chain_locked"])
        self.assertNotIn(absent["path"], result["evidence_view"].paths)
        for wrong in ("duplicate", "non-list"):
            def malformed(label, document):
                if label == "c-input":
                    document["additional_inputs"] = ([copy.deepcopy(document["files"][0])]
                                                     if wrong == "duplicate" else {})
            self.build_chain(malformed)
            with self.subTest(wrong=wrong), self.assertRaises(delta.EditorialDeltaError):
                self.read()

    def test_duplicate_input_ref_and_upstream_byte_count_cannot_contradict_exact_outputs(self):
        for mutation in ("same", "wrong-hash", "wrong-path", "wrong-bytes"):
            def mutate(label, document):
                if label == "p-lock":
                    document["input_lock"] = copy.deepcopy(document["files"][0])
                    if mutation == "wrong-hash": document["input_lock"]["sha256"] = "0" * 64
                    if mutation == "wrong-path": document["input_lock"]["path"] = "data/wrong-input.json"
                    if mutation == "wrong-bytes": document["input_lock"]["bytes"] += 1
            self.build_chain(mutate)
            with self.subTest(mutation=mutation):
                if mutation == "same":
                    self.assertTrue(self.read()["chain_locked"])
                else:
                    with self.assertRaises(delta.EditorialDeltaError): self.read()
        def count_conflict(label, document):
            if label == "c-input": document["files"][0]["bytes"] += 1
        self.build_chain(count_conflict)
        with self.assertRaisesRegex(delta.EditorialDeltaError, "byte count mismatch"):
            self.read()

    def test_revision_without_inheritance_rejects_and_joint_locked_p_reports_are_retained(self):
        for mode in ("revision-only", "two-producers"):
            def mutate(label, document):
                if label == "p-lock":
                    ref = next(row for row in document["files"] if row["path"].endswith("producer.md"))
                    alias = self.put("build/inherited/producer.md" if mode == "two-producers" else "build/isolated-p/revision.md",
                                     (self.root / ref["path"]).read_bytes())
                    if mode == "two-producers": document["files"].append(alias)
                    else: ref.update(alias)
            self.build_chain(mutate)
            with self.subTest(mode=mode):
                if mode == "revision-only":
                    with self.assertRaisesRegex(delta.EditorialDeltaError, "one exact producer.md"):
                        self.read()
                else:
                    result = self.read()
                    self.assertEqual(len(result["producer_reports"]), 2)
                    self.assertTrue(result["primary_report_is_representative"])
                    self.assertEqual(result["reports"][0], result["producer_reports"][0])
                    for ref in result["producer_reports"]:
                        self.assertEqual(result["evidence_view"].read_bytes(ref["path"]),
                                         (self.root / ref["path"]).read_bytes())

    def test_explicit_range_scopes_require_exact_locked_field_item_set(self):
        self.SCOPE = ["NOM-000502", "NOM-000503"]
        for bad in (None, "extra-field-item", "different-output-range", "prose-only"):
            def mutate(label, document):
                if label == "p-lock":
                    ids = self.SCOPE + (["NOM-000504"] if bad == "extra-field-item" else [])
                    ref = self.put("build/isolated-p/exact-field-deltas.json", json.dumps({
                        "field_changes": [{"item_id": item, "before": "old", "after": "new"} for item in ids]}).encode())
                    document["files"][-1] = ref
                if label == "a-input":
                    document["scope"] = "NOM-000502 through NOM-000503 exact successor; not installation"
                    if bad == "prose-only": document["scope"] = "the previously mentioned two items"
                if label == "a-lock":
                    document["scope"] = "NOM-000502—NOM-000504" if bad == "different-output-range" else "NOM-000502—NOM-000503 exact complete successor"
                    if bad == "prose-only": document["scope"] = "two items"
            self.build_chain(mutate)
            with self.subTest(bad=bad):
                if bad:
                    with self.assertRaises(delta.EditorialDeltaError): self.read()
                else:
                    self.assertEqual(self.read()["scope"], self.SCOPE)

    def test_astral_joint_reports_split_c_inputs_and_scope_alias_are_exact(self):
        def mutate(label, document):
            if label == "p-input": document["inputs"] = document.pop("files")
            if label == "p-lock":
                document["scope"] = {"naming_item_ids": list(self.SCOPE), "unchanged_dependency_items": ["NOM-OTHER"]}
                report = self.put("build/second-part/producer.md", b"Second full P; different object, same recorded producer.")
                naming = self.put("build/isolated-p/exact-naming-delta.jsonl", b"\n".join(
                    json.dumps({"item_id": item, "before": {}, "after": {"condition": "speaker only"}}).encode() for item in self.SCOPE))
                document["files"] += [report, naming]
            if label == "c-input":
                refs = document.pop("files")
                document["producer_output_lock"], document["producer_outputs"] = refs[0], refs[1:]
                document["effective_inputs"] = [{"path": "build/unopened-research.txt", "sha256": "A" * 64}]
            if label == "a-input":
                document["scope_item_ids"] = document.pop("scope")
                document["inputs"] = document.pop("files")
        self.build_chain(mutate)
        result = self.read()
        self.assertEqual(result["scope"], self.SCOPE)
        self.assertEqual(len(result["producer_reports"]), 2)
        self.assertNotIn("build/unopened-research.txt", [r["path"] for r in result["bindings"]])
        def missing_edge(label, document):
            mutate(label, document)
            if label == "c-input": document["producer_outputs"].pop()
        self.build_chain(missing_edge)
        with self.assertRaisesRegex(delta.EditorialDeltaError, "exact upstream output"): self.read()

    def build_chinese_field_chain(self, change=None, *, rows=None, blank_lines=False):
        """Observed field selectors over real locked TSV bytes, not acceptance mocks."""
        items = self.put("data/nomenclature/items.tsv",
                         b"item_id\tnotes\nNOM-000001\tfirst old note\nNOM-000002\tsecond old note\n")
        names = self.put("data/nomenclature/name-analysis.tsv",
                         b"name_analysis_id\titem_id\tliteral_elements\nNAME-000001\tNOM-000001\told structure\n")
        if rows is None:
            rows = [
                {"table": items["path"], "row_key": {"item_id": "NOM-000001"}, "field": "notes",
                 "before": "first old note", "after": "first exact new note"},
                {"table": items["path"], "row_key": {"item_id": "NOM-000002"}, "field": "notes",
                 "before": "second old note", "after": "second exact new note"},
                {"table": names["path"], "row_key": {"name_analysis_id": "NAME-000001"},
                 "field": "literal_elements", "before": "old structure", "after": "new exact structure"},
            ]
        separator = b"\n\n" if blank_lines else b"\n"
        payload = self.put("build/isolated-p/exact-chinese-field-delta.jsonl",
                           separator.join(json.dumps(row).encode() for row in rows) + b"\n")
        decisions = [{"table": row["table"], "row_key": next(iter(row["row_key"].values())),
                      "field": row["field"], "delta_line_1based": number * (2 if blank_lines else 1) + 1,
                      "disposition": "accepted"} for number, row in enumerate(rows)]
        def mutate(label, document):
            if label == "p-input":
                document["files"] += [items, names]
            if label == "p-lock":
                document["files"][-1] = payload
            if label == "c-lock":
                document["reviewed_delta_sha256"] = payload["sha256"]
                document["supported_exact_fields"] = [
                    {key: row[key] for key in ("table", "row_key", "field")} for row in decisions]
            if label == "a-input":
                document["scope"] = "exact Chinese field carryover, not whole M2 acceptance"
                document["reviewed_delta_sha256"] = payload["sha256"]
            if label == "a-lock":
                document.pop("author_confirmed_exact_bytes")
                document.update(status="completed-and-frozen-actual-final-A", frozen_at_utc="2026-10-18T09:59:55Z",
                                reviewed_delta_sha256=payload["sha256"], field_adjudications=copy.deepcopy(decisions))
            if change:
                change(label, document)
        self.build_chain(mutate)
        return payload

    def test_chinese_field_adjudications_resolve_locked_name_owner_and_preserve_row_scope(self):
        payload = self.build_chinese_field_chain(blank_lines=True)
        before = {path: (self.root / path).read_bytes() for path in
                  ("data/nomenclature/items.tsv", "data/nomenclature/name-analysis.tsv", payload["path"])}
        result = self.read()
        self.assertEqual(result["scope"], ["NOM-000001", "NOM-000002"])
        self.assertEqual([row["item_id"] for row in result["field_scope"]],
                         ["NOM-000001", "NOM-000002", "NOM-000001"])
        self.assertEqual([row["origin"]["line_1_based"] for row in result["field_scope"]], [1, 3, 5])
        self.assertEqual(result["field_scope"][-1]["row_key"], {"name_analysis_id": "NAME-000001"})
        self.assertEqual(result["field_adjudications"], self.documents["a-lock"]["field_adjudications"])
        self.assertEqual(result["recorded_task_ids"], list(self.IDS))
        self.assertFalse(result["formal_acceptance"])
        for path, raw in before.items():
            self.assertEqual(result["evidence_view"].read_bytes(path), raw)
            self.assertEqual((self.root / path).read_bytes(), raw)
        result["field_scope"][0]["row_key"].clear()
        self.assertEqual(self.read()["field_scope"][0]["row_key"], {"item_id": "NOM-000001"})

    def test_chinese_field_scope_is_not_a_fixed_item_or_field_count_and_ignores_decision_order(self):
        row = {"table": "data/nomenclature/name-analysis.tsv", "row_key": {"name_analysis_id": "NAME-000001"},
               "field": "literal_elements", "before": "old structure", "after": "new structure"}
        self.build_chinese_field_chain(rows=[row])
        self.assertEqual(self.read()["scope"], ["NOM-000001"])
        self.assertEqual(len(self.read()["field_scope"]), 1)
        def reverse(label, document):
            if label == "a-lock": document["field_adjudications"].reverse()
        self.build_chinese_field_chain(reverse)
        self.assertEqual(self.read()["scope"], ["NOM-000001", "NOM-000002"])

    def test_chinese_field_profile_rejects_missing_duplicate_conflicting_or_unaccepted_decisions(self):
        cases = ("missing-list", "missing-row", "extra-row", "duplicate-line", "boolean-line", "wrong-line",
                 "wrong-table", "wrong-key", "wrong-field", "missing-disposition", "pending", "counter-conflict")
        for case in cases:
            def change(label, document):
                if case == "counter-conflict" and label == "c-lock":
                    document["supported_exact_fields"][0]["field"] = "unreviewed_field"
                if label != "a-lock": return
                rows = document["field_adjudications"]
                if case == "missing-list": document.pop("field_adjudications")
                elif case == "missing-row": rows.pop()
                elif case == "extra-row": rows.append(copy.deepcopy(rows[0]))
                elif case == "duplicate-line": rows[1]["delta_line_1based"] = 1
                elif case == "boolean-line": rows[0]["delta_line_1based"] = True
                elif case == "wrong-line": rows[0]["delta_line_1based"] = 999
                elif case == "wrong-table": rows[0]["table"] = "data/nomenclature/forms.tsv"
                elif case == "wrong-key": rows[0]["row_key"] = "NOM-000099"
                elif case == "wrong-field": rows[0]["field"] = "unreviewed_field"
                elif case == "missing-disposition": rows[0].pop("disposition")
                elif case == "pending": rows[0]["disposition"] = "pending"
            self.build_chinese_field_chain(change)
            with self.subTest(case=case), self.assertRaises(delta.EditorialDeltaError):
                self.read()

    def test_chinese_field_profile_keeps_explicit_disposition_freeze_and_delta_hash_requirements(self):
        cases = (("a-lock", "disposition", None), ("a-lock", "disposition", "pending"),
                 ("a-lock", "status", "some-other-frozen-A"), ("a-lock", "frozen_at_utc", None),
                 ("a-lock", "reviewed_delta_sha256", None), ("c-lock", "reviewed_delta_sha256", "0" * 64),
                 ("a-input", "reviewed_delta_sha256", "0" * 64), ("a-input", "disposition", "pending"))
        for target, field, value in cases:
            def change(label, document):
                if label == target:
                    if value is None: document.pop(field)
                    else: document[field] = value
            self.build_chinese_field_chain(change)
            with self.subTest(target=target, field=field, value=value), self.assertRaises(delta.EditorialDeltaError):
                self.read()

    def test_chinese_field_name_owner_requires_original_locked_unique_row_not_live_fallback(self):
        for case in ("unlocked-table", "drift", "duplicate-owner", "wrong-before", "scope-conflict"):
            def change(label, document):
                if label == "p-input" and case in ("unlocked-table", "duplicate-owner"):
                    name = "data/nomenclature/name-analysis.tsv"
                    if case == "unlocked-table":
                        document["files"] = [row for row in document["files"] if row["path"] != name]
                    else:
                        ref = next(row for row in document["files"] if row["path"] == name)
                        raw = (self.root / name).read_bytes() + b"NAME-000001\tNOM-000099\told structure\n"
                        ref.update(self.put(name, raw))
                if label == "a-input" and case == "scope-conflict": document["scope_item_ids"] = ["NOM-000099"]
            rows = None
            if case == "wrong-before":
                rows = [{"table": "data/nomenclature/name-analysis.tsv", "row_key": {"name_analysis_id": "NAME-000001"},
                         "field": "literal_elements", "before": "not the locked value", "after": "new structure"}]
            self.build_chinese_field_chain(change, rows=rows)
            if case == "drift":
                path = self.root / "data/nomenclature/name-analysis.tsv"
                path.write_bytes(path.read_bytes().replace(b"NOM-000001", b"NOM-000099"))
            with self.subTest(case=case), self.assertRaises(delta.EditorialDeltaError):
                self.read()

    def test_chinese_field_profile_cannot_bypass_real_role_or_input_edges(self):
        for case in ("same-person", "missing-c-edge", "missing-a-edge", "delta-byte-drift", "duplicate-field"):
            def change(label, document):
                if label == "c-lock" and case == "same-person": document["counter_task_id"] = self.IDS[0]
                if (label, case) in (("c-input", "missing-c-edge"), ("a-input", "missing-a-edge")):
                    document["files"] = [ref for ref in document["files"]
                                         if not ref["path"].endswith("exact-chinese-field-delta.jsonl")]
            rows = None
            if case == "duplicate-field":
                row = {"table": "data/nomenclature/items.tsv", "row_key": {"item_id": "NOM-000001"},
                       "field": "notes", "before": "first old note", "after": "new note"}
                rows = [row, copy.deepcopy(row)]
            payload = self.build_chinese_field_chain(change, rows=rows)
            if case == "delta-byte-drift":
                path = self.root / payload["path"]
                path.write_bytes(path.read_bytes() + b" ")
            with self.subTest(case=case), self.assertRaises(delta.EditorialDeltaError):
                self.read()

    def build_mapped_chain(self, profile="replacement", *, inherit_scope=False, change=None):
        """Small observed v2 shapes, not synthetic claims about real acceptance."""
        def put_json(path, value):
            return self.put(path, json.dumps(value).encode())
        prior_input = put_json("build/prior-p/input-locks.json", {"producer_task_id": self.IDS[0], "files": [
            {"path": "data/unopened-historical-table.tsv", "sha256": "A" * 64}]})
        prior_report = self.put("build/prior-p/producer.md", b"Complete old P: conditions, voices and uncertainties.")
        prior_fields = put_json("build/prior-p/exact-field-deltas.json", {"field_changes": [
            {"item_id": item, "before": "baseline", "after": "old accepted proposal"} for item in self.SCOPE]})
        prior_carrier = self.put("build/prior-p/current-use-deltas.jsonl", b'{"full":"unchanged carrier"}\n')
        prior_files = [prior_input, prior_report, prior_fields, prior_carrier]
        prior_lock = put_json("build/prior-p/output-locks.json", {"producer_task_id": self.IDS[0], "files": prior_files})
        revision = self.put("build/current-v2/revision.md", b"Exact repair; all other meaning and responsibility inherited.")
        if profile == "replacement":
            current_report = self.put("build/current-v2/producer.md", b"Complete corrected P: conditions, voices and uncertainties.")
            current_fields = put_json("build/current-v2/exact-field-deltas.json", {"field_changes": [
                {"item_id": item, "before": "baseline", "after": "corrected proposal"} for item in self.SCOPE]})
            repair = put_json("build/current-v2/exact-repair-deltas.json", {"changes": [{"before": "old accepted proposal", "after": "corrected proposal"}]})
            mapped = [(prior_input, prior_input), (prior_report, current_report),
                      (prior_fields, current_fields), (prior_carrier, prior_carrier)]
            file_map = {"producer_task_id": self.IDS[0], "files": [
                {"logical_file": Path(old["path"]).name, "old_path": old["path"], "old_sha256": old["sha256"],
                 "current_path": new["path"], "current_sha256": new["sha256"]} for old, new in mapped]}
            current_outputs = [current_report, current_fields, repair, revision]
        else:
            addition = put_json("build/current-v2/exact-mirror-delta.json", {
                "item_id": self.SCOPE[0], "document": "data/old-p.json", "pointer": "/condition",
                "before": "old condition", "after": "new condition"})
            file_map = {"predecessor_output_lock": prior_lock, "additional_field_operations": [
                {"path": addition["path"], "operation_count": 1}], "effective_field_operation_count": 3}
            current_outputs = [addition, revision]
        inherited_a_refs = []
        if inherit_scope:
            prior_a_input = put_json("build/prior-a/input-locks.json", {"task_id": self.IDS[2],
                "scope": list(self.SCOPE), "files": [prior_lock, *prior_files]})
            prior_a_report = self.put("build/prior-a/adjudication.md", b"Old A: one local repair required, other conditions inherited.")
            prior_a_files = [prior_a_input, prior_a_report]
            prior_a = {"task_id": self.IDS[2], "context_policy": "full-context", "disposition": "rework-required", "files": prior_a_files}
            if change: change("prior-a", prior_a)
            prior_a_lock = put_json("build/prior-a/output-locks.json", prior_a)
            inherited_a_refs = [prior_a_lock, *prior_a_files]
        if change: change("map", file_map)
        map_ref = put_json("build/current-v2/effective-file-map.json", file_map)
        def mutate(label, document):
            if label == "p-input": document["files"] += [prior_lock, *prior_files]
            if label == "p-lock": document["files"] = [document["files"][0], map_ref, *current_outputs]
            if label in ("c-input", "a-input"): document["files"] += [prior_lock, *prior_files]
            if label == "c-input": document.pop("producer_output_sha256")
            if label == "a-input" and inherit_scope:
                document["scope"] = "One exact v2 repair plus unchanged adjudication inheritance"
                document["files"] += inherited_a_refs
            if change: change(label, document)
        self.build_chain(mutate)
        return prior_files

    def test_replacement_map_selects_full_revised_payload_without_reapplying_repairs(self):
        prior_files = self.build_mapped_chain()
        result = self.read()
        self.assertEqual(result["effective_output_profile"], "replacement-file-map")
        selected = {ref["path"] for ref in result["effective_producer_outputs"]}
        self.assertIn("build/current-v2/exact-field-deltas.json", selected)
        self.assertNotIn("build/prior-p/exact-field-deltas.json", selected)
        self.assertNotIn("build/current-v2/exact-repair-deltas.json", selected)
        self.assertEqual(len(result["producer_reports"]), 3)
        for ref in prior_files:
            self.assertEqual(result["evidence_view"].read_bytes(ref["path"]), (self.root / ref["path"]).read_bytes())
        self.assertIn("data/unopened-historical-table.tsv", [r["path"] for r in result["producer_input_files"]])

    def test_predecessor_plus_addition_preserves_original_and_supplement_once(self):
        prior_files = self.build_mapped_chain("addition")
        result = self.read()
        self.assertEqual(result["effective_output_profile"], "predecessor-plus-additions")
        paths = [ref["path"] for ref in result["effective_producer_outputs"]]
        self.assertEqual(paths, [ref["path"] for ref in prior_files] + ["build/current-v2/exact-mirror-delta.json"])
        self.assertEqual([Path(ref["path"]).name for ref in result["producer_reports"]], ["producer.md", "revision.md"])
        self.assertFalse(result["formal_acceptance"])

    def test_map_rejects_unlocked_conflicting_duplicate_or_unreviewed_members(self):
        for bad in ("map-drift", "wrong-owner", "duplicate-logical", "unlocked-current", "missing-c-old", "wrong-scope"):
            def change(label, document):
                if label == "map":
                    if bad == "map-drift": document["files"][1]["old_sha256"] = "0" * 64
                    if bad == "wrong-owner": document["producer_task_id"] = self.IDS[1]
                    if bad == "duplicate-logical": document["files"].append(copy.deepcopy(document["files"][0]))
                    if bad == "unlocked-current": document["files"][1]["current_path"] = "build/not-locked.txt"
                if label == "c-input" and bad == "missing-c-old":
                    document["files"] = [r for r in document["files"] if r["path"] != "build/prior-p/producer.md"]
                if label == "a-input" and bad == "wrong-scope": document["scope"] = [self.SCOPE[0]]
            self.build_mapped_chain(change=change)
            with self.subTest(bad=bad), self.assertRaises(delta.EditorialDeltaError): self.read()

    def test_addition_rejects_missing_predecessor_edge_duplicate_or_false_count(self):
        for bad in ("missing-predecessor", "duplicate", "count"):
            def change(label, document):
                if label == "map":
                    if bad == "duplicate": document["additional_field_operations"] *= 2
                    if bad == "count": document["additional_field_operations"][0]["operation_count"] = 2
                if label == "c-input" and bad == "missing-predecessor":
                    document["files"] = [r for r in document["files"] if r["path"] != "build/prior-p/output-locks.json"]
            self.build_mapped_chain("addition", change=change)
            with self.subTest(bad=bad), self.assertRaises(delta.EditorialDeltaError): self.read()

    def test_repair_scope_inherits_exact_same_a_scope_but_not_old_rework_disposition(self):
        self.build_mapped_chain(inherit_scope=True)
        result = self.read()
        self.assertEqual(result["scope"], self.SCOPE)
        self.assertEqual(result["reported_disposition"], "accepted")
        self.assertEqual(len(result["inherited_scope_evidence"]), 1)
        self.assertEqual(result["evidence_view"].read_json("build/prior-a/output-locks.json")["disposition"], "rework-required")
        self.assertFalse(result["new_acceptance"])
        for bad in ("wrong-identity", "missing-prior-report", "current-rework"):
            def change(label, document):
                if label == "prior-a" and bad == "wrong-identity": document["task_id"] = self.IDS[1]
                if label == "a-input" and bad == "missing-prior-report":
                    document["files"] = [r for r in document["files"] if r["path"] != "build/prior-a/adjudication.md"]
                if label == "a-lock" and bad == "current-rework": document["disposition"] = "rework-required"
            self.build_mapped_chain(inherit_scope=True, change=change)
            with self.subTest(bad=bad), self.assertRaises(delta.EditorialDeltaError): self.read()


if __name__ == "__main__":
    unittest.main()
