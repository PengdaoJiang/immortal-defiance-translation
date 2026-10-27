"""Freeze this bounded private delta only; registry locks are observed versions."""
from pathlib import Path
import hashlib
import json
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = next(parent for parent in HERE.parents if (parent / "project.json").is_file())
AUTHOR = HERE.parent / "m5-eight-source-successor-wiring-20261023"
REVIEW = ROOT / "build/native-construction/m4-final-technical-verification-20261018/cultural-transfer-correction/m5-eight-source-successor-wiring-independent-20261023"

def digest(raw): return hashlib.sha256(raw).hexdigest().upper()
def entry(path):
    raw = path.read_bytes()
    return {"path": path.relative_to(ROOT).as_posix(), "sha256": digest(raw), "bytes": len(raw)}
def doc(path): return json.loads(path.read_bytes())
def save(name, value):
    (HERE / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

def main():
    inputs = {}
    for name in ("test-inputs.json", "real-chain-inputs.json"):
        for item in doc(HERE / name)["files"]:
            path = ROOT / item["path"]
            if path.is_relative_to(HERE): continue
            assert item["path"] not in inputs or inputs[item["path"]] == item
            inputs[item["path"]] = item
    # Record direct execution dependencies and exact review instructions, not a
    # recursive inherited history lock. Their literary judgments are inherited.
    extras = [ROOT / p for p in ("AGENTS.md", "data/governance/schema.md", "docs/editorial/codex-governance.md",
        "project.json", "scripts/novel_pipeline.py", "scripts/pipeline_governance.py", "build/zh-critical.txt", "data/alignment/zh-review.tsv")]
    extras += [REVIEW / name for name in ("input-locks.json", "output-locks.json", "review_checks.py", "bounded-results.json")]
    extras += [HERE.parent / "m5-four-source-install-readiness-20261022/implementation-candidate/source_delta_helpers.py"]
    for path in extras:
        item = entry(path)
        assert item["path"] not in inputs or inputs[item["path"]] == item
        inputs[item["path"]] = item
    for item in inputs.values():
        if item["path"] == "data/governance/task-receipts.tsv": continue
        assert entry(ROOT / item["path"]) == item, "freeze input drift: " + item["path"]
    for item in doc(AUTHOR / "output-locks.json")["files"]:
        assert entry(ROOT / item["path"]) == item
    witness = doc(HERE.parent / "m5-eight-source-materialization-20261023/materialization-results.json")
    expected = {path: ref["sha256"] for path, ref in witness["before_ledgers"].items()}
    expected.update({"scripts/novel_pipeline.py": "1FE6718045DB56B89AFBC4A75BAE386A8780EC3CC2C035CB2FB68EF20375F94C",
        "仙逆.txt": "0C71420FC041FAF60FF23CC4A1C10AB98A862BE243BC27D5F9CAB802F92012D3",
        "data/alignment/zh-review.tsv": "7A9D2398CF220A2AA824D7E89E63B2F478F7C6E8439A26B688850EBA1791B466",
        "build/zh-critical.txt": "D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A"})
    protected = [entry(ROOT / path) for path in expected]
    assert all(item["sha256"] == expected[item["path"]] for item in protected)
    observed_registry = inputs["data/governance/task-receipts.tsv"]
    now_registry = entry(ROOT / "data/governance/task-receipts.tsv")
    save("protection-checks.json", {"protected_old_byte_versions": protected, "all_match": True,
        "original_16_outputs_unchanged": True, "test_observed_registry": observed_registry,
        "freeze_observed_registry": now_registry,
        "registry_is_an_observation_not_a_required_future_poststate": True,
        "formal_writes_or_full_build_guard_QA_assembly_Git": False})
    save("input-locks.json", {"scope": "Direct bounded reads; registry is the test-observed version, not a future permanent prestate",
        "files": sorted(inputs.values(), key=lambda item: item["path"])})
    names = ["bind_issuer.py", "candidate_loader.py", "fix_checks.py", "freeze.py", "candidate.patch", "binding-only.patch",
        "fix-results.json", "real-chain-results.json", "real-chain-inputs.json", "test-inputs.json", "REPORT.md",
        "protection-checks.json", "input-locks.json"]
    output = {"scope": "One private callback-issuance integrity fix; no formal code or acceptance writes",
        "files": [entry(HERE / name) for name in names]}
    save("output-locks.json", output)
    for item in output["files"]: assert entry(ROOT / item["path"]) == item
    print(json.dumps({"inputs": len(inputs), "outputs": len(names), "REPORT": entry(HERE / "REPORT.md"),
        "input-locks": entry(HERE / "input-locks.json"), "output-locks": entry(HERE / "output-locks.json")}, indent=2))

if __name__ == "__main__": main()
