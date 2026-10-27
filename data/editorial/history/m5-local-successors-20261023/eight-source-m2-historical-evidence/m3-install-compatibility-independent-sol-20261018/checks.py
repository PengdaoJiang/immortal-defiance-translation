"""Actual bounded evidence read and inherited21 checks; no full validator/assemble."""
from pathlib import Path
import ast
import copy
import csv
import io
import json
from unittest import mock
from candidate_loader import ROOT, HERE, candidate_source, load_candidate

P = load_candidate()
COMBINATION = ROOT / "build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/m5-eight-source-successor-combination-20261023"
CANDIDATE = COMBINATION / "physical-m2/candidate-root"
READS = {}

def read(path):
    raw = path.read_bytes()
    ref = dict(path=path.relative_to(ROOT).as_posix(), sha256=P.sha256_bytes(raw), bytes=len(raw))
    assert ref["path"] not in READS or READS[ref["path"]] == ref
    READS[ref["path"]] = ref
    return raw
def doc(path): return json.loads(read(path))
def parse(path): return list(csv.DictReader(io.StringIO(read(path).decode("utf-8-sig")), delimiter="\t"))
def save(name, value):
    (HERE / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

def main():
    manifest = doc(CANDIDATE / "nomenclature/manifest.json")
    screening = doc(ROOT / manifest["screening_evidence"]["path"])
    registry = CANDIDATE / "task-receipts.tsv"
    read(registry)
    receipts = P.validate_task_receipts(registry)
    assert receipts["valid"], receipts["errors"][:4]
    _, _, _, _, corpus, critical = P._current_corpus_for_assembly()
    assert critical == "B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0"
    tables = {name: parse(CANDIDATE / f"nomenclature/{name}.tsv") for name in P.NOMENCLATURE_TABLE_SCHEMAS}
    owners = {row["item_id"]: row for row in tables["items"]}
    input_count = len(P.m2_external_input_census(owners))
    historical = [ref for group in screening["dispositions"] for ref in group["evidence"] if ref["path"] == "build/zh-critical.txt"]
    assert len(historical) == 443 and len({ref["sha256"] for ref in historical}) == 1
    try:
        P._m2_locked_reference(historical[0])
    except P.PipelineError as error:
        original_failure = str(error)
    else:
        raise AssertionError("the original physical reader unexpectedly accepted D9 at B180")
    def factory(data=receipts, actual_corpus=corpus, actual_critical=critical):
        return P._m2_screening_evidence_reader(actual_corpus, actual_critical, manifest, screening, data,
            input_count=input_count, item_count=len(owners))
    reader, verify = factory()
    real_bindings = P._m2_source_old_read_bindings
    calls = []
    def observed_bindings(*args, **kwargs):
        # Observation only; exact original implementation and return are used.
        answer = real_bindings(*args, **kwargs)
        calls.append(dict(old_critical=answer[2], exact_read_domain=len(answer[0])))
        return answer
    print("real accepted PROJECT / exact24 / source-four-M1 proof started", flush=True)
    with mock.patch.object(P, "_m2_source_old_read_bindings", side_effect=observed_bindings):
        paths = [reader(ref) for ref in historical]
        verify()
    assert len(calls) == 1 and len(set(paths)) == 1
    old_path = paths[0]
    assert P.sha256_bytes(read(old_path)) == historical[0]["sha256"]
    assert reader({"path": "build/zh-critical.txt", "sha256": critical}) == (ROOT / "build/zh-critical.txt").resolve()
    read(ROOT / "build/zh-critical.txt")
    negatives = []
    def reject(name, operation):
        try: operation()
        except P.PipelineError as exc: negatives.append(dict(case=name, rejected=True, error=str(exc)))
        else: raise AssertionError("negative passed: " + name)
    reject("different-old-hash", lambda: reader({"path": "build/zh-critical.txt", "sha256": "0" * 64}))
    reject("other-logical-path", lambda: reader({"path": "build/not-the-critical.txt", "sha256": historical[0]["sha256"]}))
    naked, _ = factory(actual_corpus=None)
    reject("no-actual-source-context", lambda: naked(historical[0]))
    wrong_source, _ = factory(actual_critical="F" * 64)
    reject("wrong-current-source", lambda: wrong_source(historical[0]))
    missing_a = copy.deepcopy(receipts)
    missing_a["by_id"]["RCP-20261023-7633"]["status"] = "stale"
    no_a, _ = factory(missing_a)
    reject("no-actual-new-PROJECT-A", lambda: no_a(historical[0]))
    wrong_p = copy.deepcopy(receipts)
    wrong_p["by_id"]["RCP-20261023-7631"]["task_id"] = "/root/not_the_actual_source_project_author"
    bad_p, _ = factory(wrong_p)
    reject("wrong-real-P-identity", lambda: bad_p(historical[0]))
    real_read = Path.read_bytes
    def drift(path):
        return b"negative injected drift; no disk mutation" if path.resolve() == old_path.resolve() else real_read(path)
    with mock.patch.object(Path, "read_bytes", drift):
        reject("old-witness-drift-after-reuse", verify)
    # The 21 missing required items are later genuinely inherited groups; check
    # those exact original chain/member validators, not the entire QA report.
    required = {"NOM-001169", *(f"NOM-{number:06d}" for number in range(3338, 3358))}
    groups = [group for group in screening["dispositions"] if required & set(group["item_ids"])]
    assert len(groups) == 21 and all("inherited_chain" in group for group in groups)
    source_metadata = {row["source_id"]: row for row in parse(CANDIDATE / "research/sources.tsv")}
    census = P.m2_external_input_census(owners)
    additions = {value["item_id"] for value in census.values() if value.get("variants")
        and all(row["source"] == "actual-addition" for row in value["variants"])}
    inner = []
    for group in groups:
        members, errors = P._validate_m2_external_inherited_chain(group, item_owners=owners, tables=tables,
            source_metadata=source_metadata, evidence_refs={(ref["path"], ref["sha256"]) for ref in group["evidence"]},
            group_anchors={row["anchor"]: row["sha256"] for row in group["local_anchors"]},
            input_anchors={key: value["anchor"] for key, value in census.items() if value.get("tp")},
            receipts=receipts, actual_addition_ids=additions)
        assert not errors and required & set(members), (group["group_id"], errors[:5])
        inner.append(dict(group_id=group["group_id"], inherited_item_ids=sorted(members), errors=errors))
    # Confirm that the old/new local-anchor logic itself was not changed.
    before, candidate = candidate_source()
    def anchor_block(source):
        function = next(node for node in ast.parse(source).body if getattr(node, "name", "") == "validate_m2_external_screening")
        return next(node for node in ast.walk(function) if isinstance(node, ast.For)
            and isinstance(node.iter, ast.Subscript) and isinstance(node.iter.value, ast.Name)
            and node.iter.value.id == "group" and isinstance(node.iter.slice, ast.Constant) and node.iter.slice.value == "local_anchors")
    assert ast.dump(anchor_block(before), include_attributes=False) == ast.dump(anchor_block(candidate), include_attributes=False)
    # Execute that exact unchanged loop against one actual current B180 group,
    # proving that D9 anchor bytes cannot stand in for the current source.
    actual = next(group for group in screening["dispositions"] if "NOM-000103" in group["item_ids"])
    current_anchors = {paragraph.paragraph_id: paragraph.zh_critical for paragraph in corpus.paragraphs}
    bad_group = copy.deepcopy(actual)
    bad_group["local_anchors"][0]["sha256"] = "0" * 64
    block = ast.fix_missing_locations(ast.Module(body=[anchor_block(candidate)], type_ignores=[]))
    env = dict(P.__dict__, group=bad_group, anchors={}, context_anchors=current_anchors, gid=bad_group["group_id"])
    reject("wrong-current-local-anchor-still-rejected", lambda: exec(compile(block, "unchanged-current-anchor-loop", "exec"), env))
    verify()
    save("results.json", dict(original_first_failure=original_failure, actual_current_critical=critical,
        actual_historical_critical=historical[0]["sha256"], historical_evidence_count=len(historical), proof_calls=calls,
        actual_D9_reuse=True, current_B180_reference_unchanged=True, actual_21_inherited_groups=inner,
        negatives=negatives, current_anchor_loop_AST_unchanged=True, full_nomenclature_QA_guard_assembly=False,
        new_M2_transaction_success_not_claimed=True, formal_writes=False))
    save("read-inputs.json", dict(files=list(READS.values())))
    print(json.dumps(dict(evidence_reads=443, proof_calls=len(calls), inherited_items=21, negatives=len(negatives), all_rejected=True)), flush=True)

if __name__ == "__main__": main()
