"""Finite two-generation rules fixtures, not new literary acceptance."""
from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from scripts import editorial_delta as delta


class EditorialDocumentPrinciplesTests(unittest.TestCase):
    IDS = ("/root/fixture_rules_p", "/root/fixture_rules_c", "/root/fixture_rules_a")
    KEPT = [number for number in range(1, 19) if number != 4]
    TARGETS = ("AGENTS.md", "docs/editorial/termbase-policy.md",
               "docs/workflow/nomenclature-research.md",
               "docs/editorial/translation-style-guide.md", "docs/editorial/taste-profile.md")

    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="document-principles-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.build()

    def put(self, name, raw):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
        return {"path": name, "sha256": hashlib.sha256(raw).hexdigest().upper(), "bytes": len(raw)}

    def build(self, mutate=None):
        self.documents = {}

        def emit(label, name, document):
            if mutate:
                mutate(label, document)
            self.documents[label] = copy.deepcopy(document)
            return self.put(name, json.dumps(document, ensure_ascii=False).encode("utf-8"))

        # These historical targets deliberately do not exist. Reading rules
        # inheritance must not reopen today's target files or administrative log.
        historical = [{"path": name, "sha256": "A" * 64, "bytes": 111} for name in self.TARGETS]
        historical.append({"path": "docs/workflow/continuation.md", "sha256": "B" * 64})
        operations = [{"path": self.TARGETS[index // 4], "before": f"original {index}",
                       "after": f"principle {index}; complete condition and exception"} for index in range(18)]
        self.original_operations = copy.deepcopy(operations)
        prior_refs, prior_files = [], []
        for generation in ("old", "current"):
            base = f"build/{generation}"
            prefix = generation + "-"
            ops = copy.deepcopy(operations)
            if generation == "current":
                ops[3]["after"] = "principle 3; repaired rationale; complete condition and exception"
            payload = emit(prefix + "delta", base + "/p/rules-exact-deltas.json", {
                "producer_task_id": self.IDS[0], "scope": "Rules only, not instances or installed documents",
                "operations": ops, "successor_scope": "Only operation four repaired; others inherited"})
            p_input = emit(prefix + "p-input", base + "/p/rules-input-locks.json", {
                "producer_task_id": self.IDS[0], "files": copy.deepcopy(historical + prior_refs + prior_files)})
            p_report = self.put(base + "/p/rules-producer.md", (
                f"# {generation} P\r\nComplete rationale, voice and conditions.\r\nNo final instances approved.\r\n"
            ).encode("utf-8"))
            p_files = [p_input, p_report, payload,
                       self.put(base + "/p/rules-successor.patch", b"original exact patch\r\n"),
                       self.put(base + "/p/rules-mechanical-check.json", b'{"valid":true}')]
            if generation == "old":
                p_files.append(self.put(base + "/p/rules-handoff.md", b"Original limited handoff.\r\n"))
            p_lock = emit(prefix + "p-lock", base + "/p/rules-output-locks.json", {
                "producer_task_id": self.IDS[0], "files": p_files})
            p_upstream = [p_lock, *p_files]
            c_input = emit(prefix + "c-input", base + "/c/rules-counter-input-locks.json", {
                "counter_task_id": self.IDS[1], "producer_task_id": self.IDS[0],
                "inputs": copy.deepcopy(p_upstream), "limits": ["Inherited scope is not reread scope"]})
            c_report = self.put(base + "/c/rules-counter-review.md", (
                f"# {generation} C\r\nFull counter-review with exception and bounded recommendation.\r\n"
            ).encode("utf-8"))
            c_files = [c_input, c_report]
            c_document = {"counter_task_id": self.IDS[1], "producer_task_id": self.IDS[0],
                          "outputs": c_files, "reviewed_delta_sha256": payload["sha256"],
                          "reviewed_P_sha256": p_report["sha256"],
                          "reviewed_P_output_lock_sha256": p_lock["sha256"]}
            if generation == "current":
                c_document["inherited_accepted_operation_indices"] = list(self.KEPT)
            c_lock = emit(prefix + "c-lock", base + "/c/rules-counter-output-locks.json", c_document)
            a_input = emit(prefix + "a-input", base + "/a/rules-adjudication-input-locks.json", {
                "adjudicator_task_id": self.IDS[2], "producer_task_id": self.IDS[0],
                "counter_task_id": self.IDS[1],
                "inputs": copy.deepcopy(p_upstream + [c_lock, *c_files] + prior_refs + prior_files),
                "actual_read_scope": "Current complete P/C; inherited judgments retain original scope"})
            a_report = self.put(base + "/a/rules-adjudication.md", (
                f"# {generation} A\r\nFull disposition. Preserve the unaffected operation four wording.\r\n"
                "This does not approve final guide/taste instances or authorize production.\r\n"
            ).encode("utf-8"))
            a_files = [a_input, a_report]
            a_document = {"adjudicator_task_id": self.IDS[2], "producer_task_id": self.IDS[0],
                          "counter_task_id": self.IDS[1], "context_policy": "full-context",
                          "status": "completed-and-frozen-actual-final-A", "frozen_at_utc": "2026-10-18T09:48:51Z",
                          "input_sha256": c_report["sha256"], "reviewed_delta_sha256": payload["sha256"],
                          "files": a_files, "unresolved": [],
                          "boundaries": {"patch_installed": False, "final_guide_taste_instances_approved": False},
                          "author_confirmation": "Full exact chain confirmed, existing scope only."}
            if generation == "old":
                a_document.update(disposition="rework-required", accepted_unchanged_components=list(self.KEPT),
                                  mandatory_revisions=[{"operation_index_1based": 4, "target_path": ops[3]["path"],
                                                        "delta_pointer": "/operations/3/after",
                                                        "required_disposition": "Repair only the stated rationale"}])
            else:
                a_document.update(disposition="accepted", accepted_new_operation_indices=[4],
                                  inherited_accepted_operation_indices=list(self.KEPT),
                                  unaffected_operation4_text_inherited=True, mandatory_revisions=[])
            a_lock = emit(prefix + "a-lock", base + "/a/rules-adjudication-output-locks.json", a_document)
            refs = [p_lock, c_lock, a_lock]
            if generation == "old":
                prior_refs, prior_files = refs, p_files + c_files + a_files
                self.old_refs = copy.deepcopy(refs)
            else:
                self.refs = refs

    def read(self, **kwargs):
        return delta.read_legacy_locked_review_chain(self.root, *self.refs,
                                                     scope_profile="document-rules", **kwargs)

    def test_complete_two_generation_chain_and_prose_preserved_without_installing(self):
        result = self.read()
        self.assertEqual(len(result["bindings"]), 25)
        self.assertEqual(len(result["operations"]), 18)
        self.assertEqual(result["accepted_new_operation_indices"], [4])
        self.assertEqual(result["inherited_accepted_operation_indices"], self.KEPT)
        self.assertEqual(result["inherited"]["reported_disposition"], "rework-required")
        self.assertEqual(result["inherited_operation4"], self.original_operations[3])
        self.assertNotIn("scope", result)  # No invented NOM item scope.
        for key in ("formal_acceptance", "new_acceptance", "publishable", "documents_installed"):
            self.assertIs(result[key], False)
        for name in ("current", "inherited"):
            for role in result[name]["roles"]:
                self.assertEqual(role["report_text"], (self.root / role["report"]["path"]).read_bytes().decode())
                self.assertIn("\r\n", role["report_text"])
                self.assertEqual(role["document"]["producer_task_id"], self.IDS[0])
        self.assertEqual(result["current"]["roles"][2]["inputs"]["actual_read_scope"],
                         self.documents["current-a-input"]["actual_read_scope"])
        self.assertFalse(any((self.root / name).exists() for name in self.TARGETS))

    def test_unknown_profile_and_default_item_profile_do_not_accept_rules(self):
        for profile in ("item", "unknown"):
            with self.subTest(profile=profile), self.assertRaises(delta.EditorialDeltaError):
                delta.read_legacy_locked_review_chain(self.root, *self.refs, scope_profile=profile)

    def test_inheritance_indices_must_cover_exact_old_seventeen(self):
        cases = [("current-a-lock", "accepted_new_operation_indices", [4, 5]),
                 ("current-a-lock", "inherited_accepted_operation_indices", self.KEPT[:-1]),
                 ("current-a-lock", "inherited_accepted_operation_indices", self.KEPT + [1]),
                 ("current-a-lock", "inherited_accepted_operation_indices", [True] + self.KEPT[1:]),
                 ("old-a-lock", "accepted_unchanged_components", self.KEPT[:-1]),
                 ("current-a-lock", "unaffected_operation4_text_inherited", False),
                 ("current-c-lock", "inherited_accepted_operation_indices", self.KEPT[:-1])]
        for label, key, value in cases:
            self.build(lambda name, doc: doc.update({key: value}) if name == label else None)
            with self.subTest(label=label, key=key), self.assertRaises(delta.EditorialDeltaError):
                self.read()

    def test_inherited_operations_and_repair_before_path_cannot_drift(self):
        for index, key in ((0, "after"), (17, "before"), (3, "before"), (3, "path")):
            def mutate(label, document):
                if label == "current-delta":
                    document["operations"][index][key] += " changed"
            self.build(mutate)
            with self.subTest(index=index, key=key), self.assertRaises(delta.EditorialDeltaError):
                self.read()

    def test_final_dispositions_freeze_and_unresolved_scope_cannot_be_forged(self):
        cases = [("old-a-lock", "disposition", "accepted"),
                 ("current-a-lock", "disposition", "rework-required"),
                 ("current-a-lock", "frozen_at_utc", "2026-10-18"),
                 ("current-a-lock", "author_confirmed_exact_bytes", False),
                 ("current-a-lock", "mandatory_revisions", [{"id": "still open"}]),
                 ("current-a-lock", "unresolved", ["still open"]),
                 ("old-a-lock", "mandatory_revisions", [])]
        for label, key, value in cases:
            self.build(lambda name, doc: doc.update({key: value}) if name == label else None)
            with self.subTest(label=label, key=key), self.assertRaises(delta.EditorialDeltaError):
                self.read()

    def test_both_generations_require_complete_exact_role_edges(self):
        for label in ("old-c-input", "old-a-input", "current-c-input", "current-a-input"):
            def mutate(name, document):
                if name == label:
                    document["inputs"] = document["inputs"][1:]
            self.build(mutate)
            with self.subTest(label=label), self.assertRaisesRegex(delta.EditorialDeltaError, "exact upstream"):
                self.read()

    def test_both_generations_check_identities_and_duplicate_hash_claims(self):
        cases = [("old-c-lock", "counter_task_id", self.IDS[0]),
                 ("current-a-input", "counter_task_id", "/root/other_counter"),
                 ("old-p-input", "producer_task_id", "/root/other_producer"),
                 ("current-c-lock", "reviewed_delta_sha256", "0" * 64),
                 ("old-a-lock", "input_sha256", "0" * 64),
                 ("current-c-input", "producer_output_sha256", "0" * 64)]
        for label, key, value in cases:
            self.build(lambda name, doc: doc.update({key: value}) if name == label else None)
            with self.subTest(label=label, key=key), self.assertRaises(delta.EditorialDeltaError):
                self.read()

    def test_original_hash_size_and_path_boundary_are_checked(self):
        for key, value in (("sha256", "0" * 64), ("bytes", 1), ("path", "../outside.json")):
            refs = copy.deepcopy(self.refs)
            refs[0][key] = value
            with self.subTest(key=key), self.assertRaises(delta.EditorialDeltaError):
                delta.read_legacy_locked_review_chain(self.root, *refs, scope_profile="document-rules")

    def test_frozen_evidence_never_reads_original_paths_or_today_documents(self):
        original = self.read()
        bindings = []
        for number, ref in enumerate(original["bindings"]):
            storage = f"build/frozen/{number}.blob"
            self.put(storage, (self.root / ref["path"]).read_bytes())
            bindings.append({**ref, "storage_path": storage})
        view = delta.PinnedEditorialView(self.root, bindings)
        allowed = {self.root / row["storage_path"] for row in bindings}
        read_bytes = Path.read_bytes
        def confined(path):
            if path not in allowed:
                raise AssertionError(f"unexpected original/current read: {path}")
            return read_bytes(path)
        with mock.patch.object(Path, "read_bytes", confined):
            result = self.read(evidence_view=view)
        self.assertEqual(result["operations"], original["operations"])
        self.assertEqual(result["current"], original["current"])
        self.assertEqual(result["inherited"], original["inherited"])
        with self.assertRaisesRegex(delta.EditorialDeltaError, "undeclared"):
            self.read(evidence_view=delta.PinnedEditorialView(self.root, bindings[1:]))
        (self.root / bindings[0]["storage_path"]).write_bytes(b"changed frozen file")
        with self.assertRaises(delta.EditorialDeltaError):
            self.read(evidence_view=view)


if __name__ == "__main__":
    unittest.main()
