"""Independent bounded recheck of the issued-callback binding only."""
from pathlib import Path
import ast
import copy
import csv
import difflib
import hashlib
import importlib.util
import io
import json
import sys
from unittest import mock

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = next(parent for parent in HERE.parents if (parent / "project.json").is_file())
AUTHOR = ROOT / "build/native-construction/m3-install-compatibility-independent-sol-20261018/m5-eight-source-successor-wiring-fix-20261023"
PREVIOUS = HERE.parent / "m5-eight-source-successor-wiring-independent-20261023"
sys.path.insert(0, str(ROOT))
from scripts import pipeline_governance as governance
READS = {}

def read(path):
    raw = path.read_bytes()
    key = path.relative_to(ROOT).as_posix()
    entry = dict(path=key, sha256=hashlib.sha256(raw).hexdigest().upper(), bytes=len(raw))
    assert key not in READS or READS[key] == entry, "input changed: " + key
    READS[key] = entry
    return raw

def doc(path): return json.loads(read(path))
def rows(raw): return list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig")), delimiter="\t"))
def module(name, path):
    read(path)
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    sys.modules[name] = value
    spec.loader.exec_module(value)
    return value

def main():
    for name, expected in {
        "REPORT.md": "8DD7AA19982934ECC1D19F20B1C3AA219DCDF71D685753443CF5592E0FAB4190",
        "output-locks.json": "C979F86214F0CEAE56D9E0CF60C812C826256DD29ABA9B9B21B926F0B1125B0F",
        "binding-only.patch": "5BBCD521466FAB11CA46A03A5F626AC965B74EFB25D56599950E3F2A318854DC",
        "candidate.patch": "9E2599D2BE9131302447CC6A037512BBE7ECEBFA0BA767CDA097DA634BD959C9",
    }.items():
        assert hashlib.sha256(read(AUTHOR / name)).hexdigest().upper() == expected
    locks = doc(AUTHOR / "output-locks.json")
    for item in locks["files"]:
        raw = read(ROOT / item["path"])
        assert hashlib.sha256(raw).hexdigest().upper() == item["sha256"] and len(raw) == item["bytes"]
    old_report = read(PREVIOUS / "REPORT.md")
    assert hashlib.sha256(old_report).hexdigest().upper() == "D89B3FBB4B000A4B0E2D85C6BD823E25C8A0DCE409FDAFE51032FDEBC8EA703E"
    read(PREVIOUS / "input-locks.json")
    read(PREVIOUS / "output-locks.json")
    read(ROOT / "scripts/novel_pipeline.py")
    loader = module("independent_binding_fix_loader", AUTHOR / "candidate_loader.py")
    before, candidate = loader.candidate_source()
    previous = loader.old_loader.candidate_source()[1]
    assert hashlib.sha256(candidate.encode()).hexdigest().upper() == "5A26EC2E61986C60452BB27ACF7388790322DA8483692FD801E5393853C6E70B"
    for name, base in (("candidate.patch", before), ("binding-only.patch", previous)):
        generated = "".join(difflib.unified_diff(base.splitlines(True), candidate.splitlines(True), fromfile="a/scripts/novel_pipeline.py", tofile="b/scripts/novel_pipeline.py"))
        assert generated.encode() == read(AUTHOR / name)
    def definitions(text):
        return {node.name: ast.dump(node, include_attributes=False) for node in ast.parse(text).body if isinstance(node, (ast.FunctionDef, ast.ClassDef))}
    prior_nodes, fixed_nodes = definitions(previous), definitions(candidate)
    changed = sorted(name for name in prior_nodes if prior_nodes[name] != fixed_nodes.get(name))
    added = sorted(set(fixed_nodes) - set(prior_nodes))
    assert changed == ["_m1_source_successor_reconstructor", "validate_m1_alignment_batch_artifacts"]
    assert added == ["_m1_bind_source_reconstructor_issuer"]
    old = loader.old_loader.load_candidate()
    fixed = loader.load_candidate()
    registry_raw = read(ROOT / "data/governance/task-receipts.tsv")
    registry_rows = rows(registry_raw)
    by_id = {row["receipt_id"]: row for row in registry_rows}
    ids = tuple(f"RCP-20261011-{role}003" for role in (1, 2, 3))
    def actual_reader(logical): return read(ROOT / logical)
    receipts = governance.validate_selected_task_receipts(ids, workspace_root=ROOT, byte_reader=actual_reader)
    assert receipts["valid"], receipts["errors"]
    producer = doc(ROOT / by_id[ids[0]]["output_path"])
    manifest = doc(ROOT / producer["input_manifest_path"])
    witness = doc(AUTHOR.parent / "m5-eight-source-materialization-20261023/materialization-results.json")
    after_locks = [dict(path=logical, sha256=witness["candidate_ledgers"][logical]["sha256"]) for logical in fixed.M1_ALIGNMENT_INPUT_PATHS]
    current = {**copy.deepcopy(manifest), "locked_inputs": after_locks}
    scope_rows = {row["scope_id"]: row for row in rows(read(ROOT / "build/cli-construction/root-m1-thirty-install-20261011/candidate-root/data/alignment/zh-review.tsv"))}
    batch = dict(batch_id=producer["batch_id"], scope_ids=[row["scope_id"] for row in producer["scope_records"]])
    kwargs = dict(batch=batch, rows_by_scope=scope_rows, receipts=receipts, producer_receipt_id=ids[0],
        review_receipt_id=ids[1], adjudication_receipt_id=ids[2], dossier_path=by_id[ids[0]]["output_path"], subject_sha256=producer["subject_sha256"])
    calls = []
    def unissued(*args):
        calls.append("unissued")
        return producer["input_manifest_sha256"]
    with mock.patch.object(old, "chinese_alignment_batch_input_manifest", return_value=current):
        old_ordinary = old.validate_m1_alignment_batch_artifacts(object(), **kwargs)
        old_exploit = old.validate_m1_alignment_batch_artifacts(object(), **kwargs,
            _input_reconstructor=(unissued, old._M1_SOURCE_RECONSTRUCTOR_CAPABILITY))
    assert len(old_ordinary) == 2 and old_exploit == [] and calls == ["unissued"]
    calls.clear()
    assert not hasattr(fixed, "_M1_SOURCE_RECONSTRUCTOR_CAPABILITY")
    assert not hasattr(fixed, "_m1_bind_source_reconstructor_issuer")
    with mock.patch.object(fixed, "chinese_alignment_batch_input_manifest", return_value=current), mock.patch.object(fixed, "_m1_source_successor_reconstructor", side_effect=AssertionError("no real precheck in old-exploit negative")):
        fixed_exploit = fixed.validate_m1_alignment_batch_artifacts(object(), **kwargs,
            _input_reconstructor=(unissued, old._M1_SOURCE_RECONSTRUCTOR_CAPABILITY))
    assert any("was not issued" in error for error in fixed_exploit) and not calls
    with mock.patch.object(fixed, "chinese_alignment_batch_input_manifest", return_value=manifest):
        no_delta_errors = fixed.validate_m1_alignment_batch_artifacts(object(), **kwargs)
    assert no_delta_errors == []

    # Same independently written fixture as the previous review. Redirect only
    # its output directory and loader; the full new P/C/A/source precheck runs.
    fixture = module("independent_real_chain_fixture_binding_fix", PREVIOUS / "real_chain_check.py")
    fixture.HERE = HERE
    fixture.load_candidate = lambda: fixed
    genuine_pairs = []
    real_precheck = fixed._m1_source_successor_reconstructor
    def observe(*args):
        value = real_precheck(*args)
        genuine_pairs.append(value)
        return value
    with mock.patch.object(fixed, "_m1_source_successor_reconstructor", side_effect=observe):
        fixture.main()
    assert len(genuine_pairs) == 1
    genuine = genuine_pairs[0]
    actual_positive = doc(HERE / "real-chain-results.json")
    assert actual_positive["real_source_precheck_executed"] is True
    assert actual_positive["selected_receipt_check"] == dict(valid=True, errors=[], selected_count=27)
    assert actual_positive["actual_unchanged_batch_after_real_precheck"]["errors"] == []
    assert len(actual_positive["changed_four_cannot_fallback"]) == 4
    class EqualButNotIdentical:
        def __call__(self, *args): return unissued(*args)
        def __hash__(self): return hash(genuine[0])
        def __eq__(self, other): return True
    class NonWeakrefCallable:
        __slots__ = ()
        def __call__(self, *args): return unissued(*args)
    attacks = [
        ("stolen real credential with arbitrary callback", (unissued, genuine[1])),
        ("equal/hash-matching but not identical callback", (EqualButNotIdentical(), genuine[1])),
        ("genuine callback with different credential", (genuine[0], object())),
        ("bare callback", unissued),
        ("non-weakref callable with real credential", (NonWeakrefCallable(), genuine[1])),
    ]
    mutations = []
    with mock.patch.object(fixed, "chinese_alignment_batch_input_manifest", return_value=current):
        for name, attack in attacks:
            errors = fixed.validate_m1_alignment_batch_artifacts(object(), **kwargs, _input_reconstructor=attack)
            assert errors and any("M1 exact source inheritance rejected" in error for error in errors) and not calls
            mutations.append(dict(case=name, rejected=True, callback_calls=0, errors=errors))
        genuine_errors = fixed.validate_m1_alignment_batch_artifacts(object(), **kwargs, _input_reconstructor=genuine)
    assert genuine_errors == []
    assert read(ROOT / "data/governance/task-receipts.tsv") == registry_raw
    assert read(PREVIOUS / "REPORT.md") == old_report
    for entry in fixture.READS.values():
        if entry["path"] in READS: assert READS[entry["path"]] == entry
        READS[entry["path"]] = entry
    # Generated result is an output, not an external input dependency.
    READS.pop((HERE / "real-chain-results.json").relative_to(ROOT).as_posix(), None)
    result = dict(
        reviewer_task_id="/root/m3_final_delivery_verification_sol",
        candidate_LF_sha256=hashlib.sha256(candidate.encode()).hexdigest().upper(),
        author_output_lock_count_verified=len(locks["files"]),
        exact_patches_reconstructed=True, changed_existing_definitions=changed, added_definition=added,
        other_old_candidate_definitions_AST_unchanged=True,
        old_exploit=dict(reproduced=True, ordinary_errors=old_ordinary, attack_errors=old_exploit, callback_calls=1),
        fixed_old_exploit=dict(rejected=True, errors=fixed_exploit, callback_calls=0),
        ordinary_no_delta_errors=no_delta_errors,
        real_full_source_precheck_count=len(genuine_pairs),
        real_four_new_chains_positive=True, selected_actual_outputs=27,
        issued_pair_mutations=mutations, genuine_pair_after_mutations_errors=genuine_errors,
        formal_registry_observed_rows=len(registry_rows), formal_registry_observed_sha256=hashlib.sha256(registry_raw).hexdigest().upper(),
        original_frozen_review_retained=True, no_full_QA_guard_build_or_assembly=True,
        formal_writes=False, no_literary_verdict=True)
    (HERE / "review-results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    (HERE / "test-inputs.json").write_text(json.dumps(dict(files=list(READS.values())), ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(result, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
