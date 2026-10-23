"""Only the two still-undetermined real guard components; no M3 or assembly."""
import datetime
import json
from diagnose import P, ROOT, COMBO, CANDIDATE, READS, read, save

def main():
    result = dict(started_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        scope="actual old Chinese-only report and snapshot, same report reused; no repeated gate/M0/M1 diagnosis")
    read(ROOT / "scripts/novel_pipeline.py")
    read(ROOT / "scripts/m2_recovery_successor.py")
    document = json.loads(read(COMBO / "m2-project/subject-calculation.json"))["new_document"]
    document.update(producer_receipt_id="RCP-20261023-7631", review_receipt_id="RCP-20261023-7632",
        adjudication_receipt_id="RCP-20261023-7633", dossier_path="data/nomenclature/discovery/attempts/m2-eight-source-successor-20261023/producer.json")
    receipts = P.validate_task_receipts(CANDIDATE / "task-receipts.tsv")
    assert receipts["valid"], receipts["errors"][:3]
    read(CANDIDATE / "task-receipts.tsv")
    originals, _ = P._m2_signed_successor_inputs(receipts["by_id"][document["producer_receipt_id"]], document, CANDIDATE)
    for path, raw in originals.items():
        assert path.read_bytes() == raw
        read(path)
    _, _, _, _, corpus, critical = P._current_corpus_for_assembly()
    print("actual standard context entry; source/M1 precheck retained, earlier diagnostics not repeated", flush=True)
    with P._m2_source_predecessor_reads(corpus, critical, document, receipts,
            candidate_root=CANDIDATE, originals=originals) as values:
        old_corpus, old_critical, _, _ = values
        result["old_critical"] = old_critical
        print("old Chinese-only standard validator", flush=True)
        report = P.validate_nomenclature(old_corpus, old_critical, _chinese_only=True)
        save("chinese-report.json", report)
        result["Chinese_only"] = {key: report.get(key) for key in ("valid", "chinese_research_complete", "chinese_projection_sha256", "errors", "warnings")}
        save("chinese-subresults.json", result)
        print(json.dumps(result["Chinese_only"], ensure_ascii=False), flush=True)
        snapshot = P.load_json(P.M2_NOMENCLATURE_SNAPSHOT_PATH)
        result["signed_snapshot"] = snapshot
        result["snapshot_raw_sha256"] = P.sha256_bytes(P.M2_NOMENCLATURE_SNAPSHOT_PATH.read_bytes())
        result["snapshot_subject_sha256"] = P.governed_subject_sha256(snapshot)
        result["actual_report_subject_sha256"] = P.m2_nomenclature_snapshot_subject_sha256(report, old_critical)
        result["snapshot"] = P.validate_m2_nomenclature_snapshot(report, old_critical)
        save("chinese-subresults.json", result)
        print("snapshot " + json.dumps(result["snapshot"], ensure_ascii=False), flush=True)
    for path, raw in originals.items():
        assert path.read_bytes() == raw
    result["formal_24_unchanged"] = True
    result["finished_at"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    save("chinese-subresults.json", result)
    save("chinese-direct-inputs.json", dict(schema_version=1, files=list(READS.values())))

if __name__ == "__main__":
    main()
