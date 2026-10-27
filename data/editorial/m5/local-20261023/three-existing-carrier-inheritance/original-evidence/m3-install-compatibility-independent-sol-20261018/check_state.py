"""Hash-only transaction-state check; no QA or writes outside this directory."""
from pathlib import Path
import csv
import hashlib
import io
import json

HERE = Path(__file__).resolve().parent
ROOT = next(parent for parent in HERE.parents if (parent / "project.json").is_file())
READY = ROOT / "build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/m5-three-existing-install-ready-20261023"
inputs = json.loads((READY / "input-locks.json").read_bytes())
selected = inputs["formal_prestate"] + [ref for ref in inputs["files"] if ref["path"].startswith("data/editorial/")
    or ref["path"] in {"data/governance/task-receipts.tsv", "scripts/novel_pipeline.py", "build/zh-critical.txt"}]
checks = []
for ref in selected:
    raw = (ROOT / ref["path"]).read_bytes()
    digest = hashlib.sha256(raw).hexdigest().upper()
    checks.append({"path": ref["path"], "expected": ref["sha256"], "actual": digest, "equal": digest == ref["sha256"]})
registry = (ROOT / "data/governance/task-receipts.tsv").read_bytes()
rows = list(csv.DictReader(io.StringIO(registry.decode()), delimiter="\t"))
states = {name: json.loads((ROOT / f"data/editorial/{name}.json").read_bytes()).get("status") for name in
          ["m2-chinese-nomenclature-snapshot", "m3-english-naming-snapshot", "pilot-approval", "style-freeze"]}
result = {"scope": "Post-failure exact locked prestate check only", "checked": len(checks),
    "all_prestate_bytes_unchanged": all(check["equal"] for check in checks), "checks": checks,
    "registry_rows": len(rows), "registry_sha256": hashlib.sha256(registry).hexdigest().upper(),
    "control_states": states, "no_candidate_installation_observed": all(check["equal"] for check in checks)}
(HERE / "formal-state.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
print(json.dumps({key: value for key, value in result.items() if key != "checks"}))
