"""Complete three-interface checks; supersedes the unfrozen reader-only trial."""
from pathlib import Path
import ast
import collections
import copy
import csv
import io
import json
from unittest import mock
from candidate_loader import ROOT, HERE, candidate_source, load_candidate

P = load_candidate()
COMB = ROOT / "build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/m5-eight-source-successor-combination-20261023"
CANDIDATE = COMB / "physical-m2/candidate-root"
READS = {}
def read(path):
    raw = path.read_bytes()
    ref = dict(path=path.relative_to(ROOT).as_posix(), sha256=P.sha256_bytes(raw), bytes=len(raw))
    assert ref["path"] not in READS or READS[ref["path"]] == ref
    READS[ref["path"]] = ref
    return raw
def doc(path): return json.loads(read(path))
def save(name, value):
    (HERE / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

def main():
    enumeration = doc(HERE / "enumeration.json")
    manifest = doc(CANDIDATE / "nomenclature/manifest.json")
    screening = doc(ROOT / manifest["screening_evidence"]["path"])
    registry_raw = read(CANDIDATE / "task-receipts.tsv")
    receipts = P.validate_task_receipts(CANDIDATE / "task-receipts.tsv")
    assert receipts["valid"], receipts["errors"][:4]
    _, _, _, _, corpus, critical = P._current_corpus_for_assembly()
    items = list(csv.DictReader(io.StringIO(read(CANDIDATE / "nomenclature/items.tsv").decode("utf-8-sig")), delimiter="\t"))
    owners = {row["item_id"]: row for row in items}
    count = len(P.m2_external_input_census(owners))
    generated = {row["path"]: row for row in enumeration["generated_source_classes"]}
    paths = {row["logical_path"]: ROOT / row["path"] for row in enumeration["actual_existing_old_physical_witnesses"]}
    evidence = {logical: {"path": logical, "sha256": row["signed_sha256"]} for logical, row in generated.items()}
    def factory(data=receipts):
        return P._m2_screening_evidence_reader(corpus, critical, manifest, screening, data,
            input_count=count, item_count=len(owners))
    reader, verify = factory()
    original_bind = P._m2_source_old_read_bindings
    calls, captured = [], []
    def observe(*args, **kwargs):
        result = original_bind(*args, **kwargs)
        calls.append(dict(old_critical=result[2], exact_old_read_domain=len(result[0])))
        captured.append((args, kwargs, result))
        return result
    negatives = []
    def reject(label, operation):
        try: operation()
        except P.PipelineError as exc: negatives.append(dict(case=label, rejected=True, error=str(exc)))
        else: raise AssertionError("negative passed: " + label)
    real_open = Path.open
    def inject_read(path, raw):
        def opened(target, mode="r", buffering=-1, encoding=None, errors=None, newline=None):
            if target.resolve() == path.resolve():
                assert mode in {"r", "rt", "rb"}, "negative fixture may not write"
                return io.BytesIO(raw) if "b" in mode else io.StringIO(raw.decode(encoding or "utf-8"), newline=newline)
            return real_open(target, mode, buffering=buffering, encoding=encoding, errors=errors, newline=newline)
        return mock.patch.object(Path, "open", opened)
    print("actual new PROJECT/source/M1/old-new metadata proof: candidate interface", flush=True)
    with mock.patch.object(P, "_m2_source_old_read_bindings", side_effect=observe):
        reads = collections.Counter()
        for group in screening["dispositions"]:
            for ref in group["evidence"]:
                if ref["path"] in generated:
                    assert reader(ref) == paths[ref["path"]]
                    reads[ref["path"]] += 1
        verify()
    assert len(calls) == 1 and calls[0]["exact_old_read_domain"] == 10
    assert reads == {"build/zh-critical.txt": 443, "build/manifests/paragraphs.jsonl": 480, "build/manifests/source-units.jsonl": 328}
    args, kwargs, actual_binding = captured[0]
    old_corpus = actual_binding[1]
    # Pure projection checker arguments are the genuine old/new corpus objects
    # returned by the actual complete precheck, never fabricated acceptance.
    for logical in ("build/manifests/paragraphs.jsonl", "build/manifests/source-units.jsonl"):
        for label, path in (("old", paths[logical]), ("current", ROOT / logical)):
            with inject_read(path, b'{"wrong_projection_record": true}\n'):
                reject(logical + ":wrong-" + label + "-projection", lambda: P._m2_source_generated_metadata(old_corpus, corpus, paths["build/zh-critical.txt"]))
    logical = "build/manifests/source-units.jsonl"
    with inject_read(paths[logical], paths[logical].read_bytes() + b"\n"):
        reject("extra-old-projection-row", lambda: P._m2_source_generated_metadata(old_corpus, corpus, paths["build/zh-critical.txt"]))
    for logical, row in generated.items():
        assert reader({"path": logical, "sha256": row["current_sha256"]}) == (ROOT / logical).resolve()
        read(ROOT / logical)
        read(paths[logical])
        reject(logical + ":wrong-old-hash", lambda logical=logical: reader({"path": logical, "sha256": "0" * 64}))
    reject("arbitrary-generated-name", lambda: reader({"path": "build/manifests/volumes.jsonl", "sha256": generated["build/manifests/paragraphs.jsonl"]["signed_sha256"]}))
    reject("cross-file-hash", lambda: reader({"path": "build/manifests/paragraphs.jsonl", "sha256": generated["build/manifests/source-units.jsonl"]["signed_sha256"]}))
    real_read = Path.read_bytes
    for logical in ("build/manifests/paragraphs.jsonl", "build/manifests/source-units.jsonl"):
        for label, path in (("old", paths[logical]), ("current", ROOT / logical)):
            def drift(target, path=path):
                return b"negative drift; no disk write" if target.resolve() == path.resolve() else real_read(target)
            with mock.patch.object(Path, "read_bytes", drift):
                reject(logical + ":" + label + "-drift-after-reuse", verify)
    missing_a = copy.deepcopy(receipts)
    missing_a["by_id"]["RCP-20261023-7633"]["status"] = "stale"
    no_a, _ = factory(missing_a)
    reject("missing-new-A", lambda: no_a(evidence["build/manifests/paragraphs.jsonl"]))
    # Actual existing context: it must expose the old generated originals to
    # old7404 validators, without requiring that old P to sign future refs.
    print("actual exact old7404/D9 context, plus write rejection and exception restoration", flush=True)
    before_open = Path.open
    old_context = {}
    try:
        with P._m2_source_predecessor_reads(*args, **kwargs) as values:
            _, _, _, _, actual_old_corpus, actual_old_critical = P._current_corpus_for_assembly()
            assert actual_old_corpus == values[0] and actual_old_critical == values[1] == generated["build/zh-critical.txt"]["signed_sha256"]
            actual_old_receipts = P.validate_task_receipts()
            assert actual_old_receipts["valid"]
            old_scope = P.resolve_accepted_receipt_scope(actual_old_receipts, stage="M2", scope_id="PROJECT")
            assert old_scope["valid"] and old_scope["adjudication_receipt_id"] == "RCP-20261018-7406"
            old_manifest = P.load_json(P.NOMENCLATURE_MANIFEST_PATH)
            old_screen = P.load_json(P._m2_locked_reference(old_manifest["screening_evidence"]))
            old_reader, old_verify = P._m2_screening_evidence_reader(values[0], values[1], old_manifest, old_screen,
                actual_old_receipts, input_count=count, item_count=len(owners))
            # If the strict ten-file context were incomplete, this would try
            # to run a source locator on old7404 and fail. No new proof is used.
            with mock.patch.object(P, "_m2_source_old_read_bindings", side_effect=AssertionError("old context must not request a new chain")):
                for logical, ref in evidence.items():
                    assert old_reader(ref) == (ROOT / logical).resolve()
                    assert P.sha256_bytes((ROOT / logical).read_bytes()) == ref["sha256"]
                old_verify()
            for logical in evidence:
                for mode in ("w", "wb", "a", "r+"):
                    reject("old-context:" + logical + ":" + mode, lambda logical=logical, mode=mode: (ROOT / logical).open(mode))
            old_context = dict(old_critical=values[1], accepted_M2_A=old_scope["adjudication_receipt_id"],
                old_three_evidence_strict_reader=True, no_future_source_locator_on_old_P=True,
                source_reconstructed_from_actual_old_ledgers=True)
            raise RuntimeError("intentional bounded context exception")
    except RuntimeError as exc:
        assert str(exc) == "intentional bounded context exception"
    assert Path.open is before_open
    for logical, row in generated.items(): assert P.sha256_bytes((ROOT / logical).read_bytes()) == row["current_sha256"]
    old_context["exception_restored_current_generated_reads"] = True
    # Exact accepted proposed registry byte view only; no formal post-state or
    # receipts are created. It proves immutable old24, not live24 equality, is
    # the reader's post-registry dependency.
    print("actual accepted A56 post-registry read view, new source and metadata retained", flush=True)
    post_reader, post_verify = factory()
    post_calls = []
    def post_observe(*post_args, **post_kwargs):
        result = original_bind(*post_args, **post_kwargs)
        post_calls.append(result[2])
        return result
    with inject_read(ROOT / "data/governance/task-receipts.tsv", registry_raw), mock.patch.object(P, "_m2_source_old_read_bindings", side_effect=post_observe):
        for ref in evidence.values(): assert post_reader(ref) == paths[ref["path"]]
        post_verify()
    assert len(post_calls) == 1
    verify()
    before, candidate = candidate_source()
    def functions(source): return {node.name: node for node in ast.parse(source).body if isinstance(node, (ast.FunctionDef, ast.ClassDef))}
    a, b = functions(before), functions(candidate)
    changed = sorted(name for name in a if ast.dump(a[name], include_attributes=False) != ast.dump(b[name], include_attributes=False))
    assert changed == ["_m2_screening_evidence_reader", "_m2_source_old_read_bindings", "_m2_source_predecessor_reads"]
    save("results-complete.json", dict(actual_candidate_proof_calls=calls, exact_generated_evidence_reads=dict(reads),
        old_and_current_jsonl_standard_projections_checked=True, old_and_current_hashes=generated,
        negatives=negatives, all_negatives_rejected=True, actual_old7404_context=old_context,
        post_registry_check=dict(actual_registry_sha256=P.sha256_bytes(registry_raw), proof_calls=len(post_calls),
            exact_signed_24_immutable_predecessors=True, real_source_M1_precheck=True,
            proposed_accepted_registry_read_only_view=True, not_actual_M2_installation=True),
        existing_functions_changed=changed, formal_source_and_metadata_not_replaced=True,
        source_anchors_and_all_other_validators_AST_unchanged=True, whole_QA_guard_assembler_Git=False,
        formal_writes=False, no_new_research_or_acceptance=True))
    save("read-inputs-complete.json", dict(files=list(READS.values())))
    print(json.dumps(dict(candidate_proof_calls=len(calls), old_context=True, post_registry_proof_calls=len(post_calls),
        evidence_count=sum(reads.values()), negatives=len(negatives), all_passed=True)), flush=True)

if __name__ == "__main__": main()
