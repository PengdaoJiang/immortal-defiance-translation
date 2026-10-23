"""Finite exact evidence inventory, not a pool literary review or QA run."""
from pathlib import Path
import collections
import hashlib
import json

HERE = Path(__file__).resolve().parent
ROOT = next(parent for parent in HERE.parents if (parent / "project.json").is_file())
COMB = ROOT / "build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/m5-eight-source-successor-combination-20261023"
READS = {}
def read(path):
    raw = path.read_bytes()
    value = dict(path=path.relative_to(ROOT).as_posix(), sha256=hashlib.sha256(raw).hexdigest().upper(), bytes=len(raw))
    assert value["path"] not in READS or READS[value["path"]] == value
    READS[value["path"]] = value
    return raw
def doc(path): return json.loads(read(path))
def main():
    screening_path = COMB / "physical-m2/candidate-root/nomenclature/input-dispositions.json"
    screen = doc(screening_path)
    assert len(screen["dispositions"]) == 2156
    evidence = collections.defaultdict(list)
    for group in screen["dispositions"]:
        for ref in group["evidence"]:
            evidence[(ref["path"], ref["sha256"])].append(group["group_id"])
    for ref in screen["tp_source_migration"]["evidence"]:
        evidence[(ref["path"], ref["sha256"])].append("tp_source_migration")
    scanned = []
    for (path, sha), uses in sorted(evidence.items()):
        exists = (ROOT / path).is_file()
        actual = hashlib.sha256(read(ROOT / path)).hexdigest().upper() if exists else None
        scanned.append(dict(path=path, signed_sha256=sha, current_sha256=actual,
            same=actual == sha, uses=len(uses), first_use=uses[0]))
    signed = doc(COMB / "m2-project/PROJECT-input-manifest.json")
    auxiliary = []
    # Exactly these already-operative reference slots; no recursive graph walk.
    refs = [*screen["input_locks"], screen["prior_snapshot"], *signed["accepted_successor"]["source_inputs"],
        *signed["accepted_successor"]["source_predecessor"].values(),
        *({"path": row["path"], "sha256": row["sha256"]} for row in signed["accepted_successor"]["predecessor_files"])]
    chinese_a = doc(ROOT / "build/native-construction/m4-final-adjudicator-20261018/m5-eight-source-m2-consumers-20261023/input-locks.json")
    refs += [{key: row[key] for key in ("path", "sha256")} for row in chinese_a.get("files", chinese_a.get("inputs", []))
        if row["path"].startswith("build/manifests/") or row["path"] == "build/zh-critical.txt"]
    corpus_manifest = doc(ROOT / "data/termbase/corpus-manifest.json")
    refs.append(dict(path=corpus_manifest["count_basis"]["source_path"], sha256=corpus_manifest["count_basis"]["sha256"]))
    for ref in refs:
        actual = hashlib.sha256(read(ROOT / ref["path"])).hexdigest().upper()
        auxiliary.append(dict(path=ref["path"], signed_sha256=ref["sha256"], current_sha256=actual, same=actual == ref["sha256"]))
    generated = [row for row in scanned if row["path"].startswith("build/manifests/") or row["path"] == "build/zh-critical.txt"]
    assert {row["path"] for row in generated} == {"build/zh-critical.txt", "build/manifests/paragraphs.jsonl", "build/manifests/source-units.jsonl"}
    source_ref = signed["accepted_successor"]["source_inputs"][2]
    old_root = (ROOT / source_ref["path"]).parent
    physical = []
    for row in generated:
        path = old_root / Path(row["path"]).relative_to("build")
        actual = hashlib.sha256(read(path)).hexdigest().upper()
        assert actual == row["signed_sha256"]
        physical.append(dict(logical_path=row["path"], path=path.relative_to(ROOT).as_posix(), sha256=actual))
    result = dict(groups=2156, unique_group_migration_references=len(scanned),
        direct_evidence=scanned, direct_drift=[row for row in scanned if not row["same"]],
        operative_auxiliary_references=auxiliary, generated_source_classes=generated,
        actual_existing_old_physical_witnesses=physical,
        scope="group.evidence + TP migration; operative input/prior/source3/source-predecessor3/predecessor24, original Chinese A source-metadata refs and baseline count_basis; no recursive history graph",
        no_QA_guard_assemble_or_formal_writes=True)
    (HERE / "enumeration.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    (HERE / "enumeration-inputs.json").write_text(json.dumps(dict(files=list(READS.values())), ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(dict(groups=2156, unique_refs=len(scanned), drift=result["direct_drift"], generated_classes=len(generated)), indent=2))

if __name__ == "__main__": main()
