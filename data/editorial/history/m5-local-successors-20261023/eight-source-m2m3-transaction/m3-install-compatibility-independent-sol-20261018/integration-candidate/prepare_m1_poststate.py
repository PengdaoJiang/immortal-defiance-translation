"""Exact private M1 target, using the existing assembler plus two compatibility fixes.

No validator callback/result replacement; five exact read-only physical inputs.
Only required output/prestate and temporary files are written below this folder.
"""
from pathlib import Path
from contextlib import contextmanager
from unittest import mock
import copy
import csv
import hashlib
import io
import json
import sys
import tempfile

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = next(parent for parent in HERE.parents if (parent / "project.json").is_file())
sys.path.insert(0, str(ROOT))
from candidate_loader import load_candidate
p = load_candidate()

OUT = HERE / "m1-poststate-v4"
MATERIAL = HERE.parents[1] / "m5-eight-source-materialization-20261023"
COMBINATION = ROOT / "build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/m5-eight-source-successor-combination-20261023"
PHYSICAL = COMBINATION / "physical-m2"
REAL_OPEN = Path.open
REAL_READ = Path.read_bytes
INPUTS = {}

def digest(raw):
    return hashlib.sha256(raw).hexdigest().upper()

def read(path, expected=None):
    raw = REAL_READ(path)
    sha = digest(raw)
    if expected is not None:
        assert sha == expected, (str(path), sha, expected)
    key = path.relative_to(ROOT).as_posix()
    ref = dict(path=key, sha256=sha, bytes=len(raw))
    assert key not in INPUTS or INPUTS[key] == ref, key
    INPUTS[key] = ref
    return raw

def write_json(name, value):
    (OUT / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

@contextmanager
def exact_reads(mapping):
    view = {path.resolve(): raw for path, raw in mapping.items()}
    def open_read(path, mode="r", buffering=-1, encoding=None, errors=None, newline=None):
        key = path.resolve()
        if key not in view:
            return REAL_OPEN(path, mode, buffering=buffering, encoding=encoding, errors=errors, newline=newline)
        if mode not in {"r", "rt", "rb"}:
            raise AssertionError("private mapped input is read-only")
        raw = view[key]
        return io.BytesIO(raw) if "b" in mode else io.StringIO(raw.decode(encoding or "utf-8", errors=errors or "strict"), newline=newline)
    with mock.patch.object(Path, "open", open_read):
        yield

def main():
    assert not OUT.exists(), "never overwrite a prior frozen or attempted output"
    OUT.mkdir()
    tmp = OUT / "temporary"
    tmp.mkdir()
    read(ROOT / "scripts/novel_pipeline.py", "552FD26135F5926ACC8E232500D1233FC7294DEB8C0D396D4C029561620E3A07")
    read(PHYSICAL / "output-locks.json", "102AD9EAB8364092BC9CAD66009D82C83DB8A811EEFC5ABBFDE5F6EBA671CF3F")
    read(PHYSICAL / "PROJECT-input-manifest.prepared.json", "0FB08A54E7DAFBD8781E9D3E9F43A0766625F7216FB101EF7F3623572F68E197")
    witness_path = MATERIAL / "materialization-results.json"
    witness = json.loads(read(witness_path, "7163AB9BF552EE499A9BA764C36D33DF0EB9F2DF638D2CC3CC6DD60F7D713D72"))
    source_inputs = (witness_path, COMBINATION.parent / "m5-eight-source-allocation-20261022/patches.append.json",
        ROOT / "build/cli-construction/m3-frozen-delivery-and-source-20261011-do/job-02/candidate/candidate-build/zh-critical.txt")
    read(source_inputs[1], "BE48635E5075C3423F8C4C84E3BAC37A1AA404B4582DB8F508BC3613CED6F7E2")
    read(source_inputs[2], witness["before_critical_sha256"])
    mapping = {}
    protected = {}
    for logical, ref in witness["candidate_ledgers"].items():
        mapping[ROOT / logical] = read(ROOT / ref["path"], ref["sha256"])
        protected[ROOT / logical] = read(ROOT / logical, witness["before_ledgers"][logical]["sha256"])
    registry = ROOT / "data/governance/task-receipts.tsv"
    protected[registry] = read(registry, "4EC3FA60925C7C06F7607B86AF2A1879728A72C1AE98D8FD765153F0AE39B2B1")
    mapping[registry] = read(PHYSICAL / "proposed-post-M1-registry.tsv", "C70E2E1959A47F7BB1AA6BB18633A561555E875A40FF27E8FBADCDBA5E0D9517")
    actual_rows = list(csv.DictReader(io.StringIO(mapping[registry].decode("utf-8-sig")), delimiter="\t"))
    assert len(actual_rows) == 3647
    new_rows = [row for row in actual_rows if row["receipt_id"] in {f"RCP-20261023-{number}" for number in range(7601, 7613)}]
    assert len(new_rows) == 12
    for row in new_rows:
        doc = json.loads(read(ROOT / row["output_path"], row["output_sha256"]))
        if row["role"] == "producer":
            package = next(value for value in witness["m1_packages"] if value["batch_id"] == row["scope_id"])
            ref = package["canonical_input"]
            assert doc["input_manifest_path"] == ref["path"]
            read(ROOT / ref["path"], ref["sha256"])
    alignment_path = ROOT / "data/alignment/zh-review.tsv"
    old_alignment = read(ROOT / "build/cli-construction/root-m1-thirty-install-20261011/candidate-root/data/alignment/zh-review.tsv", "7A9D2398CF220A2AA824D7E89E63B2F478F7C6E8439A26B688850EBA1791B466")
    protected[alignment_path] = read(alignment_path, digest(old_alignment))
    gate_path = ROOT / "data/editorial/gate.json"
    old_gate_raw = read(gate_path, "DFD422A94DA97FA21B53BDA9FE1EC52957BC76010FB786F6D5DAE905475DF6B5")
    protected[gate_path] = old_gate_raw
    output = OUT / "zh-review.tsv"
    # Necessary old notes fallback is part of the standard governed projection.
    output.write_bytes(old_alignment)
    original_named = tempfile.NamedTemporaryFile
    def private_temporary(*args, **kwargs):
        kwargs["dir"] = tmp
        return original_named(*args, **kwargs)
    with exact_reads(mapping), mock.patch.object(tempfile, "NamedTemporaryFile", private_temporary):
        config = p.load_config()
        _, _, lines, _ = p.read_and_validate_baseline(config)
        records, _ = p.apply_patches(lines, config)
        corpus = p.segment_corpus(records, lines, config)
        critical = digest(("\r\n".join(record.text for record in records) + "\r\n").encode())
        assert critical == witness["after_critical_sha256"]
        print("standard M1 assembly started; exact actual four chains / new critical", critical, flush=True)
        report = p.assemble_m1_alignment_ledger(corpus, output_path=output, source_inputs=source_inputs)
        assert report["valid"] and report["complete_for_translation"], report["errors"][:8]
    after_alignment = output.read_bytes()
    before_rows = list(csv.DictReader(io.StringIO(old_alignment.decode("utf-8-sig")), delimiter="\t"))
    after_rows = list(csv.DictReader(io.StringIO(after_alignment.decode("utf-8-sig")), delimiter="\t"))
    assert len(after_rows) == len(before_rows)
    differences = [dict(scope_id=a["scope_id"], fields=[key for key in a if a[key] != b[key]])
        for a, b in zip(before_rows, after_rows, strict=True) if a != b]
    gate = json.loads(old_gate_raw)
    only_group = "full_text_alignment_completed"
    for ref in gate["artifact_locks"][only_group]:
        logical = ROOT / ref["path"]
        ref["sha256"] = digest(after_alignment if logical == alignment_path else mapping[logical])
    assert gate["editorial_decisions"] == json.loads(old_gate_raw)["editorial_decisions"]
    check_old = json.loads(old_gate_raw)
    check_new = copy.deepcopy(gate)
    check_old["artifact_locks"].pop(only_group)
    check_new["artifact_locks"].pop(only_group)
    assert check_old == check_new
    write_json("gate.proposed.json", gate)
    with exact_reads({**mapping, alignment_path: after_alignment}):
        locks = p.validate_gate_artifact_locks(gate, p.validate_editorial_decisions(gate))
    assert locks["verified"][only_group], locks
    assert not list(tmp.iterdir())
    for path, raw in protected.items():
        assert REAL_READ(path) == raw, "formal byte changed: " + str(path)
    summary = dict(state="private mechanically assembled target, not formal installation or new acceptance",
        standard_assembler="assemble_m1_alignment_ledger", full_standard_M1_validation=True,
        private_code_change="historical M1 prior-P accepts stale; repaired records read as terminal only after complete actual source/M1 precheck and exact accepted batch; governed bytes/status and ordinary intermediate semantics unchanged",
        source_inputs=[dict(path=path.relative_to(ROOT).as_posix(), sha256=digest(REAL_READ(path))) for path in source_inputs],
        source_critical_sha256=critical,
        final_scope_count=report["final_scope_count"], final_batch_count=report["final_batch_count"],
        valid=report["valid"], complete_for_translation=report["complete_for_translation"], errors=report["errors"],
        alignment_sha256=digest(after_alignment), gate_sha256=digest((OUT / "gate.proposed.json").read_bytes()),
        proposed_registry_ref=INPUTS[(PHYSICAL / "proposed-post-M1-registry.tsv").relative_to(ROOT).as_posix()],
        changed_alignment_rows=differences, gate_changed_group_only=only_group,
        gate_decisions_unchanged=True, gate_lock_verification=locks,
        formal_protected_byte_checks=len(protected), formal_writes=False,
        data_routing="exact four after-ledger reads and actual P1 proposed registry; no validation stubs",
        temporary_routing="NamedTemporaryFile physical directory only; no validator result or callback override",
        future_PROJECT_acceptance=False, ordinary_no_argument_recovery_requires_actual_new_PROJECT=True)
    write_json("results.json", summary)
    write_json("input-locks.json", dict(schema_version=1, scope="direct mechanical preparation inputs; standard assembler verifies registered outputs, not copied recursively", files=list(INPUTS.values())))
    print(json.dumps({key: summary[key] for key in ("valid", "complete_for_translation", "final_scope_count", "final_batch_count", "alignment_sha256", "gate_sha256")}, indent=2), flush=True)

if __name__ == "__main__":
    main()
