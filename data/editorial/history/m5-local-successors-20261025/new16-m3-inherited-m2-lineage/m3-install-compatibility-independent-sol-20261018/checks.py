"""One authorized real current-M2 guard, bounded M3 consumers, no assembly.

The guard is called at most once. Its real proof stays in this process and is
never serialized. Post-guard checks record exceptions instead of retrying it.
"""
from __future__ import annotations
from collections import Counter, defaultdict
import copy
import csv
from datetime import datetime, timezone
import importlib.util
import io
import json
from pathlib import Path
import re
import sys
import time
import traceback
import types
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[4]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as base
spec = importlib.util.spec_from_file_location("private_lineage_edits", HERE / "edits.py")
edits = importlib.util.module_from_spec(spec)
spec.loader.exec_module(edits)

reads = {ROOT / "scripts/novel_pipeline.py", ROOT / "scripts/pipeline_governance.py",
    ROOT / "scripts/m3_m2_validation_reuse.py", ROOT / "scripts/m2_recall_projection.py",
    ROOT / "scripts/m2_recovery_successor.py", ROOT / "AGENTS.md", ROOT / "data/governance/schema.md"}
def read(path):
    reads.add(path.resolve())
    return path.read_bytes()
def load(path):
    return json.loads(read(path))
def rows(raw):
    return list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig")), delimiter="\t"))
def now():
    return datetime.now(timezone.utc).isoformat()


def main():
    source, _ = edits.build()
    candidate = types.ModuleType("private_m3_m2_lineage")
    candidate.__file__ = str(ROOT / "scripts/novel_pipeline.py")
    sys.modules[candidate.__name__] = candidate
    exec(compile(source, candidate.__file__, "exec"), candidate.__dict__)
    failure_path = ROOT / "build/native-construction/root-cultural-transfer-correction-20261018/m5-new16-m3-standard-install-20261025-attempt2.json"
    failure_raw = read(failure_path)
    assert base.sha256_bytes(failure_raw) == "DDA856A8854689C7D8578514EBC51E8CE47C4E1144BD9AA079BFB7F21B6447D8"
    failure = json.loads(failure_raw)
    report = failure["exception_report"]
    assert failure["before_files"] == failure["after_files"]
    assert len(report["errors"]) == 3679 and len(report["warnings"]) == 2625
    classified = Counter()
    carrier_indices = defaultdict(list)
    enpr_lines, rend_lines = [], []
    for error in report["errors"]:
        if "older M2 input is not the exact same-source" in error:
            classified["manifest_primary"] += 1
        elif "producer input_manifest_sha256 must be" in error:
            classified["manifest_hash_followup"] += 1
        elif "inherited author: M2 evidence missing or drifted" in error:
            classified["carrier_snapshot_primary"] += 1
            match = re.match(r"(.*?): M3 producer item_records\[(\d+)\]", error)
            assert match
            carrier_indices[match[1]].append(int(match[2]))
        elif "promotion_representation.producer_task_id" in error:
            classified["carrier_author_followup"] += 1
        elif "conditional_carrier.producer_task_id" in error:
            classified["carrier_conditional_followup"] += 1
        elif "verified English precedent requires" in error:
            classified["ENPR_qualification"] += 1
            enpr_lines.append(int(error.split(":")[1]))
        elif "task receipt stage or scope does not match" in error:
            assert error.startswith("data/nomenclature/rendering-candidates.tsv:")
            classified["REND_scope"] += 1
            rend_lines.append(int(error.split(":")[1]))
        else:
            classified["summary_followup"] += 1
    assert dict(classified) == {"manifest_primary": 16, "manifest_hash_followup": 16,
        "carrier_snapshot_primary": 8, "carrier_author_followup": 8, "carrier_conditional_followup": 1,
        "ENPR_qualification": 273, "REND_scope": 3355, "summary_followup": 2}
    parent = ROOT / "build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/m5-new16-m3-install-ready-20261025"
    bindings = {entry["path"]: entry for entry in load(parent / "candidate-bindings.json")["bindings"]}
    def bound_table(logical):
        ref = bindings[logical]
        data = read(ROOT / ref["storage_path"])
        assert base.sha256_bytes(data) == ref["sha256"]
        return rows(data)
    tables = {name: bound_table(f"data/nomenclature/{name}.tsv") for name in base.NOMENCLATURE_TABLE_SCHEMAS}
    sources = {row["source_id"]: row for row in bound_table("data/research/sources.tsv")}
    termbase_tables = {name: bound_table(f"data/termbase/{name}.tsv") for name in base.TERMBASE_TABLE_SCHEMAS}
    items = {row["item_id"]: row for row in tables["items"]}
    registry_path = parent / "successor-registry.tsv"
    registry = rows(read(registry_path))
    registry_by_id = {row["receipt_id"]: row for row in registry}
    live_registry = rows(read(base.TASK_RECEIPTS_PATH))
    old_scopes = {row["scope_id"] for row in live_registry if row["stage"] == "M3"
        and row["role"] == "adjudicator" and row["status"] == "accepted" and row["scope_id"].startswith("M3-N2N4-")}
    assert len(old_scopes) == 18
    selected_ids = set()
    package = {}
    by_item_record = {}
    for scope in sorted(old_scopes):
        dossier_rows = [row for row in tables["dossiers"] if row["research_batch_id"] == scope and row["stage"] == "M3" and row["status"] == "accepted"]
        common = {(row["producer_receipt_id"], row["review_receipt_id"], row["adjudication_receipt_id"], row["dossier_path"]) for row in dossier_rows}
        assert len(common) == 1
        pid, cid, aid, path = common.pop()
        selected_ids.update((pid, cid, aid))
        producer = load(ROOT / path)
        assert base.sha256_bytes(read(ROOT / path)) == registry_by_id[pid]["output_sha256"]
        members = sorted({row["item_id"] for row in dossier_rows})
        assert set(members) == {row["item_id"] for row in producer["item_records"]}
        package[scope] = {"producer": producer, "producer_receipt": registry_by_id[pid],
            "review_receipt": registry_by_id[cid], "adjudication_receipt": registry_by_id[aid], "members": members}
        by_item_record.update({row["item_id"]: (scope, row) for row in producer["item_records"]})
    snapshot = load(base.M2_NOMENCLATURE_SNAPSHOT_PATH)
    selected_ids.update(snapshot[field] for field in ("producer_receipt_id", "review_receipt_id", "adjudication_receipt_id"))
    # Actual original source endpoint refs, no new source contract or acceptance.
    source_p = load(ROOT / "data/nomenclature/discovery/attempts/m2-eight-source-successor-20261023/producer.json")
    source_input = load(ROOT / source_p["input_manifest"]["path"])
    witness = load(ROOT / source_input["accepted_successor"]["source_inputs"][0]["path"])
    for value in witness["m1_packages"]:
        aid = next(row["receipt_id"] for row in registry if row["stage"] == "M1" and row["scope_id"] == value["batch_id"] and row["role"] == "adjudicator" and row["status"] == "accepted")
        cid = registry_by_id[aid]["review_of_receipt_id"]
        selected_ids.update((aid, cid, registry_by_id[cid]["review_of_receipt_id"]))
    for rid in selected_ids:
        reads.add((ROOT / registry_by_id[rid]["output_path"]).resolve())
    receipts = base._pipeline_governance.validate_selected_task_receipts(selected_ids, registry_path, workspace_root=ROOT)
    assert receipts["valid"], receipts["errors"][:3]
    assert len(selected_ids) == 69
    protected_paths = [ROOT / entry for entry in failure["before_files"]]
    before = {p.relative_to(ROOT).as_posix(): base.sha256_bytes(read(p)) for p in protected_paths}
    before["scripts/novel_pipeline.py"] = base.sha256_bytes(read(ROOT / "scripts/novel_pipeline.py"))
    checks = []
    def check(name, action):
        try:
            detail = action()
            checks.append({"name": name, "passed": True, "detail": detail})
        except Exception as exc:
            checks.append({"name": name, "passed": False, "exception": f"{type(exc).__name__}: {exc}", "traceback": traceback.format_exc()[-3500:]})
    def reject(action, contains=None):
        try:
            action()
        except (base.PipelineError, candidate.PipelineError, ValueError, KeyError) as exc:
            if contains:
                assert contains in str(exc), str(exc)
            return str(exc)
        raise AssertionError("unexpectedly accepted")
    indexed = {name: defaultdict(list) for name in ("forms", "chinese-origins", "name-analysis")}
    for name, groups in indexed.items():
        for row in tables[name]:
            groups[row["item_id"]].append(row)
    for scope, value in package.items():
        value["item_inputs"] = [{"item_id": item_id, "m2_item_subject_sha256": base.nomenclature_item_subject_sha256(item_id, "M2", item_owners=items,
            tables={name: groups[item_id] for name, groups in indexed.items()})} for item_id in value["members"]]
        value["manifest"] = base._m3_locked_input_manifest(value["producer"], value["producer_receipt"], scope)
    manifest_scopes = sorted(old_scopes - set(carrier_indices))
    assert len(manifest_scopes) == 16
    def call_manifest(module, scope, reuse=None, item_inputs=None):
        value = package[scope]
        return module._m3_inherited_m2_input_sha256(producer=value["producer"], producer_receipt=value["producer_receipt"],
            review_receipt=value["review_receipt"], adjudication_receipt=value["adjudication_receipt"], batch_id=scope,
            item_inputs=item_inputs if item_inputs is not None else value["item_inputs"], receipts=receipts,
            snapshot_path=base.M2_NOMENCLATURE_SNAPSHOT_PATH, tables=tables, research_source_metadata=sources,
            _m2_acceptance_reuse=reuse)
    # Current M2's immediate hop is same-source, so this baseline reaches the
    # exact historical failure without a source guard or synthetic proof.
    check("original-real-manifest-failure", lambda: reject(lambda: call_manifest(base, manifest_scopes[0]), "exact same-source signed predecessor"))
    original_locked = candidate._m2_locked_reference
    original_json = candidate.load_json
    def tracked_locked(ref):
        path = original_locked(ref)
        reads.add(path.resolve())
        return path
    def tracked_json(path):
        reads.add(path.resolve())
        return original_json(path)
    contexts = {}
    with patch.object(candidate, "_m2_locked_reference", tracked_locked), patch.object(candidate, "load_json", tracked_json):
        for scope in carrier_indices:
            value = package[scope]
            check("original-carrier-snapshot-failure-" + scope, lambda value=value: reject(lambda: base._m3_locked_inherited_item_context(value["producer"], value["producer_receipt"], receipts, registry_path), "M2 evidence missing or drifted"))
            def context_check(scope=scope, value=value):
                contexts[scope] = candidate._m3_locked_inherited_item_context(value["producer"], value["producer_receipt"], receipts, registry_path)
                return {"scope": scope, "changed_item_ids": sorted(contexts[scope]["changed_item_ids"])}
            check("actual-carrier-context-" + scope, context_check)
            for index in carrier_indices[scope]:
                record = value["producer"]["item_records"][index]
                def carrier_check(record=record, scope=scope, value=value):
                    declaration = record["n4_system_review"]["promotion_representation"]
                    author = candidate._m3_inherited_item_carrier_author(contexts[scope], record, ("n4_system_review", "promotion_representation"), declaration["producer_task_id"])
                    errors = candidate._validate_m3_promotion_representation(declaration, item=items[record["item_id"]],
                        approved_renderings=[row for row in tables["rendering-candidates"] if row["item_id"] == record["item_id"] and row["status"] == "approved"],
                        termbase_tables=termbase_tables, producer_task_id=author, label="actual inherited carrier", nomenclature_tables=tables,
                        item_record=record, producer_attachments=value["producer"].get("attachments"))
                    assert not errors, errors
                    return {"item_id": record["item_id"], "real_inherited_author": author}
                check("actual-carrier-item-" + record["item_id"], carrier_check)
        # Relate every downstream row to its exact actually signed package.
        enpr = tables["english-precedents"]
        actual_enpr = [enpr[line - 2] for line in enpr_lines]
        assert len(actual_enpr) == 273
        for row in actual_enpr:
            scope, record = by_item_record[row["item_id"]]
            n2 = record["n2_correspondence"]
            assert scope in manifest_scopes and n2["disposition"] == "proper-name-pinyin-route"
            assert row["evidence_type"] == "analytical-equivalent" and row["source_id"] in n2["source_ids"]
            assert base._is_chinese_orthographic_reference(sources[row["source_id"]])
        checks.append({"name": "all273-source-errors-map-to-signed-orthographic-routes-of-failed-packages", "passed": True, "detail": len(actual_enpr)})
        actual_rend = [tables["rendering-candidates"][line - 2] for line in rend_lines]
        assert len(actual_rend) == 3355
        for row in actual_rend:
            scope, _ = by_item_record[row["item_id"]]
            assert not base.validate_task_receipt_role(receipts, receipt_id=row["review_receipt_id"], role="counter-reviewer", stage="M3", scope_id=scope, allowed_statuses={"completed"})
        checks.append({"name": "all3355-REND-actual-receipts-have-correct-old-package-scope", "passed": True, "detail": len(actual_rend)})
        scope = next(iter(carrier_indices))
        value = package[scope]
        for kind in ("wrong-snapshot-hash", "wrong-snapshot-path"):
            damaged = copy.deepcopy(value["producer"])
            damaged["final_binding_and_inheritance"]["current_M2_snapshot"]["sha256" if kind.endswith("hash") else "path"] = "0" * 64 if kind.endswith("hash") else "data/editorial/not-the-M2-snapshot.json"
            check(kind, lambda damaged=damaged: reject(lambda: candidate._m3_locked_inherited_item_context(damaged, value["producer_receipt"], receipts, registry_path)))
        record = value["producer"]["item_records"][carrier_indices[scope][0]]
        declaration = record["n4_system_review"]["promotion_representation"]
        check("wrong-carrier-author", lambda: reject(lambda: candidate._m3_inherited_item_carrier_author(contexts[scope], record, ("n4_system_review", "promotion_representation"), "/root/not_the_author")))
        changed_record = copy.deepcopy(record)
        changed_record["selected_rendering_id"] = "REND-999999"
        check("changed-carrier-record", lambda: reject(lambda: candidate._m3_inherited_item_carrier_author(contexts[scope], changed_record, ("n4_system_review", "promotion_representation"), declaration["producer_task_id"])))

        # Exactly one expensive, genuine guard. No catch/retry or persisted proof.
        code_paths = (ROOT / "scripts/novel_pipeline.py", ROOT / "scripts/pipeline_governance.py",
            ROOT / "scripts/m2_recall_projection.py", ROOT / "scripts/m2_recovery_successor.py")
        version_before = base.m3_m2_snapshot_binding(base.M2_NOMENCLATURE_SNAPSHOT_PATH)
        code_before = base.m3_m2_reuse_code_sha256s(code_paths)
        guard_observer = base.M3M2GuardReadSet()
        scope_token = object()
        guard = {"calls": 1, "started_at": now(), "production_code_raw_sha256": edits.BASE_SHA,
            "scope": "single current-M2 guard; subsequent16 manifest calls only; no full M3"}
        print(json.dumps({"event": "single_real_guard_started", **guard}), flush=True)
        start = time.monotonic()
        reuse = None
        try:
            with guard_observer:
                actual_guard = base.require_m2_external_acceptance_for_m3(base.M2_NOMENCLATURE_SNAPSHOT_PATH)
            version_after = base.m3_m2_snapshot_binding(base.M2_NOMENCLATURE_SNAPSHOT_PATH)
            code_after = base.m3_m2_reuse_code_sha256s(code_paths)
            dependency_signatures = guard_observer.freeze()
            assert version_before == version_after and code_before == code_after
            assert actual_guard["valid"] and actual_guard["chinese_research_complete"]
            assert actual_guard["chinese_projection_sha256"] == version_after[2]
            proof = base.M3M2AcceptanceReuseProof(snapshot_path=version_after[0], snapshot_sha256=version_after[1],
                chinese_projection_sha256=version_after[2], source_critical_sha256=version_after[3], current_critical_sha256=version_after[3],
                dependency_signatures=dependency_signatures, code_sha256s=code_after, scope=scope_token, _seal=base._M3_M2_REUSE_PROOF_SEAL)
            reuse = (proof, scope_token)
            guard.update(valid=True, chinese_research_complete=True, errors=actual_guard["errors"],
                warning_count=len(actual_guard["warnings"]), chinese_projection_sha256=actual_guard["chinese_projection_sha256"],
                snapshot_sha256=version_after[1], dependency_count=len(dependency_signatures.dependencies),
                glob_membership_count=len(dependency_signatures.glob_memberships), result_is_summary_not_full_report=True)
        except Exception as exc:
            guard.update(valid=False, exception=f"{type(exc).__name__}: {exc}", traceback=traceback.format_exc())
        guard.update(finished_at=now(), wall_seconds=round(time.monotonic() - start, 3))
        print(json.dumps({"event": "single_real_guard_finished", **guard}), flush=True)
        if reuse is not None:
            for scope in manifest_scopes:
                def manifest_check(scope=scope):
                    digest = call_manifest(candidate, scope, reuse)
                    assert digest == package[scope]["producer_receipt"]["input_sha256"]
                    return {"scope": scope, "members": len(package[scope]["members"]), "input_sha256": digest}
                check("actual-manifest-" + scope, manifest_check)
            scope = manifest_scopes[0]
            bad_items = copy.deepcopy(package[scope]["item_inputs"])
            bad_items[0]["m2_item_subject_sha256"] = "0" * 64
            check("actual-item-input-hash-drift", lambda: reject(lambda: call_manifest(candidate, scope, reuse, bad_items)))
            check("wrong-real-proof-scope", lambda: reject(lambda: call_manifest(candidate, scope, (reuse[0], object()))))
            original_endpoint = candidate._m2_source_evidence_endpoint
            def wrong_endpoint(*args, **kwargs):
                values = original_endpoint(*args, **kwargs)
                return ({**values[0], "source_critical_sha256": "0" * 64}, *values[1:])
            with patch.object(candidate, "_m2_source_evidence_endpoint", wrong_endpoint):
                check("wrong-signed-source-endpoint", lambda: reject(lambda: call_manifest(candidate, scope, reuse)))
            base.require_current_m3_m2_reuse(reuse[0], scope=reuse[1], snapshot_path=base.M2_NOMENCLATURE_SNAPSHOT_PATH,
                current_critical_sha256=snapshot["source_critical_sha256"], code_paths=code_paths)
            guard["same_scope_exit_recheck_passed"] = True
        else:
            guard["manifest_positive_not_run"] = "real guard did not return a valid proof; no substitute or retry"

    after = {p.relative_to(ROOT).as_posix(): base.sha256_bytes(read(p)) for p in protected_paths}
    after["scripts/novel_pipeline.py"] = base.sha256_bytes(read(ROOT / "scripts/novel_pipeline.py"))
    formal_unchanged = before == after
    locks = []
    for path in sorted(reads):
        value = path.read_bytes()
        locks.append({"path": path.relative_to(ROOT).as_posix(), "sha256": base.sha256_bytes(value), "bytes": len(value)})
    result = {"base_raw_sha256": edits.BASE_SHA, "candidate_lf_sha256": base.sha256_bytes(source.encode()),
        "full_exception_report_errors_classified": dict(classified), "error_count": len(report["errors"]), "warning_count": len(report["warnings"]),
        "carrier_actual_indices": dict(carrier_indices), "checks": checks, "passed": sum(check["passed"] for check in checks),
        "failed": sum(not check["passed"] for check in checks), "real_guard": guard,
        "protected_before": before, "protected_after": after, "formal_unchanged": formal_unchanged,
        "new_guard_proof_persisted": False, "guard_calls": 1, "full_M3_or_assemble_capture_runs": 0,
        "literary_or_formal_files_written": False, "stage_QA_or_installation_success_claimed": False}
    print(json.dumps({"handoff": {"results": result, "inputs": {"schema_version": 1,
        "scope": "bounded manifest/carrier consumers, exact candidate/logical locks and one authorized actual current-M2 guard; not a full-M3 reread", "files": locks}}}, ensure_ascii=True))


if __name__ == "__main__":
    main()
