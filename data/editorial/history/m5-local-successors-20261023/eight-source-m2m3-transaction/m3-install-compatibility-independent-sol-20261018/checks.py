"""Actual 12-row source/M1 context plus narrow refusal tests; no installation."""
from pathlib import Path
import ast
import copy
import csv
import hashlib
import importlib.util
import io
import json
import sys
from unittest import mock
from candidate_loader import HERE, ROOT, candidate_source, load_candidate

sys.path.insert(0, str(ROOT))
from scripts import pipeline_governance as governance

READS = {}
def read(path):
    raw = path.read_bytes()
    item = {"path": path.relative_to(ROOT).as_posix(), "sha256": hashlib.sha256(raw).hexdigest().upper(), "bytes": len(raw)}
    assert item["path"] not in READS or READS[item["path"]] == item
    READS[item["path"]] = item
    return raw
def doc(path): return json.loads(read(path))
def rows(path): return list(csv.DictReader(io.StringIO(read(path).decode("utf-8-sig")), delimiter="\t"))
def save(name, value):
    (HERE / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

def main():
    p = load_candidate()
    combination = ROOT / "build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/m5-eight-source-successor-combination-20261023"
    source = doc(combination / "source-bindings.json")
    assert hashlib.sha256(read(combination / "source-bindings.json")).hexdigest().upper() == "D16AFF2C3D37A8CF819A82B8AD20EE7896A7FE3F5ED776D62F2667934C80664C"
    for name in ("candidate-chinese-rows.json", "prestate-plan.json", "output-locks.json"):
        read(combination / name)
    source_inputs = p._m1_source_input_references(source, source["proposed_critical"]["sha256"])
    assert source_inputs is not None
    for path in source_inputs: read(path)
    old_sha, new_sha = source["before_critical_sha256"], source["proposed_critical"]["sha256"]
    refusals = []
    for label, inputs, old, new in (
        ("missing reference", source_inputs[:2], old_sha, new_sha),
        ("outside workspace", (ROOT.parent / "outside.json", *source_inputs[1:]), old_sha, new_sha),
        ("wrong prior critical", source_inputs, "A" * 64, new_sha),
        ("wrong after critical", source_inputs, old_sha, "A" * 64),
        ("same source is not this cross-source context", source_inputs, old_sha, old_sha),
    ):
        with mock.patch.object(p, "_m1_source_successor_reconstructor", side_effect=AssertionError("bad binding must reject first")):
            try: p._m2_source_predecessor_corpus(object(), new, {}, inputs, prior_critical_sha256=old)
            except p.PipelineError as exc: refusals.append({"case": label, "rejected": True, "error": str(exc)})
            else: raise AssertionError(label)

    review = ROOT / "build/native-construction/m4-final-technical-verification-20261018/cultural-transfer-correction/m5-eight-source-successor-wiring-independent-20261023"
    fixture_path = review / "real_chain_check.py"
    read(fixture_path)
    spec = importlib.util.spec_from_file_location("real_source_context_fixture", fixture_path)
    fixture = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = fixture
    spec.loader.exec_module(fixture)
    fixture.HERE = HERE
    captures = []
    real_precheck = p._m1_source_successor_reconstructor
    class ContextFixture:
        def __getattr__(self, name): return getattr(p, name)
        def _m1_source_successor_reconstructor(self, corpus, receipts, inputs):
            issued = []
            def observed(*args):
                value = real_precheck(*args)
                issued.append(value)
                return value
            # Observe, do not replace the real complete precheck or its result.
            with mock.patch.object(p, "_m1_source_successor_reconstructor", side_effect=observed):
                old_corpus, digest = p._m2_source_predecessor_corpus(corpus, new_sha, receipts, inputs,
                    prior_critical_sha256=old_sha)
            assert len(issued) == 1 and digest == old_sha and old_corpus != corpus
            captures.append((corpus, old_corpus, receipts))
            return issued[0]
    fixture.load_candidate = lambda: ContextFixture()
    fixture.main()
    assert len(captures) == 1
    corpus, old_corpus, true_m1_receipts = captures[0]
    real = doc(HERE / "real-chain-results.json")
    assert real["selected_receipt_check"]["selected_count"] == 27 and real["real_source_precheck_executed"]
    assert real["actual_unchanged_batch_after_real_precheck"]["errors"] == []
    assert all(row["rejected"] for row in real["changed_four_cannot_fallback"])

    snapshot = doc(ROOT / "data/editorial/m2-chinese-nomenclature-snapshot.json")
    registry = {row["receipt_id"]: row for row in rows(ROOT / "data/governance/task-receipts.tsv")}
    current_ids = [snapshot[key] for key in ("producer_receipt_id", "review_receipt_id", "adjudication_receipt_id")]
    current_m2 = governance.validate_selected_task_receipts(current_ids, workspace_root=ROOT,
        byte_reader=lambda logical: read(ROOT / logical))
    assert current_m2["valid"], current_m2["errors"]
    try: p._m2_source_predecessor_corpus(corpus, new_sha, current_m2, source_inputs, prior_critical_sha256=old_sha)
    except p.PipelineError as exc: refusals.append({"case": "missing real four current M1 chains", "rejected": True, "error": str(exc)})
    else: raise AssertionError("Missing four real M1 chains accepted")
    new_document_without_new_chain = {**copy.deepcopy(snapshot), "source_critical_sha256": new_sha}
    for label, document, critical in (
        ("old PROJECT cannot accept new source", new_document_without_new_chain, new_sha),
        ("missing exact 24 predecessor set", snapshot, old_sha),
    ):
        with mock.patch.object(p, "_m2_signed_successor_inputs", side_effect=AssertionError("must reject before signed state resolution")):
            try: p._m2_signed_source_transaction_context(corpus, critical, document, current_m2,
                candidate_root=combination, originals={})
            except p.PipelineError as exc: refusals.append({"case": label, "rejected": True, "error": str(exc)})
            else: raise AssertionError(label)
    before, candidate = candidate_source()
    def nodes(text): return {node.name: ast.dump(node, include_attributes=False) for node in ast.parse(text).body
        if isinstance(node, (ast.FunctionDef, ast.ClassDef))}
    a, b = nodes(before), nodes(candidate)
    assert all(b[name] == value for name, value in a.items())
    assert set(b) - set(a) == {"_m2_source_predecessor_corpus", "_m2_signed_source_transaction_context"}
    body = next(node for node in ast.parse(candidate).body if isinstance(node, ast.FunctionDef)
        and node.name == "_m2_signed_source_transaction_context")
    alignment_calls = [node for node in ast.walk(body) if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name) and node.func.id == "validate_chinese_alignment"]
    assert len(alignment_calls) == 1 and any(kw.arg == "source_inputs" for kw in alignment_calls[0].keywords)
    for item in fixture.READS.values():
        assert item["path"] not in READS or READS[item["path"]] == item
        READS[item["path"]] = item
    save("component-results.json", {"component_only": True, "actual_27_outputs_pass": True,
        "real_12_rows_and_complete_source_M1_precheck_pass": True,
        "old_critical_standard_reconstruction": old_sha, "new_critical": new_sha,
        "actual_unchanged_M1_artifact_errors": [], "changed_four_refusals": real["changed_four_cannot_fallback"],
        "additional_refusals": refusals, "all_old_definitions_AST_unchanged": True,
        "explicit_M1_call_shape_verified_not_executed_as_whole_QA": True,
        "new_M2_PROJECT_positive": False, "M2_M3_transaction_or_old_guard_run": False,
        "formal_writes_or_build_guard_fullQA_assemble_Git": False})
    save("test-inputs.json", {"files": sorted(READS.values(), key=lambda item: item["path"])})
    print("Components: actual 12/27 source-M1 positive; 8 additional refusals; new M2 PROJECT remains absent/rejected.")

if __name__ == "__main__": main()
