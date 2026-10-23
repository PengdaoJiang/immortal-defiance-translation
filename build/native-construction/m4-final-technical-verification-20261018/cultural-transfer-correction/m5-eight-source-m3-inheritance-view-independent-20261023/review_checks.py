"""Independent finite M3 input/carrier interfaces; no new source/guard call."""
from pathlib import Path
import ast
import copy
import csv
import difflib
import hashlib
import importlib.util
import io
import json
import sys
from unittest import mock

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = next(path for path in HERE.parents if (path / "project.json").is_file())
AUTHOR = ROOT / "build/native-construction/m3-install-compatibility-independent-sol-20261018/m5-eight-source-m3-inheritance-view-repair-20261023"
READS = {}
def read(path):
    raw = path.read_bytes()
    key = path.relative_to(ROOT).as_posix()
    entry = dict(path=key, sha256=hashlib.sha256(raw).hexdigest().upper(), bytes=len(raw))
    assert key not in READS or READS[key] == entry, "input drift: " + key
    READS[key] = entry
    return raw
def save(name, value):
    (HERE / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
def load(name, file):
    spec = importlib.util.spec_from_file_location(name, file)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module
def main():
    for name, digest in {
        "REPORT.md": "4005BAEBA3B3B8DD3A53C072CEE0AF9529071376D2BCB7FECD4F2D8C053699F3",
        "input-locks.json": "98C929079B56593337104207B346EAFD110DC9332EB324ABEE388C39B75FF56C",
        "output-locks.json": "5E8413603EEFFA48BBF5F8B74E946CE8C03ADBF8C0F38A7D5F7D080F60E099B5",
        "candidate.patch": "1D88A9084E29D16E250FB7A83169CA18F015B481CD9AEE594BE48117EFE1E054",
    }.items(): assert hashlib.sha256(read(AUTHOR / name)).hexdigest().upper() == digest
    input_locks = json.loads(read(AUTHOR / "input-locks.json"))
    output_locks = json.loads(read(AUTHOR / "output-locks.json"))
    for entry in input_locks["files"] + output_locks["files"]:
        raw = read(ROOT / entry["path"])
        assert hashlib.sha256(raw).hexdigest().upper() == entry["sha256"] and len(raw) == entry["bytes"]
    sys.path.insert(0, str(AUTHOR))
    core = load("independent_inheritance_core", AUTHOR / "checks.py")
    core.save = save
    P = core.P
    before, candidate = core.candidate_source()
    formal = read(ROOT / "scripts/novel_pipeline.py")
    assert hashlib.sha256(candidate.encode()).hexdigest().upper() == "F5CE1174518E649FFC9A2442EB7AAEFBA1495914CA70E465F88BBF2ED20E4AD3"
    exact_patch = "".join(difflib.unified_diff(before.splitlines(True), candidate.splitlines(True), fromfile="a/scripts/novel_pipeline.py", tofile="b/scripts/novel_pipeline.py"))
    assert exact_patch.encode() == read(AUTHOR / "candidate.patch")
    def nodes(text): return {node.name: node for node in ast.parse(text).body if isinstance(node, (ast.FunctionDef, ast.ClassDef))}
    a, b = nodes(before), nodes(candidate)
    modified = sorted(name for name in a if ast.dump(a[name]) != ast.dump(b[name]))
    assert modified == ["_m2_accepted_successor_evidence", "_m3_inherited_m2_input_sha256", "_m3_locked_package_predecessor_context", "validate_m3_n2n4_batch_artifacts"]
    assert sorted(b.keys() - a.keys()) == ["_m3_locked_input_manifest"]
    # The exact existing production mint site / readset path and standard
    # assembler are unchanged; no positive proof is fabricated for this test.
    assert ast.dump(a["validate_nomenclature"]) == ast.dump(b["validate_nomenclature"])
    assert ast.dump(a["assemble_m3_naming_system"]) == ast.dump(b["assemble_m3_naming_system"])
    prohibited_calls = []
    def prohibited(*args, **kwargs):
        prohibited_calls.append(True)
        raise AssertionError("new full source/guard call is outside this bounded review")
    print("replay pure current-manifest / exact historical input / carrier interfaces; inherit locked real source proof", flush=True)
    # --tail is the author's exact finite pure continuation; its reported
    # source-precheck count=1 belongs to the frozen earlier real run, not here.
    with mock.patch.object(sys, "argv", [str(AUTHOR / "checks.py"), "--tail"]), mock.patch.object(P, "_m2_source_old_read_bindings", side_effect=prohibited), mock.patch.object(P, "require_m2_external_acceptance_for_m3", side_effect=prohibited):
        core.main()
    assert not prohibited_calls
    boundary = load("independent_inheritance_boundary", AUTHOR / "boundary_checks.py")
    boundary.HERE = HERE  # only its final result path uses HERE
    with mock.patch.object(boundary.P, "_m2_source_old_read_bindings", side_effect=prohibited), mock.patch.object(boundary.P, "require_m2_external_acceptance_for_m3", side_effect=prohibited):
        boundary.main()
    assert not prohibited_calls
    # Additional finite negatives target actual unchanged historical chain
    # identities/status and the statement route's real current accepted A.
    registry = core.READY / "successor-registry.tsv"
    receipts = P.validate_task_receipts(registry)
    assert receipts["valid"]
    snapshot = P.load_json(P.M2_NOMENCLATURE_SNAPSHOT_PATH)
    exact_evidence = P._m2_signed_successor_inputs(receipts["by_id"][snapshot["producer_receipt_id"]], snapshot, core.COMBO / "physical-m2/candidate-root")
    declarations = P.load_json(core.READY / "candidate-bindings.json")["bindings"]
    view, paths = P._m3_candidate_file_bindings(declarations)
    errors = []
    tables = {name: P._load_nomenclature_table(name, errors, current_view=view) for name in P.NOMENCLATURE_TABLE_SCHEMAS}
    assert not errors
    sources = {row["source_id"]: row for row in P._read_exact_tsv_rows(paths["data/research/sources.tsv"], P.RESEARCH_SOURCE_HEADER, label="exact candidate sources")}
    row = receipts["by_id"]["RCP-20261015-7101"]
    c = next(value for value in receipts["by_id"].values() if value["review_of_receipt_id"] == row["receipt_id"])
    adjudication = next(value for value in receipts["by_id"].values() if value["review_of_receipt_id"] == c["receipt_id"])
    producer = P.load_json(ROOT / row["output_path"])
    manifest = P._m3_locked_input_manifest(producer, row, row["scope_id"])
    additional = []
    def reject(label, operation):
        try: operation()
        except (P.PipelineError, ValueError) as exc: additional.append(dict(case=label, rejected=True, error=str(exc)))
        else: raise AssertionError("negative passed: " + label)
    def operation(evidence, p_row=row):
        # Negative-only isolation of an invalid historical read; never an
        # alternative production evidence provider or positive acceptance.
        with mock.patch.object(P, "_m2_accepted_successor_evidence", return_value=evidence):
            return P._m3_inherited_m2_input_sha256(producer=producer, producer_receipt=p_row, review_receipt=c, adjudication_receipt=adjudication,
                batch_id=row["scope_id"], item_inputs=manifest["item_inputs"], receipts=receipts, snapshot_path=P.M2_NOMENCLATURE_SNAPSHOT_PATH,
                tables=tables, research_source_metadata=sources)
    for label in ("historical-M2-A-not-accepted", "historical-M2-identities-collide"):
        originals = dict(exact_evidence[0])
        history = list(csv.DictReader(io.StringIO(originals[P.TASK_RECEIPTS_PATH].decode("utf-8-sig")), delimiter="\t"))
        old = json.loads(originals[P.M2_NOMENCLATURE_SNAPSHOT_PATH])
        by_id = {value["receipt_id"]: value for value in history}
        old_a = by_id[old["adjudication_receipt_id"]]
        if label.endswith("not-accepted"): old_a["status"] = "stale"
        else: old_a["task_id"] = by_id[old["producer_receipt_id"]]["task_id"]
        stream = io.StringIO(newline="")
        writer = csv.DictWriter(stream, P.TASK_RECEIPT_HEADER, delimiter="\t", lineterminator="\n")
        writer.writeheader(); writer.writerows(history)
        originals[P.TASK_RECEIPTS_PATH] = stream.getvalue().encode("utf-8")
        reject(label, lambda originals=originals: operation((originals, exact_evidence[1])))
    changed_row = dict(row); changed_row["output_sha256"] = "0" * 64
    reject("historical-M3-receipt-immutability", lambda: operation(exact_evidence, changed_row))
    for suffix in ("TECHNIQUES", "ARTIFACTS"):
        path = ROOT / f"data/nomenclature/batches/attempts/M3-N2N4-20261011-{suffix}.m5-eight-source-20261023.producer.json"
        p_doc = P.load_json(path)
        p_row = next(value for value in receipts["by_id"].values() if value["output_path"] == path.relative_to(ROOT).as_posix())
        bad = copy.deepcopy(receipts)
        review = next(value for value in bad["by_id"].values() if value["review_of_receipt_id"] == p_row["receipt_id"])
        final = next(value for value in bad["by_id"].values() if value["review_of_receipt_id"] == review["receipt_id"])
        final["status"] = "stale"
        reject("statement-missing-current-A:" + suffix, lambda p_doc=p_doc, p_row=p_row, bad=bad: P._m3_locked_inherited_item_context(p_doc, p_row, bad, registry))
    assert len(additional) == 5
    view.verify()
    for key, entry in core.READS.items():
        if key not in READS: READS[key] = entry
        else: assert READS[key] == entry
    for key, entry in READS.items(): assert hashlib.sha256((ROOT / key).read_bytes()).hexdigest().upper() == entry["sha256"], key
    assert read(ROOT / "scripts/novel_pipeline.py") == formal
    save("additional-results.json", dict(scope="negative-only invalid historical chain/current A fixtures", negatives=additional, all_rejected=True))
    save("review-results.json", dict(reviewer_task_id="/root/m3_final_delivery_verification_sol", candidate_LF_sha256=hashlib.sha256(candidate.encode()).hexdigest().upper(),
        author_inputs_checked=len(input_locks["files"]), author_outputs_checked=len(output_locks["files"]), modified_functions=modified,
        issuer_validate_nomenclature_and_assembler_AST_unchanged=True, actual_manifest_interfaces=18, historical_inputs=16, carrier_interfaces=8,
        orthographic_interfaces=273, rendering_scope_interfaces=3355, existing_negative_interfaces=26, additional_negatives=5,
        new_full_source_prechecks_or_public_guard_calls=0, positive_source_precheck_inherited_from_locked_author_run=True,
        production_same_call_proof_positive_deferred_to_root_standard_entry=True, no_positive_proof_minted_here=True,
        no_formal_writes_Git_outer_QA_or_assembly=True))
    save("test-inputs.json", dict(files=list(READS.values())))
    print(json.dumps(dict(pure_interfaces_passed=True, existing_negatives=26, additional_negatives=5, source_and_guard_calls=0, production_proof_positive_deferred=True)), flush=True)
if __name__ == "__main__": main()
