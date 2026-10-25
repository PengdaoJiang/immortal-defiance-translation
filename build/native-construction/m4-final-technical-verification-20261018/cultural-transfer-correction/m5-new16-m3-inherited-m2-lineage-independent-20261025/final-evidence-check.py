"""Frozen evidence/hash consistency only. No consumer, guard or QA execution."""
from __future__ import annotations
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
HERE = Path(__file__).resolve().parent
AUTHOR = ROOT / "build/native-construction/m3-install-compatibility-independent-sol-20261018/m5-new16-m3-inherited-m2-lineage-20261025"


def sha(raw):
    return hashlib.sha256(raw).hexdigest().upper()


def save(name, value):
    (HERE / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    expected = {"REPORT.md": "271ABF35021590617AD9A526662334B7571176F5899CBB7AC21AEFC60722A82B",
        "results.json": "65B9F152FB4F46EF68BB115D84D69529732A3016F90652585C8B429C9BBEDEE0",
        "input-locks.json": "5FE8926E558364610D713D17BCBBAF3A49E75C41144A6063BB569985DEBFC8F2",
        "output-locks.json": "BF4EC6392BC0CF0E164C0F208AC00478BCA03625D807B431CDA6F7510E38B386"}
    paths = set()
    def locked(path, digest=None, size=None):
        raw = path.read_bytes()
        assert digest is None or sha(raw) == digest, path
        assert size is None or len(raw) == size, path
        paths.add(path)
        return raw
    for name, digest in expected.items():
        locked(AUTHOR / name, digest)
    counts = {}
    for name, count in (("input-locks.json", 292), ("output-locks.json", 11)):
        entries = json.loads(locked(AUTHOR / name))["files"]
        assert len(entries) == count and len({entry["path"] for entry in entries}) == count
        counts[name] = count
        for entry in entries:
            locked(ROOT / entry["path"], entry["sha256"], entry["bytes"])
    locked(HERE / "partial-output-locks.json", "D9434300A9E928193C4005EC149D42663CEE82192075A4693947A7BD2CD79F7E")
    for entry in json.loads(locked(HERE / "partial-output-locks.json"))["files"]:
        locked(ROOT / entry["path"], entry["sha256"], entry["bytes"])
    for entry in json.loads(locked(HERE / "partial-input-locks.json"))["files"]:
        locked(ROOT / entry["path"], entry["sha256"], entry["bytes"])
    result = json.loads(locked(AUTHOR / "results.json"))
    partial = json.loads(locked(HERE / "partial-results.json"))
    assert len(result["checks"]) == result["passed"] == 38 and result["failed"] == 0
    assert all(check["passed"] for check in result["checks"])
    assert partial["passed"] == 16 and all(check["passed"] for check in partial["checks"])
    assert result["candidate_lf_sha256"] == partial["candidate_lf_sha256"] == "AB08E787272D8C9E7CB87A32B0F5B9FA0616878D0A8A2C7FA5B54E6429A861F8"
    manifests = [check["detail"] for check in result["checks"] if check["name"].startswith("actual-manifest-")]
    assert len(manifests) == len({value["scope"] for value in manifests}) == 16
    assert sum(value["members"] for value in manifests) == 2594
    carriers = [check["detail"] for check in result["checks"] if check["name"].startswith("actual-carrier-item-")]
    assert len(carriers) == len({value["item_id"] for value in carriers}) == 8
    assert {value["real_inherited_author"] for value in carriers} == {"/root/m3_p_species_artifacts", "/root/m3_p_culture_techniques"}
    assert sum(result["full_exception_report_errors_classified"].values()) == result["error_count"] == 3679
    assert result["full_exception_report_errors_classified"]["ENPR_qualification"] == 273
    assert result["full_exception_report_errors_classified"]["REND_scope"] == 3355
    summary = json.loads(locked(AUTHOR / "guard-return-summary.json"))
    guard = result["real_guard"]
    assert guard["calls"] == result["guard_calls"] == result["explicit_guard_call_count"] == 1
    assert guard["valid"] and guard["chinese_research_complete"] and not guard["errors"]
    assert guard["same_scope_exit_recheck_passed"] and guard["dependency_count"] == 4141 and guard["glob_membership_count"] == 0
    assert guard["warning_count"] == 2873 and guard["wall_seconds"] == 320.898
    for key in ("started_at", "finished_at", "wall_seconds", "snapshot_sha256", "chinese_projection_sha256", "dependency_count", "glob_membership_count", "production_code_raw_sha256"):
        assert summary[key] == guard[key], key
    assert result["guard_report_summary_is_not_full_return"] and not result["new_guard_proof_persisted"]
    assert result["protected_before"] == result["protected_after"] and result["formal_unchanged"]
    for path, digest in result["protected_after"].items():
        locked(ROOT / path, digest)
    assert not result["stage_QA_or_installation_success_claimed"] and result["full_M3_or_assemble_capture_runs"] == 0
    wrong_snapshot = [check for check in result["checks"] if check["name"] in {"wrong-snapshot-hash", "wrong-snapshot-path"}]
    assert len(wrong_snapshot) == 2 and all(check["detail"] == "current confirmed P differs from its actual receipt bytes" for check in wrong_snapshot)
    for check_name in ("statement-rejects-wrong-logical-path", "statement-rejects-wrong-hash", "statement-cannot-search-older-D9-hash", "real-source-endpoint-rejects-bogus-proof-without-running-guard"):
        assert any(check["name"] == check_name and check["passed"] for check in partial["checks"])
    locked(Path(__file__))
    save("final-results.json", {"task_id": "/root/m3_final_delivery_verification_sol", "verdict": "bounded-technical-review-pass-no-required-fix-found",
        "author_final_locks_verified": counts, "author_actual_checks_inherited": 38, "independent_checks_inherited_from_frozen_partial": 16,
        "author_actual_manifests": len(manifests), "author_actual_manifest_members": 2594, "author_actual_carriers": len(carriers),
        "author_single_real_guard": guard, "guard_summary_not_full_report": True,
        "current_protected_files_verified": len(result["protected_after"]), "partial_preserved_exact": True,
        "new_guard_or_author_checks_or_consumer_executions_this_final_turn": 0,
        "formal_Git_literary_writes": False, "stage_or_installation_acceptance": False,
        "limits": "Author's true same-process guarded positives are inherited, not independently rerun. Independent16 branch checks do not claim a complete carrier/manifest positive; wrong-P snapshot tests retain their actual first rejection."})
    save("input-locks.json", {"schema_version": 1, "task_id": "/root/m3_final_delivery_verification_sol", "scope": "final frozen author evidence plus unchanged independent partial, hash-only final consistency", "files": [
        {"path": path.relative_to(ROOT).as_posix(), "sha256": sha(path.read_bytes()), "bytes": path.stat().st_size} for path in sorted(paths)]})
    print(json.dumps({"author_locks": counts, "author_checks_inherited": 38, "independent_checks_inherited": 16, "protected": len(result["protected_after"]), "inputs": len(paths), "new_guard_calls": 0}))


if __name__ == "__main__":
    main()
