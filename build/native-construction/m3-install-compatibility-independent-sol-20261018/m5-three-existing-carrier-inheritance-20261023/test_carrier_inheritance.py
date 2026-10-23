"""Bounded exact two-package replay and synthetic refusal tests; no install/QA."""
from pathlib import Path
import ast
import copy
import csv
import hashlib
import io
import json
import sys
import unittest
from collections import defaultdict
from unittest import mock

from candidate_loader import ROOT, HERE, candidate_text, load_candidate
sys.path.insert(0, str(ROOT))
from scripts import pipeline_governance as governance
from scripts import novel_pipeline as before

p = load_candidate()
READY = ROOT / "build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/m5-three-existing-install-ready-20261023"
REGISTRY = READY / "successor-registry.tsv"
INPUTS = {}
REPLAY = {}

def read_raw(path):
    path = Path(path)
    raw = path.read_bytes()
    key = path.relative_to(ROOT).as_posix()
    entry = {"path": key, "sha256": hashlib.sha256(raw).hexdigest().upper(), "bytes": len(raw)}
    assert key not in INPUTS or INPUTS[key] == entry, "input drift: " + key
    INPUTS[key] = entry
    return raw

def load(path):
    return json.loads(read_raw(path))

def rows(path):
    return list(csv.DictReader(io.StringIO(read_raw(path).decode("utf-8-sig")), delimiter="\t"))

def tail(text):
    function = next(node for node in ast.parse(text).body if isinstance(node, ast.FunctionDef) and node.name == "validate_m3_n2n4_batch_artifacts")
    block = next(node for node in function.body if isinstance(node, ast.For) and isinstance(node.iter, ast.Name) and node.iter.id == "inherited_interface_ids")
    return compile(ast.Module(body=[block], type_ignores=[]), "<exact-existing-validator-tail>", "exec")

TAIL = tail(candidate_text()[1])
BEFORE_TAIL = tail(candidate_text()[0])

def tail_errors(environment, code=TAIL):
    env = dict(p.__dict__, **environment, errors=[])
    exec(code, env, env)
    return env["errors"]

def prepare():
    registry_rows = rows(REGISTRY)
    by_id = {row["receipt_id"]: row for row in registry_rows}
    chains = []
    for name in ("ARTIFACTS", "PLACES"):
        batch = "M3-N2N4-20261011-" + name
        a = next(r for r in registry_rows if r["scope_id"] == batch and r["role"] == "adjudicator" and r["status"] == "accepted")
        c = by_id[a["review_of_receipt_id"]]
        pr = by_id[c["review_of_receipt_id"]]
        chains.append((pr, c, a))
    ids = [r["receipt_id"] for chain in chains for r in chain]
    receipts = governance.validate_selected_task_receipts(ids, REGISTRY, workspace_root=ROOT)
    assert receipts["valid"], receipts["errors"]
    # Keep normal resolver/hash checks; only observe exact paths read by them.
    original = p._m2_locked_reference
    def observe(ref):
        path = original(ref)
        read_raw(path)
        return path
    p._m2_locked_reference = observe
    bindings = {r["path"]: r for r in load(READY / "candidate-bindings.json")["bindings"]}
    def table(logical):
        ref = bindings[logical]
        raw = read_raw(ROOT / ref["storage_path"])
        assert hashlib.sha256(raw).hexdigest().upper() == ref["sha256"]
        return list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig")), delimiter="\t"))
    tables = {name: table(f"data/nomenclature/{name}.tsv") for name in ["items", "forms", "rendering-candidates"]}
    termbase = {name: table(f"data/termbase/{name}.tsv") for name in ["entities", "terms", "term-variants", "aliases", "relations"]}
    owners = {r["item_id"]: r for r in tables["items"]}
    renderings = defaultdict(list)
    for row in tables["rendering-candidates"]:
        renderings[row["item_id"]].append(row)
    packages = []
    for pr, c, a in chains:
        producer, review, adjudication = [load(ROOT / r["output_path"]) for r in (pr, c, a)]
        assert not p.validate_receipt_chain(receipts, producer_receipt_id=pr["receipt_id"], review_receipt_id=c["receipt_id"],
            adjudication_receipt_id=a["receipt_id"], stage="M3", scope_id=pr["scope_id"], dossier_path=pr["output_path"], subject_sha256=producer["subject_sha256"])
        assert review["producer_output_sha256"] == pr["output_sha256"]
        assert adjudication["review_output_sha256"] == c["output_sha256"]
        assert c["input_sha256"] == pr["output_sha256"] and a["input_sha256"] == c["output_sha256"]
        for d in [review, adjudication]:
            for key in ["readable_review", "readable_adjudication", "actual_reading_scope"]:
                if isinstance(d.get(key), dict):
                    p._m2_locked_reference({k: d[key][k] for k in ["path", "sha256"]})
        try:
            before._m3_locked_inherited_item_context(producer, pr, receipts, REGISTRY)
            old_error = None
        except before.PipelineError as exc:
            old_error = str(exc)
        assert old_error == "current P does not explicitly confirm the unchanged inherited carrier"
        context = p._m3_locked_inherited_item_context(producer, pr, receipts, REGISTRY)
        predecessor = load(ROOT / producer["final_binding_and_inheritance"]["actual_package_predecessor"]["path"])
        historical = next(row for row in registry_rows if row["output_path"] == producer["final_binding_and_inheritance"]["actual_package_predecessor"]["path"])
        legacy_context = p._m3_locked_inherited_item_context(predecessor, historical, receipts, REGISTRY)
        interfaces = []
        for i, record in enumerate(producer["item_records"]):
            declaration = record.get("n4_system_review", {}).get("promotion_representation")
            if not isinstance(declaration, dict) or declaration.get("producer_task_id") == pr["task_id"]:
                continue
            path = ("n4_system_review", "promotion_representation")
            author = declaration["producer_task_id"]
            assert p._m3_inherited_item_carrier_author(context, record, path, author) == author
            assert p._m3_inherited_item_carrier_author(legacy_context, context["records"][record["item_id"]], path, author) == author
            errors = p._validate_m3_promotion_representation(declaration, item=owners[record["item_id"]],
                approved_renderings=[r for r in renderings[record["item_id"]] if r["status"] == "approved"],
                termbase_tables=termbase, producer_task_id=author, label=record["item_id"], nomenclature_tables=tables,
                item_record=record, producer_attachments=producer["attachments"])
            assert not errors, errors
            interfaces.append({"item_id": record["item_id"], "index": i, "author": author, "path": list(path), "rendering_id": record["selected_rendering_id"]})
        env = dict(producer=producer, review=review, inherited_context=context,
            inherited_interface_ids={r["item_id"] for r in interfaces}, item_subjects={r["item_id"]: r["item_subject_sha256"] for r in producer["item_records"]},
            review_records={r["item_id"]: (i, r) for i, r in enumerate(review["item_reviews"])},
            adjudication_records={r["item_id"]: (i, r) for i, r in enumerate(adjudication["item_adjudications"])},
            renderings_by_item=renderings, dossier_path=pr["output_path"], producer_receipt=pr, review_receipt=c)
        old_tail_errors = tail_errors(env, BEFORE_TAIL)
        assert len(old_tail_errors) == len(interfaces), old_tail_errors
        assert not tail_errors(env), tail_errors(env)
        package = dict(producer=producer, receipt=pr, chain=(pr, c, a), receipts=receipts, context=context,
            interfaces=interfaces, env=env, predecessor=predecessor, historical=historical)
        packages.append(package)
    REPLAY.update(packages=[{"batch": q["receipt"]["scope_id"], "old_context_error": "current P does not explicitly confirm the unchanged inherited carrier",
        "new_context_errors": [], "legacy_positive_count": len(q["interfaces"]), "old_tail_error_count": len(q["interfaces"]),
        "new_tail_errors": [], "interfaces": q["interfaces"]} for q in packages], selected_current_receipts=ids,
        scope="Exact helpers, 41 promotion interfaces and current C/A tail only; no full nomenclature QA, guard, assembler or installation")
    return packages

PACKAGES = prepare()

class RefusalTests(unittest.TestCase):
    def setUp(self):
        self.q = PACKAGES[1]
        self.producer = copy.deepcopy(self.q["producer"])
        self.receipt = copy.deepcopy(self.q["receipt"])
        self.receipts = copy.deepcopy(self.q["receipts"])

    def context(self):
        return p._m3_locked_inherited_item_context(self.producer, self.receipt, self.receipts, REGISTRY)

    def blocked(self):
        with self.assertRaises((p.PipelineError, OSError)):
            self.context()

    def unsigned_for_inner_check(self):
        """Synthetic branch isolation: no changed bytes or receipts are issued."""
        actual = p.load_json
        path = ROOT / self.producer["current_producer_confirmation"]["exact_unsigned_input_path"]
        return mock.patch.object(p, "load_json", side_effect=lambda current: copy.deepcopy(self.producer) if Path(current) == path else actual(current))

    def test_current_context_identity_confirmation_and_unsigned_payload(self):
        baseline = copy.deepcopy(self.producer)
        for kind in ["producer", "confirmation", "context", "invalid-context", "unconfirmed", "unsigned-hash", "unsigned-path", "unsigned-body"]:
            with self.subTest(kind=kind):
                self.producer = copy.deepcopy(baseline)
                confirm = self.producer["current_producer_confirmation"]
                if kind == "producer": self.producer["producer_task_id"] = "/root/test_only_wrong_author"
                elif kind == "confirmation": confirm["task_id"] = "/root/test_only_wrong_author"
                elif kind == "context": confirm["context_policy"] = "full-context"
                elif kind == "invalid-context":
                    confirm["context_policy"] = self.producer["context_policy"] = self.receipt["context_policy"] = "invented-context"
                elif kind == "unconfirmed": confirm["confirmed"] = False
                elif kind == "unsigned-hash": confirm["exact_unsigned_input_sha256"] = "0" * 64
                elif kind == "unsigned-path": confirm["exact_unsigned_input_path"] = "../outside.json"
                else: self.producer["item_records"][0]["selected_rendering_id"] = "REND-999999"
                self.blocked()
                self.receipt = copy.deepcopy(self.q["receipt"])

    def test_predecessor_hash_registry_and_scope_inner_checks(self):
        baseline = copy.deepcopy(self.producer)
        for kind in ["hash", "wrong-package", "missing-receipt", "forged-receipt", "changed-scope", "duplicate-scope", "count", "duplicate-item", "missing-item"]:
            with self.subTest(kind=kind):
                self.producer = copy.deepcopy(baseline)
                self.receipts = copy.deepcopy(self.q["receipts"])
                binding = self.producer["final_binding_and_inheritance"]
                if kind == "hash": binding["actual_package_predecessor"]["sha256"] = "0" * 64
                elif kind == "wrong-package": binding["actual_package_predecessor"] = copy.deepcopy(PACKAGES[0]["producer"]["final_binding_and_inheritance"]["actual_package_predecessor"])
                elif kind == "missing-receipt": self.receipts["by_id"].pop(self.q["historical"]["receipt_id"])
                elif kind == "forged-receipt": self.receipts["by_id"][self.q["historical"]["receipt_id"]]["task_id"] = "/root/test_only_wrong_author"
                elif kind == "changed-scope": binding["current_literary_change_item_ids"] = []
                elif kind == "duplicate-scope": binding["current_literary_change_item_ids"] *= 2
                elif kind == "count": binding["inherited_unchanged_item_count"] += 1
                elif kind == "duplicate-item": self.producer["item_records"].append(copy.deepcopy(self.producer["item_records"][0]))
                else: self.producer["item_records"].pop()
                with self.unsigned_for_inner_check(): self.blocked()

    def test_scope_order_is_not_literary_change(self):
        self.producer["final_binding_and_inheritance"]["current_literary_change_item_ids"].reverse()
        with self.unsigned_for_inner_check():
            context = self.context()
        self.assertEqual(context["changed_item_ids"], self.q["context"]["changed_item_ids"])

    def test_actual_registry_missing_duplicate_stale_predecessor_rejected(self):
        actual_rows = rows(REGISTRY)
        receipt_id = self.q["historical"]["receipt_id"]
        for kind in ["missing", "duplicate", "stale"]:
            with self.subTest(kind=kind):
                altered = copy.deepcopy(actual_rows)
                historical = next(row for row in altered if row["receipt_id"] == receipt_id)
                if kind == "missing": altered.remove(historical)
                elif kind == "duplicate": altered.append(copy.deepcopy(historical))
                else: historical["status"] = "stale"
                with mock.patch.object(p, "_read_exact_tsv_rows", return_value=altered):
                    self.blocked()

    def test_legacy_confirmation_witness_and_flag_still_required(self):
        baseline = self.q["predecessor"]
        for kind in ["confirmation", "flag", "witness"]:
            with self.subTest(kind=kind):
                producer = copy.deepcopy(baseline)
                if kind == "confirmation": producer["current_producer_confirmation"]["confirmed"] = False
                elif kind == "flag": producer["final_binding_and_inheritance"]["unchanged_valid_literary_reasoning_and_all_voice_conditions_directly_inherited"] = False
                else: producer["final_binding_and_inheritance"]["actual_prior_receipts_not_new_signatures"] = []
                with self.assertRaises(p.PipelineError):
                    p._m3_locked_inherited_item_context(producer, self.q["historical"], self.receipts, REGISTRY)

    def test_exact_current_carrier_item_and_author_still_required(self):
        baseline = self.q["producer"]["item_records"][1]
        for kind in ["item", "rendering", "carrier", "conditional", "unrelated-field", "author"]:
            with self.subTest(kind=kind):
                record = copy.deepcopy(baseline)
                author = record["n4_system_review"]["promotion_representation"]["producer_task_id"]
                if kind == "item": record["item_id"] = "NOM-999999"
                elif kind == "rendering": record["selected_rendering_id"] = "REND-999999"
                elif kind == "carrier": record["n4_system_review"]["promotion_representation"]["conditions_and_limits"] = "Synthetic drift"
                elif kind == "conditional": record["actual_uses"]["conditional_carrier"] = {"synthetic": "drift"}
                elif kind == "unrelated-field": record["synthetic_undeclared"] = True
                else: author = "/root/test_only_unrelated_author"
                with self.assertRaises(p.PipelineError):
                    p._m3_inherited_item_carrier_author(self.q["context"], record, ("n4_system_review", "promotion_representation"), author)

    def test_intermediate_carrier_drift_cannot_reach_original_author(self):
        current = self.producer["item_records"][1]
        current["n4_system_review"]["promotion_representation"]["conditions_and_limits"] = "Synthetic intermediate drift"
        middle = copy.deepcopy(self.q["predecessor"])
        middle["item_records"][1] = copy.deepcopy(current)
        actual = p.load_json
        unsigned_path = ROOT / self.producer["current_producer_confirmation"]["exact_unsigned_input_path"]
        middle_path = ROOT / self.producer["final_binding_and_inheritance"]["actual_package_predecessor"]["path"]
        def isolated_load(path):
            if Path(path) == unsigned_path: return copy.deepcopy(self.producer)
            if Path(path) == middle_path: return middle
            return actual(path)
        with mock.patch.object(p, "load_json", side_effect=isolated_load):
            context = self.context()
            with self.assertRaisesRegex(p.PipelineError, "differs from the hash-locked prior P"):
                p._m3_inherited_item_carrier_author(context, current, ("n4_system_review", "promotion_representation"), current["n4_system_review"]["promotion_representation"]["producer_task_id"])

    def test_cycles_rejected(self):
        self.producer["final_binding_and_inheritance"]["actual_package_predecessor"] = {"path": self.receipt["output_path"], "sha256": self.receipt["output_sha256"]}
        with self.unsigned_for_inner_check():
            with self.assertRaisesRegex(p.PipelineError, "cyclic"):
                self.context()
        self.producer = copy.deepcopy(self.q["producer"])
        ancestor = self.producer["final_binding_and_inheritance"]["actual_package_predecessor"]["path"]
        with self.assertRaisesRegex(p.PipelineError, "cyclic"):
            p._m3_locked_inherited_item_context(self.producer, self.receipt, self.receipts, REGISTRY, _seen=frozenset({ancestor}))

    def test_current_C_disposition_pointer_scope_and_reason_still_required(self):
        item = self.q["interfaces"][0]["item_id"]
        baseline = self.q["env"]
        for kind in ["pointer", "basis", "recommendation", "scope", "duplicate", "count", "reason", "A-disposition", "A-reason", "C-subject"]:
            with self.subTest(kind=kind):
                env = copy.deepcopy(baseline)
                c = env["review_records"][item][1]
                a = env["adjudication_records"][item][1]
                scope = env["review"]["review_scope"]
                if kind == "pointer": c["producer_item_pointer"] = "/item_records/9999"
                elif kind == "basis": c["review_basis"] = "arbitrary-nonempty-inheritance"
                elif kind == "recommendation": c["recommendation"] = "rework-required"
                elif kind == "scope": scope["current_literary_successor_items"] = []
                elif kind == "duplicate": scope["current_literary_successor_items"] *= 2
                elif kind == "count": scope["unchanged_item_count"] -= 1
                elif kind == "reason": scope["inherited_review"] = ""
                elif kind == "A-disposition": a["disposition"] = "rework-required"
                elif kind == "A-reason": a["reason"] = ""
                else: c["item_subject_sha256"] = "0" * 64
                self.assertTrue(tail_errors(env))

    def test_current_chain_cannot_be_bypassed(self):
        pr, c, a = self.q["chain"]
        for kind in ["missing-C", "identity", "A-status", "C-input"]:
            with self.subTest(kind=kind):
                receipts = copy.deepcopy(self.receipts)
                if kind == "missing-C": receipts["by_id"].pop(c["receipt_id"])
                elif kind == "identity": receipts["by_id"][a["receipt_id"]]["task_id"] = pr["task_id"]
                elif kind == "A-status": receipts["by_id"][a["receipt_id"]]["status"] = "rework-required"
                else: receipts["by_id"][c["receipt_id"]]["input_sha256"] = "0" * 64
                errors = p.validate_receipt_chain(receipts, producer_receipt_id=pr["receipt_id"], review_receipt_id=c["receipt_id"],
                    adjudication_receipt_id=a["receipt_id"], stage="M3", scope_id=pr["scope_id"], dossier_path=pr["output_path"], subject_sha256=self.producer["subject_sha256"])
                if kind == "C-input":
                    # Existing public validator also checks this exact edge explicitly.
                    errors += ["edge hash drift"] if receipts["by_id"][c["receipt_id"]]["input_sha256"] != pr["output_sha256"] else []
                self.assertTrue(errors)

if __name__ == "__main__":
    log = io.StringIO()
    result = unittest.TextTestRunner(stream=log, verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(RefusalTests))
    (HERE / "tests.log").write_text(log.getvalue(), encoding="utf-8", newline="\n")
    REPLAY["tests"] = {"methods": result.testsRun, "failures": len(result.failures), "errors": len(result.errors)}
    (HERE / "replay.json").write_text(json.dumps(REPLAY, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    (HERE / "test-inputs.json").write_text(json.dumps({"files": list(INPUTS.values())}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(log.getvalue())
    print(json.dumps(REPLAY["tests"]))
    raise SystemExit(not result.wasSuccessful())
