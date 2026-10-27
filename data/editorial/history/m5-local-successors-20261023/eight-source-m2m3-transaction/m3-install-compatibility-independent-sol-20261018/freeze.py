"""Finite private component freeze; no recursive payload copying."""
from pathlib import Path
import hashlib
import json
import sys
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = next(parent for parent in HERE.parents if (parent / "project.json").is_file())
def entry(path):
    raw = path.read_bytes()
    return {"path": path.relative_to(ROOT).as_posix(), "sha256": hashlib.sha256(raw).hexdigest().upper(), "bytes": len(raw)}
def doc(path): return json.loads(path.read_bytes())
def save(name, value):
    (HERE / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
def main():
    inputs = {item["path"]: item for item in doc(HERE / "test-inputs.json")["files"] if not (ROOT / item["path"]).is_relative_to(HERE)}
    extras = ["AGENTS.md", "data/governance/schema.md", "docs/editorial/codex-governance.md", "project.json",
        "scripts/novel_pipeline.py", "scripts/pipeline_governance.py", "scripts/m3_m2_validation_reuse.py",
        "data/alignment/zh-review.tsv", "build/zh-critical.txt", "仙逆.txt",
        "data/editorial/m3-english-naming-snapshot.json", "data/editorial/pilot-approval.json", "data/editorial/style-freeze.json", "data/editorial/gate.json"]
    local_a = "build/native-construction/m4-final-adjudicator-20261018/m5-eight-source-m2-consumers-20261023/"
    extras += [local_a + name for name in ("adjudication.md", "input-locks.json", "output-locks.json")]
    witness = doc(HERE.parent / "m5-eight-source-materialization-20261023/materialization-results.json")
    extras += list(witness["before_ledgers"])
    for relative in extras:
        item = entry(ROOT / relative)
        if relative in inputs: assert inputs[relative] == item
        inputs[relative] = item
    for item in inputs.values(): assert entry(ROOT / item["path"]) == item, item["path"]
    protected = {path: ref["sha256"] for path, ref in witness["before_ledgers"].items()}
    protected.update({"scripts/novel_pipeline.py": "552FD26135F5926ACC8E232500D1233FC7294DEB8C0D396D4C029561620E3A07",
        "仙逆.txt": "0C71420FC041FAF60FF23CC4A1C10AB98A862BE243BC27D5F9CAB802F92012D3",
        "data/alignment/zh-review.tsv": "7A9D2398CF220A2AA824D7E89E63B2F478F7C6E8439A26B688850EBA1791B466",
        "build/zh-critical.txt": "D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A"})
    values = [entry(ROOT / path) for path in protected]
    assert all(item["sha256"] == protected[item["path"]] for item in values)
    save("protection-checks.json", {"protected_exact_bytes": values, "all_match": True,
        "registry_is_observed_version_not_future_poststate": inputs["data/governance/task-receipts.tsv"],
        "formal_writes_and_fullQA_guard_build_assembly_Git": False})
    save("input-locks.json", {"scope": "Actual source/M1 fixture and current small unique-outlet payload; no future whole-registry lock", "files": sorted(inputs.values(), key=lambda item: item["path"])})
    names = ["source_transaction_helpers.py", "candidate_loader.py", "component.patch", "checks.py", "component-results.json",
        "real-chain-results.json", "real-chain-inputs.json", "test-inputs.json", "REPORT.md", "INSTALLATION-SEQUENCE.md", "freeze.py", "protection-checks.json", "input-locks.json"]
    save("output-locks.json", {"scope": "Two preflight components only, not wired complete M2/M3 transaction", "files": [entry(HERE / name) for name in names]})
    print(json.dumps({"inputs": len(inputs), "outputs": len(names), "REPORT": entry(HERE / "REPORT.md"), "input-locks": entry(HERE / "input-locks.json"), "output-locks": entry(HERE / "output-locks.json")}, indent=2))
if __name__ == "__main__": main()
