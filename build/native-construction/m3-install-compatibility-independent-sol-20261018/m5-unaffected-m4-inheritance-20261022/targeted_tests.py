"""Private offline fixtures only. No production writes, corpus build or QA."""
from __future__ import annotations

import ast
import copy
import importlib.util
import io
import json
from pathlib import Path
import sys
import tempfile
import types
import unittest
from unittest import mock

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = next(parent for parent in HERE.parents if (parent / "project.json").is_file())
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))
from build_candidate import candidate_source

before, source = candidate_source()
p = types.ModuleType("scripts.private_m4_inheritance_candidate")
p.__file__ = str(ROOT / "scripts/novel_pipeline.py")
p.__package__ = "scripts"
sys.modules[p.__name__] = p
exec(compile(source, p.__file__, "exec"), p.__dict__)
SCOPES = frozenset({"PROJECT-M4-PILOT", "PROJECT-M4-STYLE"})


class Fixture:
    """Synthetic IDs and payloads are test data, never production acceptance."""
    def __init__(self, root):
        root = root.resolve()
        self.root = root
        self.candidate = root / "build/candidate"
        self.paths = {"ROOT": root, "NOMENCLATURE_DIR": root / "data/nomenclature",
                      "TERMBASE_DIR": root / "data/termbase"}
        for name, rel in {
            "TASK_RECEIPTS_PATH": "data/governance/task-receipts.tsv",
            "PILOT_APPROVAL_PATH": "data/editorial/pilot-approval.json",
            "STYLE_FREEZE_PATH": "data/editorial/style-freeze.json",
            "GATE_PATH": "data/editorial/gates.json",
            "M3_NAMING_SNAPSHOT_PATH": "data/nomenclature/m3.json",
            "NOMENCLATURE_MANIFEST_PATH": "data/nomenclature/manifest.json",
            "N0_INVENTORY_COVERAGE_PATH": "data/nomenclature/n0-inventory-coverage.tsv",
            "RESEARCH_SOURCES_PATH": "data/research/sources.tsv",
            "TERMBASE_MANIFEST_PATH": "data/termbase/corpus-manifest.json",
        }.items():
            self.paths[name] = root / rel
        self.registry = root / "build/registry.tsv"
        self.changed = [f"NOM-{i:06d}" for i in (1, 2, 3)]
        self.keys = [p.sha256_bytes(f"use{i}".encode()) for i in range(6)]
        self.critical = p.sha256_bytes(b"unchanged fixture critical")
        self.corpus = types.SimpleNamespace(paragraphs=[
            types.SimpleNamespace(paragraph_id=f"SU-000001-P{i + 1:04d}", critical_sha256=p.sha256_bytes(f"para{i}".encode()))
            for i in range(6)])
        self.rows = []
        self.old_chain = self.chain(10, "M3", "M3-N2N4-FIXTURE", {})
        self.project = self.chain(20, "M3", "PROJECT", {})
        self.pilot_chain = self.chain(30, "M4", "PROJECT-M4-PILOT", {})
        self.style_chain = self.chain(40, "M4", "PROJECT-M4-STYLE", {})
        self.rows = self.old_chain + self.project + self.pilot_chain + self.style_chain
        self.proof_path = "data/fixture/m4-applicability.md"
        self.write(self.proof_path, b"Synthetic bounded literary disposition fixture; not a real acceptance.\n")
        for name in ("docs/editorial/translation-style-guide.md", "docs/editorial/taste-profile.md"):
            self.write(name, b"unchanged fixture\n")
        self.make_tables()
        self.old_add = "data/fixture/old/additional-current-use-projections.jsonl"
        self.new_add = "data/fixture/new/additional-current-use-projections.jsonl"
        self.old_mirror = "data/fixture/old/exact-P-scope-handoffs.jsonl"
        self.new_mirror = "data/fixture/new/exact-P-scope-handoffs.jsonl"
        self.write(self.old_add, b"")
        self.use_rows = []
        for i, key in enumerate(self.keys):
            item = self.changed[i // 2]
            self.use_rows.append({"source_key_sha256": key, "linked_item_ids": [item],
                "current_projection": {"item_id": item, "source_anchor": self.corpus.paragraphs[i].paragraph_id,
                    "source_critical_sha256": self.corpus.paragraphs[i].critical_sha256}})
        self.old_records = [{"item_id": f"NOM-{i:06d}", "choice": "old", "actual_uses": {
            "source_key_sha256s": [], "current_use_asset": "primary-unchanged", "explicit_dependency_edges": [],
            "additional_source_key_sha256s": [], "additional_current_source_asset": self.old_add,
            "exact_scope_handoff_asset": self.old_mirror}}
            for i in range(1, 5)]
        self.new_records = copy.deepcopy(self.old_records)
        for i, record in enumerate(self.new_records[:3]):
            record["choice"] = "new"
            record["actual_uses"].update(additional_source_key_sha256s=self.keys[i * 2:i * 2 + 2],
                                         additional_current_source_asset=self.new_add, exact_scope_handoff_asset=self.new_mirror)
        self.old_mirrors = [{"item_id": r["item_id"], "payload": "old"} for r in self.old_records]
        self.new_mirrors = copy.deepcopy(self.old_mirrors)
        for row in self.new_mirrors[:3]:
            row["payload"] = "new"
        self.jsonl(self.old_mirror, self.old_mirrors)
        self.jsonl(self.new_mirror, self.new_mirrors)
        self.jsonl(self.new_add, self.use_rows)
        self.old_doc = {"subject_sha256": "A" * 64, "item_records": self.old_records,
                        "attachments": [self.ref(self.old_add), self.ref(self.old_mirror)]}
        self.update_chain(self.old_chain, self.old_doc)
        pilot = {**self.control(self.pilot_chain, "approved"), "source_critical_sha256": self.critical,
                 "nomenclature_manifest_sha256": self.hash(self.paths["NOMENCLATURE_MANIFEST_PATH"]),
                 "style_guide_sha256": self.hash(root / "docs/editorial/translation-style-guide.md"),
                 "samples": [{"source_paragraph_ids": ["SU-000002-P0001"]}]}
        self.write(self.paths["PILOT_APPROVAL_PATH"], pilot)
        style = {**self.control(self.style_chain, "frozen"),
                 "pilot_approval_sha256": self.hash(self.paths["PILOT_APPROVAL_PATH"]),
                 "nomenclature_manifest_sha256": pilot["nomenclature_manifest_sha256"],
                 "termbase_manifest_sha256": self.hash(self.paths["TERMBASE_MANIFEST_PATH"]),
                 "style_guide_sha256": pilot["style_guide_sha256"],
                 "taste_profile_sha256": self.hash(root / "docs/editorial/taste-profile.md")}
        self.write(self.paths["STYLE_FREEZE_PATH"], style)
        self.update_chain(self.pilot_chain, {"subject_sha256": p.governed_subject_sha256(pilot)})
        self.update_chain(self.style_chain, {"subject_sha256": p.governed_subject_sha256(style)})
        self.write(self.paths["M3_NAMING_SNAPSHOT_PATH"], self.control(self.project, "captured"))
        self.write(self.paths["GATE_PATH"], {"editorial_decisions": {
            "english_naming_system_approved": True, "pilot_translation_approved": True,
            "style_guide_frozen": True, "full_text_alignment_completed": True}})
        self.annotation = {**self.ref(self.proof_path), "kind": "unaffected M4 inheritance",
             "changed_item_ids": self.changed, "changed_use_source_keys": self.keys,
             "pilot": self.ref(self.paths["PILOT_APPROVAL_PATH"]), "style": self.ref(self.paths["STYLE_FREEZE_PATH"]),
             "asset_deltas": [{"before": self.ref(a), "after": self.ref(b)} for a, b in
                              [(self.old_add, self.new_add), (self.old_mirror, self.new_mirror)]]}
        self.incoming = self.chain(50, "M3", "M3-N2N4-FIXTURE", {})
        self.new_doc = {"subject_sha256": "B" * 64, "item_records": self.new_records,
            "attachments": [self.ref(self.new_add), self.ref(self.new_mirror), self.annotation]}
        self.refresh()

    def write(self, path, value):
        path = self.root / path if isinstance(path, str) else path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(value if isinstance(value, bytes) else (json.dumps(value, ensure_ascii=False) + "\n").encode())

    def hash(self, path):
        return p.sha256_bytes((self.root / path if isinstance(path, str) else path).read_bytes())

    def ref(self, path):
        path = self.root / path if isinstance(path, str) else path
        return {"path": path.relative_to(self.root).as_posix(), "sha256": self.hash(path)}

    def jsonl(self, path, rows):
        self.write(path, ''.join(json.dumps(row) + "\n" for row in rows).encode())

    def chain(self, serial, stage, scope, doc):
        rows = []
        for offset, role in enumerate(("producer", "counter-reviewer", "adjudicator")):
            row = dict.fromkeys(p.TASK_RECEIPT_HEADER, "")
            row.update(receipt_id=f"RCP-20261020-{serial + offset:04d}", task_id=f"/root/fixture_{role.replace('-', '_')}",
                role=role, stage=stage, scope_id=scope, input_sha256="A" * 64,
                output_path=f"data/fixture/{serial + offset}.json", output_sha256="A" * 64,
                review_of_receipt_id=rows[-1]["receipt_id"] if rows else "", context_policy="full-context" if offset == 2 else "isolated-context",
                status="accepted" if offset == 2 else "completed", created_at="2026-10-20T00:00:00Z", notes="synthetic offline fixture")
            rows.append(row)
        self.update_chain(rows, {"subject_sha256": "A" * 64, **doc})
        return rows

    def update_chain(self, rows, doc):
        for index, row in enumerate(rows):
            self.write(row["output_path"], doc if index == 0 else {"fixture_review": row["role"], "upstream": rows[index - 1]["output_sha256"]})
            row["output_sha256"] = self.hash(row["output_path"])
            if index:
                row["input_sha256"] = rows[index - 1]["output_sha256"]

    def control(self, rows, status):
        return {"status": status, "dossier_path": rows[0]["output_path"], **dict(zip(
            ("producer_receipt_id", "review_receipt_id", "adjudication_receipt_id"), [r["receipt_id"] for r in rows]))}

    def make_tables(self):
        for group, schemas in (("nomenclature", p.NOMENCLATURE_TABLE_SCHEMAS), ("termbase", p.TERMBASE_TABLE_SCHEMAS)):
            for name, header in schemas.items():
                rows = []
                if name == "items":
                    rows = [{"item_id": f"NOM-{i:06d}", "canonical_owner_id": f"ENT-{i:04d}"} for i in range(1, 5)]
                elif name == "entities":
                    rows = [{"entity_id": f"ENT-{i:04d}", "en_preferred": "old", "zh_canonical": "中文不变"} for i in range(1, 5)]
                elif name == "rendering-candidates":
                    rows = [{"rendering_id": f"REND-{i:06d}", "item_id": f"NOM-{i:06d}", "rendering_en": "old", "review_receipt_id": "old-C"} for i in range(1, 5)]
                if rows:
                    columns = list(rows[0])
                else:
                    columns = ["fixture_id", "payload"]
                old = p._tsv_rows_text(columns, rows).encode()
                new_rows = copy.deepcopy(rows)
                if name == "entities":
                    for row in new_rows[:2]: row["en_preferred"] = "new"
                if name == "rendering-candidates":
                    for row in new_rows[:2]: row["rendering_en"] = "new"
                self.write(f"data/{group}/{name}.tsv", old)
                self.write(f"build/candidate/{group}/{name}.tsv", p._tsv_rows_text(columns, new_rows).encode())
        for group, name, raw in [("nomenclature", "manifest.json", b"{}\n"),
                                  ("nomenclature", "n0-inventory-coverage.tsv", b"id\tvalue\n"),
                                  ("research", "sources.tsv", b"source_id\tvalue\n")]:
            self.write(f"data/{group}/{name}", raw)
            self.write(f"build/candidate/{group}/{name}", raw)
        self.write(self.paths["TERMBASE_MANIFEST_PATH"], b"{}\n")

    def refresh(self):
        self.update_chain(self.incoming, self.new_doc)
        self.write(self.paths["TASK_RECEIPTS_PATH"], p._tsv_rows_text(p.TASK_RECEIPT_HEADER, self.rows).encode())
        self.successor = copy.deepcopy(self.rows)
        for row in self.successor:
            if row["receipt_id"] in {r["receipt_id"] for r in self.old_chain + self.project}:
                row.update(status="superseded", notes="exact local successor fixture")
        self.successor.extend(copy.deepcopy(self.incoming))
        self.write(self.registry, p._tsv_rows_text(p.TASK_RECEIPT_HEADER, self.successor).encode())
        self.originals = {path: path.read_bytes() for name, path in self.paths.items()
                          if name not in {"ROOT", "NOMENCLATURE_DIR", "TERMBASE_DIR"}}
        for directory, schemas in (("nomenclature", p.NOMENCLATURE_TABLE_SCHEMAS), ("termbase", p.TERMBASE_TABLE_SCHEMAS)):
            self.originals.update({self.root / f"data/{directory}/{name}.tsv":
                                  (self.root / f"data/{directory}/{name}.tsv").read_bytes() for name in schemas})

    def verify(self):
        return p._m3_unaffected_m4_inputs(self.candidate, self.registry, self.originals, self.corpus, self.critical)

    def prepare(self, scopes):
        return p._prepare_m3_successor_registry(self.registry, registry_path=self.paths["TASK_RECEIPTS_PATH"],
            snapshot=json.loads(self.originals[self.paths["M3_NAMING_SNAPSHOT_PATH"]]),
            pilot=json.loads(self.originals[self.paths["PILOT_APPROVAL_PATH"]]),
            style=json.loads(self.originals[self.paths["STYLE_FREEZE_PATH"]]), preserved_m4_scopes=scopes)


class BoundedInheritanceTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="m4-inheritance-fixture-")
        self.addCleanup(temp.cleanup)
        self.f = Fixture(Path(temp.name).resolve())
        patch = mock.patch.multiple(p, **self.f.paths)
        patch.start()
        self.addCleanup(patch.stop)

    def reject(self):
        self.f.refresh()
        with self.assertRaises((p.PipelineError, ValueError)):
            self.f.verify()

    def test_exact_bounded_inheritance_keeps_m4_bytes_and_closes_m3(self):
        f = self.f
        initial = {path: path.read_bytes() for path in f.root.rglob("*") if path.is_file()}
        scopes, observed = f.verify()
        self.assertEqual(scopes, SCOPES)
        self.assertIn(f.root / f.proof_path, observed)
        text, incoming, changed = f.prepare(scopes)
        self.assertEqual(changed, {"M3-N2N4-FIXTURE"})
        payloads = p._m3_successor_control_payloads(f.originals, preserved_m4_scopes=scopes)
        self.assertNotIn(f.paths["PILOT_APPROVAL_PATH"], payloads)
        self.assertNotIn(f.paths["STYLE_FREEZE_PATH"], payloads)
        self.assertEqual(json.loads(payloads[f.paths["M3_NAMING_SNAPSHOT_PATH"]])["status"], "stale")
        gate = json.loads(payloads[f.paths["GATE_PATH"]])["editorial_decisions"]
        self.assertFalse(gate["english_naming_system_approved"])
        self.assertTrue(gate["pilot_translation_approved"])
        self.assertTrue(gate["style_guide_frozen"])
        self.assertEqual(initial, {path: path.read_bytes() for path in initial})

    def test_missing_statement_uses_conservative_default(self):
        self.f.new_doc["attachments"].remove(self.f.annotation)
        self.f.refresh()
        self.assertEqual(self.f.verify()[0], frozenset())
        with self.assertRaises(p.PipelineError): self.f.prepare(frozenset())

    def test_existing_physical_bindings_need_no_self_contained_candidate_tree(self):
        f = self.f
        bindings = []
        for path in f.candidate.rglob("*"):
            if path.is_file():
                bindings.append({"path": "data/" + path.relative_to(f.candidate).as_posix(),
                                 "storage_path": path.relative_to(f.root).as_posix(), "sha256": f.hash(path)})
        view, paths = p._m3_candidate_file_bindings(bindings)
        unused = f.root / "build/no-candidate-tree"
        scopes, _ = p._m3_unaffected_m4_inputs(unused, f.registry, f.originals, f.corpus, f.critical,
                                              candidate_file=lambda logical: paths[logical])
        self.assertEqual(scopes, SCOPES)
        self.assertFalse(unused.exists())
        view.verify()

    def test_missing_current_acceptance_rejected(self):
        self.f.incoming[-1]["status"] = "unresolved"
        self.reject()

    def test_duplicate_role_identity_rejected(self):
        self.f.incoming[-1]["task_id"] = self.f.incoming[0]["task_id"]
        self.reject()

    def test_drifted_readable_statement_rejected(self):
        self.f.write(self.f.proof_path, b"drift")
        self.reject()

    def test_wrong_current_source_rejected(self):
        with self.assertRaises(p.PipelineError):
            p._m3_unaffected_m4_inputs(self.f.candidate, self.f.registry, self.f.originals, self.f.corpus, "F" * 64)

    def test_wrong_control_hash_rejected(self):
        self.f.annotation["pilot"]["sha256"] = "F" * 64
        self.reject()

    def test_drifted_style_content_binding_rejected(self):
        self.f.write("docs/editorial/taste-profile.md", b"changed")
        self.reject()

    def test_unrelated_item_record_change_rejected(self):
        self.f.new_records[-1]["choice"] = "undeclared"
        self.reject()

    def test_removed_original_use_rejected(self):
        self.f.old_records[0]["actual_uses"]["source_key_sha256s"] = ["E" * 64]
        self.f.update_chain(self.f.old_chain, self.f.old_doc)
        self.reject()

    def test_duplicate_declared_item_rejected(self):
        self.f.annotation["changed_item_ids"] = self.f.changed + self.f.changed[:1]
        self.reject()

    def test_undeclared_source_key_rejected(self):
        self.f.annotation["changed_use_source_keys"] = self.f.keys[:-1]
        self.reject()

    def test_candidate_chinese_delta_rejected(self):
        path = self.f.candidate / "termbase/entities.tsv"
        self.f.write(path, path.read_bytes().replace("中文不变".encode(), "中文变了".encode(), 1))
        self.reject()

    def test_candidate_other_owner_delta_rejected(self):
        path = self.f.candidate / "termbase/entities.tsv"
        self.f.write(path, path.read_bytes().replace(b"ENT-0004\told", b"ENT-0004\tnew"))
        self.reject()

    def test_candidate_global_form_addition_rejected(self):
        path = self.f.candidate / "nomenclature/forms.tsv"
        self.f.write(path, path.read_bytes() + b"FORM-000001\tglobal\n")
        self.reject()

    def test_additional_wrong_owner_rejected(self):
        self.f.use_rows[0]["linked_item_ids"] = ["NOM-000004"]
        self.refresh_asset_and_reject(self.f.new_add, self.f.use_rows)

    def test_additional_wrong_source_anchor_hash_rejected(self):
        self.f.use_rows[0]["current_projection"]["source_critical_sha256"] = "F" * 64
        self.refresh_asset_and_reject(self.f.new_add, self.f.use_rows)

    def test_additional_pilot_overlap_rejected(self):
        self.f.corpus.paragraphs[0].paragraph_id = "SU-000002-P0001"
        self.f.use_rows[0]["current_projection"]["source_anchor"] = "SU-000002-P0001"
        self.refresh_asset_and_reject(self.f.new_add, self.f.use_rows)

    def test_additional_unscoped_key_rejected(self):
        self.f.use_rows[0]["source_key_sha256"] = "F" * 64
        self.refresh_asset_and_reject(self.f.new_add, self.f.use_rows)

    def test_missing_additional_delta_rejected(self):
        self.f.annotation["asset_deltas"] = self.f.annotation["asset_deltas"][1:]
        self.reject()

    def test_missing_current_mirror_delta_rejected(self):
        self.f.annotation["asset_deltas"] = self.f.annotation["asset_deltas"][:1]
        self.reject()

    def test_historical_attachment_cannot_replace_current_mirror(self):
        extra = "data/fixture/historical/exact-P-scope-handoffs.jsonl"
        self.f.jsonl(extra, self.f.old_mirrors)
        self.f.old_doc["attachments"].append(self.f.ref(extra))
        self.f.update_chain(self.f.old_chain, self.f.old_doc)
        self.f.annotation["asset_deltas"][-1]["before"] = self.f.ref(extra)
        self.reject()

    def test_duplicate_delta_rejected(self):
        self.f.annotation["asset_deltas"].append(copy.deepcopy(self.f.annotation["asset_deltas"][-1]))
        self.reject()

    def test_unrelated_mirror_delta_rejected(self):
        self.f.new_mirrors[-1]["payload"] = "foreign"
        self.refresh_asset_and_reject(self.f.new_mirror, self.f.new_mirrors)

    def refresh_asset_and_reject(self, path, rows):
        self.f.jsonl(path, rows)
        for ref in self.f.new_doc["attachments"]:
            if ref.get("path") == path: ref.update(self.f.ref(path))
        for delta in self.f.annotation["asset_deltas"]:
            if delta["after"]["path"] == path: delta["after"] = self.f.ref(path)
        self.reject()

    def test_m3_project_cannot_remain_accepted(self):
        scopes, _ = self.f.verify()
        for row in self.f.successor:
            if row["stage"] == "M3" and row["scope_id"] == "PROJECT":
                row.update(next(r for r in self.f.rows if r["receipt_id"] == row["receipt_id"]))
        self.f.write(self.f.registry, p._tsv_rows_text(p.TASK_RECEIPT_HEADER, self.f.successor).encode())
        with self.assertRaisesRegex(p.PipelineError, "close exactly"): self.f.prepare(scopes)

    def test_m4_chain_cannot_be_closed_or_promoted(self):
        self.f.successor[-7]["notes"] = "mutated old chain"
        self.f.write(self.f.registry, p._tsv_rows_text(p.TASK_RECEIPT_HEADER, self.f.successor).encode())
        with self.assertRaises(p.PipelineError): self.f.verify()

    def test_invalid_preserved_scope_cannot_bypass_project(self):
        with self.assertRaises(p.PipelineError): self.f.prepare(frozenset({"PROJECT"}))
        with self.assertRaises(p.PipelineError):
            p._m3_successor_control_payloads(self.f.originals, preserved_m4_scopes=frozenset({"PROJECT"}))

    def test_source_successor_cannot_reuse_preservation(self):
        with self.assertRaises(p.PipelineError):
            p._prepare_m3_successor_registry(self.f.registry, registry_path=self.f.paths["TASK_RECEIPTS_PATH"],
                snapshot={}, pilot={}, style={}, after_m2_successor=True, preserved_m4_scopes=SCOPES)

    def test_candidate_ast_is_exactly_three_function_changes_and_one_helper(self):
        def functions(text):
            return {node.name: ast.dump(node, include_attributes=False) for node in ast.parse(text).body
                    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))}
        old, new = functions(before), functions(source)
        self.assertEqual(new.keys() - old.keys(), {"_m3_unaffected_m4_inputs"})
        self.assertEqual({name for name in old if old[name] != new[name]}, {
            "_prepare_m3_successor_registry", "_m3_successor_control_payloads", "assemble_m3_naming_system"})


if __name__ == "__main__":
    spec = importlib.util.spec_from_file_location("private_original_m3_tests", ROOT / "tests/test_m3_successor.py")
    prior = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(prior)
    prior.p = p
    reference_tree = ast.parse((ROOT / "tests/test_m3_reference_inputs.py").read_text(encoding="utf-8"))
    binding_class = next(node for node in reference_tree.body if isinstance(node, ast.ClassDef) and node.name == "BindingTests")
    logical_fn = next(node for node in reference_tree.body if isinstance(node, ast.FunctionDef) and node.name == "logical_paths")
    # No import-time directory write to the existing tests' own build tree.
    import scripts.editorial_delta as editorial
    namespace = {"p": p, "Path": Path, "copy": copy, "unittest": unittest, "tempfile": tempfile,
                 "mock": mock, "editorial": editorial, "EditorialDeltaError": editorial.EditorialDeltaError,
                 "digest": p.sha256_bytes, "HERE": HERE}
    exec(compile(ast.Module(body=[logical_fn, binding_class], type_ignores=[]), "existing-reference-fixture", "exec"), namespace)
    suite = unittest.TestSuite([unittest.defaultTestLoader.loadTestsFromModule(prior),
                                unittest.defaultTestLoader.loadTestsFromTestCase(namespace["BindingTests"]),
                                unittest.defaultTestLoader.loadTestsFromTestCase(BoundedInheritanceTests)])
    stream = io.StringIO()
    result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
    log = stream.getvalue()
    (HERE / "test-results.txt").write_text(log, encoding="utf-8", newline="\n")
    print(log)
    raise SystemExit(not result.wasSuccessful())
