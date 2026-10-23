"""Bounded independent PROJECT reference review; no source/M1 proof or QA.

Real new P/C/A and exact candidate payload are read, never installed. The
author's throwing dispatch sentinel is retained; no successful proof is faked.
"""
from __future__ import annotations
import ast
import contextlib
import copy
import hashlib
import io
import json
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[5]
HERE = Path(__file__).resolve().parent
AUTHOR = ROOT / "build/native-construction/m3-install-compatibility-independent-sol-20261018/m5-new16-project-reference-bytes-20261024"


def sha(raw):
    return hashlib.sha256(raw).hexdigest().upper()


def save(name, value):
    (HERE / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    expected = {"REPORT.md": "17D059E18CE9BF3011544F2232E7BCCFC8AC67E44546CD711CD273279F87679D",
        "candidate.patch": "685393F95949B7E1457F86BD33C97759355D07C2BA339102DA58C8C77742E202",
        "input-locks.json": "C88C5D7F41A9D842827EE373BFC1A10FD9E6275EAF6525022CCCA50D295555FF",
        "output-locks.json": "86D7D39D39885DB798284058E36FC30B6FB6BFE1F58F703D7B4A504484CFDFA4",
        "results.json": "A04866F75A20F54ED7CF963E6A47EF8B28EE97D6A5D41DFCE67435AD6E0DA34D"}
    paths = set()
    for name, digest in expected.items():
        path = AUTHOR / name
        assert sha(path.read_bytes()) == digest, name
        paths.add(path)
    counts = {}
    for name in ("input-locks.json", "output-locks.json"):
        entries = json.loads((AUTHOR / name).read_bytes())["files"]
        counts[name] = len(entries)
        for entry in entries:
            path = ROOT / entry["path"]
            raw = path.read_bytes()
            assert sha(raw) == entry["sha256"] and len(raw) == entry["bytes"], entry["path"]
            paths.add(path)

    check_path = AUTHOR / "checks.py"
    tree = ast.parse(check_path.read_text(encoding="utf-8"))
    main_node = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "main")
    main_node.body.insert(-1, ast.parse("CAPTURE.update(locals())").body[0])
    ast.fix_missing_locations(tree)
    env = {"__file__": str(check_path), "__name__": "independent_project_bytes_replay", "CAPTURE": {}}
    exec(compile(tree, str(check_path), "exec"), env)
    stdout = io.StringIO()
    with contextlib.redirect_stdout(stdout):
        env["main"]()
    replay = json.loads(stdout.getvalue())
    state = env["CAPTURE"]
    candidate, base = state["candidate"], env["base"]
    assert replay["results"]["passed"] == 26
    assert sha(replay["patch"].encode()) == expected["candidate.patch"]
    assert replay["results"]["candidate_lf_sha256"] == "C8944675FC1E33B9A654409DDF87F167B39FB417BCB848684F18243DCE4E4858"
    save("author-replay-results.json", replay["results"])
    paths.update(ROOT / entry["path"] for entry in replay["inputs"]["files"])

    checks = []
    def passed(name, detail=None):
        checks.append({"name": name, "passed": True, "detail": detail})
    def reject(name, fn, message=None):
        try:
            fn()
        except candidate.PipelineError as exc:
            assert message is None or message in str(exc), (name, str(exc))
            passed(name, str(exc))
        else:
            raise AssertionError("not rejected: " + name)

    ref = state["producer"]["input_manifest"]
    malformed = (("nonobject-null", None), ("nonobject-list", list(ref)),
        ("missing-path", {"sha256": ref["sha256"], "bytes": ref["bytes"]}),
        ("missing-hash", {"path": ref["path"], "bytes": ref["bytes"]}),
        ("unknown-size-alias", {"path": ref["path"], "sha256": ref["sha256"], "size": ref["bytes"]}),
        ("nonstring-path", {**ref, "path": Path(ref["path"])}),
        ("zero-not-actual-length", {**ref, "bytes": 0}),
        ("large-not-actual-length", {**ref, "bytes": 2**63}))
    for name, value in malformed:
        reject("PROJECT-reference-" + name, lambda value=value: candidate._m2_project_reference(value))
    watched = state["watched"]
    for field in ("input_manifest", "candidate_output_locks"):
        actual = state["producer"][field]
        two = {key: actual[key] for key in ("path", "sha256")}
        assert candidate._m2_project_reference(actual) == candidate._m2_project_reference(two) == two
        assert two in watched and all(set(value) == {"path", "sha256"} for value in watched)
        passed("watched-exactly-preserves-checked-with-or-without-bytes-" + field, {"normalized": two, "declared_bytes": actual["bytes"]})

    target = ROOT / ref["path"]
    raw = target.read_bytes()
    bad = raw[:-1] + bytes([raw[-1] ^ 1])
    assert len(bad) == len(raw) and sha(bad) != sha(raw)
    original_read = Path.read_bytes
    reads = []
    def second_read_drift(path):
        if path.resolve() == target.resolve():
            reads.append(path)
            return bad if len(reads) >= 2 else original_read(path)
        return original_read(path)
    with patch.object(Path, "read_bytes", second_read_drift):
        reject("same-size-second-read-drift-rejected-by-helper-hash", lambda: candidate._m2_project_reference(ref), "size or bytes drifted")
    assert len(reads) == 2
    def watched_drift(path):
        return bad if path.resolve() == target.resolve() else original_read(path)
    normalized = candidate._m2_project_reference(ref)
    with patch.object(Path, "read_bytes", watched_drift):
        reject("normalized-watched-recheck-rejects-later-same-size-drift", lambda: candidate._m2_locked_reference(normalized), "missing or drifted")

    # Actual NAME consumer with the true signed candidate governed payload in
    # a read-only snapshot view. Its path and real P/C/A/hash checks run; this
    # neither writes a captured snapshot nor calls the English-permission guard.
    original_load = candidate.load_json
    def snapshot_view(path):
        if path.resolve() == base.M2_NOMENCLATURE_SNAPSHOT_PATH.resolve():
            return copy.deepcopy(state["new_doc"])
        return original_load(path)
    with patch.object(candidate, "load_json", snapshot_view):
        names = candidate._m2_external_name_witness(snapshot_path=base.M2_NOMENCLATURE_SNAPSHOT_PATH, receipts=state["receipts"])
    expected_names_path = state["candidate_root"] / "nomenclature/name-analysis.tsv"
    expected_names = base._read_exact_tsv_rows(expected_names_path, base.NOMENCLATURE_TABLE_SCHEMAS["name-analysis"], label="actual signed candidate NAME witness")
    assert names == expected_names
    paths.add(expected_names_path)
    passed("actual-new-PCA-NAME-consumer-retains-exact-signed-candidate-witness", {"NAME_rows": len(names), "formal_snapshot_written": False})
    for field, metadata in (("input_manifest", {"unexpected": True}),
            ("candidate_output_locks", {"unexpected": True}),
            ("input_manifest", {"bytes": "23535"}),
            ("candidate_output_locks", {"bytes": None})):
        altered = copy.deepcopy(state["producer"])
        altered[field].update(metadata)
        def faulty_name_view(path, altered=altered):
            return altered if path.resolve() == state["p_path"].resolve() else snapshot_view(path)
        with patch.object(candidate, "load_json", faulty_name_view):
            reject("NAME-consumer-rejects-" + field + "-" + next(iter(metadata)),
                lambda: candidate._m2_external_name_witness(snapshot_path=base.M2_NOMENCLATURE_SNAPSHOT_PATH, receipts=state["receipts"]))
    for key, value in (("task_id", "/root/not_actual_producer"), ("subject_sha256", "0" * 64)):
        altered = copy.deepcopy(state["producer"])
        altered[key] = value
        def faulty_guard_view(path, altered=altered):
            return altered if path.resolve() == state["p_path"].resolve() else snapshot_view(path)
        with patch.object(candidate, "load_json", faulty_guard_view):
            reject("NAME-original-producer-guard-retained-" + key,
                lambda: candidate._m2_external_name_witness(snapshot_path=base.M2_NOMENCLATURE_SNAPSHOT_PATH, receipts=state["receipts"]), "accepted Chinese projection")

    # Old 7631 has neither optional size field. Compare the whole original
    # signed-input interface, not a synthetic accepted chain or validator.
    old_row = state["history"]["by_id"][state["old_doc"]["producer_receipt_id"]]
    old_args = (old_row, state["old_doc"], state["old_root"])
    assert base._m2_signed_successor_inputs(*old_args) == candidate._m2_signed_successor_inputs(*old_args)
    passed("old-no-bytes-whole-signed-input-interface-24-and-10-unchanged")

    before_nodes = {node.name: node for node in ast.parse(state["source"]).body if isinstance(node, (ast.FunctionDef, ast.ClassDef))}
    after_nodes = {node.name: node for node in ast.parse(state["candidate_source"]).body if isinstance(node, (ast.FunctionDef, ast.ClassDef))}
    expected_calls = {"_m1_registered_source_inputs": 2, "_m2_external_name_witness": 2,
        "_m2_source_evidence_endpoint": 3, "_m2_signed_successor_inputs": 2,
        "_m2_signed_source_transaction_context": 1, "_m2_source_old_read_bindings": 2,
        "_m2_accepted_successor_evidence": 1}
    actual_calls = {name: sum(isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "_m2_project_reference" for node in ast.walk(after_nodes[name])) for name in expected_calls}
    assert actual_calls == expected_calls and sum(actual_calls.values()) == 13
    class UnwrapAdapter(ast.NodeTransformer):
        def visit_Call(self, node):
            self.generic_visit(node)
            return node.args[0] if isinstance(node.func, ast.Name) and node.func.id == "_m2_project_reference" else node
    for name in expected_calls.keys() - {"_m2_external_name_witness"}:
        unwrapped = UnwrapAdapter().visit(copy.deepcopy(after_nodes[name]))
        assert ast.dump(unwrapped, include_attributes=False) == ast.dump(before_nodes[name], include_attributes=False), name
    for before_stmt, after_stmt in zip(before_nodes["_m2_external_name_witness"].body, after_nodes["_m2_external_name_witness"].body, strict=True):
        # Only these two assignment expressions changed; all real guards are exact.
        if isinstance(before_stmt, ast.Assign) and any(isinstance(target, ast.Name) and target.id in {"input_manifest", "locks"} for target in before_stmt.targets):
            continue
        assert ast.dump(before_stmt, include_attributes=False) == ast.dump(after_stmt, include_attributes=False)
    changed = sorted(name for name in before_nodes if ast.dump(before_nodes[name], include_attributes=False) != ast.dump(after_nodes[name], include_attributes=False))
    assert changed == sorted(expected_calls)
    assert set(after_nodes) - set(before_nodes) == {"_m2_project_reference"}
    passed("seven-functions-thirteen-adapters-only-all-original-guards-and-rest-of-module-unchanged", actual_calls)
    assert target.read_bytes() == raw
    assert candidate._m2_project_reference(ref) == normalized
    after = {path: sha((ROOT / path).read_bytes()) for path in replay["results"]["protected_before"]}
    assert after == replay["results"]["protected_before"]
    save("independent-results.json", {"task_id": "/root/m3_final_delivery_verification_sol", "author_locks_verified": counts,
        "author_checks_passed": 26, "independent_checks_passed": len(checks), "checks": checks,
        "actual_new_PCA": replay["results"]["actual_new_chain"], "source_M1_metadata_full_prechecks": 0,
        "full_QA_guard_assemble_capture_runs": 0, "formal_files_written": False, "protected_after": after,
        "boundary": "Actual frozen candidate governed payload in read-only views, not an installed/accepted formal snapshot; dispatch sentinel throws with no proof returned."})
    paths.update((check_path, Path(__file__)))
    save("input-locks.json", {"schema_version": 1, "task_id": "/root/m3_final_delivery_verification_sol", "files": [
        {"path": path.relative_to(ROOT).as_posix(), "sha256": sha(path.read_bytes()), "bytes": path.stat().st_size} for path in sorted(paths)]})
    print(json.dumps({"author": 26, "independent": len(checks), "inputs": len(paths), "protected_unchanged": True}))


if __name__ == "__main__":
    main()
