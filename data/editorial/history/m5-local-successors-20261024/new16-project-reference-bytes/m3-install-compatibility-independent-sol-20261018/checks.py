"""Exact PROJECT-reference adaptation only; no guard or installation."""
from __future__ import annotations
import ast
import copy
import csv
import difflib
import io
import json
from pathlib import Path
import sys
import types
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[4]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as base

BASE_SHA = "86F0FDA4EF273B89346283294B95C06654C4433EAC7BD89A208ABE06CB143AFF"
HELPER = '''def _m2_project_reference(ref: Any) -> dict[str, str]:
    """Normalize only signed PROJECT input/output-lock references.

    Optional byte counts are checked, not silently discarded. Once checked,
    the exact hash also preserves that size for existing watched rechecks.
    """
    if not isinstance(ref, dict) or set(ref) not in ({"path", "sha256"}, {"path", "sha256", "bytes"}):
        raise PipelineError("M2 PROJECT reference keys mismatch")
    locked = {key: ref[key] for key in ("path", "sha256")}
    path = _m2_locked_reference(locked)
    if "bytes" in ref:
        if type(ref["bytes"]) is not int or ref["bytes"] < 0:
            raise PipelineError("M2 PROJECT reference bytes must be a nonnegative integer")
        raw = path.read_bytes()
        if len(raw) != ref["bytes"] or sha256_bytes(raw) != ref["sha256"]:
            raise PipelineError("M2 PROJECT reference size or bytes drifted")
    return locked
'''

read_paths: set[Path] = {ROOT / "scripts/pipeline_governance.py", ROOT / "AGENTS.md", ROOT / "data/governance/schema.md"}
def read(path):
    read_paths.add(path.resolve())
    return path.read_bytes()
def load(path):
    return json.loads(read(path))
def rows(raw):
    return list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig")), delimiter="\t"))


def main():
    path = ROOT / "scripts/novel_pipeline.py"
    source_raw = read(path)
    assert base.sha256_bytes(source_raw) == BASE_SHA
    source = source_raw.decode("utf-8-sig").replace("\r\n", "\n")
    tree = ast.parse(source)
    edits = []
    changed = {}
    for node in tree.body:
        if not isinstance(node, ast.FunctionDef):
            continue
        start = node.lineno - 1
        body = "".join(source.splitlines(keepends=True)[start:node.end_lineno])
        revised = body
        if node.name in {"_m1_registered_source_inputs", "_m2_signed_successor_inputs"}:
            revised = revised.replace("load_json(_m2_locked_reference(ref))", "load_json(_m2_locked_reference(_m2_project_reference(ref)))")
        if node.name in {"_m1_registered_source_inputs", "_m2_source_evidence_endpoint", "_m2_signed_source_transaction_context", "_m2_source_old_read_bindings", "_m2_accepted_successor_evidence"}:
            revised = revised.replace('_m2_locked_reference(producer["input_manifest"])', '_m2_locked_reference(_m2_project_reference(producer["input_manifest"]))')
        if node.name == "_m2_signed_successor_inputs":
            revised = revised.replace('_m2_locked_reference(dossier.get("candidate_output_locks"))', '_m2_locked_reference(_m2_project_reference(dossier.get("candidate_output_locks")))')
        if node.name == "_m2_external_name_witness":
            revised = revised.replace('load_json(_m2_locked_reference({\n        key: input_ref.get(key) for key in ("path", "sha256")\n    }))', 'load_json(_m2_locked_reference(_m2_project_reference(input_ref)))')
            revised = revised.replace('load_json(_m2_locked_reference({key: ref.get(key) for key in ("path", "sha256")}))', 'load_json(_m2_locked_reference(_m2_project_reference(ref)))')
        if node.name == "_m2_source_evidence_endpoint":
            revised = revised.replace('watched.extend([producer["input_manifest"], producer["candidate_output_locks"],', 'watched.extend([_m2_project_reference(producer["input_manifest"]), _m2_project_reference(producer["candidate_output_locks"]),')
        if node.name == "_m2_source_old_read_bindings":
            revised = revised.replace('producer["input_manifest"],\n', '_m2_project_reference(producer["input_manifest"]),\n')
        if revised != body:
            edits.append((start, node.end_lineno, revised))
            changed[node.name] = (body, revised)
        if node.name == "_m2_locked_reference":
            edits.append((node.end_lineno, node.end_lineno, "\n\n" + HELPER))
    lines = source.splitlines(keepends=True)
    for start, end, revised in sorted(edits, reverse=True):
        lines[start:end] = [revised]
    candidate_source = "".join(lines)
    assert len(changed) == 7
    before_nodes = {n.name: ast.dump(n, include_attributes=False) for n in tree.body if hasattr(n, "name")}
    after_nodes = {n.name: ast.dump(n, include_attributes=False) for n in ast.parse(candidate_source).body if hasattr(n, "name")}
    assert set(after_nodes) - set(before_nodes) == {"_m2_project_reference"}
    assert {name for name in before_nodes if before_nodes[name] != after_nodes[name]} == set(changed)
    assert before_nodes["_m2_locked_reference"] == after_nodes["_m2_locked_reference"]
    candidate = types.ModuleType("private_project_reference_bytes")
    candidate.__file__ = str(path)
    sys.modules[candidate.__name__] = candidate
    exec(compile(candidate_source, str(path), "exec"), candidate.__dict__)
    p_path = ROOT / "data/nomenclature/discovery/attempts/m2-new16-successor-20261024/producer.json"
    producer = load(p_path)
    assert base.sha256_bytes(read(p_path)) == "9658B70824790284A2F3BB926EA88FD5AA848AD2F59DF4582EAE9E525D1CA636"
    candidate_root = ROOT / producer["candidate_root"]
    project_manifest = load(ROOT / producer["input_manifest"]["path"])
    nom_manifest = load(candidate_root / "nomenclature/manifest.json")
    screening = load(ROOT / nom_manifest["screening_evidence"]["path"])
    registry_path = candidate_root / "task-receipts.tsv"
    registry = rows(read(registry_path))
    by_id = {row["receipt_id"]: row for row in registry}
    pids = [row["receipt_id"] for row in registry if row["output_path"] == p_path.relative_to(ROOT).as_posix()]
    assert len(pids) == 1
    pid = pids[0]
    cids = [row["receipt_id"] for row in registry if row["review_of_receipt_id"] == pid and row["role"] == "counter-reviewer"]
    assert len(cids) == 1
    aids = [row["receipt_id"] for row in registry if row["review_of_receipt_id"] == cids[0] and row["role"] == "adjudicator" and row["status"] == "accepted"]
    assert len(aids) == 1
    new_doc = base.m2_nomenclature_snapshot_document({"acceptance_profile": base.M2_EXTERNAL_PROFILE,
        "external_screening": {"input_total": sum(len(group["input_ids"]) for group in screening["dispositions"]),
            "screening_sha256": producer["screening_sha256"], "prior_snapshot": screening["prior_snapshot"]},
        "chinese_projection_sha256": producer["chinese_projection_sha256"],
        "item_count": len(rows(read(candidate_root / "nomenclature/items.tsv")))}, producer["source_critical_sha256"],
        producer_receipt_id=pid, review_receipt_id=cids[0], adjudication_receipt_id=aids[0], dossier_path=by_id[pid]["output_path"])
    assert base.governed_subject_sha256(new_doc) == producer["subject_sha256"]
    old_doc = load(base.M2_NOMENCLATURE_SNAPSHOT_PATH)
    old_p_path = ROOT / "data/nomenclature/discovery/attempts/m2-eight-source-successor-20261023/producer.json"
    old_producer = load(old_p_path)
    old_manifest = load(ROOT / old_producer["input_manifest"]["path"])
    witness = load(ROOT / old_manifest["accepted_successor"]["source_inputs"][0]["path"])
    selected = {pid, cids[0], aids[0]}
    for package in witness["m1_packages"]:
        aid = next(row["receipt_id"] for row in registry if row["stage"] == "M1" and row["scope_id"] == package["batch_id"] and row["role"] == "adjudicator" and row["status"] == "accepted")
        cid = by_id[aid]["review_of_receipt_id"]
        selected.update((aid, cid, by_id[cid]["review_of_receipt_id"]))
    for rid in selected:
        read_paths.add((ROOT / by_id[rid]["output_path"]).resolve())
    receipts = base._pipeline_governance.validate_selected_task_receipts(selected, registry_path, workspace_root=ROOT)
    assert receipts["valid"], receipts["errors"][:4]
    protected = [ROOT / "scripts/novel_pipeline.py", base.TASK_RECEIPTS_PATH, base.M2_NOMENCLATURE_SNAPSHOT_PATH,
        base.M3_NAMING_SNAPSHOT_PATH, base.PILOT_APPROVAL_PATH, base.STYLE_FREEZE_PATH, base.GATE_PATH]
    before = {p.relative_to(ROOT).as_posix(): base.sha256_bytes(read(p)) for p in protected}
    checks = []
    def good(name, detail=None):
        checks.append({"name": name, "passed": True, **({"detail": detail} if detail is not None else {})})
    def rejects(name, action, error_type=base.PipelineError):
        try:
            action()
        except error_type as exc:
            good(name, str(exc))
        else:
            raise AssertionError("not rejected: " + name)
    rejects("original-actual-new-P-signed-inputs-fails-keys", lambda: base._m2_signed_successor_inputs(by_id[pid], new_doc, candidate_root))
    for field in ("input_manifest", "candidate_output_locks"):
        rejects("original-strict-reader-actual-" + field, lambda field=field: base._m2_locked_reference(producer[field]))

    original_locked = candidate._m2_locked_reference
    original_load = candidate.load_json
    def tracked_locked(ref):
        path = original_locked(ref)
        read_paths.add(path.resolve())
        return path
    def tracked_load(path):
        read_paths.add(path.resolve())
        return original_load(path)
    with patch.object(candidate, "_m2_locked_reference", tracked_locked), patch.object(candidate, "load_json", tracked_load):
        for label, p in (("new9658", producer), ("old7631", old_producer)):
            for field in ("input_manifest", "candidate_output_locks"):
                normalized = candidate._m2_project_reference(p[field])
                assert normalized == {key: p[field][key] for key in ("path", "sha256")}
                candidate._m2_locked_reference(normalized)
                good(label + "-" + field + "-exact-ref", p[field])
        originals, candidates = candidate._m2_signed_successor_inputs(by_id[pid], new_doc, candidate_root)
        assert len(originals) == 24 and len(candidates) == 10 and len(project_manifest["candidate_files"]) == 11
        good("actual-new-P-24-and-10-standard-plus-screening-bindings")
        endpoint, history, old_root, old_originals, watched = candidate._m2_source_evidence_endpoint(new_doc, receipts, producer["source_critical_sha256"])
        assert endpoint == old_doc and endpoint["producer_receipt_id"] == "RCP-20261023-7631"
        assert len(old_originals) == 24
        assert all(set(ref) == {"path", "sha256"} for ref in watched)
        for ref in watched:
            candidate._m2_locked_reference(ref)
        good("actual-same-source-real-PCA-to-7631-endpoint-and-exit-watch", {"new_chain": [pid, cids[0], aids[0]], "watched_occurrences": len(watched)})
        # The actual governing payload is projected from the true candidate;
        # no formal snapshot or accepted state is written for this test.
        def candidate_snapshot(path):
            if path.resolve() == base.M2_NOMENCLATURE_SNAPSHOT_PATH.resolve():
                return copy.deepcopy(new_doc)
            return tracked_load(path)
        with patch.object(candidate, "load_json", candidate_snapshot):
            assert candidate._m1_registered_source_inputs(receipts) == tuple((ROOT / ref["path"]).resolve() for ref in old_manifest["accepted_successor"]["source_inputs"])
        good("ordinary-M1-locator-consumes-true-new-governed-payload-no-formal-write")
        marker, reached = object(), []
        class StopAtRealSourceValidator(Exception):
            pass
        def stop(corpus, critical, document, endpoint_receipts, **kwargs):
            assert corpus is marker and critical == producer["source_critical_sha256"]
            assert document == old_doc and endpoint_receipts["by_id"][old_doc["producer_receipt_id"]]["status"] == "completed"
            assert kwargs["originals"] == old_originals and kwargs["candidate_root"] == old_root
            reached.append(document["producer_receipt_id"])
            raise StopAtRealSourceValidator("no source/M1 proof or bindings returned")
        reader, verify = candidate._m2_screening_evidence_reader(marker, producer["source_critical_sha256"], nom_manifest, screening, receipts,
            input_count=new_doc["input_count"], item_count=new_doc["item_count"])
        with patch.object(candidate, "_m2_source_old_read_bindings", stop):
            rejects("actual-reader-dispatch-reaches-original-source-validator", lambda: reader({"path": "build/zh-critical.txt", "sha256": witness["before_critical_sha256"]}), StopAtRealSourceValidator)
        assert reached == ["RCP-20261023-7631"]
        verify()
        ref = producer["input_manifest"]
        for name, mutation in (("bool", True), ("negative", -1), ("float", float(ref["bytes"])), ("string", str(ref["bytes"])),
                ("null", None), ("smaller", ref["bytes"] - 1), ("larger", ref["bytes"] + 1)):
            rejects("bad-byte-count-" + name, lambda mutation=mutation: candidate._m2_project_reference({**ref, "bytes": mutation}), candidate.PipelineError)
        rejects("unknown-reference-key", lambda: candidate._m2_project_reference({**ref, "other": 1}), candidate.PipelineError)
        rejects("reference-path-escape", lambda: candidate._m2_project_reference({**ref, "path": "../AGENTS.md"}), candidate.PipelineError)
        rejects("reference-hash-drift", lambda: candidate._m2_project_reference({**ref, "sha256": "0" * 64}), candidate.PipelineError)
        rejects("generic-reader-still-rejects-bytes", lambda: candidate._m2_locked_reference(ref), candidate.PipelineError)
        # Do not normalize an arbitrary source/evidence ref through a new route.
        rejects("ordinary-source-reader-still-rejects-extra-key", lambda: candidate._m2_locked_reference({**old_manifest["accepted_successor"]["source_inputs"][0], "bytes": 1}), candidate.PipelineError)
        wrong_producer = copy.deepcopy(producer)
        wrong_producer["candidate_output_locks"]["bytes"] += 1
        def bad_p(path):
            return wrong_producer if path.resolve() == p_path.resolve() else tracked_load(path)
        with patch.object(candidate, "load_json", bad_p):
            rejects("actual-signed-inputs-rejects-output-lock-size", lambda: candidate._m2_signed_successor_inputs(by_id[pid], new_doc, candidate_root), candidate.PipelineError)
        good("temporary-reader-restored", candidate._m2_project_reference(ref))
    failure_path = ROOT / "build/native-construction/root-cultural-transfer-correction-20261018/m5-new16-m2-standard-install-20261024.json"
    failure_raw = read(failure_path)
    assert base.sha256_bytes(failure_raw) == "F0B77FA795CB0A0D7AB1ACEFBEF885B7B56CBADB09471D7BF6B9CAF6C3ABEC16"
    failure = json.loads(failure_raw)
    assert failure["before"] == failure["after"]
    good("recorded-failure-24-prestate-equals-after", len(failure["before"]))
    after = {p.relative_to(ROOT).as_posix(): base.sha256_bytes(read(p)) for p in protected}
    assert before == after
    inputs = []
    for p in sorted(read_paths):
        data = p.read_bytes()
        inputs.append({"path": p.relative_to(ROOT).as_posix(), "sha256": base.sha256_bytes(data), "bytes": len(data)})
    patch_text = "".join(difflib.unified_diff(source.splitlines(keepends=True), candidate_source.splitlines(keepends=True), fromfile="a/scripts/novel_pipeline.py", tofile="b/scripts/novel_pipeline.py"))
    result = {"base_raw_sha256": BASE_SHA, "candidate_lf_sha256": base.sha256_bytes(candidate_source.encode()),
        "changed_existing_functions": sorted(changed), "new_function": "_m2_project_reference", "generic_reference_AST_unchanged": True,
        "checks": checks, "passed": len(checks), "protected_before": before, "protected_after": after,
        "actual_new_chain": [pid, cids[0], aids[0]], "source_M1_metadata_full_prechecks": 0,
        "full_QA_guard_assemble_capture_runs": 0, "formal_files_written": False}
    print(json.dumps({"patch": patch_text, "results": result, "inputs": {"schema_version": 1,
        "scope": "actual new9658 and original7631 PROJECT two-field references and signed same-source predecessor chain; no semantic full precheck", "files": inputs}}, ensure_ascii=True))


if __name__ == "__main__":
    main()
