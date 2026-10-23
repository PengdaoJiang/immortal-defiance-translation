"""One actual nested guard and bounded read-set negatives; no outer M3/assembly."""
from pathlib import Path
import ast
import datetime
import hashlib
import importlib
import json
from unittest import mock
from candidate_loader import ROOT, HERE, load_candidate, source

P = load_candidate()
REUSE = importlib.import_module(P.M3M2GuardReadSet.__module__)
COMBO = ROOT / "build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/m5-eight-source-successor-combination-20261023"
CANDIDATE = COMBO / "physical-m2/candidate-root"
DIAGNOSTIC = HERE.parent / "m5-eight-source-m2-predecessor-guard-diagnostic-20261023"
READS = {}

def read(path):
    raw = path.read_bytes()
    ref = dict(path=path.relative_to(ROOT).as_posix(), sha256=hashlib.sha256(raw).hexdigest().upper(), bytes=len(raw))
    assert ref["path"] not in READS or READS[ref["path"]] == ref
    READS[ref["path"]] = ref
    return raw

def save(name, value):
    (HERE / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

def main():
    result = dict(started_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        scope="one actual unchanged guard nested in real signed old-source context and unchanged observer; no outer M3/QA/assembler")
    negatives = []
    def reject(label, operation, error_type):
        try:
            operation()
        except error_type as exc:
            negatives.append(dict(case=label, error=str(exc), rejected=True))
        else:
            raise AssertionError("negative passed: " + label)
    for logical in ("scripts/novel_pipeline.py", "scripts/m3_m2_validation_reuse.py", "scripts/m2_recovery_successor.py"):
        read(ROOT / logical)
    for name in ("subresults.json", "chinese-subresults.json", "observer-subresults.json"):
        read(DIAGNOSTIC / name)
    enumeration = json.loads(read(HERE.parent / "m5-eight-source-m2-generated-evidence-20261023/enumeration.json"))
    generated = {row["path"]: row for row in enumeration["generated_source_classes"]}
    physical = {row["logical_path"]: ROOT / row["path"] for row in enumeration["actual_existing_old_physical_witnesses"]}
    for logical in generated:
        assert P.sha256_bytes(read(ROOT / logical)) == generated[logical]["current_sha256"]
        assert P.sha256_bytes(read(physical[logical])) == generated[logical]["signed_sha256"]
    document = json.loads(read(COMBO / "m2-project/subject-calculation.json"))["new_document"]
    document.update(producer_receipt_id="RCP-20261023-7631", review_receipt_id="RCP-20261023-7632",
        adjudication_receipt_id="RCP-20261023-7633", dossier_path="data/nomenclature/discovery/attempts/m2-eight-source-successor-20261023/producer.json")
    receipts = P.validate_task_receipts(CANDIDATE / "task-receipts.tsv")
    assert receipts["valid"], receipts["errors"][:3]
    read(CANDIDATE / "task-receipts.tsv")
    originals, _ = P._m2_signed_successor_inputs(receipts["by_id"][document["producer_receipt_id"]], document, CANDIDATE)
    signed = json.loads(read(COMBO / "m2-project/PROJECT-input-manifest.json"))["accepted_successor"]
    for ref in [*signed["predecessor_files"], *signed["source_inputs"], *signed["source_predecessor"].values()]:
        assert P.sha256_bytes(read(ROOT / ref["path"])) == ref["sha256"]
    for path, raw in originals.items():
        assert path.read_bytes() == raw
        read(path)
    _, _, _, _, corpus, critical = P._current_corpus_for_assembly()
    result["current_critical"] = critical
    before_open = Path.open
    print("actual signed source/M1 precheck and exact old ten-input read domain", flush=True)
    try:
        with P._m2_source_predecessor_reads(corpus, critical, document, receipts,
                candidate_root=CANDIDATE, originals=originals) as values:
            old_corpus, old_critical, _, alignment = values
            result["old_critical"] = old_critical
            result["real_new_M1_precheck"] = {key: alignment.get(key) for key in ("valid", "complete_for_translation", "errors")}
            print("one actual require_m2_external_acceptance_for_m3 inside unchanged read-set observer", flush=True)
            observer = P.M3M2GuardReadSet()
            with observer:
                report = P.require_m2_external_acceptance_for_m3(P.M2_NOMENCLATURE_SNAPSHOT_PATH)
            binding = observer.freeze()
            result["actual_nested_guard"] = dict(valid=report["valid"], chinese_research_complete=report["chinese_research_complete"],
                chinese_projection_sha256=report["chinese_projection_sha256"], errors=report["errors"], warnings_count=len(report["warnings"]),
                prior_plain_report_projection=json.loads((DIAGNOSTIC / "chinese-subresults.json").read_bytes())["Chinese_only"]["chinese_projection_sha256"])
            assert report["valid"] and report["chinese_research_complete"] and not report["errors"]
            assert report["chinese_projection_sha256"] == result["actual_nested_guard"]["prior_plain_report_projection"]
            dependencies = dict(binding.dependencies)
            selected = []
            for logical in ("build/manifests/paragraphs.jsonl", "build/manifests/source-units.jsonl"):
                for label, path in (("current-logical", ROOT / logical), ("exact-old-physical", physical[logical])):
                    key = REUSE._path_key(path)
                    assert key in dependencies
                    selected.append(dict(role=label, path=path.relative_to(ROOT).as_posix(), signature=dependencies[key]))
            result["guard_readset"] = dict(dependency_count=len(dependencies), selected_metadata=selected,
                both_old_physical_and_current_formal_monitored=True, freeze_succeeded=True)
            save("results.json", result)
            print("real nested guard returned valid; both metadata endpoints monitored", flush=True)
            actual_stat = REUSE._stat_signature
            for row in selected:
                changed_key = REUSE._path_key(ROOT / row["path"])
                def drift(path, changed_key=changed_key):
                    signature = actual_stat(path)
                    if REUSE._path_key(path) == changed_key:
                        return (*signature[:-1], signature[-1] + 1)
                    return signature
                with mock.patch.object(REUSE, "_stat_signature", drift):
                    reject("readset drift:" + row["role"] + ":" + row["path"],
                        lambda: REUSE.assert_m3_m2_guard_dependencies_unchanged(binding), P.M3M2AcceptanceReuseError)
            REUSE.assert_m3_m2_guard_dependencies_unchanged(binding)
            for logical in ("build/manifests/paragraphs.jsonl", "build/manifests/source-units.jsonl"):
                for mode in ("w", "wb", "a", "r+"):
                    reject("bound metadata write:" + logical + ":" + mode,
                        lambda logical=logical, mode=mode: (ROOT / logical).open(mode), P.PipelineError)
                reject("wrong signed hash:" + logical,
                    lambda logical=logical: P._m2_locked_reference(dict(path=logical, sha256="0" * 64)), P.PipelineError)
                assert P.sha256_bytes((ROOT / logical).read_bytes()) == generated[logical]["signed_sha256"]
            # This intentional exception exercises the existing finally and
            # exact watched old/current locks, not a replacement cleanup path.
            raise RuntimeError("bounded intentional exception after actual guard")
    except RuntimeError as exc:
        assert str(exc) == "bounded intentional exception after actual guard"
    assert Path.open is before_open
    for logical in generated:
        assert P.sha256_bytes((ROOT / logical).read_bytes()) == generated[logical]["current_sha256"]
    for path, raw in originals.items():
        assert path.read_bytes() == raw
    before, candidate = source()
    def functions(text):
        return {node.name: node for node in ast.parse(text).body if isinstance(node, (ast.FunctionDef, ast.ClassDef))}
    a, b = functions(before), functions(candidate)
    changed = [name for name in a if ast.dump(a[name], include_attributes=False) != ast.dump(b[name], include_attributes=False)]
    assert changed == ["_m2_source_predecessor_reads"] and a.keys() == b.keys()
    result.update(negatives=negatives, all_negatives_rejected=True, negatives_count=len(negatives),
        exception_restored_old_and_current_readers=True, actual_24_formal_inputs_unchanged=True,
        changed_functions=changed, observer_and_all_validators_AST_unchanged=True,
        no_full_outer_M3_QA_guard_suite_or_assembly=True, no_formal_writes_or_Git=True,
        finished_at=datetime.datetime.now(datetime.timezone.utc).isoformat())
    save("results.json", result)
    save("direct-inputs.json", dict(schema_version=1, scope="direct narrow test inputs and actual signed references, not recursive evidence copies", files=list(READS.values())))
    print(json.dumps(dict(nested_guard_valid=True, physical_and_logical_metadata_watched=True, negative_count=len(negatives), formal_24_unchanged=True)))

if __name__ == "__main__":
    main()
