"""Native domain revisions over genuinely validated, temporary locked chains.

Only synthetic judgments are registered here. These tests establish transport,
ownership and atomicity, not the literary quality of the fixture's judgments.
"""
from __future__ import annotations

import copy
from pathlib import Path
import unittest
from unittest import mock

from scripts import editorial_delta as delta
from scripts import novel_pipeline as pipeline
from tests import test_editorial_effective_version as version_fixture
from tests import test_editorial_revision_publication as revision_fixture
from tests import test_editorial_use_domains as domain_fixture


class EditorialRevisionDomainTests(unittest.TestCase):
    def setUp(self):
        self.fx = version_fixture.EditorialEffectiveVersionTests(methodName="runTest")
        self.fx.setUp()
        self.addCleanup(self.fx.doCleanups)
        self.root, base = self.fx.root, self.fx.base
        self.item_id = self.fx.item_id
        self.primary_asset = base.attachment_name
        self.additional_asset = "data/nomenclature/isolated/additional-current.jsonl"
        self.empty_shared_asset = "data/nomenclature/isolated/shared-empty.jsonl"
        self.local_asset = "build/domain-legacy/actual-use-successors.jsonl"
        self.primary_key, self.additional_key, self.dependency_key = (letter * 64 for letter in "ACD")
        self.local_key = "LOCAL-DOMAIN-1"
        self.additional = {
            "source_key_sha256": self.additional_key,
            "linked_item_ids": [self.item_id],
            "source_tuple": ["SU-ISOLATED-P1", "源字", "quoted source, not an assertion"],
            "raw_source": {"paragraph_id": "SU-ISOLATED-P1", "zh_critical": "源字"},
            "current_projection": {"reason": "Complete additional-use rationale.",
                                   "voice": "uncertain character", "conditions": ["address only"],
                                   "exceptions": ["not narrator confirmation"]},
            "history": {"original_reason": "Keep the exact inherited explanation."},
        }
        self.additional_other = {**copy.deepcopy(self.additional), "source_key_sha256": "E" * 64,
                                 "linked_item_ids": ["NOM-UNSELECTED"]}
        self.dependency_edge = {"source_key_sha256": self.dependency_key, "item_id": self.item_id,
                                "condition": "Keep the whole dependency condition."}
        self.second_dependency_edge = {"source_key_sha256": self.primary_key, "item_id": "NOM-000002",
                                       "condition": "The second object depends on the first object's use."}
        self.dependency = {
            "association": {"source_key_sha256": self.dependency_key,
                            "source_tuple": ["SU-DEPENDENCY-P1", "完整依赖源文"],
                            "linked_item_ids": [self.item_id],
                            "explicit_dependency_edges": [copy.deepcopy(self.dependency_edge)]},
            "explicit_dependency_edges": [copy.deepcopy(self.dependency_edge)],
            "raw_source": {"paragraph_id": "SU-DEPENDENCY-P1", "zh_critical": "完整依赖源文"},
            "current_projection": {"reason": "Full dependent-use rationale.", "voice": "character",
                                   "conditions": ["only under the stated dependency"],
                                   "exceptions": ["do not transfer ownership"],
                                   "payload": {"canonical_owner_id": self.item_id,
                                               "source_paragraph_id": "SU-DEPENDENCY-P1"}},
        }
        primary_rows = [copy.deepcopy(base.attachment_document),
                        copy.deepcopy(self.fx.second_carrier_document), self.dependency]
        for record, item in zip(primary_rows, (self.item_id, "NOM-000002")):
            record["association"]["linked_item_ids"] = [item]
            record["raw_source"] = {"paragraph_id": item + "-P1", "zh_critical": "完整原文"}
        primary_rows[0]["explicit_dependency_edges"] = [copy.deepcopy(self.second_dependency_edge)]
        base.attachment_document = primary_rows[0]
        self.fx.second_carrier_document = primary_rows[1]
        for name, rows in ((self.primary_asset, primary_rows),
                           (self.additional_asset, [self.additional, self.additional_other]),
                           (self.empty_shared_asset, [])):
            raw = b"".join(delta._encoded(row) + b"\r\n" for row in rows)
            ref = base.write(name, raw)
            lock = {"formal_target_path": name, "sha256": ref["sha256"], "bytes": len(raw)}
            if name == self.primary_asset:
                base.package_document["attachments"][0] = lock
            else:
                base.package_document["attachments"].append(lock)
        for index, record in enumerate(base.package_document["item_records"]):
            record["actual_uses"].update(
                source_key_sha256s=[self.primary_key, self.dependency_key] if index == 0 else ["B" * 64],
                additional_current_source_asset=self.additional_asset,
                additional_source_key_sha256s=[self.additional_key] if index == 0 else [],
                shared_root_component_asset=self.empty_shared_asset,
                shared_root_interface_source_keys=[],
                explicit_dependency_edges=[copy.deepcopy(self.dependency_edge if index == 0
                                                          else self.second_dependency_edge)],
            )
        # Existing supplemental inheritance requires its real source-version
        # input. Keep the old source unchanged and lock a temporary paragraph.
        naming = delta._json((self.root / base.naming["path"]).read_bytes())
        naming["source_critical_sha256"] = base.critical["sha256"]
        base.naming = base.write_json(base.naming["path"], naming)
        for locks in (base.formal, base.manifest["formal_projection_locks"]):
            next(row for row in locks if row["path"] == base.naming["path"]).update(base.naming)
        base.sync_package()
        base.sync_controls()
        base.sync_project()
        self.fx.old_producer = copy.deepcopy(base.package["producer"])
        self.fx.fields[0]["document_sha256"] = self.fx.old_producer["output_sha256"]
        self.local = {
            "local_use_key": self.local_key, "item_id": self.item_id,
            "source_paragraph_id": "SU-ISOLATED-P1", "full_zh_critical": "源字",
            "critical_text_sha256": delta._sha("源字".encode()),
            "span_zero_based_half_open": [0, 2], "consumed_zh": "源字",
            "after_english": "Original local form",
            "voice_and_conditions": "Quoted character only; retain uncertainty and the exception.",
            "source_reason": {"reason": "Full source interpretation.", "exception": "No narrator endorsement."},
            "history": {"original_local_key": self.local_key, "original_form": "Original local form"},
        }
        local_ref = base.write(self.local_asset, delta._encoded(self.local) + b"\r\n")
        paragraph_ref = base.write("build/domain-legacy/paragraphs.jsonl", delta._encoded({
            "paragraph_id": self.local["source_paragraph_id"], "zh_critical": self.local["full_zh_critical"],
            "critical_sha256": self.local["critical_text_sha256"]}) + b"\n")
        reading_ref = base.write_json("build/domain-legacy/source-read-locks.json", {
            "paragraph_manifest": paragraph_ref["path"], "sha256": paragraph_ref["sha256"],
            "records": [{"paragraph_id": self.local["source_paragraph_id"],
                         "critical_sha256": self.local["critical_text_sha256"]}]})
        directive = {"current_asset_local_path": self.local_asset, "item_selector": self.item_id,
                     "local_use_keys": [self.local_key], "inherit_existing_assets_and_raw": True}
        fields = [copy.deepcopy(self.fx.fields[0]), {
            "item_id": self.item_id, "document": self.fx.old_producer["output_path"],
            "document_sha256": self.fx.old_producer["output_sha256"],
            "pointer": "/item_records/0/actual_uses/current_cultural_transfer_successor",
            "before": None, "before_is_absent": True, "after": directive}]
        field_ref = base.write("build/domain-legacy/exact-field-deltas.jsonl",
                               b"".join(delta._encoded(row) + b"\n" for row in fields))

        def configure_legacy(label, document):
            if label == "p-input":
                document["files"].extend([base.naming, paragraph_ref, {
                    "path": self.fx.old_producer["output_path"],
                    "sha256": self.fx.old_producer["output_sha256"]}])
            elif label == "p-lock":
                document["files"] = [ref for ref in document["files"]
                                     if Path(ref["path"]).name != "exact-field-deltas.jsonl"]
                document["files"].extend([field_ref, local_ref, reading_ref])
            elif label == "a-input":
                document["scope"] = [self.item_id]

        self.fx.chain.build_chain(configure_legacy)
        self.fx.initialize()
        self.store = self.root / "build/frozen-domain-revisions"
        delta.freeze_editorial_version(self.root, self.fx.store, self.store)
        self.signer = revision_fixture.EditorialRevisionPublicationTests(methodName="runTest")
        self.signer.fx, self.signer.root, self.signer.store = self.fx, self.root, self.store
        self.signer.item_id, self.signer.sequence = self.item_id, 0
        self.initial = self.signer.load()
        self.originals = {path.relative_to(self.root).as_posix(): path.read_bytes()
                          for path in self.root.rglob("*") if path.is_file()
                          and not path.is_relative_to(self.store)}

    def revision(self, *, operations=None, mutate=None, item_id=None, loaded=None,
                 input_paths=None, scope_id=None):
        loaded = self.signer.load() if loaded is None else loaded
        owner = item_id or self.item_id
        selected = self.signer.item(loaded, owner)
        view = loaded["current_view"]
        primary_keys = [self.primary_key, self.dependency_key] if owner == self.item_id else ["B" * 64]
        consumers = [{"item_id": owner, "current_asset": self.primary_asset,
                      "current_asset_sha256": delta._sha(view.read_bytes(self.primary_asset)),
                      "source_key_sha256s": primary_keys, "operations": []}]
        if owner == self.item_id:
            for kind, asset, key in (("additional", self.additional_asset, self.additional_key),
                                     ("local", self.local_asset, self.local_key),
                                     ("dependency", self.primary_asset, self.dependency_key)):
                consumers.append({"item_id": owner, "use_domain": kind, "current_asset": asset,
                                  "current_asset_sha256": delta._sha(view.read_bytes(asset)), "use_keys": [key],
                                  "operations": copy.deepcopy((operations or {}).get(kind, []))})
        else:
            consumers.append({"item_id": owner, "use_domain": "dependency", "current_asset": self.primary_asset,
                              "current_asset_sha256": delta._sha(view.read_bytes(self.primary_asset)),
                              "use_keys": [self.primary_key],
                              "operations": copy.deepcopy((operations or {}).get("dependency", []))})
        before = copy.deepcopy(selected["item_record"]["conditions"])
        payload = {
            "baseline": {"version_id": loaded["version_id"], "items": {owner: copy.deepcopy(selected["item_record"])}},
            "changes": [{"record_key": owner, "pointer": "/conditions", "before": before,
                         "after": [*before, "Retain each explicitly bound domain and its own source voice."]}],
            "conditions": {"reason": "Complete synthetic domain reasoning.",
                           "voice": "character", "conditions": ["address only", {"uncertainty": "retained"}],
                           "exceptions": ["No domain implies equivalence to another object."]},
            "consumers": consumers,
        }
        if mutate:
            mutate(payload)
        previous = self.signer.item_id
        try:
            self.signer.item_id = owner
            return self.signer.revision(loaded, payload=payload, input_paths=input_paths, scope_id=scope_id)
        finally:
            self.signer.item_id = previous

    def assert_unchanged_originals(self):
        for name, raw in self.originals.items():
            if name != "data/governance/task-receipts.tsv":
                self.assertEqual((self.root / name).read_bytes(), raw, name)

    def assert_rejected(self, revision, pattern):
        before = (self.store / "current.json").read_bytes()
        with self.assertRaisesRegex(delta.EditorialDeltaError, pattern):
            self.signer.advance(revision)
        self.assertEqual((self.store / "current.json").read_bytes(), before)
        self.assert_unchanged_originals()

    def legacy_bytes(self, chains):
        legacy = [entry["chain"] for entry in chains if entry["kind"] == "legacy"]
        self.assertEqual(len(legacy), 1)
        chain = legacy[0]
        frozen = chain["evidence_view"]
        return {"task_ids": chain["recorded_task_ids"], "reports": chain["reports"],
                "local": frozen.read_bytes(self.local_asset),
                "outputs": {ref["path"]: frozen.read_bytes(ref["path"]) for ref in chain["producer_outputs"]},
                "report_bytes": {ref["path"]: frozen.read_bytes(ref["path"]) for ref in chain["reports"]}}

    def test_all_domains_change_and_inherit_complete_records_with_exact_current_locks(self):
        original_legacy = self.legacy_bytes(delta.read_current_successor_chains(self.initial))
        additional_op = {"use_key": self.additional_key, "pointer": "/current_projection/reason",
                         "before": self.additional["current_projection"]["reason"],
                         "after": "Revised complete reason; all original scope limits remain."}
        local_op = {"use_key": self.local_key, "pointer": "/after_english",
                    "before": self.local["after_english"], "after": "Revised local form"}
        revision = self.revision(operations={"additional": [additional_op], "local": [local_op]})
        locked_inputs = {ref["path"]: ref["sha256"] for ref in revision["input"]["files"]}
        selected = self.signer.item(self.initial)
        for ref in selected["bindings"]:
            self.assertEqual(locked_inputs[ref["path"]], delta._sha(self.initial["current_view"].read_bytes(ref["path"])))
        self.signer.advance(revision)
        loaded = self.signer.load()
        view = loaded["current_view"]
        expected_additional = copy.deepcopy(self.additional)
        expected_additional["current_projection"]["reason"] = additional_op["after"]
        self.assertEqual(view.read_jsonl(self.additional_asset), [expected_additional, self.additional_other])
        expected_local = {**copy.deepcopy(self.local), "after_english": local_op["after"]}
        self.assertEqual(pipeline.select_current_local_uses(view, self.local_asset, self.item_id, [self.local_key]),
                         [expected_local])
        self.assertNotEqual(view.read_bytes(self.local_asset), original_legacy["local"])
        self.assertEqual(view.read_bytes(self.primary_asset), self.initial["current_view"].read_bytes(self.primary_asset))
        self.assertEqual(view.read_bytes(self.additional_asset).splitlines(keepends=True)[1],
                         self.initial["current_view"].read_bytes(self.additional_asset).splitlines(keepends=True)[1])
        self.assertEqual(pipeline.select_current_actual_use(view, self.primary_asset, self.dependency_key), self.dependency)
        self.assertEqual(self.signer.item(loaded, "NOM-000002")["item_record"],
                         self.signer.item(self.initial, "NOM-000002")["item_record"])
        for binding in loaded["inputs"]["effective_items"]["items"]:
            for ref in binding["bindings"]:
                self.assertEqual(ref["sha256"], delta._sha(view.read_bytes(ref["path"])))
        chains = delta.read_current_successor_chains(loaded)
        self.assertEqual(self.legacy_bytes(chains), original_legacy)
        self.assertEqual(original_legacy["local"], delta._encoded(self.local) + b"\r\n")
        native = [entry["chain"] for entry in chains if entry["kind"] == "editorial-revision-v1"]
        self.assertEqual(len(native), 1)
        self.assertEqual(len(set(native[0]["recorded_task_ids"])), 3)
        self.assertEqual(native[0]["document"], revision["document"])
        for name, raw in revision["report_bytes"].items():
            self.assertEqual(native[0]["evidence_view"].read_bytes(name), raw)
        self.assertFalse(loaded["inputs"]["formal_acceptance"])
        self.assert_unchanged_originals()

    def test_second_revision_uses_local_current_before_and_inherits_other_domains(self):
        original_legacy = self.legacy_bytes(delta.read_current_successor_chains(self.initial))
        first = self.revision(operations={"local": [{"use_key": self.local_key, "pointer": "/after_english",
            "before": self.local["after_english"], "after": "First successor form"}]})
        self.signer.advance(first)
        middle = self.signer.load()
        current = middle["current_view"].read_jsonl(self.local_asset)[0]
        second = self.revision(loaded=middle, operations={"local": [{
            "use_key": self.local_key, "pointer": "/after_english",
            "before": current["after_english"], "after": "Second successor form"}]})
        self.signer.advance(second)
        final = self.signer.load()
        self.assertEqual(final["current_view"].read_jsonl(self.local_asset),
                         [{**self.local, "after_english": "Second successor form"}])
        self.assertNotEqual(final["current_view"].read_bytes(self.local_asset), original_legacy["local"])
        chains = delta.read_current_successor_chains(final)
        self.assertEqual(self.legacy_bytes(chains), original_legacy)
        native = [entry["chain"] for entry in chains if entry["kind"] == "editorial-revision-v1"]
        self.assertEqual(len(native), 2)
        for chain, revision in zip(native, (first, second)):
            self.assertEqual(chain["document"], revision["document"])
            self.assertEqual(len(set(chain["recorded_task_ids"])), 3)
            for name, raw in revision["report_bytes"].items():
                self.assertEqual(chain["evidence_view"].read_bytes(name), raw)
        for asset in (self.additional_asset, self.primary_asset):
            self.assertEqual(final["current_view"].read_bytes(asset), self.initial["current_view"].read_bytes(asset))
        stale = self.revision(loaded=final, operations={"local": [{
            "use_key": self.local_key, "pointer": "/after_english",
            "before": self.local["after_english"], "after": "Must not apply"}]})
        self.assert_rejected(stale, "before mismatch")

    def test_empty_additional_and_shared_declarations_need_no_fictitious_consumer(self):
        revision = self.revision(item_id="NOM-000002")
        self.assertEqual(len(revision["document"]["payload"]["consumers"]), 2)
        self.assertEqual([row.get("use_domain") for row in revision["document"]["payload"]["consumers"]],
                         [None, "dependency"])
        self.signer.advance(revision)
        loaded = self.signer.load()
        for asset in (self.primary_asset, self.additional_asset, self.empty_shared_asset, self.local_asset):
            self.assertEqual(loaded["current_view"].read_bytes(asset), self.initial["current_view"].read_bytes(asset))
        self.assert_unchanged_originals()

    def test_missing_domain_declaration_fields_or_whole_domain_reject_without_commit(self):
        def omit_domain(payload):
            payload["consumers"] = [row for row in payload["consumers"] if row.get("use_domain") != "dependency"]

        for label, mutate in (("whole-domain", omit_domain),
                              ("kind", lambda p: p["consumers"][1].pop("use_domain")),
                              ("keys", lambda p: p["consumers"][1].pop("use_keys"))):
            with self.subTest(label=label):
                self.assert_rejected(self.revision(mutate=mutate), "consumer|domain")

    def test_wrong_hash_or_explicit_association_change_reject_without_commit(self):
        self.assert_rejected(self.revision(mutate=lambda p: p["consumers"][1].update(current_asset_sha256="0" * 64)),
                             "hash|SHA|input|lock")
        operation = {"use_key": self.additional_key, "pointer": "/linked_item_ids",
                     "before": [self.item_id], "after": ["NOM-000002"]}
        self.assert_rejected(self.revision(operations={"additional": [operation]}),
                             "identity|ownership|source|association|protected")

    def test_parent_replacement_cannot_bypass_source_or_ownership_protection(self):
        association = copy.deepcopy(self.dependency["association"])
        wrong_owner = {**association, "linked_item_ids": ["NOM-000002"]}
        wrong_source = {**association, "source_tuple": ["SU-DIFFERENT", "不是原段"]}
        for label, after in (("owner", wrong_owner), ("source", wrong_source)):
            with self.subTest(label=label):
                operation = {"use_key": self.dependency_key, "pointer": "/association",
                             "before": association, "after": after}
                self.assert_rejected(self.revision(operations={"dependency": [operation]}),
                                     "identity|ownership|source|association|protected")
        raw_source = self.additional["raw_source"]
        self.assert_rejected(self.revision(operations={"additional": [{
            "use_key": self.additional_key, "pointer": "/raw_source", "before": raw_source,
            "after": {**raw_source, "zh_critical": "伪造原文"}}]}), "source|provenance|protected")
        for field in ("canonical_owner_id", "source_paragraph_id"):
            with self.subTest(parent_projection_field=field):
                projection = copy.deepcopy(self.dependency["current_projection"])
                projection["payload"][field] = "different identity hidden under a parent replacement"
                self.assert_rejected(self.revision(operations={"dependency": [{
                    "use_key": self.dependency_key, "pointer": "/current_projection",
                    "before": self.dependency["current_projection"], "after": projection}]}),
                    "identity|ownership|source|provenance|protected")

    def test_dependent_use_change_requires_owner_and_dependent_but_no_fictitious_item_edit(self):
        before = self.initial["current_view"].read_jsonl(self.primary_asset)[0]
        operation = {"use_key": self.primary_key, "pointer": "/current_projection/reason",
                     "before": before["current_projection"]["reason"],
                     "after": "Complete shared interpretation, preserving both original objects."}
        missing_owner = self.revision(item_id="NOM-000002", operations={"dependency": [operation]},
                                      mutate=lambda payload: payload.update(changes=[]))
        self.assert_rejected(missing_owner, "omits affected current consumers")
        def include_owner(payload):
            owner = self.signer.item(self.initial)
            payload["baseline"]["items"][self.item_id] = copy.deepcopy(owner["item_record"])
            for domain in pipeline.select_current_item_use_domains(self.initial["current_view"], owner):
                asset = domain["current_asset"]
                payload["consumers"].append({"item_id": self.item_id, "use_domain": domain["kind"],
                    "current_asset": asset, "current_asset_sha256": delta._sha(self.initial["current_view"].read_bytes(asset)),
                    "use_keys": domain["keys"], "operations": []})
            payload["changes"] = []

        # Include every affected object's exact binding, including the owner's
        # local asset. Sign through the same helper, never invent receipts.
        paths = {"data/editorial/effective-items.json"}
        for item in self.initial["inputs"]["effective_items"]["items"]:
            paths.update(ref["path"] for ref in item["bindings"])
        revision = self.revision(item_id="NOM-000002", operations={"dependency": [operation]}, mutate=include_owner,
                                  input_paths=paths, scope_id="PROJECT")
        self.signer.advance(revision)
        final = self.signer.load()
        for item_id in (self.item_id, "NOM-000002"):
            self.assertEqual(self.signer.item(final, item_id)["item_record"],
                             self.signer.item(self.initial, item_id)["item_record"])
        expected = copy.deepcopy(before)
        expected["current_projection"]["reason"] = operation["after"]
        self.assertEqual(final["current_view"].read_jsonl(self.primary_asset)[0], expected)
        self.assertEqual(final["current_view"].read_bytes(self.primary_asset).splitlines(keepends=True)[1:],
                         self.initial["current_view"].read_bytes(self.primary_asset).splitlines(keepends=True)[1:])
        successor = delta.read_current_successor_chains(final)[-1]["successor"]
        self.assertEqual(successor["scope"], [self.item_id, "NOM-000002"])
        self.assertEqual(successor["item_changes"], [])
        self.assert_unchanged_originals()


class EditorialSharedRootRevisionTests(unittest.TestCase):
    def setUp(self):
        shape = domain_fixture.CurrentItemUseDomainTests(methodName="runTest")
        shape.setUp()
        self.addCleanup(shape.doCleanups)
        self.shared = copy.deepcopy(shape.shared_row)
        self.shared["related_items"] = ["NOM-000001", "NOM-000002"]
        self.aggregate = {**copy.deepcopy(shape.aggregate),
                          "interface_related_item_ids": list(self.shared["related_items"]),
                          "full_locked_handoff_record": copy.deepcopy(self.shared)}
        self.shared_asset = "data/nomenclature/isolated/shared-root-current.jsonl"
        self.aggregate_asset = "data/nomenclature/isolated/shared-aggregate-current.jsonl"
        self.key = self.aggregate["source_key_sha256"]
        original_setup = version_fixture.EditorialEffectiveVersionTests.setUp

        def with_shared_assets(version):
            # This hook only configures the existing temporary fixture before
            # its real package/PROJECT/control re-signing. No verifier is mocked.
            original_setup(version)
            for name, row in ((self.shared_asset, self.shared), (self.aggregate_asset, self.aggregate)):
                raw = delta._encoded(row) + b"\r\n"
                ref = version.base.write(name, raw)
                version.base.package_document["attachments"].append({
                    "formal_target_path": name, "sha256": ref["sha256"], "bytes": len(raw)})
            for record in version.base.package_document["item_records"]:
                record["actual_uses"].update(
                    additional_current_source_asset=self.aggregate_asset, additional_source_key_sha256s=[],
                    shared_root_component_asset=self.shared_asset, shared_root_interface_source_keys=[self.key])

        self.signer = revision_fixture.EditorialRevisionPublicationTests(methodName="runTest")
        with mock.patch.object(version_fixture.EditorialEffectiveVersionTests, "setUp", with_shared_assets):
            self.signer.setUp()
        self.addCleanup(self.signer.doCleanups)
        self.root, self.store = self.signer.root, self.signer.store
        self.initial = self.signer.initial

    def revision(self, loaded, owners, after_text):
        view = loaded["current_view"]
        items, consumers, paths = {}, [], {"data/editorial/effective-items.json"}
        for owner in owners:
            item = self.signer.item(loaded, owner)
            items[owner] = copy.deepcopy(item["item_record"])
            paths.update(ref["path"] for ref in item["bindings"])
            for domain in pipeline.select_current_item_use_domains(view, item):
                asset = domain["current_asset"]
                operations = []
                if owner == owners[0] and domain["kind"] == "shared-root":
                    operations = [{"use_key": self.key, "pointer": "/after_effective_record/text",
                                   "before": domain["records"][0]["after_effective_record"]["text"],
                                   "after": after_text}]
                consumers.append({"item_id": owner, "use_domain": domain["kind"], "current_asset": asset,
                                  "current_asset_sha256": delta._sha(view.read_bytes(asset)),
                                  "use_keys": domain["keys"], "operations": operations})
        payload = {"baseline": {"version_id": loaded["version_id"], "items": items}, "changes": [],
                   "conditions": {"reason": "Full shared-interface rationale, not same-object equivalence.",
                                  "voice": "speaker", "conditions": self.shared["after_effective_record"]["conditions"],
                                  "exceptions": ["Keep both related objects and every original source boundary."]},
                   "consumers": consumers}
        return self.signer.revision(loaded, payload=payload, input_paths=paths, scope_id="PROJECT")

    def test_two_shared_generations_update_exact_mirror_and_keep_locked_handoff_and_both_responsibilities(self):
        owners = self.shared["related_items"]
        missing = self.revision(self.initial, owners[:1], "must not publish without related object")
        self.signer.assert_rejected_without_pointer_change(missing, pattern="omits affected current consumers")
        first = self.revision(self.initial, owners, "First reviewed shared successor")
        self.signer.advance(first)
        middle = self.signer.load()
        second = self.revision(middle, owners, "Second reviewed shared successor")
        shared_op = next(row for row in second["document"]["payload"]["consumers"] if row["operations"])["operations"][0]
        self.assertEqual(shared_op["before"], "First reviewed shared successor")
        self.signer.advance(second)
        final = self.signer.load()
        expected = {**copy.deepcopy(self.shared["after_effective_record"]), "text": shared_op["after"]}
        self.assertEqual(final["current_view"].read_jsonl(self.shared_asset),
                         [{**self.shared, "after_effective_record": expected}])
        aggregate = final["current_view"].read_jsonl(self.aggregate_asset)[0]
        self.assertEqual(aggregate, {**self.aggregate, "current_projection": expected})
        self.assertEqual(aggregate["full_locked_handoff_record"], self.shared)
        for owner in owners:
            item = self.signer.item(final, owner)
            self.assertEqual(item["item_record"], self.signer.item(self.initial, owner)["item_record"])
            domains = pipeline.select_current_item_use_domains(final["current_view"], item)
            shared = next(row for row in domains if row["kind"] == "shared-root")
            self.assertEqual(shared["records"][0]["after_effective_record"], expected)
            self.assertEqual(shared["mirrors"][0]["record"]["current_projection"], expected)
        chains = [entry for entry in delta.read_current_successor_chains(final)
                  if entry["kind"] == "editorial-revision-v1"]
        self.assertEqual(len(chains), 2)
        for entry, revision in zip(chains, (first, second)):
            self.assertEqual(entry["successor"]["scope"], owners)
            self.assertEqual(entry["successor"]["item_changes"], [])
            self.assertEqual(entry["chain"]["document"], revision["document"])
            self.assertEqual(len(set(entry["chain"]["recorded_task_ids"])), 3)
            for name, raw in revision["report_bytes"].items():
                self.assertEqual(entry["chain"]["evidence_view"].read_bytes(name), raw)
        self.signer.assert_sources_unchanged()


if __name__ == "__main__":
    unittest.main()
