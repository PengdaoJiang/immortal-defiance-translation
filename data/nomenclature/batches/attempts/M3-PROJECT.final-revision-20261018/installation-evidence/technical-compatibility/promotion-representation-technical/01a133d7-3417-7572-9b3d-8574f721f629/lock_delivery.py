"""Freeze this technical delivery, excluding every host-maintained file."""
import ast
import hashlib
import json
import os
import subprocess
from pathlib import Path

JOB = Path(__file__).resolve().parent
REPO = JOB.parents[3]
HOST_FILES = {"prompt.txt", "request.json", "request.json.tmp", "prompt.txt.tmp",
              "stdout.jsonl", "stderr.log", "result.md", "output-locks.json"}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    locks = json.loads((JOB / "input-locks.json").read_text(encoding="utf-8"))
    assert all(digest(Path(row["path"])) == row["sha256"] for row in locks["files"])
    qa = json.loads((JOB / "qa.json").read_text(encoding="utf-8"))
    assert qa["targeted_tests"] == {"run": 16, "failures": 0, "errors": 0}
    assert qa["existing_regression_tests"] == {"run": 4, "failures": 0, "errors": 0}
    qa["upstream_lock_checks"] = []
    proposal = "build/native-construction/m3-p-culture-techniques-20261013/final-standard-check-20261013/"
    for rel, count in ((proposal + "promotion-representation-input-locks.json", 8),
                       (proposal + "promotion-representation-output-locks.json", 4),
                       ("build/native-construction/m3-final-combination-astra-20261013/culture-species-v3/output-locks.json", 46)):
        path = REPO / rel
        doc = json.loads(path.read_text(encoding="utf-8"))
        mismatches = [row["path"] for row in doc["files"] if digest(REPO / row["path"]) != row["sha256"]]
        assert len(doc["files"]) == count and not mismatches
        qa["upstream_lock_checks"].append({"path": rel, "sha256": digest(path), "file_count": count,
                                         "mismatches": mismatches, "scope": "byte lock verification only"})
    env = dict(os.environ)
    env["GIT_CEILING_DIRECTORIES"] = str(JOB)
    qa["patch_apply_checks"] = []
    for name in ("pipeline.patch", "termbase-policy.patch"):
        result = subprocess.run(["git", "apply", "--check", "--verbose", str(JOB / name)],
                                cwd=JOB / "baseline", env=env, capture_output=True, text=True)
        assert result.returncode == 0, result.stderr
        qa["patch_apply_checks"].append({"patch": name, "command": "git apply --check --verbose " + name,
            "cwd": "isolated baseline; git ceiling is job", "exit_code": result.returncode,
            "stdout": result.stdout, "stderr": result.stderr})

    def definitions(path):
        data = path.read_bytes()
        lines = data.splitlines(keepends=True)
        return {node.name: {"sha256": hashlib.sha256(b"".join(lines[node.lineno - 1:node.end_lineno])).hexdigest().upper(),
                            "line": node.lineno}
                for node in ast.parse(data).body if isinstance(node, (ast.FunctionDef, ast.ClassDef))}

    before = JOB / "baseline/scripts/novel_pipeline.py"
    after = JOB / "candidate/scripts/novel_pipeline.py"
    base_defs, candidate_defs = definitions(before), definitions(after)
    changed = [name for name in base_defs if base_defs[name]["sha256"] != candidate_defs.get(name, {}).get("sha256")]
    assert changed == ["validate_m3_n2n4_batch_artifacts", "validate_nomenclature"]
    unchanged = [{"definition": name, "sha256": base_defs[name]["sha256"],
                  "baseline_line": base_defs[name]["line"], "candidate_line": candidate_defs[name]["line"]}
                 for name in base_defs if name not in changed]
    support = []
    for name in ("pipeline_governance.py", "m3_m2_validation_reuse.py", "m2_recall_projection.py", "m2_recovery_successor.py"):
        candidate_path, base_path = JOB / "candidate/scripts" / name, JOB / "baseline/scripts" / name
        assert candidate_path.read_bytes() == base_path.read_bytes()
        support.append({"path": "candidate/scripts/" + name, "sha256": digest(candidate_path), "baseline_equal": True})
    write_json(JOB / "unchanged-code-locks.json", {"baseline_pipeline_sha256": digest(before),
        "candidate_pipeline_sha256": digest(after), "changed_existing_definitions": changed,
        "new_definitions": sorted(candidate_defs.keys() - base_defs.keys()), "unchanged_definition_count": len(unchanged),
        "unchanged_definitions": unchanged, "copied_support_modules": support})
    qa["unchanged_code_lock_path"] = "unchanged-code-locks.json"
    write_json(JOB / "qa.json", qa)
    files = []
    for path in sorted(JOB.rglob("*")):
        if not path.is_file() or path.name in HOST_FILES or path.name.endswith(".tmp") or "__pycache__" in path.parts:
            continue
        files.append({"path": path.relative_to(JOB).as_posix(), "bytes": path.stat().st_size, "sha256": digest(path)})
    write_json(JOB / "output-locks.json", {"task_id": locks["task_id"],
        "identity_source": locks["identity_source"], "status": "frozen technical candidate; not installed or accepted",
        "files": files})
    print(json.dumps({"locked_output_files": len(files), "output_lock_sha256": digest(JOB / "output-locks.json")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
