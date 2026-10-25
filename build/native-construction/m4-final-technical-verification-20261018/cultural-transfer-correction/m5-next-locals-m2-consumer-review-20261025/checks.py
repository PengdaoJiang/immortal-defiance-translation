"""Bounded independent real local helpers, not full QA/guard/installation.

Author43 checks are replayed with outputs redirected here. A private read-only
poststate uses the actual new P/C/A, candidate bytes and standard snapshot/NAME
pure functions. No candidate output, receipt, source or formal file is changed.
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
AUTHOR = ROOT / "build/native-construction/m3-install-compatibility-independent-sol-20261018/m5-next-locals-m2-consumer-20261025/compatibility-candidate"


def sha(raw):
    return hashlib.sha256(raw).hexdigest().upper()


def save(name, value):
    (HERE / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    expected = {"REPORT.md": "1EA9CF6D90EA441FEAF2F3A8BE12A83F8143416F5A18E12AD48E49555ECFD0D8",
        "candidate.patch": "DA5350A5D292E82BB4DAB17E282004EADFA31BAE359A0811918F5AC8239B1714",
        "input-locks.json": "D1B5B0498EC10097F01D3BB2E10432A529C030E732BAF77D809ED738420F6AD5",
        "output-locks.json": "12F46594204A0AEA1558EA89C6B6D5E0AFA68115656D9EE1AE84FF30495B450D"}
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
    path = AUTHOR / "checks.py"
    tree = ast.parse(path.read_text(encoding="utf-8"))
    class PrivateOutputs(ast.NodeTransformer):
        def visit_BinOp(self, node):
            self.generic_visit(node)
            if isinstance(node.left, ast.Name) and node.left.id == "HERE" and isinstance(node.right, ast.Constant) and node.right.value == "candidate.patch":
                node.left = ast.Name(id="AUTHOR", ctx=ast.Load())
            return node
        def visit_Assign(self, node):
            self.generic_visit(node)
            if any(isinstance(target, ast.Name) and target.id == "root_after" for target in node.targets):
                node.value = ast.parse("AUTHOR.parent", mode="eval").body
            return node
    tree = PrivateOutputs().visit(tree)
    main_node = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "main")
    main_node.body.insert(-1, ast.parse("CAPTURE.update(locals())").body[0])
    ast.fix_missing_locations(tree)
    env = {"__file__": str(path), "__name__": "independent_next_locals_consumer_replay", "CAPTURE": {}, "AUTHOR": AUTHOR}
    exec(compile(tree, str(path), "exec"), env)
    env["HERE"] = HERE
    with contextlib.redirect_stdout(io.StringIO()):
        env["main"]()
    state = env["CAPTURE"]
    replay = json.loads((HERE / "results.json").read_bytes())
    assert replay["passed"] == 43 and replay["failed"] == 0
    assert replay["candidate_LF"] == "7D428028D3646EAED441D9566F56A4451E0BDA86B0D45609607203F304FC5254"
    p, probe = state["p"], env["probe"]
    checks = []
    def good(name, detail=None):
        checks.append({"name": name, "passed": True, "detail": detail})
    def call(group, tables=None):
        return state["call"](group, tables)
    def reject(name, group, tables=None, expected_text=None):
        members, errors = call(group, tables)
        assert not members and errors and (expected_text is None or any(expected_text in error for error in errors)), (name, errors)
        good(name, errors)
    ap = state["ap"]
    for value, name in ((None, "null"), ([], "array"), ({"producer_task_id": ap["inherited_chain"]["producer"]["task_id"], "outputs": None}, "outputs-null")):
        assert not state["reachable"](value)
        good("AP-invalid-manifest-shape-" + name + "-cannot-promote-scope")
    bad = copy.deepcopy(state["lock_doc"])
    bad["outputs"].append({"path": state["target"]["path"], "sha256": "0" * 64})
    assert not state["reachable"](bad)
    good("AP-duplicate-target-path-even-different-hash-rejected")
    # Exact matching field is required; a generic files manifest is not an outputs lock.
    bad = copy.deepcopy(state["lock_doc"]); bad["files"] = bad.pop("outputs")
    assert not state["reachable"](bad)
    good("AP-other-manifest-layout-not-silently-used")

    honger = state["honger"]
    for field in ("literal_elements", "disclosure_constraint"):
        tables = copy.deepcopy(state["tables"])
        row = next(row for row in tables["name-analysis"] if row["name_analysis_id"] == "NAME-000996")
        row[field] += " independent negative"
        group = copy.deepcopy(honger); state["reproject"](group, tables)
        reject("NAME-non-M3-" + field + "-drift-rejected", group, tables, "exact accepted M2 witness")
    tables = copy.deepcopy(state["tables"])
    next(row for row in tables["name-analysis"] if row["name_analysis_id"] == "NAME-000996")["status"] = "reviewed"
    group = copy.deepcopy(honger); group["inherited_chain"]["members"][0]["name_analysis_ids"] = []
    state["reproject"](group, tables)
    reject("NAME-original-required-reviewed-member-cannot-be-omitted", group, tables, "membership differs")
    real_witness = p._m2_external_name_witness
    def superseded_witness(**kwargs):
        rows = real_witness(**kwargs)
        for row in rows:
            if row["name_analysis_id"] == "NAME-000996":
                row["status"] = "superseded"
        return rows
    with patch.object(p, "_m2_external_name_witness", superseded_witness):
        reject("NAME-old-superseded-witness-cannot-be-revived", honger, expected_text="exact accepted M2 witness")

    # Actual standard post-write read domain, simulated read-only in memory.
    # Build the document with the unchanged public pure function and actual P.
    # Never mint a guard proof or invent future literary acceptance.
    actual_p = state["real_p"]
    registry_rows = probe.tsv(probe.CANDIDATE / "task-receipts.tsv")
    by_id = {row["receipt_id"]: row for row in registry_rows}
    producer_path = ROOT / "data/nomenclature/discovery/attempts/m2-next-locals-successor-20261025/producer.json"
    pr = next(row for row in registry_rows if row["output_path"] == producer_path.relative_to(ROOT).as_posix())
    cr = next(row for row in registry_rows if row["review_of_receipt_id"] == pr["receipt_id"] and row["role"] == "counter-reviewer")
    ar = next(row for row in registry_rows if row["review_of_receipt_id"] == cr["receipt_id"] and row["role"] == "adjudicator" and row["status"] == "accepted")
    candidate_manifest = probe.doc(probe.CANDIDATE / "nomenclature/manifest.json")
    screening = probe.doc(ROOT / candidate_manifest["screening_evidence"]["path"])
    doc = p.m2_nomenclature_snapshot_document({"acceptance_profile": p.M2_EXTERNAL_PROFILE,
        "external_screening": {"input_total": sum(len(group["input_ids"]) for group in screening["dispositions"]),
            "screening_sha256": actual_p["screening_sha256"], "prior_snapshot": screening["prior_snapshot"]},
        "chinese_projection_sha256": actual_p["chinese_projection_sha256"], "item_count": len(state["tables"]["items"])},
        actual_p["source_critical_sha256"], producer_receipt_id=pr["receipt_id"], review_receipt_id=cr["receipt_id"],
        adjudication_receipt_id=ar["receipt_id"], dossier_path=pr["output_path"])
    assert p.governed_subject_sha256(doc) == actual_p["subject_sha256"]
    actual_registry = (probe.CANDIDATE / "task-receipts.tsv").read_bytes()
    original_registry = p.TASK_RECEIPTS_PATH.read_bytes()
    old_doc = p.load_json(p.M2_NOMENCLATURE_SNAPSHOT_PATH)
    old_ids = [old_doc[key] for key in ("producer_receipt_id", "review_receipt_id", "adjudication_receipt_id")]
    old_receipts = p._pipeline_governance.validate_selected_task_receipts(old_ids, receipt_path=p.TASK_RECEIPTS_PATH, workspace_root=ROOT)
    assert old_receipts["valid"]
    old_names = real_witness(snapshot_path=p.M2_NOMENCLATURE_SNAPSHOT_PATH, receipts=old_receipts)
    current_names = probe.tsv(p.NOMENCLATURE_DIR / "name-analysis.tsv")
    spliced = p._m2_successor_name_splice(current_names, old_names, state["tables"]["name-analysis"])
    current_row = next(row for row in current_names if row["name_analysis_id"] == "NAME-000996")
    spliced_row = next(row for row in spliced if row["name_analysis_id"] == "NAME-000996")
    assert all(spliced_row[field] == current_row[field] for field in p.M2_NAME_ENGLISH_FIELDS)
    new_snapshot_bytes = (json.dumps(doc, ensure_ascii=False, indent=2) + "\n").encode()
    original_open = Path.open
    selections = []
    select_real = p._pipeline_governance.validate_selected_task_receipts
    def observed_select(ids, **kwargs):
        result = select_real(ids, **kwargs)
        selections.append({"ids": list(ids), "valid": result["valid"], "covered": result.get("validated_output_receipt_ids"), "errors": result["errors"]})
        return result
    @contextlib.contextmanager
    def formal_view(snapshot_bytes, registry_bytes):
        bindings = {p.M2_NOMENCLATURE_SNAPSHOT_PATH.resolve(): snapshot_bytes, p.TASK_RECEIPTS_PATH.resolve(): registry_bytes}
        def opened(path, mode="r", *args, **kwargs):
            value = bindings.get(path.resolve())
            if value is None:
                return original_open(path, mode, *args, **kwargs)
            if mode not in {"r", "rt", "rb"}:
                raise p.PipelineError("independent formal simulation is read-only")
            return io.BytesIO(value) if "b" in mode else io.StringIO(value.decode(kwargs.get("encoding") or "utf-8"))
        with patch.object(Path, "open", opened):
            yield
    with patch.object(p._pipeline_governance, "validate_selected_task_receipts", observed_select):
        with formal_view(new_snapshot_bytes, actual_registry):
            selected = p._pipeline_governance.validate_selected_task_receipts([pr["receipt_id"], cr["receipt_id"], ar["receipt_id"]], receipt_path=p.TASK_RECEIPTS_PATH, workspace_root=ROOT)
            assert selected["valid"], selected["errors"]
            m2_view = p._m2_external_accepted_name_view(spliced, snapshot_path=p.M2_NOMENCLATURE_SNAPSHOT_PATH, receipts=selected)
            tables = {**state["tables"], "name-analysis": m2_view}
            members, errors = call(honger, tables)
            assert not errors and set(members) == set(honger["item_ids"]), errors
            assert next(row for row in m2_view if row["name_analysis_id"] == "NAME-000996")["status"] == "proposed"
        good("actual-new-PCA-readonly-poststate-selects-new-formal-chain-and-standard-NAME-view", {
            "new_chain": [pr["receipt_id"], cr["receipt_id"], ar["receipt_id"]], "old_chain": old_ids,
            "selected_calls": selections, "real_formal_installation": False})
        # A new snapshot with the old registry cannot fall back to a closed or absent row.
        with formal_view(new_snapshot_bytes, original_registry):
            reject("poststate-new-snapshot-with-old-registry-fails-closed", honger, expected_text="current accepted PROJECT")
        # Conversely candidate registry closes old7684; retaining old snapshot does not revive it.
        with formal_view(p.M2_NOMENCLATURE_SNAPSHOT_PATH.read_bytes(), actual_registry):
            reject("candidate-closed-old-chain-cannot-be-used-as-current", honger, expected_text="current accepted PROJECT")

    # Entire unchanged outer current-record guard remains responsible for token
    # navigation changes. Author43 exercises actual C and A records separately.
    node = next(node for node in ast.walk(state["new_tree"]) if isinstance(node, ast.For) and isinstance(node.target, ast.Name) and node.target.id == "token")
    token_code = compile(ast.fix_missing_locations(ast.Module(body=[copy.deepcopy(node)], type_ignores=[])), "<exact token loop>", "exec")
    for text in ("甲E27乙", "E27-extra", "E270"):
        values = {"tokens": ["E27"], "scope": {"original_member_token": "E27"}, "selected": text,
            "boundary": r"[\w-]", "re": p.re, "PipelineError": p.PipelineError}
        try:
            exec(token_code, values)
        except p.PipelineError:
            pass
        else:
            raise AssertionError("ASCII boundary was loosened: " + text)
    good("ASCII-proposal-key-boundaries-still-reject-CJK-adjacency-hyphen-and-numeric-prefix")
    before_tree, after_tree = ast.parse(state["before"]), ast.parse(state["after"])
    before_helper = next(node for node in before_tree.body if isinstance(node, ast.FunctionDef) and node.name == "_validate_m2_external_inherited_chain")
    after_tree.body = [copy.deepcopy(before_helper) if isinstance(node, ast.FunctionDef) and node.name == before_helper.name else node for node in after_tree.body]
    assert ast.dump(before_tree, include_attributes=False) == ast.dump(after_tree, include_attributes=False)
    assert "Unicode boundaries also reject a short Chinese substring" in state["after"]
    good("whole-module-only-one-helper-changed-and-stale-nearby-comment-identified")
    assert state["protected"] == {path: sha((ROOT / path).read_bytes()) for path in state["protected"]}
    assert sha((ROOT / "scripts/pipeline_governance.py").read_bytes()) == "02E9D7FDF5AE60B1FB090219F3CA8939879BD50AEEE991210E9DAC3B18F3E853"
    good("formal24-plus-code-and-root-governance-successor-unchanged")
    paths.update(ROOT / path for path in probe.READS)
    paths.add(Path(__file__))
    save("independent-results.json", {"task_id": "/root/m3_final_delivery_verification_sol", "author_locks_verified": counts,
        "author_checks_replayed": 43, "independent_checks_passed": len(checks), "checks": checks,
        "actual_helper_scope": "eight real inherited groups; 003416 has no chain and was not called", "readonly_poststate_only": True,
        "full_validator_guard_QA_assembly_capture_calls": 0, "formal_Git_literary_writes": False,
        "comment_suggestion": "Replace old Unicode-boundary rejects short Chinese substring comment with ASCII/key boundary versus exact CJK navigation distinction; no semantic code fix identified."})
    save("input-locks.json", {"schema_version": 1, "task_id": "/root/m3_final_delivery_verification_sol", "files": [
        {"path": path.relative_to(ROOT).as_posix(), "sha256": sha(path.read_bytes()), "bytes": path.stat().st_size} for path in sorted(paths)]})
    print(json.dumps({"author_checks": 43, "independent_checks": len(checks), "inputs": len(paths), "poststate_readonly": True}))


if __name__ == "__main__":
    main()
