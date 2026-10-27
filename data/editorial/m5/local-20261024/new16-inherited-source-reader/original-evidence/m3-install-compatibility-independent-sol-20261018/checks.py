"""Read-only narrow checks; stdout is a generated handoff, not stage QA.

No output file is written here. Candidate functions replace exact top-level
definitions in memory. Faults are temporary in-memory reader mutations only.
"""
from __future__ import annotations

import ast
import copy
import csv
import difflib
import hashlib
import io
import json
from pathlib import Path
import sys
import types
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[4]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as base

HERE = Path(__file__).resolve().parent
EXPECTED_BASE = "7DE6D8D8C2BB9BA40A0202DAF73C6D8E0F59F0CCDD782BEF0DB203F2618307B8"
read_paths: set[Path] = set()


def digest(raw):
    return hashlib.sha256(raw).hexdigest().upper()


def raw(path):
    read_paths.add(path.resolve())
    return path.read_bytes()


def load(path):
    return json.loads(raw(path))


def main():
    live_path = ROOT / "scripts/novel_pipeline.py"
    source_raw = raw(live_path)
    assert digest(source_raw) == EXPECTED_BASE
    source = source_raw.decode("utf-8-sig").replace("\r\n", "\n")
    replacements_path = HERE / "candidate-functions.py"
    replacements = raw(replacements_path).decode("utf-8")
    nodes = {node.name: node for node in ast.parse(source).body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))}
    replacement_nodes = {node.name: node for node in ast.parse(replacements).body if isinstance(node, ast.FunctionDef)}
    source_lines = source.splitlines(keepends=True)
    replacement_lines = replacements.splitlines(keepends=True)
    edits = []
    for name, node in replacement_nodes.items():
        body = "".join(replacement_lines[node.lineno - 1:node.end_lineno]) + "\n"
        if name in nodes:
            before = nodes[name]
            edits.append((before.lineno - 1, before.end_lineno, body))
        else:
            at = nodes["_m2_screening_evidence_reader"].lineno - 1
            edits.append((at, at, body + "\n\n"))
    for start, end, body in sorted(edits, reverse=True):
        source_lines[start:end] = [body]
    candidate_source = "".join(source_lines)
    candidate = types.ModuleType("private_inherited_source_candidate")
    candidate.__file__ = str(live_path)
    sys.modules[candidate.__name__] = candidate
    exec(compile(candidate_source, str(live_path), "exec"), candidate.__dict__)
    diff = "".join(difflib.unified_diff(source.splitlines(keepends=True), candidate_source.splitlines(keepends=True),
        fromfile="a/scripts/novel_pipeline.py", tofile="b/scripts/novel_pipeline.py"))
    changed = sorted(name for name in nodes if name in replacement_nodes)
    assert changed == ["_m1_registered_source_inputs", "_m2_screening_evidence_reader"]

    snapshot = load(base.M2_NOMENCLATURE_SNAPSHOT_PATH)
    registry_raw = raw(base.TASK_RECEIPTS_PATH)
    registry = list(csv.DictReader(io.StringIO(registry_raw.decode("utf-8-sig")), delimiter="\t"))
    by_id = {row["receipt_id"]: row for row in registry}
    selected_ids = {snapshot[field] for field in ("producer_receipt_id", "review_receipt_id", "adjudication_receipt_id")}
    p_row = by_id[snapshot["producer_receipt_id"]]
    producer = load(ROOT / p_row["output_path"])
    manifest_path = ROOT / producer["input_manifest"]["path"]
    manifest = load(manifest_path)
    refs = manifest["accepted_successor"]["source_inputs"]
    witness_path = ROOT / refs[0]["path"]
    witness = load(witness_path)
    for package in witness["m1_packages"]:
        aids = [row["receipt_id"] for row in registry if row["stage"] == "M1"
            and row["scope_id"] == package["batch_id"] and row["role"] == "adjudicator" and row["status"] == "accepted"]
        assert len(aids) == 1
        cid = by_id[aids[0]]["review_of_receipt_id"]
        selected_ids.update((by_id[cid]["review_of_receipt_id"], cid, aids[0]))
    assert len(selected_ids) == 15
    for rid in selected_ids:
        read_paths.add((ROOT / by_id[rid]["output_path"]).resolve())
    receipts = base._pipeline_governance.validate_selected_task_receipts(selected_ids, workspace_root=ROOT)
    assert receipts["valid"], receipts["errors"][:3]
    critical = snapshot["source_critical_sha256"]
    original_locked = candidate._m2_locked_reference
    original_load = candidate.load_json
    original_signed = candidate._m2_signed_successor_inputs

    def tracked_locked(ref):
        path = original_locked(ref)
        read_paths.add(path.resolve())
        return path

    def tracked_load(path):
        read_paths.add(path.resolve())
        return original_load(path)

    checks = []
    def passed(name, detail=None):
        checks.append({"name": name, "passed": True, **({"detail": detail} if detail else {})})

    def reject(name, action):
        try:
            action()
        except (candidate.PipelineError, KeyError, ValueError) as exc:
            passed(name, str(exc))
        else:
            raise AssertionError("not rejected: " + name)

    protected = [live_path, base.TASK_RECEIPTS_PATH, base.M2_NOMENCLATURE_SNAPSHOT_PATH,
        base.M3_NAMING_SNAPSHOT_PATH, base.PILOT_APPROVAL_PATH, base.STYLE_FREEZE_PATH,
        base.GATE_PATH, base.CHINESE_REVIEW_STATUS_PATH, ROOT / "仙逆.txt",
        *(ROOT / name for name in base.M1_ALIGNMENT_INPUT_PATHS)]
    before = {path.relative_to(ROOT).as_posix(): digest(raw(path)) for path in protected}
    with patch.object(candidate, "_m2_locked_reference", tracked_locked), patch.object(candidate, "load_json", tracked_load):
        endpoint, endpoint_receipts, candidate_root, originals, watched = candidate._m2_source_evidence_endpoint(snapshot, receipts, critical)
        assert endpoint == snapshot and endpoint_receipts is receipts
        assert len(originals) == 24 and len(candidate._m2_signed_successor_inputs(p_row, snapshot, candidate_root)[1]) == 10
        assert len(manifest["candidate_files"]) == 11  # Ten standard table/control files plus the screening JSON.
        for ref in watched:
            candidate._m2_locked_reference(ref)
        passed("actual-7631-accepted-chain-24-predecessors-11-candidates-three-source-refs", {
            "producer": endpoint["producer_receipt_id"], "watched_reference_occurrences": len(watched),
            "signed_successor_candidate_map": 10, "locked_candidate_files_including_screening": 11})
        old_locator = base._m1_registered_source_inputs(receipts)
        new_locator = candidate._m1_registered_source_inputs(receipts)
        assert old_locator == new_locator == tuple((ROOT / ref["path"]).resolve() for ref in refs)
        passed("actual-current-M1-locator-old-new-return-same-three-exact-paths")

        nomenclature_manifest = load(base.NOMENCLATURE_MANIFEST_PATH)
        screening = load(ROOT / nomenclature_manifest["screening_evidence"]["path"])
        calls = []
        class ReachedEndpoint(Exception):
            pass
        marker = object()
        def stop_at_real_source_validator(corpus, current, document, history, **kwargs):
            assert corpus is marker and current == critical
            assert candidate.governed_subject_sha256(document) == candidate.governed_subject_sha256(snapshot)
            assert all(document[key] == snapshot[key] for key in (
                "producer_receipt_id", "review_receipt_id", "adjudication_receipt_id", "source_critical_sha256"))
            assert history is receipts
            assert kwargs["originals"] == originals and kwargs["candidate_root"] == candidate_root
            calls.append(document["producer_receipt_id"])
            raise ReachedEndpoint("dispatch only; no source/M1 proof returned")
        reader, verify = candidate._m2_screening_evidence_reader(marker, critical, nomenclature_manifest, screening, receipts,
            input_count=snapshot["input_count"], item_count=snapshot["item_count"])
        with patch.object(candidate, "_m2_source_old_read_bindings", stop_at_real_source_validator):
            assert reader({"path": "build/zh-critical.txt", "sha256": critical}) == ROOT / "build/zh-critical.txt"
            passed("current-live-critical-direct-route-still-reads-current-B180")
            try:
                reader({"path": "build/zh-critical.txt", "sha256": witness["before_critical_sha256"]})
            except ReachedEndpoint:
                pass
            else:
                raise AssertionError("source validator not reached")
        assert calls == ["RCP-20261023-7631"]
        passed("historical-reader-dispatches-to-real-7631-validator-only-not-a-proof")
        verify()  # Empty because sentinel did not issue a historical read binding.

        reject("invalid-receipts", lambda: candidate._m2_source_evidence_endpoint(snapshot, {**receipts, "valid": False}, critical))
        reject("wrong-source-endpoint", lambda: candidate._m2_source_evidence_endpoint(snapshot, receipts, "0" * 64))
        reject("wrong-snapshot-subject", lambda: candidate._m2_source_evidence_endpoint({**snapshot, "item_count": snapshot["item_count"] + 1}, receipts, critical))
        reject("unaccepted-current-project", lambda: candidate._m2_source_evidence_endpoint({**snapshot, "status": "stale"}, receipts, critical))

        def load_fault(target, mutate):
            def faulty(path):
                value = tracked_load(path)
                if path.resolve() == target.resolve():
                    value = copy.deepcopy(value)
                    mutate(value)
                return value
            return faulty
        def manifest_fault(name, mutate, action=None):
            with patch.object(candidate, "load_json", load_fault(manifest_path, mutate)):
                reject(name, action or (lambda: candidate._m2_source_evidence_endpoint(snapshot, receipts, critical)))
        p_path = ROOT / p_row["output_path"]
        for name, key, value in (("wrong-actual-P-task", "task_id", "/root/not_the_actual_P"),
                ("candidate-root-escape", "candidate_root", "../escape")):
            with patch.object(candidate, "load_json", load_fault(p_path, lambda doc, key=key, value=value: doc.__setitem__(key, value))):
                reject(name, lambda: candidate._m2_source_evidence_endpoint(snapshot, receipts, critical))
        manifest_fault("missing-exact-predecessor", lambda doc: doc["accepted_successor"]["predecessor_files"].pop())
        manifest_fault("duplicate-exact-predecessor", lambda doc: doc["accepted_successor"]["predecessor_files"].append(doc["accepted_successor"]["predecessor_files"][0]))
        manifest_fault("source-inputs-null", lambda doc: doc["accepted_successor"].__setitem__("source_inputs", None))
        manifest_fault("source-inputs-duplicate", lambda doc: doc["accepted_successor"]["source_inputs"].__setitem__(1, doc["accepted_successor"]["source_inputs"][0]))
        manifest_fault("missing-source-proof-cannot-cross-D9-B180", lambda doc: doc["accepted_successor"].pop("source_inputs"))
        manifest_fault("M1-missing-source-proof-does-not-return-None", lambda doc: doc["accepted_successor"].pop("source_inputs"),
            lambda: candidate._m1_registered_source_inputs(receipts))
        manifest_fault("wrong-signed-source-input-hash", lambda doc: doc["accepted_successor"]["source_inputs"][2].__setitem__("sha256", "0" * 64))
        with patch.object(candidate, "load_json", load_fault(witness_path, lambda doc: doc.__setitem__("before_critical_sha256", "0" * 64))):
            reject("wrong-source-witness-old-endpoint", lambda: candidate._m2_source_evidence_endpoint(snapshot, receipts, critical))
        prior = snapshot["prior_snapshot"]
        def wrong_prior(ref):
            if ref == prior:
                return base.M2_NOMENCLATURE_SNAPSHOT_PATH.resolve()
            return tracked_locked(ref)
        with patch.object(candidate, "_m2_locked_reference", wrong_prior):
            reject("wrong-canonical-history-path", lambda: candidate._m2_source_evidence_endpoint(snapshot, receipts, critical))
        drift_path = ROOT / refs[0]["path"]
        def drift(ref):
            if ref == refs[0]:
                raise candidate.PipelineError("injected actual signed source witness drift")
            return tracked_locked(ref)
        with patch.object(candidate, "_m2_locked_reference", drift):
            reject("source-witness-drift", lambda: candidate._m2_source_evidence_endpoint(snapshot, receipts, critical))
        reject("no-arbitrary-path-alias", lambda: reader({"path": "../AGENTS.md", "sha256": "0" * 64}))
        reject("unrelated-evidence-drift-is-not-routed", lambda: reader({"path": "data/editorial/issues.tsv", "sha256": "0" * 64}))
        with patch.object(candidate, "M2_NOMENCLATURE_SNAPSHOT_PATH", HERE / "absent-snapshot.json"):
            assert candidate._m1_registered_source_inputs(receipts) is None
        passed("normal-no-M2-snapshot-M1-route-retains-None")
        assert candidate._m2_source_evidence_endpoint(snapshot, receipts, critical)[0] == snapshot
        passed("all-in-memory-reader-faults-restore-originals")

    standard_dir = ROOT / "build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/m5-new16-m2-standard-candidate-20261024"
    prepared = load(standard_dir / "PROJECT-input-manifest.prepared.json")
    assert digest(raw(standard_dir / "PROJECT-input-manifest.prepared.json")) == "79845B24F873A7C6CA15A6BC0BDA7A75D64CC52D7D2B0EC0463DFF2F25D54524"
    declaration = prepared["accepted_successor"]
    assert "source_inputs" not in declaration
    signed_prestate = {entry["formal_path"]: entry for entry in declaration["predecessor_files"]}
    assert len(signed_prestate) == 24
    old = signed_prestate[base.M2_NOMENCLATURE_SNAPSHOT_PATH.relative_to(ROOT).as_posix()]
    assert old["sha256"] == digest(raw(base.M2_NOMENCLATURE_SNAPSHOT_PATH))
    old_registry = signed_prestate[base.TASK_RECEIPTS_PATH.relative_to(ROOT).as_posix()]
    assert old_registry["sha256"] == digest(registry_raw)
    assert prepared["source_critical_sha256"] == critical
    passed("frozen-prepared-new16-structure-is-same-source-no-fake-migration", {
        "predecessor_count": 24, "old_snapshot_sha256": old["sha256"], "old_registry_sha256": old_registry["sha256"],
        "actual_new_P_C_A_available_or_validated": False})

    after = {path.relative_to(ROOT).as_posix(): digest(raw(path)) for path in protected}
    assert before == after
    for path in (ROOT / "scripts/pipeline_governance.py", ROOT / "AGENTS.md", ROOT / "data/governance/schema.md", ROOT / "docs/editorial/codex-governance.md"):
        raw(path)
    inputs = []
    for path in sorted(read_paths):
        if path == replacements_path:
            continue
        data = path.read_bytes()
        inputs.append({"path": path.relative_to(ROOT).as_posix(), "sha256": digest(data), "bytes": len(data)})
    result = {"scope": "accepted 7631 locator and strict existing 24/11; prepared new16 structure only; no accepted same-source successor fixture",
        "base_raw_sha256": EXPECTED_BASE, "candidate_lf_sha256": digest(candidate_source.encode("utf-8")),
        "existing_functions_changed": changed, "new_private_locator": "_m2_source_evidence_endpoint",
        "checks": checks, "passed": len(checks), "protected_before": before, "protected_after": after,
        "actual_selected_receipt_outputs": sorted(selected_ids),
        "actual_source_M1_metadata_precheck_runs": 0, "sentinel_dispatch_count": len(calls),
        "full_QA_guard_assemble_capture_runs": 0, "formal_files_written": False,
        "same_source_accepted_successor_positive": "not run: genuine new PROJECT P/C/A not supplied",
        "fault_model": "temporary in-memory decoded-object or locked-reader faults; no fixture accepted chains, no files mutated"}
    print(json.dumps({"patch": diff, "results": result, "inputs": {"schema_version": 1,
        "scope": "actual 7631 current M2/four M1 selected outputs, signed 24/11 and three source refs; frozen prepared new16 shape only", "files": inputs}}, ensure_ascii=True))


if __name__ == "__main__":
    main()
