"""Independent safe partial only: no author checks.py, guard, or full QA.

Uses actual current/old signed locator data. Exact modified branch AST is
executed for bounded negatives; a throwing sentinel stops the no-proof source
delegate. No valid proof is created and no complete manifest is claimed passed.
"""
from __future__ import annotations
import ast
import copy
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import sys
import types
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[5]
HERE = Path(__file__).resolve().parent
AUTHOR = ROOT / "build/native-construction/m3-install-compatibility-independent-sol-20261018/m5-new16-m3-inherited-m2-lineage-20261025"
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as base


def sha(raw):
    return hashlib.sha256(raw).hexdigest().upper()


def save(name, value):
    (HERE / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    reads = set()
    def raw(path):
        reads.add(path.resolve())
        return path.read_bytes()
    expected = {"PRELIMINARY.md": "2D23A7F03A04384FA00148288DF6DCF1DB5FED1DC4A40B06B819FD3DA574B435",
        "candidate.patch": "D5C81BDC6F26CF3106A60DE12896F5CA25B15D76B69983A0C666F680015D547E",
        "preliminary-input-locks.json": "B1E2D86455845100E317F9110AE4D6D903DD0E5AD01250ADB5186E224EE32CA8",
        "preliminary-output-locks.json": "8352C28B33C6DB3A90C7FCEAAC865863B20446569260F9868F115BB931000949"}
    for name, digest in expected.items():
        assert sha(raw(AUTHOR / name)) == digest, name
    counts = {}
    for name in ("preliminary-input-locks.json", "preliminary-output-locks.json"):
        entries = json.loads(raw(AUTHOR / name))["files"]
        counts[name] = len(entries)
        for entry in entries:
            data = raw(ROOT / entry["path"])
            assert sha(data) == entry["sha256"] and len(data) == entry["bytes"], entry["path"]
    source_path = ROOT / "scripts/novel_pipeline.py"
    source = raw(source_path).decode("utf-8-sig").replace("\r\n", "\n")
    lines = source.splitlines(keepends=True)
    diff = raw(AUTHOR / "candidate.patch").decode().splitlines(keepends=True)
    out, index, at = [], 0, 2
    while at < len(diff):
        match = re.fullmatch(r"@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@.*\n?", diff[at])
        assert match
        start = int(match[1]) - 1
        out.extend(lines[index:start]); index, at = start, at + 1
        while at < len(diff) and not diff[at].startswith("@@ "):
            mark, text = diff[at][0], diff[at][1:]
            if mark in " -":
                assert lines[index] == text
                index += 1
            if mark in " +":
                out.append(text)
            at += 1
    out.extend(lines[index:])
    candidate_source = "".join(out)
    assert sha(candidate_source.encode()) == "AB08E787272D8C9E7CB87A32B0F5B9FA0616878D0A8A2C7FA5B54E6429A861F8"
    before, after = ast.parse(source), ast.parse(candidate_source)
    named = lambda tree: {node.name: node for node in tree.body if isinstance(node, (ast.FunctionDef, ast.ClassDef))}
    bn, an = named(before), named(after)
    changed = sorted(name for name in bn if ast.dump(bn[name], include_attributes=False) != ast.dump(an[name], include_attributes=False))
    assert bn.keys() == an.keys() and changed == ["_m3_inherited_m2_input_sha256", "_m3_locked_package_predecessor_context"]
    # Replace only the two AST definitions back: the whole module must match.
    restored = copy.deepcopy(after)
    restored.body = [copy.deepcopy(bn[node.name]) if getattr(node, "name", None) in changed else node for node in restored.body]
    assert ast.dump(before, include_attributes=False) == ast.dump(restored, include_attributes=False)
    candidate = types.ModuleType("private_independent_lineage_partial")
    candidate.__file__ = str(source_path)
    sys.modules[candidate.__name__] = candidate
    exec(compile(candidate_source, str(source_path), "exec"), candidate.__dict__)
    tests = []
    def good(name, detail=None):
        tests.append({"name": name, "passed": True, "detail": detail})
    def reject(name, action, text=None):
        try:
            action()
        except (base.PipelineError, candidate.PipelineError) as exc:
            assert text is None or text in str(exc), (name, str(exc))
            good(name, str(exc))
        else:
            raise AssertionError("not rejected: " + name)
    good("exact-patch-syntax-and-full-module-AST-only-two-functions", changed)

    protected_paths = [source_path, base.TASK_RECEIPTS_PATH, base.M2_NOMENCLATURE_SNAPSHOT_PATH,
        base.M3_NAMING_SNAPSHOT_PATH, base.PILOT_APPROVAL_PATH, base.STYLE_FREEZE_PATH, base.GATE_PATH]
    protected_before = {path.relative_to(ROOT).as_posix(): sha(raw(path)) for path in protected_paths}
    snapshot = json.loads(raw(base.M2_NOMENCLATURE_SNAPSHOT_PATH))
    registry = list(csv.DictReader(io.StringIO(raw(base.TASK_RECEIPTS_PATH).decode("utf-8-sig")), delimiter="\t"))
    by_id = {row["receipt_id"]: row for row in registry}
    ids = {snapshot[key] for key in ("producer_receipt_id", "review_receipt_id", "adjudication_receipt_id")}
    failure_path = ROOT / "build/native-construction/root-cultural-transfer-correction-20261018/m5-new16-m3-standard-install-20261025-attempt2.json"
    failure = json.loads(raw(failure_path))
    assert failure["before_files"] == failure["after_files"]
    scope = next(re.match(r"(.*?): M3 producer item_records", error)[1] for error in failure["exception_report"]["errors"] if "inherited author: M2 evidence missing or drifted" in error)
    aid = next(row["receipt_id"] for row in registry if row["stage"] == "M3" and row["scope_id"] == scope and row["role"] == "adjudicator" and row["status"] == "accepted")
    cid = by_id[aid]["review_of_receipt_id"]; pid = by_id[cid]["review_of_receipt_id"]
    ids.update((pid, cid, aid))
    for rid in ids:
        raw(ROOT / by_id[rid]["output_path"])
    receipts = base._pipeline_governance.validate_selected_task_receipts(ids, workspace_root=ROOT)
    assert receipts["valid"], receipts["errors"]
    producer = json.loads(raw(ROOT / by_id[pid]["output_path"]))
    base_original_locked = base._m2_locked_reference
    def track_manifest_reference(ref):
        path = base_original_locked(ref)
        reads.add(path.resolve())
        return path
    with patch.object(base, "_m2_locked_reference", track_manifest_reference):
        manifest = base._m3_locked_input_manifest(producer, by_id[pid], scope)
    current_m2 = producer["final_binding_and_inheritance"]["current_M2_snapshot"]
    assert current_m2["path"] == base.M2_NOMENCLATURE_SNAPSHOT_PATH.relative_to(ROOT).as_posix()
    assert current_m2["sha256"] == snapshot["prior_snapshot"]["sha256"]
    prior = json.loads(raw(base._m2_locked_reference(snapshot["prior_snapshot"])))
    assert prior["source_critical_sha256"] == snapshot["source_critical_sha256"]
    original_locked, original_json = candidate._m2_locked_reference, candidate.load_json
    def tracked_locked(ref):
        path = original_locked(ref); reads.add(path.resolve()); return path
    def tracked_json(path):
        reads.add(path.resolve()); return original_json(path)
    def forbidden(*args, **kwargs):
        raise AssertionError("No current corpus, source/M1 precheck or guard authorized in this partial check")
    with patch.object(candidate, "_m2_locked_reference", tracked_locked), patch.object(candidate, "load_json", tracked_json), \
            patch.object(candidate, "_current_corpus_for_assembly", forbidden), patch.object(candidate, "_m2_source_old_read_bindings", forbidden), \
            patch.object(candidate, "require_m2_external_acceptance_for_m3", forbidden):
        # Immediate same-source evidence only: actual signed 0CE -> FE bytes.
        immediate, _ = candidate._m2_accepted_successor_evidence(snapshot, receipts)
        assert immediate[base.M2_NOMENCLATURE_SNAPSHOT_PATH] == raw(base._m2_locked_reference(snapshot["prior_snapshot"]))
        endpoint_data = candidate._m2_source_evidence_endpoint(snapshot, receipts, snapshot["source_critical_sha256"])
        endpoint, history, source_root, earlier, watched = endpoint_data
        assert endpoint == prior and len(earlier) == 24
        earlier_doc = json.loads(earlier[base.M2_NOMENCLATURE_SNAPSHOT_PATH])
        assert endpoint["source_critical_sha256"] != earlier_doc["source_critical_sha256"]
        good("real-current-P-immediate-prior-and-signed-source-endpoint-locators-only", {
            "current_P": snapshot["producer_receipt_id"], "immediate_P": prior["producer_receipt_id"],
            "current_sha256": sha(raw(base.M2_NOMENCLATURE_SNAPSHOT_PATH)), "prior_sha256": sha(immediate[base.M2_NOMENCLATURE_SNAPSHOT_PATH]),
            "source_original_count": len(earlier), "full_source_check_run": False})

        # Exact new statement snapshot block, with a real P's already locked
        # manifest. This is not the complete carrier/current-P confirmation.
        context = an["_m3_locked_package_predecessor_context"]
        layout = next(node for node in context.body if isinstance(node, ast.If) and node.orelse and "exact_unsigned_input_path" in ast.unparse(node.test))
        start = next(i for i, node in enumerate(layout.orelse) if isinstance(node, ast.Assign) and any(isinstance(target, ast.Name) and target.id == "snapshot_ref" for target in node.targets))
        statement_code = compile(ast.fix_missing_locations(ast.Module(body=copy.deepcopy(layout.orelse[start:]), type_ignores=[])), "<exact statement snapshot block>", "exec")
        def statement(ref, manifest_value=manifest):
            values = {**vars(candidate), "current_m2": ref, "manifest": manifest_value, "receipts": receipts}
            exec(statement_code, values)
            return values["snapshot"]
        assert statement(current_m2) == prior
        good("actual-statement-snapshot-block-resolves-only-current-P-immediate-FE", {"scope": scope, "not_full_carrier_validation": True})
        reject("statement-rejects-wrong-logical-path", lambda: statement({**current_m2, "path": "data/editorial/not-the-M2-snapshot.json"}))
        reject("statement-rejects-wrong-hash", lambda: statement({**current_m2, "sha256": "0" * 64}), "exact accepted M2 predecessor")
        reject("statement-cannot-search-older-D9-hash", lambda: statement({**current_m2, "sha256": sha(earlier[base.M2_NOMENCLATURE_SNAPSHOT_PATH])}), "exact accepted M2 predecessor")
        reject("statement-preserves-canonical-M2-manifest-hash-binding", lambda: statement(current_m2, {**manifest, "m2_snapshot_sha256": "0" * 64}), "canonical input")
        reject("statement-preserves-canonical-Chinese-projection-binding", lambda: statement(current_m2, {**manifest, "m2_chinese_projection_sha256": "0" * 64}), "canonical input")

        # Exact source-hop conditions. Reuse already-validated real locator
        # data for negative tests, never a source acceptance/proof result.
        loop = next(node for node in an["_m3_inherited_m2_input_sha256"].body if isinstance(node, ast.While))
        guards = [node for node in loop.body if isinstance(node, ast.If) and ("M3 older M2 input is not the exact signed predecessor" in ast.unparse(node) or "earlier_doc.get('source_critical_sha256') != old.get('source_critical_sha256')" == ast.unparse(node.test))]
        assert len(guards) == 2
        source_code = compile(ast.fix_missing_locations(ast.Module(body=copy.deepcopy(guards), type_ignores=[])), "<exact cross-source hop guards>", "exec")
        def source_scope(endpoint_value=endpoint_data, *, doc=earlier_doc, prior_path=None, reuse=None, evidence=None):
            values = {**vars(candidate), "snapshot": snapshot, "receipts": receipts, "old": endpoint,
                "earlier_doc": doc, "earlier": earlier, "root": source_root.relative_to(ROOT).as_posix(),
                "prior_path": prior_path or base._m2_locked_reference(endpoint["prior_snapshot"]), "_m2_acceptance_reuse": reuse,
                "_m2_source_evidence_endpoint": lambda *args: endpoint_value}
            if evidence is not None:
                values["_m2_accepted_successor_evidence"] = evidence
            exec(source_code, values)
        reject("cross-source-rejects-noncaptured-predecessor", lambda: source_scope(doc={**earlier_doc, "status": "stale"}), "exact signed predecessor")
        reject("cross-source-rejects-wrong-prior-archive-bytes", lambda: source_scope(prior_path=base.M2_NOMENCLATURE_SNAPSHOT_PATH), "exact signed predecessor")
        for name, changed_endpoint in (("endpoint", ({**endpoint, "captured_at": "independent mismatch"}, *endpoint_data[1:])),
                ("24-originals", (endpoint, history, source_root, {}, watched)),
                ("root", (endpoint, history, source_root / "wrong", earlier, watched))):
            reject("cross-source-rejects-mismatched-" + name, lambda value=changed_endpoint: source_scope(value), "signed source endpoint")
        class StopAtOriginalEvidence(Exception):
            pass
        def stop(document, historical, *, _m2_acceptance_reuse):
            assert document == endpoint and historical is history and _m2_acceptance_reuse is None
            raise StopAtOriginalEvidence("No source proof or successful evidence returned")
        try:
            source_scope(evidence=stop)
        except StopAtOriginalEvidence:
            good("no-proof-cross-source-route-must-dispatch-original-evidence-before-continuing", "throwing sentinel only")
        else:
            raise AssertionError("original evidence delegate bypassed")
        reject("real-source-endpoint-rejects-bogus-proof-without-running-guard", lambda: source_scope(reuse=(object(), object())), "cannot reuse the current guard")
        good("original-source-validator-reuse-proof-and-watched-exit-code-AST-unchanged", "No valid proof minted or source-success result returned in this process")

    protected_after = {path.relative_to(ROOT).as_posix(): sha(raw(path)) for path in protected_paths}
    assert protected_after == protected_before
    save("partial-results.json", {"task_id": "/root/m3_final_delivery_verification_sol", "status": "partial-not-final",
        "author_static_lock_counts": counts, "checks": tests, "passed": len(tests), "candidate_lf_sha256": sha(candidate_source.encode()),
        "protected_before": protected_before, "protected_after": protected_after, "source_M1_metadata_or_real_guard_calls": 0,
        "full_QA_assemble_capture_calls": 0, "author_checks_py_executed": False, "valid_proof_minted": False,
        "full_manifest_or_carrier_positive": False, "formal_files_written": False})
    reads.add(Path(__file__))
    save("partial-input-locks.json", {"schema_version": 1, "task_id": "/root/m3_final_delivery_verification_sol", "scope": "safe partial static and narrow branch checks only", "files": [
        {"path": path.relative_to(ROOT).as_posix(), "sha256": sha(path.read_bytes()), "bytes": path.stat().st_size} for path in sorted(reads)]})
    print(json.dumps({"status": "partial-not-final", "checks": len(tests), "inputs": len(reads), "guard_calls": 0}))


if __name__ == "__main__":
    main()
