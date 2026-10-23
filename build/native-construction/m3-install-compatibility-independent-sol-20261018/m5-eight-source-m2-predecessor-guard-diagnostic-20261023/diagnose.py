"""Read-only decomposition of the actual old-state guard; no assembly or QA."""
from pathlib import Path
import datetime
import hashlib
import importlib
import json
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = next(path for path in HERE.parents if (path / "project.json").is_file())
sys.path.insert(0, str(ROOT))
P = importlib.import_module("scripts.novel_pipeline")
COMBO = ROOT / "build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/m5-eight-source-successor-combination-20261023"
CANDIDATE = COMBO / "physical-m2/candidate-root"
READS = {}

def read(path):
    raw = path.read_bytes()
    READS[path.relative_to(ROOT).as_posix()] = dict(path=path.relative_to(ROOT).as_posix(),
        sha256=hashlib.sha256(raw).hexdigest().upper(), bytes=len(raw))
    return raw

def save(name, value):
    (HERE / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

def main():
    result = dict(started_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        mode="actual signed ten-input old context; gate/M0/M1 only; not full nomenclature/QA/assembly")
    read(ROOT / "scripts/novel_pipeline.py")
    read(ROOT / "scripts/m2_recovery_successor.py")
    read(ROOT / "build/native-construction/root-cultural-transfer-correction-20261018/m5-eight-source-m2-standard-install-20261023-attempt3.json")
    document = json.loads(read(COMBO / "m2-project/subject-calculation.json"))["new_document"]
    document.update(producer_receipt_id="RCP-20261023-7631", review_receipt_id="RCP-20261023-7632",
        adjudication_receipt_id="RCP-20261023-7633", dossier_path="data/nomenclature/discovery/attempts/m2-eight-source-successor-20261023/producer.json")
    receipts = P.validate_task_receipts(CANDIDATE / "task-receipts.tsv")
    assert receipts["valid"], receipts["errors"][:3]
    read(CANDIDATE / "task-receipts.tsv")
    producer = receipts["by_id"][document["producer_receipt_id"]]
    originals, _ = P._m2_signed_successor_inputs(producer, document, CANDIDATE)
    for path, raw in originals.items():
        assert path.read_bytes() == raw
        read(path)
    signed = json.loads(read(COMBO / "m2-project/PROJECT-input-manifest.json"))
    refs = signed["accepted_successor"]
    for ref in [*refs["predecessor_files"], *refs["source_inputs"], *refs["source_predecessor"].values()]:
        assert hashlib.sha256(read(ROOT / ref["path"])).hexdigest().upper() == ref["sha256"]
    _, _, _, _, corpus, critical = P._current_corpus_for_assembly()
    result["new_critical"] = critical
    print("enter exact signed old-source context (unchanged actual precheck)", flush=True)
    with P._m2_source_predecessor_reads(corpus, critical, document, receipts,
            candidate_root=CANDIDATE, originals=originals) as values:
        old_corpus, old_critical, _, alignment_new = values
        result["old_critical"] = old_critical
        result["real_new_M1_precheck"] = {key: alignment_new.get(key) for key in ("valid", "complete_for_translation", "errors")}
        gate = P.load_json(P.GATE_PATH)
        decisions = P.validate_editorial_decisions(gate)
        locks = P.validate_gate_artifact_locks(gate, decisions)
        result["old_gate"] = dict(decisions=decisions, locks=locks)
        save("subresults.json", result)
        print("old gate " + json.dumps(locks["states"], ensure_ascii=False), flush=True)
        from scripts.m2_recovery_successor import m0_external_route_compatibility
        try:
            result["old_M0"] = m0_external_route_compatibility(P, None, P.validate_task_receipts())
        except Exception as exc:
            result["old_M0"] = dict(error_type=type(exc).__name__, error=str(exc))
        save("subresults.json", result)
        print("old M0 " + json.dumps(result["old_M0"], ensure_ascii=False), flush=True)
        alignment = P.validate_chinese_alignment(old_corpus)
        result["old_M1"] = {key: alignment.get(key) for key in ("valid", "complete_for_translation", "errors", "warnings", "scope_total", "batch_total")}
        save("subresults.json", result)
        print("old M1 " + json.dumps(result["old_M1"], ensure_ascii=False), flush=True)
    for path, raw in originals.items():
        assert path.read_bytes() == raw
    result["formal_24_unchanged"] = True
    result["finished_at"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    result["Chinese_only_report_and_snapshot_not_rerun"] = True
    save("subresults.json", result)
    save("input-locks.json", dict(schema_version=1, scope="direct diagnostic inputs and signed immutable references; no recursive literary payload copy", files=list(READS.values())))

if __name__ == "__main__":
    main()
