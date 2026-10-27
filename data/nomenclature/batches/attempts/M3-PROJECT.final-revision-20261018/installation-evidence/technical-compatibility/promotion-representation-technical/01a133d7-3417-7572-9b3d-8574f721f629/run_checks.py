"""Reproduce technical checks without writes outside this job."""
from __future__ import annotations

import ast
import csv
import difflib
import io
import json
import sys
import unittest
from pathlib import Path
from unittest import mock

JOB = Path(__file__).resolve().parent
REPO = JOB.parents[3]
CANDIDATE = JOB / "candidate"
sys.dont_write_bytecode = True
sys.path.insert(0, str(CANDIDATE))
sys.path.insert(0, str(CANDIDATE / "tests"))
from scripts import novel_pipeline as p


def digest(path):
    return p.sha256_bytes(path.read_bytes())


def main():
    locks = json.loads((JOB / "input-locks.json").read_text(encoding="utf-8"))
    extra_locks = {row["path"]: row for row in locks["files"]}
    if not all(digest(Path(row["path"])) == row["sha256"] for row in extra_locks.values()):
        raise RuntimeError("Previously locked input changed; do not refresh its lock")

    def locked(path):
        path = path.resolve()
        data = path.read_bytes()
        extra_locks[str(path)] = {"path": str(path), "sha256": p.sha256_bytes(data), "bytes": len(data)}
        return data

    proposal_dir = REPO / "build/native-construction/m3-p-culture-techniques-20261013/final-standard-check-20261013"
    proposal = [json.loads(line) for line in locked(proposal_dir / "promotion-representation-deltas.jsonl").decode("utf-8").splitlines()]
    candidate_root = REPO / "build/native-construction/m3-final-combination-astra-20261013/culture-species-v3/candidate-root"
    tables = {}
    for name in ("items", "rendering-candidates"):
        tables[name] = list(csv.DictReader(io.StringIO(locked(candidate_root / f"nomenclature/{name}.tsv").decode("utf-8")), delimiter="\t"))
    terms = {}
    for name in p.TERMBASE_TABLE_SCHEMAS:
        terms[name] = list(csv.DictReader(io.StringIO(locked(candidate_root / f"termbase/{name}.tsv").decode("utf-8")), delimiter="\t"))
    owners = {row["item_id"]: row for row in tables["items"]}
    compatibility = []
    with mock.patch.object(p, "ROOT", REPO):
        for row in proposal:
            declaration = row["after"]
            for reference in declaration["evidence"]:
                locked(REPO / reference["path"])
            errors = p._validate_m3_promotion_representation(declaration,
                item=owners[row["item_id"]], approved_renderings=[r for r in tables["rendering-candidates"]
                    if r["item_id"] == row["item_id"] and r["status"] == "approved"],
                termbase_tables=terms, producer_task_id=declaration["producer_task_id"], label=row["item_id"])
            compatibility.append({"item_id": row["item_id"], "binding_errors": errors,
                "scope": "read-only transport compatibility only; no receipt chain or promotion acceptance"})

    standard_path = REPO / "build/native-construction/m3-final-combination-astra-20261013/standard-packages-culture-species-v2/installation-root/data/nomenclature/batches/attempts/M3-N2N4-20261011-CULTURE.final-20261013.producer.json"
    standard = json.loads(locked(standard_path))
    shape = {"path": str(standard_path), "root_keys": sorted(standard),
        "item_record_keys": sorted(standard["item_records"][0]),
        "n4_keys": sorted(standard["item_records"][0]["n4_system_review"]),
        "scope": "JSON shape inspection only; draft is not an accepted producer"}

    stream = io.StringIO()
    suite = unittest.defaultTestLoader.discover(str(CANDIDATE / "tests"), pattern="test_promotion_representation.py")
    result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)

    # Run selected existing regression methods with unchanged bodies. Their
    # module import and ROOT are redirected to this candidate; corpus loading
    # in setUpClass is unnecessary for these four bounded methods.
    regression_path = REPO / "tests/test_nomenclature.py"
    locked(regression_path)
    tree = ast.parse(regression_path.read_text(encoding="utf-8"))
    # Execute only imports and the test class, avoiding the original module's
    # importer and main block. Test method and fixture helper bodies are intact.
    tree.body = [node for node in tree.body if isinstance(node, (ast.Import, ast.ImportFrom, ast.ClassDef))]
    namespace = {"__file__": str(regression_path), "ROOT": CANDIDATE, "pipeline": p, "__name__": "isolated_existing_regressions"}
    exec(compile(tree, str(regression_path), "exec"), namespace)
    original_class = namespace["NomenclatureTests"]

    class IsolatedRegressions(original_class):
        @classmethod
        def setUpClass(cls):
            cls.first_source_unit = "SU-000001"
            cls.context_anchor = "SU-000001-P0001"

    (CANDIDATE / "data").mkdir(exist_ok=True)
    names = ["test_m2_subject_excludes_later_canonical_owner_but_m3_includes_it",
        "test_m3_research_packages_follow_explicit_dossier_membership",
        "test_m3_subject_locks_status_source_metadata_and_owner_promotion",
        "test_m3_json_contract_checks_membership_not_literary_templates"]
    regression_suite = unittest.TestSuite(IsolatedRegressions(name) for name in names)
    regression = unittest.TextTestRunner(stream=stream, verbosity=2).run(regression_suite)
    all_inputs_unchanged = all(digest(Path(row["path"])) == row["sha256"] for row in extra_locks.values())
    locks["files"] = sorted(extra_locks.values(), key=lambda row: row["path"])
    (JOB / "input-locks.json").write_text(json.dumps(locks, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    for rel in ("scripts/novel_pipeline.py", "docs/editorial/termbase-policy.md"):
        before = (JOB / "baseline" / rel).read_text(encoding="utf-8").splitlines(keepends=True)
        after = (CANDIDATE / rel).read_text(encoding="utf-8").splitlines(keepends=True)
        patch = "".join(difflib.unified_diff(before, after, fromfile=f"a/{rel}", tofile=f"b/{rel}"))
        destination = JOB / ("pipeline.patch" if rel.startswith("scripts") else "termbase-policy.patch")
        destination.write_text(patch, encoding="utf-8", newline="\n")
    (JOB / "test-results.txt").write_text(stream.getvalue(), encoding="utf-8")
    report = {"status": "technical candidate only; not installed or accepted",
        "targeted_tests": {"run": result.testsRun, "failures": len(result.failures), "errors": len(result.errors)},
        "existing_regression_tests": {"run": regression.testsRun, "failures": len(regression.failures), "errors": len(regression.errors)},
        "real_proposal_transport_checks": compatibility, "standard_candidate_shape": shape,
        "input_lock_count": len(extra_locks), "all_input_locks_unchanged": all_inputs_unchanged,
        "formal_schema2_M2_guard": "not mocked; negative missing-acceptance test only; formal current M2 pass not asserted",
        "full_entry_fixture": "real registry/chain/P-C-A artifact/subject/promotion call path, synthetic schema1 M2; surrounding synthetic project intentionally lacks M2/N0 acceptance",
        "support_modules_unchanged": ["pipeline_governance.py", "m3_m2_validation_reuse.py", "m2_recall_projection.py", "m2_recovery_successor.py"]}
    (JOB / "qa.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(stream.getvalue())
    print(json.dumps({key: report[key] for key in ("targeted_tests", "existing_regression_tests", "input_lock_count", "all_input_locks_unchanged")}, ensure_ascii=False))
    print("45 proposal transport bindings:", len(compatibility), "failures:", sum(bool(row["binding_errors"]) for row in compatibility))
    return 0 if result.wasSuccessful() and regression.wasSuccessful() and all_inputs_unchanged and not any(row["binding_errors"] for row in compatibility) else 1


if __name__ == "__main__":
    raise SystemExit(main())
