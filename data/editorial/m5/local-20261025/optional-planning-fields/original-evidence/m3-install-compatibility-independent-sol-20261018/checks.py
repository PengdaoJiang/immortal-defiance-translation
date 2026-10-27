"""Small existing consumer fixtures only; no real guard, corpus build or acceptance.

The upstream ExternalFixture is compiled in memory with its import and TEST_AREA
redirected. All its synthetic P/C/A are test contracts, never real task receipts.
"""
from __future__ import annotations

import ast
import copy
import csv
import io
import json
import sys
import tempfile
import types
import unittest
from contextlib import ExitStack, contextmanager
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT))
from edits import CODE, SCHEMA, FIELDS, build, diff, sha

RESULTS = []
FIXTURE_PATH = ROOT / "tests/test_m2_external_route.py"


def record(name, check, detail=None):
    if not check:
        failure = {"name": name, "detail": detail, "completed_checks": RESULTS,
            "recorded_at": datetime.now(timezone.utc).isoformat()}
        suffix = datetime.now(timezone.utc).strftime("%H%M%S%f")
        (HERE / f"fixture-failure-{suffix}.json").write_text(json.dumps(failure, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    assert check, name
    RESULTS.append({"name": name, "passed": True, **({"detail": detail} if detail is not None else {})})


def module_from(source, name):
    module = types.ModuleType(name)
    module.__file__ = str(CODE)
    sys.modules[name] = module
    exec(compile(source, str(CODE), "exec"), module.__dict__)
    return module


def fixture_namespace(module):
    tree = ast.parse(FIXTURE_PATH.read_text(encoding="utf-8"))
    body = []
    for node in tree.body:
        if isinstance(node, ast.ImportFrom) and node.module == "scripts" and any(n.name == "novel_pipeline" for n in node.names):
            continue
        if isinstance(node, ast.Assign) and any(isinstance(n, ast.Name) and n.id == "TEST_AREA" for n in node.targets):
            node.value = ast.parse(f"Path({str(HERE / 'fixtures')!r})", mode="eval").body
        body.append(node)
    tree.body = body
    ast.fix_missing_locations(tree)
    ns = {"__name__": "optional_planning_fixture", "__file__": str(FIXTURE_PATH), "p": module}
    exec(compile(tree, str(FIXTURE_PATH), "exec"), ns)
    return ns


@contextmanager
def fixture(ns, module, blank=True):
    with tempfile.TemporaryDirectory(prefix="optional-", dir=HERE / "fixtures") as name:
        fx = ns["ExternalFixture"](Path(name))
        if blank:
            fx.item.update({field: "" for field in FIELDS})
            fx.sync()
        with environment(module, fx):
            yield fx


@contextmanager
def environment(module, fx):
    with ExitStack() as stack:
        values = dict(ROOT=fx.root, NOMENCLATURE_DIR=fx.nom, NOMENCLATURE_MANIFEST_PATH=fx.nom / "manifest.json",
            M2_EXTERNAL_INPUT_LOCKS=tuple(fx.locks), M2_EXTERNAL_TP_COUNT=1, M2_EXTERNAL_TP_CRITICAL=fx.critical,
            TASK_RECEIPTS_PATH=fx.registry, M2_NOMENCLATURE_SNAPSHOT_PATH=fx.snapshot, RESEARCH_SOURCES_PATH=fx.sources,
            TERMBASE_DIR=fx.terms, ISSUE_SCOPES_PATH=fx.root / "data/editorial/issue-scopes.tsv")
        for key, value in values.items():
            stack.enter_context(mock.patch.object(module, key, value))
        stack.enter_context(mock.patch.object(module._pipeline_governance, "ROOT", fx.root))
        yield


def validate(module, fx, seeds=set(), **kw):
    with environment(module, fx):
        return module.validate_nomenclature(fx.corpus, fx.critical, nomenclature_dir=fx.nom,
            research_sources_path=fx.sources, receipt_path=fx.registry, termbase_dir=fx.terms,
            required_seed_forms=seeds, m2_snapshot_path=fx.snapshot, **kw)


def v1(fx):
    fx.manifest.pop("acceptance_profile", None)
    fx.manifest.pop("screening_evidence", None)
    fx.manifest["schema_version"] = 1
    fx.write(fx.nom / "manifest.json", fx.manifest)


def planning_errors(report):
    return [error for error in report["errors"] if any(field in error for field in FIELDS)]


def protected():
    paths = [CODE, SCHEMA, ROOT / "AGENTS.md", ROOT / "data/nomenclature/manifest.json",
        ROOT / "data/governance/task-receipts.tsv", ROOT / "data/editorial/gate.json",
        ROOT / "data/editorial/m2-chinese-nomenclature-snapshot.json",
        ROOT / "data/editorial/m3-english-naming-snapshot.json",
        ROOT / "data/editorial/pilot-approval.json", ROOT / "data/editorial/style-freeze.json",
        ROOT / "data/nomenclature/m2-seed-obligations.tsv"]
    paths += [ROOT / f"data/nomenclature/{name}.tsv" for name in (
        "items", "chinese-origins", "forms", "name-analysis", "dossiers", "english-precedents", "rendering-candidates", "n0-inventory-coverage")]
    return {path: sha(path.read_bytes()) for path in paths if path.is_file()}


def check_actual_append():
    """Only four real enum predicates, not an actual full-stage fixture."""
    path = ROOT / "build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/m5-next-locals-materialization-20261025/m2-items.append.tsv"
    raw = path.read_bytes()
    assert sha(raw) == "C4C8E3B2E569460ADCFD1EACF9FF7A1B406ED3A050E8DFC19B17A6E05642B9AD"
    rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8")), delimiter="\t"))
    before, after, _, _ = build()
    def predicates(source):
        function = next(node for node in ast.parse(source).body if isinstance(node, ast.FunctionDef) and node.name == "validate_nomenclature")
        loop = next(node for node in function.body if isinstance(node, ast.For) and ast.unparse(node.target) == "(item_id, row)")
        body = [copy.deepcopy(node) for node in loop.body if isinstance(node, ast.If)
            and any(f'row["{field}"] not in' in ast.get_source_segment(source, node.test) for field in FIELDS)]
        assert len(body) == 4
        return compile(ast.fix_missing_locations(ast.Module(body=body, type_ignores=[])), str(CODE), "exec")
    counts = {}
    for name, source, external in (("original_v2_errors", before, True), ("candidate_v2_errors", after, True), ("candidate_v1_errors", after, False)):
        code = predicates(source)
        errors = []
        for row in rows:
            exec(code, {"row": row, "external_route": external, "prefix": row["item_id"], "errors": errors})
        counts[name] = len(errors)
    assert len(rows) == 8 and all(row[field] == "" for row in rows for field in FIELDS)
    assert counts == {"original_v2_errors": 32, "candidate_v2_errors": 0, "candidate_v1_errors": 32}
    assert path.read_bytes() == raw
    result = {"recorded_at": datetime.now(timezone.utc).isoformat(), "path": path.relative_to(ROOT).as_posix(),
        "sha256": sha(raw), "rows": len(rows), "exact_empty_planning_cells": 32,
        "predicate_error_counts": counts, "input_bytes_unchanged": True,
        "scope": "actual extracted four enum predicates only; partial rows lack complete origins/screening/PCA; not whole validator or acceptance"}
    (HERE / "append8-results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False))


def main():
    started = datetime.now(timezone.utc).isoformat()
    before, after, schema_before, schema_after = build()
    protected_before = protected()
    base = module_from(before, "optional_planning_original")
    candidate = module_from(after, "optional_planning_candidate")
    ns = fixture_namespace(candidate)

    original_tree, candidate_tree = ast.parse(before), ast.parse(after)
    reverse = after
    for field in FIELDS:
        reverse = reverse.replace(f'if (not external_route or row["{field}"] != "") and row["{field}"] not in {{',
            f'if row["{field}"] not in {{', 1)
    record("whole_module_AST_after_reversing_only_four_predicates", ast.dump(ast.parse(reverse)) == ast.dump(original_tree))
    changed = [a.name for a, b in zip(original_tree.body, candidate_tree.body, strict=True)
        if ast.dump(a) != ast.dump(b) and isinstance(a, (ast.FunctionDef, ast.AsyncFunctionDef))]
    record("only_validate_nomenclature_changed", changed == ["validate_nomenclature"], changed)

    # Current live rows are read only for their four enumerated values, not re-QA'd.
    with (ROOT / "data/nomenclature/items.tsv").open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    allowed = dict(depth=set("ABCD"), cultural_density={"low", "medium", "high"},
        recurrence_scope={"single", "chapter", "volume", "cross-volume", "whole-book"},
        mistranslation_risk={"low", "medium", "high", "critical"})
    record("all_current_populated_planning_values_remain_valid", all(row[field] in allowed[field]
        for row in rows for field in FIELDS), {"rows": len(rows), "cells": len(rows) * 4})

    with fixture(ns, candidate) as fx:
        original = validate(base, fx)
        actual = validate(candidate, fx)
        record("original_reproduces_four_empty_field_rejections", len(planning_errors(original)) == 4, planning_errors(original))
        record("v2_exact_empty_cells_no_additional_external_valid", actual["valid"] and actual["chinese_research_complete"], actual["errors"])
        record("v2_no_default_projection_hash_matches_original_bytes", actual["chinese_projection_sha256"] == original["chinese_projection_sha256"])
        record("input_row_empty_cells_unchanged", all(fx.item[field] == "" for field in FIELDS))
        record("v2_does_not_create_N1_or_adopt_claims", actual["accepted_m2_dossiers"] == 0 and actual["supported_upstream_origin_claims"] == 0)
        # The normal production v2 path never loads the retired seed table.
        with mock.patch.object(candidate, "_load_m2_seed_obligations", side_effect=AssertionError("must not load retired v1 seeds")):
            normal = validate(candidate, fx, seeds=None)
        record("production_v2_seed_route_unchanged", normal["valid"] and normal["known_seed_obligations_total"] == 0)
        explicit = validate(candidate, fx, seeds={"修真"})
        record("explicit_seed_depth_protection_unchanged", explicit["missing_seed_obligations"] == ["TEST-SEED-0001"])
        for field in FIELDS:
            for value in ("invalid", " ", "a"):
                fx.item[field] = value
                fx.sync()
                report = validate(candidate, fx)
                record(f"v2_{field}_{value!r}_reject", not report["valid"] and any(field in error for error in report["errors"]))
            fx.item[field] = ""
        fx.sync()
        # Every value remains in the actual item subject. Empty != any default.
        owners = {fx.item["item_id"]: fx.item}
        for stage in ("M2", "M3"):
            empty_hash = candidate.nomenclature_item_subject_sha256(fx.item["item_id"], stage, item_owners=owners, tables=fx.tables)
            for field in FIELDS:
                fx.item[field] = sorted(allowed[field])[0]
                new_hash = candidate.nomenclature_item_subject_sha256(fx.item["item_id"], stage, item_owners=owners, tables=fx.tables)
                record(f"{stage}_subject_retains_{field}_empty_vs_populated", new_hash != empty_hash)
                fx.item[field] = ""
        fx.sync()
        v1(fx)
        old_report, new_report = validate(base, fx), validate(candidate, fx)
        record("v1_empty_cells_exact_old_report_and_four_rejections", old_report == new_report and len(planning_errors(new_report)) == 4)

    with fixture(ns, candidate) as fx:
        report = validate(candidate, fx)
        fx.project(report)
        snapshot = candidate.validate_m2_nomenclature_snapshot(report, fx.critical, snapshot_path=fx.snapshot, receipt_path=fx.registry)
        record("v2_empty_planning_synthetic_PROJECT_subject_contract_positive", snapshot["complete"], snapshot["errors"])

    for field in FIELDS:
        with fixture(ns, candidate) as fx:
            header = [name for name in candidate.NOMENCLATURE_TABLE_SCHEMAS["items"] if name != field]
            fx.tsv(fx.nom / "items.tsv", header, [fx.item])
            report = validate(candidate, fx)
            record(f"column_{field}_still_required", not report["valid"] and any("header" in e for e in report["errors"]))

    # Each established enumerated value: full consumer report identical, both routes.
    for route in ("v1", "v2"):
        with fixture(ns, candidate, blank=False) as fx:
            for field in FIELDS:
                original_value = fx.item[field]
                for value in sorted(allowed[field]):
                    fx.item[field] = value
                    fx.sync()
                    if route == "v1":
                        v1(fx)
                    expected = validate(base, fx)
                    actual = validate(candidate, fx)
                    record(f"{route}_nonempty_{field}_{value}_full_report_identical", actual == expected)
                fx.item[field] = original_value

    # Required research is not bypassed by the absence of a planning rating.
    with fixture(ns, candidate) as fx:
        fx.add_external()
        report = validate(candidate, fx)
        record("empty_planning_with_synthetic_locked_N1_contract_positive", report["valid"] and report["accepted_m2_dossiers"] == 1, report["errors"])
        fx.receipts[-1]["status"] = "unresolved"
        fx.sync()
        report = validate(candidate, fx)
        record("empty_planning_missing_accepted_N1_reject", not report["valid"] and not report["required_external_research_complete"])
    with fixture(ns, candidate) as fx:
        fx.group["mode"] = "new-research"
        fx.sync()
        report = validate(candidate, fx)
        record("empty_planning_empty_claims_without_N1_reject", not report["valid"] and any("independent N1" in e for e in report["errors"]))
    for mutation, expected in (
        (lambda fx: fx.item.update(kind="nonsense"), "invalid kind"),
        (lambda fx: fx.item.update(source_status="source-question"), "alignment_issue_ids"),
        (lambda fx: fx.item.update(context_anchor="SU-999999-P0001"), "context_anchor"),
        (lambda fx: fx.item.update(first_source_unit="SU-999999"), "first_source_unit"),
        (lambda fx: fx.item.update(zh_form="不在原文"), "attested"),
        (lambda fx: fx.item.update(kind="person-name"), "Chinese name structure"),
    ):
        with fixture(ns, candidate) as fx:
            mutation(fx)
            fx.sync()
            report = validate(candidate, fx)
            record(f"empty_planning_preserves_{expected}_reject", not report["valid"] and any(expected in e for e in report["errors"]), report["errors"])
    for key, value, expected in (("language", "en", "English-language"),
        ("locator", "https://www.qidian.com/book/1", "excluded novel"),
        ("authority_level", "project-only", "qualified")):
        with fixture(ns, candidate) as fx:
            fx.add_external()
            fx.source_rows[0][key] = value
            fx.sync()
            report = validate(candidate, fx)
            record(f"empty_planning_source_{key}_reject", not report["valid"] and any(expected in e for e in report["errors"]), report["errors"])
    with fixture(ns, candidate) as fx:
        fx.add_external()
        fx.receipts[1]["task_id"] = fx.receipts[0]["task_id"]
        fx.sync()
        report = validate(candidate, fx)
        record("empty_planning_same_P_C_identity_reject", not report["valid"])
    with fixture(ns, candidate, blank=False) as fx:
        fx.add_external()
        good = validate(candidate, fx)
        record("populated_N1_subject_baseline_positive", good["valid"])
        fx.item.update({field: "" for field in FIELDS})
        fx.sync()
        changed = validate(candidate, fx)
        record("erasing_old_scores_does_not_reuse_signed_N1_subject", not changed["valid"] and any("subject" in e or "input" in e for e in changed["errors"]), changed["errors"])

    # Two original methods were tried first (first-failure.json). One assumes
    # UTF-8 defaults on Windows; the other reuses its first PROJECT snapshot
    # after deleting that chain for the second mode, now correctly rejected by
    # the current accepted-NAME-view reader. Fresh-fixture positives above cover
    # their real consumer contracts without weakening or editing that reader.
    selected = ["test_missing_duplicate_and_unknown_inputs_are_rejected", "test_locked_universe_cannot_be_redefined",
        "test_actual_addition_cannot_be_omitted", "test_known_required_cultural_source_missing_cannot_complete",
        "test_required_package_without_acceptance_is_rejected", "test_no_extra_needs_locked_evidence_not_fixed_prose_slots",
        "test_bounded_research_requires_accepted_negative_conclusion", "test_empty_external_claims_without_researched_chain_are_rejected",
        "test_same_person_project_or_n1_chain_is_rejected", "test_tp_and_current_source_text_drift_are_rejected",
        "test_external_source_metadata_drift_invalidates_projection", "test_english_and_platform_sources_and_candidate_structure_are_rejected",
        "test_project_coverage_structure_cannot_be_forged", "test_old_v1_remains_fail_closed_even_with_v2_dispositions_present",
        "test_new_english_candidate_table_before_acceptance_is_rejected", "test_chinese_projection_survives_later_english_completion_flag",
        "test_used_evidence_file_drift_is_rejected"]
    stream = io.StringIO()
    suite = unittest.TestSuite(ns["ExternalRouteTests"](name) for name in selected)
    run = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
    record("17_existing_small_external_route_regressions", run.wasSuccessful() and run.testsRun == 17, stream.getvalue())
    protected_after = protected()
    record("protected_formal_code_schema_and_control_bytes_unchanged", protected_before == protected_after,
        {"count": len(protected_before), "paths": {str(p.relative_to(ROOT)).replace('\\', '/'): value for p, value in protected_after.items()}})
    result = {"started_at": started, "finished_at": datetime.now(timezone.utc).isoformat(),
        "scope": "one-paragraph synthetic existing consumers and enumerated current cells only; no real guard/QA/acceptance",
        "base_raw": sha(CODE.read_bytes()), "base_LF": sha(before.encode()), "candidate_LF": sha(after.encode()),
        "schema_before_raw": sha(SCHEMA.read_bytes()), "schema_candidate_LF": sha(schema_after.encode()),
        "passed_checks": len(RESULTS), "failed_checks": 0, "checks": RESULTS}
    (HERE / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "checks"}, ensure_ascii=False))


if __name__ == "__main__":
    main()
