"""Bounded independent review probes; never execute the production writer.

Run with python -B. Disposable rollback fixtures stay below this job and are
removed by TemporaryDirectory. Real repository inputs are read only. Mocked
entry tests stop before preparation/transactions and confer no authority.
"""
from __future__ import annotations

import copy
import csv
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
from unittest.mock import patch

JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[5]
TECH = ROOT / "data/editorial/m7/technical/final-reception"
sys.path.insert(0, str(TECH))
import check_current as a
import write_steps as w

p = a.p
RESULTS = []


def digest(raw):
    return hashlib.sha256(raw).hexdigest().upper()


def run(name, fn):
    try:
        detail = fn()
    except Exception as exc:
        RESULTS.append({"test": name, "ok": False, "error": f"{type(exc).__name__}: {exc}"})
    else:
        RESULTS.append({"test": name, "ok": True, "detail": detail})


def refused(fn):
    try:
        fn()
    except Exception as exc:
        return str(exc)
    raise AssertionError("expected refusal did not occur")


def live_guard():
    guard = a.bounded.ReadGuard(p)
    guard.record_units()
    return guard


def ref(name):
    raw = (ROOT / name).read_bytes()
    return {"path": name, "bytes": len(raw), "sha256": digest(raw)}


def fixture(fn):
    with tempfile.TemporaryDirectory(prefix=".review-probe-", dir=JOB) as folder:
        root = Path(folder).resolve(strict=True)
        guard = a.bounded.ReadGuard(SimpleNamespace(ROOT=root, PipelineError=p.PipelineError))
        guard.record_units()
        old = {"units/920.json": b"old920", "units/1761.json": b"old1761", "registry.tsv": b"old-registry"}
        new = {name: b"new-" + raw for name, raw in old.items()}
        for name, raw in old.items():
            path = guard._path(name)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(raw)
            guard.add(name)
        result_path = "result.json"
        before = {name: digest(raw) for name, raw in old.items()} | {result_path: None}
        return fn(root, guard, old, new, result_path, before)


def transaction(guard, before, new, result_path, verify):
    return w.apply_transaction(guard, before=before, initial=new, verify=verify,
             result_path=result_path, context={"operation": "isolated-review-fixture"})


def restored(root, old, result_path):
    assert all((root / name).read_bytes() == raw for name, raw in old.items())
    assert not (root / result_path).exists()


def chain_test():
    guard = live_guard()
    merged, report, checked = w.receipt_payload(guard, CANDIDATE, BINDING,
                    stage="M7", scope="PROJECT", subject=DELTA["sha256"])
    w.bind_literary_locks(guard, LOCKS, report, BINDING, DELTA["sha256"])
    assert checked["receipt_chain_accepted"]
    old = (ROOT / w.REGISTRY).read_bytes()
    assert merged.startswith(old), "old registry bytes were reserialized differently"
    assert len({report["by_id"][BINDING[field]]["task_id"] for field in a.RECEIPT_FIELDS}) == 3
    STATE.update(merged=merged, report=report)
    return {"three_real_receipts_valid": True, "old_registry_exact_prefix": True,
            "old_registry_sha256": digest(old), "merged_sha256": digest(merged),
            "role_ids": [report["by_id"][BINDING[field]]["task_id"] for field in a.RECEIPT_FIELDS]}


def mutated_chain(kind):
    report = copy.deepcopy(STATE["report"])
    if kind == "self-review":
        report["by_id"][BINDING["review_receipt_id"]]["task_id"] = report["by_id"][BINDING["producer_receipt_id"]]["task_id"]
        checked = p.validate_codex_artifact_receipts(BINDING, report, stage="M7", scope_id="PROJECT",
                    producer_required=True, review_required=True, acceptance_required=True, subject_sha256=DELTA["sha256"])
        assert not checked["receipt_chain_accepted"]
        return checked["errors"]
    if kind == "subject":
        return refused(lambda: w.selected_chain(live_guard(), STATE["merged"], BINDING,
                              stage="M7", scope="PROJECT", subject="0" * 64))
    if kind == "impersonation":
        report["by_id"][BINDING["producer_receipt_id"]]["task_id"] = "00000000-0000-4000-8000-000000000001"
        return refused(lambda: w.bind_literary_locks(live_guard(), LOCKS, report, BINDING, DELTA["sha256"]))
    if kind == "duplicate":
        rows = list(csv.DictReader(io.StringIO(CANDIDATE_RAW.decode()), delimiter="\t"))
        extra = p._tsv_rows_text(p.TASK_RECEIPT_HEADER, [rows[0]]).split("\n", 1)[1].encode()
        return refused(lambda: w.selected_chain(live_guard(), STATE["merged"] + extra, BINDING,
                               stage="M7", scope="PROJECT", subject=DELTA["sha256"]))


def exact_operations():
    guard = live_guard()
    frozen = a.document(guard.add("data/editorial/m6-bilingual-approved-snapshot.json", a.FIXED["data/editorial/m6-bilingual-approved-snapshot.json"]))
    wanted = {row["source_paragraph_id"] for row in a.document(guard.add_ref(DELTA))["changes"]}
    selected = []
    source_path, source_sha = a.SOURCE["paragraphs"]
    raw = (ROOT / source_path).read_bytes()
    assert digest(raw) == source_sha
    for line in raw.splitlines():
        row = json.loads(line)
        if row["paragraph_id"] in wanted:
            selected.append(SimpleNamespace(**row))
    assert len(selected) == 2
    corpus = SimpleNamespace(paragraphs=selected)
    delta, raw, bases, afters = a.successor_bases_and_afters(guard, corpus, frozen, DELTA)
    for name, base in bases.items():
        assert a.document(guard.add(name)) == base
        after = copy.deepcopy(afters[name])
        for op in delta["changes"]:
            if op["path"] == name:
                index = int(op["pointer"].split("/")[2])
                assert after["segments"][index]["en"] == op["after"]
                after["segments"][index]["en"] = op["before"]
        assert after == base, "a non-en field changed"
    STATE.update(corpus=corpus, frozen=frozen)
    STATE.update(delta=delta, afters=afters)
    return {"exact_en_changes": 2, "non_en_fields_preserved": True,
            "current_two_targets_equal_frozen_base": True}


def bad_before():
    delta = a.document((ROOT / DELTA["path"]).read_bytes())
    delta["changes"][0]["before"] += " forbidden"
    raw = w.encode(delta)
    guard = live_guard()
    real = guard.add_ref
    with patch.object(guard, "add_ref", side_effect=lambda r: raw if r == DELTA else real(r)):
        return refused(lambda: a.successor_bases_and_afters(guard, STATE["corpus"], STATE["frozen"], DELTA))


def partial():
    message = refused(lambda: p._master_reader_notes(preview=False))
    assert "partial" in message
    return message


def real_payloads():
    payloads = w.exact_en_payloads(live_guard(), STATE["delta"], STATE["afters"])
    result = []
    for name, raw in payloads.items():
        op = next(row for row in STATE["delta"]["changes"] if row["path"] == name)
        old = (ROOT / name).read_bytes()
        old_token = json.dumps(op["before"], ensure_ascii=False).encode()
        new_token = json.dumps(op["after"], ensure_ascii=False).encode()
        assert old.count(old_token) == 1 and old.replace(old_token, new_token, 1) == raw
        result.append({"path": name, "bytes": len(raw), "sha256": digest(raw)})
    return {"exact_whole_target_outputs": result, "every_other_original_byte_unchanged": True}


def real_scoped_qa():
    units = {Path(name).stem for name in STATE["afters"]}
    selected = {}
    for kind in ("units", "paragraphs", "volumes"):
        name, expected = a.SOURCE[kind]
        raw = (ROOT / name).read_bytes()
        assert digest(raw) == expected
        values = [json.loads(line) for line in raw.splitlines()]
        selected[kind] = [row for row in values if kind == "volumes" or row["source_unit_id"] in units]
    corpus = p.Corpus(volumes=[p.Volume(**row) for row in selected["volumes"]],
                      units=[p.SourceUnit(**row) for row in selected["units"]],
                      paragraphs=[p.Paragraph(**row) for row in selected["paragraphs"]],
                      paratext_paragraphs=[], coverage={})
    with tempfile.TemporaryDirectory(prefix=".review-probe-qa-", dir=JOB) as folder:
        root = Path(folder).resolve(strict=True)
        targets = root / "units"
        targets.mkdir()
        payloads = w.exact_en_payloads(live_guard(), STATE["delta"], STATE["afters"])
        for name, raw in payloads.items():
            (targets / Path(name).name).write_bytes(raw)
        reader = csv.DictReader(io.StringIO((ROOT / "data/alignment/status.tsv").read_text(encoding="utf-8")), delimiter="\t")
        rows = [row for row in reader if row["source_unit_id"] in units]
        with (root / "status.tsv").open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=reader.fieldnames, delimiter="\t")
            writer.writeheader()
            writer.writerows(rows)
        qa = p.validate_translation_units(corpus, translation_dir=targets, status_path=root / "status.tsv",
                    pilot_entry_authorized=True, formal_entry_authorized=True, validation_only=True)
    assert qa["valid"], qa["errors"]
    STATE["scoped_corpus"] = corpus
    STATE["scoped_status_rows"] = rows
    STATE["scoped_status_fields"] = reader.fieldnames
    return {"units": len(corpus.units), "paragraphs": len(corpus.paragraphs), "valid": qa["valid"],
            "errors": qa["errors"], "scope": "real exact after bytes, structural QA only; no formal install or final QA"}


def real_data_transaction():
    # Actual old/new payloads, but all four transaction outputs are disposable
    # fixture files. Original P/C/A are read directly, never copied/re-signed.
    with tempfile.TemporaryDirectory(prefix=".review-probe-real-transaction-", dir=JOB) as folder:
        root = Path(folder).resolve(strict=True)
        guard = a.bounded.ReadGuard(SimpleNamespace(ROOT=root, PipelineError=p.PipelineError))
        targets = w.exact_en_payloads(live_guard(), STATE["delta"], STATE["afters"])
        old = {name: (ROOT / name).read_bytes() for name in (*targets, w.REGISTRY)}
        for name, raw in old.items():
            path = guard._path(name)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(raw)
        guard.record_units()
        for name in old:
            guard.add(name)
        status = root / "status.tsv"
        with status.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=STATE["scoped_status_fields"], delimiter="\t")
            writer.writeheader()
            writer.writerows(STATE["scoped_status_rows"])
        result_path = "data/editorial/m7/fixture-result.json"
        before = {name: digest(raw) for name, raw in old.items()} | {result_path: None}
        new = targets | {w.REGISTRY: STATE["merged"]}
        def verify(post):
            for name, expected in new.items():
                assert post.add(name) == expected
            _, chain = w.selected_chain(live_guard(), post.add(w.REGISTRY), BINDING,
                        stage="M7", scope="PROJECT", subject=DELTA["sha256"])
            qa = p.validate_translation_units(STATE["scoped_corpus"],
                translation_dir=root / "translation/en/units", status_path=status,
                pilot_entry_authorized=True, formal_entry_authorized=True, validation_only=True)
            assert qa["valid"] and chain["receipt_chain_accepted"]
            return {"exact_real_candidate_structural_qa": qa["valid"], "real_chain_valid": True}
        result = transaction(guard, before, new, result_path, verify)
        assert len(result["installed_exact_outputs"]) == 3
        assert not list(root.rglob(".m5-rollback-*"))
        return {"real_two_en_and_three_receipt_payloads_transactionally_verified_in_job_fixture": True,
                "formal_repository_outputs_written": False, "all_fixture_files_removed_on_return": True}


def syntax_only():
    with patch.object(p, "_read_master_selection", return_value={"coverage": "whole-book", "segments": {}}):
        assert p._master_reader_notes(preview=False) == ({}, {})
    return "Bare whole-book label and empty selection pass syntax; literary coverage remains an external responsibility."


def subject_test():
    qa = a.document((ROOT / w.QA).read_bytes())
    master = a.document((ROOT / w.MASTER).read_bytes())
    qa["checks"] = [{"check_id": name, "passed": True, "evidence": "synthetic only"} for name in (
        "source-critical-identity", "translation-snapshot-identity", "unit-and-metadata-coverage",
        "bilingual-approval", "no-high-severity-target-blockers", "rebuild-verification")]
    assert p.governed_subject_sha256(qa) != p.governed_subject_sha256(master)
    return "Two controls have different governed subjects; no literary receipt created."


def success():
    def test(root, guard, old, new, result_path, before):
        def verify(post):
            for name, raw in new.items():
                assert post.add(name) == raw
            return {"fixture_valid": True}
        result = transaction(guard, before, new, result_path, verify)
        assert len(result["installed_exact_outputs"]) == 3
        assert (root / result_path).exists()
        assert not list(root.rglob(".m5-rollback-*"))
        return "Three fixture outputs plus result installed and verified; backups cleaned."
    return fixture(test)


def rollback(atomic_failure=False):
    def test(root, guard, old, new, result_path, before):
        def verify(post):
            raise RuntimeError("injected post-install verification failure")
        if atomic_failure:
            real = p.atomic_write_bytes
            def write(path, raw):
                if path == root / "units/1761.json":
                    raise OSError("injected second write failure")
                return real(path, raw)
            with patch.object(p, "atomic_write_bytes", side_effect=write):
                message = refused(lambda: transaction(guard, before, new, result_path, verify))
        else:
            message = refused(lambda: transaction(guard, before, new, result_path, verify))
        restored(root, old, result_path)
        assert not list(root.rglob(".m5-rollback-*"))
        return {"all_old_bytes_restored": True, "new_result_absent": True, "reported_exception": message,
                "diagnostic_is_false_signature_drift": "watched input drifted" in message}
    return fixture(test)


def bad_cas():
    def test(root, guard, old, new, result_path, before):
        before["registry.tsv"] = "0" * 64
        message = refused(lambda: transaction(guard, before, new, result_path, lambda post: {}, ))
        restored(root, old, result_path)
        return message
    return fixture(test)


def restore_failure():
    def test(root, guard, old, new, result_path, before):
        real = a.bounded.os.replace
        def replace(src, dst):
            if Path(src).name.startswith(".m5-rollback-") and Path(dst) == root / "units/1761.json":
                raise OSError("injected restore failure")
            return real(src, dst)
        def verify(post):
            raise RuntimeError("injected verification failure")
        with patch.object(a.bounded.os, "replace", side_effect=replace):
            message = refused(lambda: transaction(guard, before, new, result_path, verify))
        assert "TRANSACTION_RECOVERY_REQUIRED" in message
        backups = list(root.rglob(".m5-rollback-*"))
        assert len(backups) == 1 and backups[0].read_bytes() == old["units/1761.json"]
        assert (root / "units/920.json").read_bytes() == old["units/920.json"]
        assert (root / "registry.tsv").read_bytes() == old["registry.tsv"]
        return {"other_outputs_restored": True, "one_exact_backup_retained": True, "reported_exception": message}
    return fixture(test)


def cleanup_failure():
    def test(root, guard, old, new, result_path, before):
        with patch.object(a.bounded, "_cleanup_output_backups", return_value=["injected cleanup failure"]):
            message = refused(lambda: transaction(guard, before, new, result_path, lambda post: {}))
        assert "COMMITTED_BUT_BACKUP_CLEANUP_FAILED" in message
        assert all((root / name).read_bytes() == raw for name, raw in new.items())
        assert (root / result_path).exists()
        return message
    return fixture(test)


def head_and_writer():
    # Only the current section in this in-memory fixture is relevant. This does
    # not read the real execution page or claim a real Git authority check.
    owner = "01a0b8cd-4168-7bb2-a7fd-afa33b150d85"
    other = "00000000-0000-4000-8000-000000000001"
    raw = ("## 当前执行入口\n2026-11-14：用户授权本机主任务 `" + owner +
           "` 从 `fixed-basis` 接管 M7。只做本地。\n## 历史\n用户授权旧主任务 `" + other + "` 接管 M7\n").encode()
    expected = "a" * 40
    entry_ref = {"path": w.ENTRY, "sha256": digest(raw)}
    request = {"expected_head": expected, "execution_entry": entry_ref, "writer_task_id": owner}
    guard = SimpleNamespace(add_ref=lambda value: raw, add=lambda *args: raw)
    with patch.object(w.subprocess, "check_output", return_value=raw), patch.object(a, "require_head") as check:
        boundary = w.bind_formal_authority(guard, request, owner)
        boundary()
        check.assert_called_once_with(expected)
        wrong = refused(lambda: w.bind_formal_authority(guard, request, other))
        assert "authorized formal writer" in wrong
        dirty_guard = SimpleNamespace(add_ref=lambda value: raw + b"dirty")
        dirty = refused(lambda: w.bind_formal_authority(dirty_guard, request, owner))
        assert "working execution entry differs" in dirty
        bad_ref = copy.deepcopy(request)
        bad_ref["execution_entry"]["sha256"] = "0" * 64
        assert "exact expected HEAD" in refused(lambda: w.bind_formal_authority(guard, bad_ref, owner))
    with patch.object(w.subprocess, "check_output", return_value=raw), \
         patch.object(a, "require_head", side_effect=p.PipelineError("project HEAD changed")):
        boundary = w.bind_formal_authority(guard, request, owner)
        assert refused(boundary) == "project HEAD changed"
    return {"current_section_owner_selected": True, "wrong_caller_rejected": True,
            "entry_hash_and_worktree_drift_rejected": True, "HEAD_drift_rejected": True,
            "limits": "Narrow mocked Git/entry fixture; actual execution page not read and formal execute not run."}


def boundary_drift(after_commit=False):
    def test(root, guard, old, new, result_path, before):
        calls = []
        def boundary():
            calls.append(len(calls) + 1)
            if len(calls) == (5 if after_commit else 3):
                raise p.PipelineError("project HEAD changed")
        message = refused(lambda: w.apply_transaction(guard, before=before, initial=new, verify=lambda post: {},
            result_path=result_path, context={"operation": "isolated-head-drift"}, boundary_check=boundary))
        if after_commit:
            assert "COMMITTED_BUT_POSTCHECK_FAILED" in message
            assert all((root / name).read_bytes() == raw for name, raw in new.items())
            assert (root / result_path).exists()
        else:
            restored(root, old, result_path)
        return {"reported_exception": message, "boundary_calls": len(calls),
                "old_bytes_restored": not after_commit, "new_outputs_retained": after_commit}
    return fixture(test)


if __name__ == "__main__":
    assert a.ROOT.resolve() == ROOT.resolve()
    CODE = ["data/editorial/m7/technical/final-reception/" + name for name in
            ("check_current.py", "probe_successor.py", "write_steps.py", "preflight_successor.py", "test_adapter.py", "test_write_steps.py", "README.md", "WRITE_STEPS.md")]
    CODE += ["scripts/novel_pipeline.py", "scripts/pipeline_governance.py", "scripts/m5_bounded_freeze.py"]
    start = {name: ref(name) for name in CODE}
    head_before = a.head()
    DELTA = ref("data/editorial/m7/literary/producer/proposed-changes.json")
    CANDIDATE = ref("data/editorial/m7/literary/reception/receipt-candidate.tsv")
    CANDIDATE_RAW = (ROOT / CANDIDATE["path"]).read_bytes()
    rows = list(csv.DictReader(io.StringIO(CANDIDATE_RAW.decode()), delimiter="\t"))
    BINDING = dict(zip(a.RECEIPT_FIELDS, [row["receipt_id"] for row in rows]))
    BINDING["dossier_path"] = rows[0]["output_path"]
    LOCKS = {role: ref(path) for role, path in (
        ("producer", "data/editorial/m7/literary/producer/output-locks.json"),
        ("counter-reviewer", "data/editorial/m7/literary/counter/job-01/output-locks.json"),
        ("adjudicator", "data/editorial/m7/literary/adjudication/output-locks.json"))}
    STATE = {}
    run("01 real three-receipt preflight and complete locked originals", chain_test)
    for index, kind in enumerate(("self-review", "subject", "impersonation", "duplicate"), 2):
        run(f"{index:02d} reject {kind}", lambda kind=kind: mutated_chain(kind))
    run("06 exact real source anchors, M6 before and two-en projection", exact_operations)
    run("07 reject incorrect target before", bad_before)
    run("08 actual partial selection refuses final route", partial)
    run("09 selection syntax cannot certify omissions", syntax_only)
    run("10 QA and MASTER governed subjects differ", subject_test)
    run("11 actual transaction helper fixture success", success)
    run("12 actual helper rollback after verifier failure", rollback)
    run("13 actual helper rollback after second write failure", lambda: rollback(True))
    run("14 reject stale output CAS before writes", bad_cas)
    run("15 failed restore retains exact backup", restore_failure)
    run("16 cleanup failure reports committed exact outputs", cleanup_failure)
    run("17 exact existing-entry authority and HEAD boundary", head_and_writer)
    run("18 real two-en payloads preserve every other original byte", real_payloads)
    run("19 original scoped validator on exact 116-paragraph candidate", real_scoped_qa)
    run("20 actual payloads through isolated four-output transaction", real_data_transaction)
    run("21 in-transaction HEAD drift rolls back all outputs", boundary_drift)
    run("22 post-commit HEAD drift reports exact committed outputs", lambda: boundary_drift(True))
    end = {name: ref(name) for name in CODE}
    print(json.dumps({"scope": "independent bounded technical probes, no formal mutation",
        "head_before": head_before, "head_after": a.head(), "tested_code": start,
        "code_drift": [name for name in CODE if start[name] != end[name]],
        "checks": RESULTS, "passed": sum(row["ok"] for row in RESULTS), "total": len(RESULTS)}, ensure_ascii=False, indent=2))
    raise SystemExit(0 if all(row["ok"] for row in RESULTS) and start == end else 1)
