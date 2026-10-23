"""Freeze only this small private M1 locator delta and bounded read evidence."""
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
    inputs = {item["path"]: item for item in doc(HERE / "test-inputs.json")["files"]}
    extras = ["AGENTS.md", "data/governance/schema.md", "docs/editorial/codex-governance.md",
        "docs/workflow/continuation-20260919.md", "project.json", "scripts/novel_pipeline.py", "scripts/pipeline_governance.py",
        "data/editorial/m2-chinese-nomenclature-snapshot.json", "data/editorial/m3-english-naming-snapshot.json",
        "data/editorial/gate.json", "data/alignment/zh-review.tsv", "build/zh-critical.txt", "仙逆.txt"]
    consumer = "build/native-construction/m4-bilingual-counter-20261018/m5-eight-source-m2-consumers-20261023/"
    extras += [consumer + name for name in ("producer-zh.md", "input-manifest.json", "candidate-output-locks.json", "chinese-proposals.jsonl")]
    prior = HERE.parent / "m5-eight-source-successor-wiring-fix-20261023"
    extras += [(prior / name).relative_to(ROOT).as_posix() for name in ("REPORT.md", "input-locks.json", "output-locks.json", "fix-results.json", "real-chain-results.json")]
    material = HERE.parent / "m5-eight-source-materialization-20261023"
    witness = doc(material / "materialization-results.json")
    extras += list(witness["before_ledgers"])
    # Selected actual current M2 chain bytes, not another full-registry scan.
    registry = __import__("csv").DictReader((ROOT / "data/governance/task-receipts.tsv").read_text(encoding="utf-8-sig").splitlines(), delimiter="\t")
    for row in registry:
        if row["receipt_id"] in {"RCP-20261018-7404", "RCP-20261018-7405", "RCP-20261018-7406"}:
            extras.append(row["output_path"])
    for relative in extras:
        item = entry(ROOT / relative)
        if relative in inputs: assert inputs[relative] == item, "input drift: " + relative
        inputs[relative] = item
    for item in inputs.values(): assert entry(ROOT / item["path"]) == item
    expected = {path: ref["sha256"] for path, ref in witness["before_ledgers"].items()}
    expected.update({"scripts/novel_pipeline.py": "CC39B78F6223A66421A1008DBFFD1208FC2834897F1F151B0B6746B2DD5F854C",
        "仙逆.txt": "0C71420FC041FAF60FF23CC4A1C10AB98A862BE243BC27D5F9CAB802F92012D3",
        "data/alignment/zh-review.tsv": "7A9D2398CF220A2AA824D7E89E63B2F478F7C6E8439A26B688850EBA1791B466",
        "build/zh-critical.txt": "D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A"})
    protected = [entry(ROOT / path) for path in expected]
    assert all(item["sha256"] == expected[item["path"]] for item in protected)
    save("protection-checks.json", {"protected_exact_old_bytes": protected, "all_match": True,
        "registry_read_version_not_future_poststate": inputs["data/governance/task-receipts.tsv"],
        "M2_M3_semantic_AST_unchanged": True, "formal_writes": False,
        "full_QA_guard_build_assembly_Git": False})
    save("input-locks.json", {"scope": "Bounded direct reads and inherited references; no future whole-registry prestate", "files": sorted(inputs.values(), key=lambda item: item["path"])})
    names = ["standard_source_inputs.py", "candidate_loader.py", "candidate.patch", "checks.py", "checks.json", "test-inputs.json",
        "REPORT.md", "freeze.py", "protection-checks.json", "input-locks.json"]
    output = {"scope": "Private ordinary-M1 locator only; M2/M3 cross-source acceptance remains unimplemented and rejected", "files": [entry(HERE / name) for name in names]}
    save("output-locks.json", output)
    print(json.dumps({"input_count": len(inputs), "output_count": len(names),
        "REPORT": entry(HERE / "REPORT.md"), "input-locks": entry(HERE / "input-locks.json"), "output-locks": entry(HERE / "output-locks.json")}, indent=2))

if __name__ == "__main__": main()
