"""Offline synthetic successor contracts, never real literary acceptance."""
import copy
import json
import tempfile
import unittest
from contextlib import ExitStack
from pathlib import Path
from unittest import mock

from scripts import novel_pipeline as p
from scripts import m2_recovery_successor as recovery
from tests.test_m3_successor import chain, control

SIGNED_SUCCESSOR_INPUTS = p._m2_signed_successor_inputs


class SuccessorContractTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="m2-accepted-contract-")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.m2 = chain(10, "M2", "PROJECT")
        self.package = chain(20, "M3", "M3-N2N4-UNCHANGED")
        self.m3 = chain(30, "M3", "PROJECT")
        self.pilot = chain(40, "M4", "PROJECT-M4-PILOT")
        self.style = chain(50, "M4", "PROJECT-M4-STYLE")
        self.incoming = chain(60, "M2", "PROJECT")
        self.official = [*self.m2, *self.package, *self.m3, *self.pilot, *self.style]
        self.proposed = copy.deepcopy(self.official)
        self.closed = {row["receipt_id"] for row in [*self.m2, *self.m3, *self.pilot, *self.style]}
        for row in self.proposed:
            if row["receipt_id"] in self.closed:
                row.update(status="superseded", notes="Exact local Chinese successor; original judgment retained")
        self.proposed.extend(copy.deepcopy(self.incoming))
        self.originals = {path: json.dumps(control(rows, status)).encode() for path, rows, status in (
            (p.M2_NOMENCLATURE_SNAPSHOT_PATH, self.m2, "captured"),
            (p.M3_NAMING_SNAPSHOT_PATH, self.m3, "captured"),
            (p.PILOT_APPROVAL_PATH, self.pilot, "approved"),
            (p.STYLE_FREEZE_PATH, self.style, "frozen"))}

    def prepare(self):
        return p._prepare_m2_accepted_successor_registry(self.official, self.proposed, self.originals)

    def test_exact_four_chain_closure_keeps_package(self):
        self.assertEqual(self.prepare(), self.closed)
        self.assertEqual(self.proposed[3:6], self.package)

    def test_partial_extra_and_reordered_closure_rejected(self):
        for mode in ("partial", "extra", "order"):
            saved = copy.deepcopy(self.proposed)
            with self.subTest(mode=mode):
                if mode == "partial":
                    self.proposed[0] = self.official[0]
                elif mode == "extra":
                    self.proposed[3].update(status="stale", notes="not authorized")
                else:
                    self.proposed[0], self.proposed[1] = self.proposed[1], self.proposed[0]
                with self.assertRaises(p.PipelineError):
                    self.prepare()
            self.proposed = saved

    def test_provenance_and_early_m3_append_rejected(self):
        self.proposed[0]["output_sha256"] = "B" * 64
        with self.assertRaisesRegex(p.PipelineError, "provenance"):
            self.prepare()
        self.proposed[0]["output_sha256"] = self.official[0]["output_sha256"]
        self.proposed[-1]["stage"] = "M3"
        with self.assertRaisesRegex(p.PipelineError, "one new PROJECT"):
            self.prepare()

    def test_arbitrary_stale_predecessor_rejected(self):
        self.originals[p.M3_NAMING_SNAPSHOT_PATH] = json.dumps(control(self.m3, "stale")).encode()
        with self.assertRaisesRegex(p.PipelineError, "accepted M2/M3"):
            self.prepare()

    def test_wrong_control_chain_and_same_identity_rejected(self):
        self.originals[p.M3_NAMING_SNAPSHOT_PATH] = json.dumps(control(self.package, "captured")).encode()
        with self.assertRaisesRegex(p.PipelineError, "exact current chain"):
            self.prepare()
        self.originals[p.M3_NAMING_SNAPSHOT_PATH] = json.dumps(control(self.m3, "captured")).encode()
        self.official[1]["task_id"] = self.official[0]["task_id"]
        with self.assertRaisesRegex(p.PipelineError, "exact current chain"):
            self.prepare()

    def test_name_splice_preserves_current_english_and_new_chinese(self):
        old = dict(name_analysis_id="NAME-001275", literal_elements="旧中文",
                   pinyin_form="", recommended_strategy="", status="proposed", review_receipt_id="old")
        current = {**old, "pinyin_form": "Existing", "recommended_strategy": "pinyin", "status": "approved"}
        candidate = {**old, "literal_elements": "已裁中文", "review_receipt_id": "new-C"}
        result = p._m2_successor_name_splice([current], [old], [candidate])[0]
        self.assertEqual(result, {**current, "literal_elements": "已裁中文", "review_receipt_id": "new-C"})
        for field in p.M2_NAME_ENGLISH_FIELDS:
            with self.subTest(field=field), self.assertRaisesRegex(p.PipelineError, "English NAME"):
                p._m2_successor_name_splice([current], [old], [{**candidate, field: "new English"}])
        with self.assertRaisesRegex(p.PipelineError, "membership"):
            p._m2_successor_name_splice([current], [old], [])

    def test_post_m2_m3_registry_closes_packages_only(self):
        official_path, candidate_path = self.root / "official.tsv", self.root / "candidate.tsv"
        official_path.write_text(p._tsv_rows_text(p.TASK_RECEIPT_HEADER, self.proposed), encoding="utf-8")
        candidate = copy.deepcopy(self.proposed)
        for row in candidate[3:6]:
            row.update(status="superseded", notes="actual naming successor")
        candidate.extend(chain(70, "M3", "M3-N2N4-UNCHANGED"))
        candidate_path.write_text(p._tsv_rows_text(p.TASK_RECEIPT_HEADER, candidate), encoding="utf-8")
        args = dict(registry_path=official_path, snapshot=control(self.m3, "stale"),
                    pilot=control(self.pilot, "stale"), style=control(self.style, "stale"))
        _, incoming, scopes = p._prepare_m3_successor_registry(candidate_path, after_m2_successor=True, **args)
        self.assertEqual(len(incoming), 3)
        self.assertEqual(scopes, {"M3-N2N4-UNCHANGED"})
        with self.assertRaisesRegex(p.PipelineError, "captured predecessor"):
            p._prepare_m3_successor_registry(candidate_path, **args)

    def test_inherited_manifest_preserves_old_global_hashes_and_all_items(self):
        prior = dict(status="captured", chinese_projection_sha256="A" * 64)
        originals = {p.M2_NOMENCLATURE_SNAPSHOT_PATH: json.dumps(prior).encode(),
                     p.TASK_RECEIPTS_PATH: p._tsv_rows_text(p.TASK_RECEIPT_HEADER, self.package).encode()}
        items = [{"item_id": "NOM-000001", "m2_item_subject_sha256": "C" * 64}]
        manifest = dict(schema_version=1, stage="M3", batch_id="M3-N2N4-UNCHANGED",
                        m2_snapshot_sha256=p.sha256_bytes(originals[p.M2_NOMENCLATURE_SNAPSHOT_PATH]),
                        m2_chinese_projection_sha256="A" * 64, item_inputs=items)
        path = self.root / "manifest.json"
        path.write_text(json.dumps(manifest), encoding="utf-8")
        digest = p.canonical_payload_sha256(manifest)
        self.package[0]["input_sha256"] = digest
        originals[p.TASK_RECEIPTS_PATH] = p._tsv_rows_text(p.TASK_RECEIPT_HEADER, self.package).encode()
        producer = dict(producer_task_id=self.package[0]["task_id"],
            stage="M3", batch_id="M3-N2N4-UNCHANGED",
            input_manifest_sha256=digest, input_manifest=dict(
            path="manifest.json", sha256=p.sha256_bytes(path.read_bytes()), canonical_payload_sha256=digest))
        args = dict(producer=producer, producer_receipt=self.package[0], review_receipt=self.package[1],
                    adjudication_receipt=self.package[2], batch_id="M3-N2N4-UNCHANGED", item_inputs=items,
                    receipts={}, snapshot_path=self.root / "current.json", tables={}, research_source_metadata={})
        args["snapshot_path"].write_text("{}", encoding="utf-8")
        with mock.patch.object(p, "ROOT", self.root), mock.patch.object(
                p, "_m2_accepted_successor_evidence", return_value=(originals, {})), mock.patch.object(
                p, "_m3_verify_unchanged_m2_dependencies"):
            self.assertEqual(p._m3_inherited_m2_input_sha256(**args), digest)
            changed = [{**items[0], "m2_item_subject_sha256": "D" * 64}]
            with self.assertRaisesRegex(p.PipelineError, "unchanged complete item"):
                p._m3_inherited_m2_input_sha256(**{**args, "item_inputs": changed})
            self.package[1]["task_id"] = "another-task"
            with self.assertRaisesRegex(p.PipelineError, "exact unchanged old"):
                p._m3_inherited_m2_input_sha256(**args)
            self.package[1]["task_id"] = "/root/fixture_counter-reviewer"
            path.write_text("{}", encoding="utf-8")
            with self.assertRaisesRegex(p.PipelineError, "drifted"):
                p._m3_inherited_m2_input_sha256(**args)

    def test_shared_chinese_dependencies_must_really_be_unchanged(self):
        manifest_path = self.root / "manifest.json"
        old_screen, new_screen = self.root / "old-screen.json", self.root / "new-screen.json"
        group = dict(group_id="GROUP", item_ids=["NOM-000001"],
                     required_claim_ids=["CLAIM"], meaning="unchanged")
        screen = dict(dispositions=[group])
        for path in (old_screen, new_screen):
            path.write_text(json.dumps(screen), encoding="utf-8")
        ref = lambda path: dict(path=path.name, sha256=p.sha256_bytes(path.read_bytes()))
        old_manifest = dict(screening_evidence=ref(old_screen))
        manifest_path.write_text(json.dumps(dict(screening_evidence=ref(new_screen))), encoding="utf-8")
        source = dict.fromkeys(p.RESEARCH_SOURCE_HEADER, "")
        source.update(source_id="SOURCE", title="original source")
        claim = dict.fromkeys(p.NOMENCLATURE_TABLE_SCHEMAS["chinese-origins"], "")
        claim.update(claim_id="CLAIM", item_id="NOM-000001", source_id="SOURCE")
        originals = {manifest_path: json.dumps(old_manifest).encode(),
                     p.RESEARCH_SOURCES_PATH: p._tsv_rows_text(p.RESEARCH_SOURCE_HEADER, [source]).encode(),
                     p.NOMENCLATURE_DIR / "chinese-origins.tsv": p._tsv_rows_text(
                         p.NOMENCLATURE_TABLE_SCHEMAS["chinese-origins"], [claim]).encode()}
        tables = {"chinese-origins": [claim]}
        with mock.patch.object(p, "ROOT", self.root), mock.patch.object(p, "NOMENCLATURE_MANIFEST_PATH", manifest_path):
            p._m3_verify_unchanged_m2_dependencies(originals, {"NOM-000001"}, tables, {"SOURCE": source})
            with self.assertRaisesRegex(p.PipelineError, "changed Chinese source"):
                p._m3_verify_unchanged_m2_dependencies(originals, {"NOM-000001"}, tables, {"SOURCE": {**source, "title": "changed"}})
            group["meaning"] = "changed shared conclusion"
            new_screen.write_text(json.dumps(screen), encoding="utf-8")
            manifest_path.write_text(json.dumps(dict(screening_evidence=ref(new_screen))), encoding="utf-8")
            with self.assertRaisesRegex(p.PipelineError, "screening dependencies"):
                p._m3_verify_unchanged_m2_dependencies(originals, {"NOM-000001"}, tables, {"SOURCE": source})

    def test_shared_other_member_claim_is_checked_but_unused_history_is_not_a_source(self):
        manifest_path, screen_path = self.root / "manifest.json", self.root / "screen.json"
        group = dict(group_id="SHARED", item_ids=["NOM-000001", "NOM-000002"],
                     required_claim_ids=["CLAIM-OTHER"])
        screen_path.write_text(json.dumps(dict(dispositions=[group])), encoding="utf-8")
        manifest = dict(screening_evidence=dict(path=screen_path.name,
                                               sha256=p.sha256_bytes(screen_path.read_bytes())))
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        claim = dict.fromkeys(p.NOMENCLATURE_TABLE_SCHEMAS["chinese-origins"], "")
        claim.update(claim_id="CLAIM-OTHER", item_id="NOM-000002", source_id="SOURCE",
                     claim_text="actual shared claim", status="supported", notes="original limit")
        historical = {**claim, "claim_id": "HISTORY", "item_id": "NOM-000001", "source_id": "NOT-REGISTERED"}
        source = dict.fromkeys(p.RESEARCH_SOURCE_HEADER, "")
        source.update(source_id="SOURCE", title="shared source")
        tables = {"chinese-origins": [claim, historical]}
        originals = {manifest_path: manifest_path.read_bytes(),
                     p.RESEARCH_SOURCES_PATH: p._tsv_rows_text(p.RESEARCH_SOURCE_HEADER, [source]).encode(),
                     p.NOMENCLATURE_DIR / "chinese-origins.tsv": p._tsv_rows_text(
                         p.NOMENCLATURE_TABLE_SCHEMAS["chinese-origins"], tables["chinese-origins"]).encode()}
        with mock.patch.object(p, "ROOT", self.root), mock.patch.object(p, "NOMENCLATURE_MANIFEST_PATH", manifest_path):
            check = lambda values, sources: p._m3_verify_unchanged_m2_dependencies(
                originals, {"NOM-000001"}, values, sources)
            check(tables, {"SOURCE": source})
            # Governance succession alone does not rewrite the claim's sense.
            check({"chinese-origins": [{**claim, "evidence_receipt_id": "actual-new-P"}, historical]}, {"SOURCE": source})
            for field in ("claim_text", "source_id", "status", "notes"):
                with self.subTest(field=field), self.assertRaisesRegex(p.PipelineError, "changed Chinese claim"):
                    check({"chinese-origins": [{**claim, field: "changed"}, historical]},
                          {"SOURCE": source, "changed": {**source, "source_id": "changed"}})
            with self.assertRaisesRegex(p.PipelineError, "changed Chinese claim"):
                check({"chinese-origins": [historical]}, {"SOURCE": source})

    def test_inherited_virtual_claim_sources_are_complete_shared_dependencies(self):
        manifest_path, screen_path = self.root / "manifest.json", self.root / "screen.json"
        group = dict(group_id="SHARED", item_ids=["NOM-000001", "NOM-000002"], required_claim_ids=[],
                     inherited_chain=dict(members=[dict(item_id="NOM-000002", claim_ids=[],
                         source_ids=["EXPLICIT"], external_claims=[dict(source_id="VIRTUAL", claim_text="fixed")])]))
        screen_path.write_text(json.dumps(dict(dispositions=[group])), encoding="utf-8")
        manifest = dict(screening_evidence=dict(path=screen_path.name,
                                               sha256=p.sha256_bytes(screen_path.read_bytes())))
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        sources = {key: {**dict.fromkeys(p.RESEARCH_SOURCE_HEADER, ""), "source_id": key}
                   for key in ("EXPLICIT", "VIRTUAL")}
        originals = {manifest_path: manifest_path.read_bytes(),
                     p.RESEARCH_SOURCES_PATH: p._tsv_rows_text(p.RESEARCH_SOURCE_HEADER, list(sources.values())).encode(),
                     p.NOMENCLATURE_DIR / "chinese-origins.tsv": p._tsv_rows_text(
                         p.NOMENCLATURE_TABLE_SCHEMAS["chinese-origins"], []).encode()}
        with mock.patch.object(p, "ROOT", self.root), mock.patch.object(p, "NOMENCLATURE_MANIFEST_PATH", manifest_path):
            p._m3_verify_unchanged_m2_dependencies(originals, {"NOM-000001"}, {"chinese-origins": []}, sources)
            for key in sources:
                changed = {**sources, key: {**sources[key], "notes": "new qualification"}}
                with self.subTest(source=key), self.assertRaisesRegex(p.PipelineError, "changed Chinese source"):
                    p._m3_verify_unchanged_m2_dependencies(originals, {"NOM-000001"}, {"chinese-origins": []}, changed)


class AcceptedTransactionTests(unittest.TestCase):
    """Exercise real file-set/closure/splice code; literary validators are stubs."""
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="m2-accepted-transaction-")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.stack = ExitStack()
        self.addCleanup(self.stack.close)
        paths = dict(ROOT=self.root, NOMENCLATURE_DIR=self.root / "data/nomenclature",
                     TERMBASE_DIR=self.root / "data/termbase")
        for key, rel in dict(TASK_RECEIPTS_PATH="data/governance/task-receipts.tsv",
                             RESEARCH_SOURCES_PATH="data/research/sources.tsv",
                             NOMENCLATURE_MANIFEST_PATH="data/nomenclature/manifest.json",
                             N0_INVENTORY_COVERAGE_PATH="data/nomenclature/n0-inventory-coverage.tsv",
                             M2_NOMENCLATURE_SNAPSHOT_PATH="data/editorial/m2-chinese-nomenclature-snapshot.json",
                             M3_NAMING_SNAPSHOT_PATH="data/editorial/m3-english-naming-snapshot.json",
                             PILOT_APPROVAL_PATH="data/editorial/pilot-approval.json",
                             STYLE_FREEZE_PATH="data/editorial/style-freeze.json",
                             GATE_PATH="data/editorial/gate.json",
                             TERMBASE_MANIFEST_PATH="data/termbase/corpus-manifest.json").items():
            paths[key] = self.root / rel
        for key, value in paths.items():
            self.stack.enter_context(mock.patch.object(p, key, value))
        for path in p._m2_successor_formal_paths():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("{}\n", encoding="utf-8")
        for name, header in p.NOMENCLATURE_TABLE_SCHEMAS.items():
            (p.NOMENCLATURE_DIR / f"{name}.tsv").write_text(p._tsv_rows_text(header, []), encoding="utf-8")
        self.m2, self.m3 = chain(10, "M2", "PROJECT"), chain(20, "M3", "PROJECT")
        self.pilot, self.style = chain(30, "M4", "PROJECT-M4-PILOT"), chain(40, "M4", "PROJECT-M4-STYLE")
        self.new = chain(50, "M2", "PROJECT")
        self.old_rows = [*self.m2, *self.m3, *self.pilot, *self.style]
        p.TASK_RECEIPTS_PATH.write_text(p._tsv_rows_text(p.TASK_RECEIPT_HEADER, self.old_rows), encoding="utf-8")
        for path, rows, status in ((p.M2_NOMENCLATURE_SNAPSHOT_PATH, self.m2, "captured"),
                                  (p.M3_NAMING_SNAPSHOT_PATH, self.m3, "captured"),
                                  (p.PILOT_APPROVAL_PATH, self.pilot, "approved"),
                                  (p.STYLE_FREEZE_PATH, self.style, "frozen")):
            path.write_text(json.dumps(control(rows, status)), encoding="utf-8")
        decisions = dict.fromkeys(("local_source_structure_policy_accepted", "target_language_confirmed",
            "intended_use_confirmed", "full_text_alignment_completed", "chinese_nomenclature_research_completed",
            "english_naming_system_approved", "pilot_translation_approved", "style_guide_frozen"), True)
        p.GATE_PATH.write_text(json.dumps(dict(editorial_decisions=decisions, artifact_locks={})), encoding="utf-8")
        old_name = dict.fromkeys(p.NOMENCLATURE_TABLE_SCHEMAS["name-analysis"], "")
        old_name.update(name_analysis_id="NAME-001275", literal_elements="old Chinese", status="proposed")
        self.witness = [old_name]
        self.current_name = {**old_name, "pinyin_form": "Existing", "recommended_strategy": "pinyin", "status": "approved"}
        self.name_path = p.NOMENCLATURE_DIR / "name-analysis.tsv"
        self.name_path.write_text(p._tsv_rows_text(p.NOMENCLATURE_TABLE_SCHEMAS["name-analysis"], [self.current_name]), encoding="utf-8")
        self.originals = {path: path.read_bytes() for path in p._m2_successor_formal_paths()}
        prior_path = p.M2_NOMENCLATURE_SNAPSHOT_PATH.parent / "history" / (
            "m2-chinese-nomenclature-snapshot-" + p.sha256_bytes(self.originals[p.M2_NOMENCLATURE_SNAPSHOT_PATH]) + ".json")
        prior_path.parent.mkdir()
        prior_path.write_bytes(self.originals[p.M2_NOMENCLATURE_SNAPSHOT_PATH])
        self.prior = dict(path=prior_path.relative_to(self.root).as_posix(), sha256=p.sha256_bytes(prior_path.read_bytes()))
        self.candidate = self.root / "candidate"
        self.candidate_inputs = {}
        for path in [p.NOMENCLATURE_MANIFEST_PATH, p.N0_INVENTORY_COVERAGE_PATH, p.RESEARCH_SOURCES_PATH,
                     *(p.NOMENCLATURE_DIR / f"{name}.tsv" for name in p.NOMENCLATURE_TABLE_SCHEMAS)]:
            target = self.candidate / path.relative_to(self.root / "data")
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(path.read_bytes())
            self.candidate_inputs[target] = target.read_bytes()
        name = self.candidate / "nomenclature/name-analysis.tsv"
        name.write_text(p._tsv_rows_text(p.NOMENCLATURE_TABLE_SCHEMAS["name-analysis"],
            [{**old_name, "literal_elements": "new Chinese", "review_receipt_id": self.new[1]["receipt_id"]}]), encoding="utf-8")
        self.candidate_inputs[name] = name.read_bytes()
        rows = copy.deepcopy(self.old_rows)
        for row in rows:
            row.update(status="superseded", notes="exact local successor")
        rows.extend(self.new)
        registry = self.candidate / "task-receipts.tsv"
        registry.write_text(p._tsv_rows_text(p.TASK_RECEIPT_HEADER, rows), encoding="utf-8")
        report = dict(valid=True, chinese_research_complete=True, chinese_projection_sha256="B" * 64,
                      errors=[], external_screening=dict(prior_snapshot=self.prior))
        self.report = report
        self.post_fail = False
        def validate(*args, **kwargs):
            if self.post_fail and "nomenclature_dir" not in kwargs and self.name_path.read_bytes() != self.originals[self.name_path]:
                return {**report, "valid": False}
            return report
        mocks = dict(_current_corpus_for_assembly=lambda: (None, None, None, None, None, "C" * 64),
            validate_nomenclature=validate,
            validate_m2_nomenclature_snapshot=lambda *a, **k: dict(complete=True, errors=[]),
            validate_m3_naming_snapshot=lambda *a, **k: dict(complete=True),
            validate_pilot_approval=lambda *a, **k: dict(valid=True, complete=True, status="approved"),
            validate_style_freeze=lambda *a, **k: dict(valid=True, complete=True, status="frozen"),
            validate_editorial_decisions=lambda doc: doc["editorial_decisions"],
            validate_gate_artifact_locks=lambda doc, dec: dict(verified=dict.fromkeys(dec, True)),
            validate_chinese_alignment=lambda *a: dict(valid=True, complete_for_translation=True),
            validate_task_receipts=lambda *a: dict(valid=True, errors=[], by_id={r["receipt_id"]: r for r in rows}),
            _validate_m2_external_v2_source_registry=lambda *a, **k: None,
            m2_nomenclature_snapshot_document=lambda *a: dict(status="captured", prior_snapshot=self.prior,
                chinese_projection_sha256="B" * 64, source_critical_sha256="C" * 64),
            resolve_accepted_receipt_scope=lambda *a, **k: dict(valid=True, adjudication_receipt_id=self.new[2]["receipt_id"]),
            _m2_signed_successor_inputs=lambda *a: (self.originals, self.candidate_inputs),
            _m2_external_name_witness=lambda **k: self.witness)
        for key, value in mocks.items():
            self.stack.enter_context(mock.patch.object(p, key, side_effect=value))
        self.stack.enter_context(mock.patch.object(recovery, "m0_external_route_compatibility", return_value={"valid": True}))

    def run_transaction(self, **kwargs):
        return p._assemble_m2_external_repair(self.candidate, captured_at="2026-10-18T01:00:00Z",
                                             dry_run=kwargs.get("dry_run", False), accepted_successor=True)

    def assert_unchanged(self):
        for path, raw in self.originals.items():
            self.assertEqual(path.read_bytes(), raw, str(path))

    def test_dry_run_zero_writes(self):
        with mock.patch.object(p, "_atomic_replace_file_set") as commit:
            result = self.run_transaction(dry_run=True)
        commit.assert_not_called()
        self.assertFalse(result["formal_acceptance"])
        # Dry-run reports the prospective changed-file count, not logical payload size.
        self.assertEqual(result["formal_write_count"], 10)
        self.assert_unchanged()

    def test_atomic_commit_splices_and_invalidates_without_losing_history(self):
        result = self.run_transaction()
        self.assertTrue(result["formal_acceptance"])
        self.assertEqual(result["formal_write_count"], 10)
        installed = p._read_exact_tsv_rows(self.name_path, p.NOMENCLATURE_TABLE_SCHEMAS["name-analysis"], label="fixture")[0]
        self.assertEqual(installed["literal_elements"], "new Chinese")
        for field in p.M2_NAME_ENGLISH_FIELDS:
            self.assertEqual(installed[field], self.current_name[field])
        for path in (p.M3_NAMING_SNAPSHOT_PATH, p.PILOT_APPROVAL_PATH, p.STYLE_FREEZE_PATH):
            self.assertEqual(json.loads(path.read_bytes())["status"], "stale")
            archive = path.parent / "history" / f"{path.stem}-{p.sha256_bytes(self.originals[path])}.json"
            self.assertEqual(archive.read_bytes(), self.originals[path])
        decisions = json.loads(p.GATE_PATH.read_bytes())["editorial_decisions"]
        self.assertTrue(decisions["full_text_alignment_completed"])
        self.assertTrue(decisions["chinese_nomenclature_research_completed"])
        self.assertFalse(decisions["english_naming_system_approved"])
        self.assertFalse(decisions["pilot_translation_approved"])
        self.assertFalse(decisions["style_guide_frozen"])

    def test_unchanged_payloads_are_not_physically_replaced(self):
        expected = {self.name_path, p.TASK_RECEIPTS_PATH, p.M2_NOMENCLATURE_SNAPSHOT_PATH,
                    p.M3_NAMING_SNAPSHOT_PATH, p.PILOT_APPROVAL_PATH, p.STYLE_FREEZE_PATH,
                    p.GATE_PATH}
        expected.update(path.parent / "history" / f"{path.stem}-{p.sha256_bytes(self.originals[path])}.json"
                        for path in (p.M3_NAMING_SNAPSHOT_PATH, p.PILOT_APPROVAL_PATH, p.STYLE_FREEZE_PATH))
        with mock.patch.object(p, "_atomic_replace_file_set", wraps=p._atomic_replace_file_set) as commit, \
                mock.patch.object(p.os, "replace", wraps=p.os.replace) as replace:
            result = self.run_transaction()
        self.assertEqual(set(commit.call_args.args[0]), expected)
        self.assertEqual(result["formal_write_count"], len(expected))
        destinations = {Path(call.args[1]) for call in replace.call_args_list}
        self.assertTrue(expected <= destinations)
        for path, raw in self.originals.items():
            if path not in expected:
                self.assertNotIn(path, destinations)
                self.assertEqual(path.read_bytes(), raw)

    def test_changed_table_is_physically_replaced(self):
        path = p.NOMENCLATURE_DIR / "items.tsv"
        candidate = self.candidate / "nomenclature/items.tsv"
        row = {**dict.fromkeys(p.NOMENCLATURE_TABLE_SCHEMAS["items"], ""), "item_id": "NOM-000001"}
        changed = p._tsv_rows_text(p.NOMENCLATURE_TABLE_SCHEMAS["items"], [row]).encode("utf-8")
        candidate.write_bytes(changed)
        self.candidate_inputs[candidate] = changed
        with mock.patch.object(p, "_atomic_replace_file_set", wraps=p._atomic_replace_file_set) as commit:
            result = self.run_transaction()
        self.assertEqual(commit.call_args.args[0][path], changed)
        self.assertEqual(path.read_bytes(), changed)
        self.assertEqual(result["formal_write_count"], 11)

    def test_unchanged_input_drift_after_swap_rejects_and_rolls_back_changed_files(self):
        unchanged = p.NOMENCLATURE_DIR / "items.tsv"
        real_commit = p._atomic_replace_file_set
        drift = b"external change during physical commit"
        def commit_with_drift(payloads, *, verify):
            self.assertNotIn(unchanged, payloads)
            def verify_after_drift():
                unchanged.write_bytes(drift)
                verify()
            real_commit(payloads, verify=verify_after_drift)
        with mock.patch.object(p, "_atomic_replace_file_set", side_effect=commit_with_drift):
            with self.assertRaisesRegex(p.PipelineError, "unchanged formal input changed"):
                self.run_transaction()
        self.assertEqual(unchanged.read_bytes(), drift)  # Do not overwrite another writer's change.
        for path, raw in self.originals.items():
            if path != unchanged:
                self.assertEqual(path.read_bytes(), raw)
        for path in (p.M3_NAMING_SNAPSHOT_PATH, p.PILOT_APPROVAL_PATH, p.STYLE_FREEZE_PATH):
            self.assertFalse((path.parent / "history" / f"{path.stem}-{p.sha256_bytes(self.originals[path])}.json").exists())

    def test_post_write_failure_rolls_everything_back(self):
        self.post_fail = True
        with self.assertRaisesRegex(p.PipelineError, "verification failed"):
            self.run_transaction()
        self.assert_unchanged()
        for path in (p.M3_NAMING_SNAPSHOT_PATH, p.PILOT_APPROVAL_PATH, p.STYLE_FREEZE_PATH):
            self.assertFalse((path.parent / "history" / f"{path.stem}-{p.sha256_bytes(self.originals[path])}.json").exists())

    def test_history_collision_rejects_before_writes(self):
        path = p.M3_NAMING_SNAPSHOT_PATH
        archive = path.parent / "history" / f"{path.stem}-{p.sha256_bytes(self.originals[path])}.json"
        archive.write_bytes(b"collision")
        with self.assertRaisesRegex(p.PipelineError, "archive collision"):
            self.run_transaction()
        self.assert_unchanged()

    def test_wrong_prior_rejected(self):
        self.prior["sha256"] = "F" * 64
        with self.assertRaisesRegex(p.PipelineError, "exact archived"):
            self.run_transaction()
        self.assert_unchanged()

    def signed_manifest_fixture(self, *, omit_splice=False, omit_predecessor=False):
        refs = []
        for index, (path, raw) in enumerate(self.originals.items()):
            witness = self.root / "before" / f"{index}.bin"
            witness.parent.mkdir(exist_ok=True)
            witness.write_bytes(raw)
            refs.append(dict(formal_path=path.relative_to(self.root).as_posix(),
                             path=witness.relative_to(self.root).as_posix(), sha256=p.sha256_bytes(raw)))
        doc = dict(status="captured", chinese_projection_sha256="B" * 64, screening_sha256="C" * 64)
        subject = p.governed_subject_sha256(doc)
        files = [dict(path=path.relative_to(self.root).as_posix(), sha256=p.sha256_bytes(raw))
                 for path, raw in self.candidate_inputs.items()]
        declared = dict(predecessor_files=refs[:-1] if omit_predecessor else refs,
                        preserved_name_english_fields=[] if omit_splice else list(p.M2_NAME_ENGLISH_FIELDS))
        manifest = dict(stage="M2", scope_id="PROJECT", subject_sha256=subject,
                        chinese_projection_sha256="B" * 64, screening_sha256="C" * 64,
                        candidate_files=files, accepted_successor=declared)
        manifest_path, lock_path, producer_path = [self.root / name for name in ("input.json", "output.json", "producer.json")]
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        lock_path.write_text(json.dumps(dict(files=files)), encoding="utf-8")
        ref = lambda path: dict(path=path.relative_to(self.root).as_posix(), sha256=p.sha256_bytes(path.read_bytes()))
        producer = dict(task_id=self.new[0]["task_id"], subject_sha256=subject,
                        candidate_root=self.candidate.relative_to(self.root).as_posix(),
                        input_manifest=ref(manifest_path), candidate_output_locks=ref(lock_path))
        producer_path.write_text(json.dumps(producer), encoding="utf-8")
        row = {**self.new[0], "input_sha256": ref(manifest_path)["sha256"],
               "output_path": ref(producer_path)["path"], "output_sha256": ref(producer_path)["sha256"]}
        return row, doc

    def test_signed_exact_prestate_and_candidate_files(self):
        row, doc = self.signed_manifest_fixture()
        originals, candidates = SIGNED_SUCCESSOR_INPUTS(row, doc, self.candidate)
        self.assertEqual(originals, self.originals)
        self.assertEqual(candidates, self.candidate_inputs)
        self.candidate.joinpath("nomenclature/items.tsv").write_bytes(b"drift")
        with self.assertRaisesRegex(p.PipelineError, "drifted"):
            SIGNED_SUCCESSOR_INPUTS(row, doc, self.candidate)

    def test_unsigned_splice_missing_prestate_and_wrong_producer_rejected(self):
        for option in ("omit_splice", "omit_predecessor"):
            with self.subTest(option=option):
                row, doc = self.signed_manifest_fixture(**{option: True})
                with self.assertRaises(p.PipelineError):
                    SIGNED_SUCCESSOR_INPUTS(row, doc, self.candidate)
        row, doc = self.signed_manifest_fixture()
        with self.assertRaisesRegex(p.PipelineError, "literary P/input/root"):
            SIGNED_SUCCESSOR_INPUTS({**row, "task_id": "different"}, doc, self.candidate)

    def test_readonly_candidate_permission_is_not_a_general_english_bypass(self):
        nom = self.candidate / "nomenclature"
        tables = {name: p._read_exact_tsv_rows(nom / f"{name}.tsv", header, label="fixture")
                  for name, header in p.NOMENCLATURE_TABLE_SCHEMAS.items()}
        with mock.patch.object(p, "_m2_external_english_permission", return_value=True):
            p._m2_successor_candidate_english(nom, tables, p.M2_NOMENCLATURE_SNAPSHOT_PATH)
            with self.assertRaisesRegex(p.PipelineError, "actual accepted formal"):
                p._m2_successor_candidate_english(p.NOMENCLATURE_DIR, tables, p.M2_NOMENCLATURE_SNAPSHOT_PATH)
            tables["name-analysis"][0]["pinyin_form"] = "new candidate"
            with self.assertRaisesRegex(p.PipelineError, "English NAME"):
                p._m2_successor_candidate_english(nom, tables, p.M2_NOMENCLATURE_SNAPSHOT_PATH)
        with mock.patch.object(p, "_m2_external_english_permission", return_value=False):
            with self.assertRaisesRegex(p.PipelineError, "actual accepted formal"):
                p._m2_successor_candidate_english(nom, tables, p.M2_NOMENCLATURE_SNAPSHOT_PATH)

    def test_new_english_bytes_rejected(self):
        path = self.candidate / "nomenclature/english-precedents.tsv"
        path.write_text("new English", encoding="utf-8")
        with self.assertRaisesRegex(p.PipelineError, "historical English"):
            self.run_transaction()
        self.assert_unchanged()

    def test_post_m2_recovery_recognizes_only_signed_result(self):
        self.run_transaction()
        with mock.patch.object(p, "_m2_accepted_successor_evidence", return_value=(self.originals, self.candidate_inputs)):
            self.assertEqual(p._m3_post_m2_successor_prestate(), self.originals)
            doc = json.loads(p.M3_NAMING_SNAPSHOT_PATH.read_bytes())
            doc["notes"] = "arbitrary stale state"
            p.M3_NAMING_SNAPSHOT_PATH.write_text(json.dumps(doc), encoding="utf-8")
            with self.assertRaisesRegex(p.PipelineError, "exact post-M2 invalidated"):
                p._m3_post_m2_successor_prestate()

    def test_mid_swap_failure_rolls_back(self):
        real_replace = p.os.replace
        count = 0
        def fail_once(source, destination):
            nonlocal count
            count += 1
            if count == 4:
                raise OSError("synthetic interrupted swap")
            return real_replace(source, destination)
        with mock.patch.object(p.os, "replace", side_effect=fail_once):
            with self.assertRaisesRegex(OSError, "interrupted swap"):
                self.run_transaction()
        self.assert_unchanged()

    def test_prestate_drift_rejected_without_transaction(self):
        doc = dict(status="captured", prior_snapshot=self.prior,
                   chinese_projection_sha256="B" * 64, source_critical_sha256="C" * 64)
        changed = p.NOMENCLATURE_DIR / "items.tsv"
        def drift(*args):
            changed.write_bytes(b"external change during preflight")
            return doc
        with mock.patch.object(p, "m2_nomenclature_snapshot_document", side_effect=drift):
            with self.assertRaisesRegex(p.PipelineError, "changed during preflight"):
                self.run_transaction()
        for path, raw in self.originals.items():
            if path != changed:
                self.assertEqual(path.read_bytes(), raw)


if __name__ == "__main__":
    unittest.main()
