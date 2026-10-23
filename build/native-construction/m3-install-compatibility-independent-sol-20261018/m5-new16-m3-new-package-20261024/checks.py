"""Offline registry-preparation checks, never package acceptance or assembly."""
from __future__ import annotations

import ast
import copy
import csv
import importlib.util
import io
import json
from pathlib import Path
import re
import sys
import tempfile
import types
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[4]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as base

BASE_SHA = "86F0FDA4EF273B89346283294B95C06654C4433EAC7BD89A208ABE06CB143AFF"
read_paths = {ROOT / "scripts/novel_pipeline.py", ROOT / "data/nomenclature/schema.md",
    ROOT / "data/governance/schema.md", ROOT / "AGENTS.md"}


def read(path):
    read_paths.add(path.resolve())
    return path.read_bytes()


def rows(raw):
    return list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig")), delimiter="\t"))


def main():
    source_raw = read(ROOT / "scripts/novel_pipeline.py")
    assert base.sha256_bytes(source_raw) == BASE_SHA
    source = source_raw.decode("utf-8-sig").replace("\r\n", "\n")
    lines = source.splitlines(keepends=True)
    diff = read(HERE / "candidate.patch").decode("utf-8").splitlines(keepends=True)
    out, index, at = [], 0, 2
    while at < len(diff):
        match = re.fullmatch(r"@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@.*\n?", diff[at])
        assert match
        start = int(match[1]) - 1
        out.extend(lines[index:start])
        index, at = start, at + 1
        while at < len(diff) and not diff[at].startswith("@@ "):
            mark, body = diff[at][0], diff[at][1:]
            if mark in " -":
                assert lines[index] == body
                index += 1
            if mark in " +":
                out.append(body)
            at += 1
    out.extend(lines[index:])
    candidate_source = "".join(out)
    before_ast, after_ast = ast.parse(source), ast.parse(candidate_source)
    bm = {node.name: ast.dump(node, include_attributes=False) for node in before_ast.body if hasattr(node, "name")}
    am = {node.name: ast.dump(node, include_attributes=False) for node in after_ast.body if hasattr(node, "name")}
    assert bm.keys() == am.keys()
    assert [name for name in bm if bm[name] != am[name]] == ["_prepare_m3_successor_registry"]
    candidate = types.ModuleType("private_m3_new_package")
    candidate.__file__ = str(ROOT / "scripts/novel_pipeline.py")
    sys.modules[candidate.__name__] = candidate
    exec(compile(candidate_source, candidate.__file__, "exec"), candidate.__dict__)

    protected = [ROOT / "scripts/novel_pipeline.py", base.TASK_RECEIPTS_PATH,
        base.NOMENCLATURE_DIR / "dossiers.tsv", base.M2_NOMENCLATURE_SNAPSHOT_PATH,
        base.M3_NAMING_SNAPSHOT_PATH, base.PILOT_APPROVAL_PATH, base.STYLE_FREEZE_PATH, base.GATE_PATH]
    protected_before = {path.relative_to(ROOT).as_posix(): base.sha256_bytes(read(path)) for path in protected}

    legacy_path = ROOT / "tests/test_m3_successor.py"
    read(legacy_path)
    spec = importlib.util.spec_from_file_location("private_legacy_successor_tests", legacy_path)
    legacy = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(legacy)
    legacy.p = candidate
    stream = io.StringIO()
    # Existing fixtures write only into a temporary directory below this private root.
    with patch.object(tempfile, "tempdir", str(HERE)):
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(legacy.M3SuccessorTests)
        legacy_result = unittest.TextTestRunner(stream=stream).run(suite)
    assert legacy_result.wasSuccessful(), stream.getvalue()

    common = ROOT / "build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/m5-eight-source-successor-combination-20261023"
    old_registry = common / "physical-m2/candidate-root/task-receipts.tsv"
    real_candidate = common / "m3-install-ready/successor-registry.tsv"
    old_dossier_dir = common / "physical-m2/candidate-root/nomenclature"
    old_dossier_path = old_dossier_dir / "dossiers.tsv"
    official = rows(read(old_registry))
    incoming_candidate = rows(read(real_candidate))
    assert base.sha256_bytes(read(old_registry)) == "A56B06DF713FF0EFFE6A5527AD37A947C564682875C4D355E13E81F1EFCAA999"
    assert base.sha256_bytes(read(real_candidate)) == "8EC509D91BFF032C5D3ECAC18187F37C92EB449693A01B18DDEA38162335A053"
    assert base.sha256_bytes(read(old_dossier_path)) == "90B4A75551687041A38E19D868DA043859AEE9F497D300A4AD4CDD8CDB25F695"
    controls = {}
    for name, file in (("snapshot", "m3-english-naming-snapshot-B445AC0C87A61E2B263CB9AB9E11F767CEE710AAA4FA8394244D3541DA162A54.json"),
            ("pilot", "pilot-approval-A874127BCD50625E18F1AA1B89C27D54BCF03F48B359573A59261AD664CE8CB1.json"),
            ("style", "style-freeze-A7117E91EDDBFFA513F52A448E99FA8AF179CCDFAEF98A266D65EE2C22A09888.json")):
        controls[name] = json.loads(read(ROOT / "data/editorial/history" / file))
    read(common / "m3-install-ready/handoff.md")
    actual_args = dict(registry_path=old_registry, **controls, after_m2_successor=True)
    expected = base._prepare_m3_successor_registry(real_candidate, **actual_args)
    observed_reads = []
    original_reader = candidate._read_exact_tsv_rows
    def observed_reader(path, *args, **kwargs):
        observed_reads.append(path.resolve())
        return original_reader(path, *args, **kwargs)
    with patch.object(candidate, "NOMENCLATURE_DIR", old_dossier_dir), patch.object(candidate, "_read_exact_tsv_rows", observed_reader):
        actual = candidate._prepare_m3_successor_registry(real_candidate, **actual_args)
    assert expected == actual and len(actual[1]) == 6 and len(actual[2]) == 2
    assert (old_dossier_path.resolve() in observed_reads)
    checks = [{"name": "real-eight-source-two-package-replacement-old-new-return-identical", "passed": True,
        "incoming_receipt_ids": [row["receipt_id"] for row in actual[1]], "scopes": sorted(actual[2])}]
    scope = sorted(actual[2])[0]
    official_by_id = {row["receipt_id"]: row for row in official}
    old_aid = next(row["receipt_id"] for row in official if row["stage"] == "M3" and row["scope_id"] == scope
        and row["role"] == "adjudicator" and row["status"] == "accepted")
    old_pid = official_by_id[official_by_id[old_aid]["review_of_receipt_id"]]["review_of_receipt_id"]

    def reject(name, official_rows, proposed_rows, mutate_dossiers=None):
        def fault_reader(path, *args, **kwargs):
            if path.resolve() == old_registry.resolve():
                return copy.deepcopy(official_rows)
            if path.resolve() == real_candidate.resolve():
                return copy.deepcopy(proposed_rows)
            values = original_reader(path, *args, **kwargs)
            if mutate_dossiers is not None and path.resolve() == old_dossier_path.resolve():
                values = mutate_dossiers(values)
            return values
        with patch.object(candidate, "NOMENCLATURE_DIR", old_dossier_dir), patch.object(candidate, "_read_exact_tsv_rows", fault_reader):
            try:
                candidate._prepare_m3_successor_registry(real_candidate, **actual_args)
            except candidate.PipelineError as exc:
                checks.append({"name": name, "passed": True, "error": str(exc)})
            else:
                raise AssertionError("not rejected: " + name)

    for mode in ("remove-all-history", "only-producer-residue", "history-all-stale", "broken-current-scope"):
        changed = copy.deepcopy(official)
        if mode in {"remove-all-history", "only-producer-residue"}:
            changed = [row for row in changed if not (row["stage"] == "M3" and row["scope_id"] == scope
                and (mode == "remove-all-history" or row["role"] != "producer"))]
        elif mode == "history-all-stale":
            for row in changed:
                if row["stage"] == "M3" and row["scope_id"] == scope:
                    row["status"] = "stale"
        else:
            rid = old_pid
            next(row for row in changed if row["receipt_id"] == rid)["scope_id"] = "PROJECT"
        by_id = {row["receipt_id"]: row for row in changed}
        proposal = [copy.deepcopy(row) for row in incoming_candidate if row["receipt_id"] in by_id or row in actual[1]]
        for index, row in enumerate(proposal[:len(changed)]):
            if mode == "history-all-stale" and row["stage"] == "M3" and row["scope_id"] == scope:
                proposal[index] = copy.deepcopy(by_id[row["receipt_id"]])
            elif mode == "broken-current-scope" and row["receipt_id"] == rid:
                proposal[index]["scope_id"] = "PROJECT"
        reject("known-official-scope-" + mode, changed, proposal)

    # Even if DOS declarations are missing, historical receipt residue cannot
    # become a new package. No historical failed-attempt reuse policy is added.
    changed = copy.deepcopy(official)
    for row in changed:
        if row["stage"] == "M3" and row["scope_id"] == scope:
            row["status"] = "stale"
    proposal = copy.deepcopy(incoming_candidate)
    changed_by_id = {row["receipt_id"]: row for row in changed}
    proposal[:len(changed)] = [copy.deepcopy(changed_by_id[row["receipt_id"]])
        if row["stage"] == "M3" and row["scope_id"] == scope else row for row in proposal[:len(changed)]]
    reject("historical-scope-residue-no-DOS-still-not-new", changed, proposal,
        lambda values: [row for row in values if row["research_batch_id"] != scope])

    for name, mutate in (("old-chain-provenance-change", lambda data: data[0].__setitem__("task_id", "/root/not_actual")),
            ("partial-old-chain-closure", lambda data: data.__setitem__(next(i for i, row in enumerate(data[:len(official)])
                if row["receipt_id"] == old_pid), copy.deepcopy(official_by_id[old_pid])))):
        proposal = copy.deepcopy(incoming_candidate)
        mutate(proposal)
        reject(name, official, proposal)

    # Pure preparer fixture reuses the existing test suite's A/B scopes. It is
    # not a production scope allocation, artifact acceptance or future19 chain.
    fixture_incoming = legacy.chain(700, "M3", "M3-N2N4-A")
    fixture_project = legacy.chain(710, "M3", "PROJECT")
    fixture_official = [*legacy.chain(720, "M3", "M3-N2N4-B"), *fixture_project]
    fixture_proposal = copy.deepcopy(fixture_official)
    for row in fixture_proposal:
        if row["scope_id"] == "PROJECT":
            row.update(status="superseded", notes="offline preparer closure")
    fixture_proposal.extend(fixture_incoming)
    fixture_dos = [{**dict.fromkeys(base.NOMENCLATURE_TABLE_SCHEMAS["dossiers"], ""), "stage": "M3", "research_batch_id": "M3-N2N4-B"}]
    def fixture_reader(path, *args, **kwargs):
        if path == old_registry:
            return copy.deepcopy(fixture_official)
        if path == real_candidate:
            return copy.deepcopy(fixture_proposal)
        assert path == base.NOMENCLATURE_DIR / "dossiers.tsv"  # Not any candidate DOS path.
        return copy.deepcopy(fixture_dos)
    with patch.object(candidate, "_read_exact_tsv_rows", fixture_reader):
        text, appended, scopes = candidate._prepare_m3_successor_registry(real_candidate,
            registry_path=old_registry, snapshot=legacy.control(fixture_project, "captured"),
            pilot={"status": "not-started"}, style={"status": "not-started"})
    assert appended == fixture_incoming and scopes == {"M3-N2N4-A"}
    checks.append({"name": "offline-preparer-only-never-issued-undeclared-scope-no-old-chain", "passed": True,
        "literary_or_new19_acceptance": False})

    current_dossiers = rows(read(base.NOMENCLATURE_DIR / "dossiers.tsv"))
    current_registry = rows(read(base.TASK_RECEIPTS_PATH))
    declared = {row["research_batch_id"] for row in current_dossiers if row["stage"] == "M3" and row["status"] != "superseded" and row["research_batch_id"]}
    accepted = [row for row in current_registry if row["stage"] == "M3" and row["scope_id"] in declared
        and row["role"] == "adjudicator" and row["status"] == "accepted"]
    current_by_id = {row["receipt_id"]: row for row in current_registry}
    active_ids = {row["item_id"] for row in current_dossiers if row["stage"] == "M3" and row["status"] != "superseded" and row["research_batch_id"] in declared}
    responsibility = set()
    for row in accepted:
        cid = row["review_of_receipt_id"]
        responsibility.update((row["receipt_id"], cid, current_by_id[cid]["review_of_receipt_id"]))
    assert len(declared) == 18 and len(active_ids) == 3355 and len(responsibility) == 54
    protected_after = {path.relative_to(ROOT).as_posix(): base.sha256_bytes(read(path)) for path in protected}
    assert protected_before == protected_after
    inputs = []
    for path in sorted(read_paths):
        if path == HERE / "candidate.patch":
            continue
        data = path.read_bytes()
        inputs.append({"path": path.relative_to(ROOT).as_posix(), "sha256": base.sha256_bytes(data), "bytes": len(data)})
    result = {"base_raw_sha256": BASE_SHA, "candidate_lf_sha256": base.sha256_bytes(candidate_source.encode()),
        "AST_changed": ["_prepare_m3_successor_registry"], "patch_exact_replay": True,
        "legacy_methods_run": legacy_result.testsRun, "legacy_success": legacy_result.wasSuccessful(),
        "legacy_log": stream.getvalue(), "checks": checks, "narrow_checks_passed": len(checks),
        "current_structure_only": {"packages": len(declared), "item_ids": len(active_ids), "responsibility_rows": len(responsibility)},
        "protected_before": protected_before, "protected_after": protected_after,
        "actual_new19_PCA_or_canonical_available": False, "full19_or_stage_QA_run": False,
        "full_QA_guard_source_M1_assemble_capture_runs": 0, "formal_files_written": False}
    print(json.dumps({"results": result, "inputs": {"schema_version": 1,
        "scope": "current old18 structure and exact historical two-package replacement prestate; no future19 artifact", "files": inputs}}, ensure_ascii=True))


if __name__ == "__main__":
    main()
