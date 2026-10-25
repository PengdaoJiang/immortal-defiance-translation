"""Small synthetic consumer/route review, not current-project QA or acceptance.

Frozen author85 checks are redirected to this private directory. Two excluded
original methods run on both base and candidate without changing their fixture
logic; their real remaining failure is recorded, not converted into a pass.
"""
from __future__ import annotations
import ast
import contextlib
import copy
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[5]
HERE = Path(__file__).resolve().parent
AUTHOR = ROOT / "build/native-construction/m3-install-compatibility-independent-sol-20261018/m5-optional-planning-fields-20261025"


def sha(raw):
    return hashlib.sha256(raw).hexdigest().upper()


def save(name, value):
    (HERE / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    expected = {"REPORT.md": "C1723C229150CDDC44E81149B3CF7E6DE2D55A00532C70DEA894056E8622E523",
        "candidate.patch": "836E664851FFDA8CDE3B29AD11EC43B52F1641A87DC1DAF077172FDC73C69657",
        "input-locks.json": "CA7A8C0D8363C5396E7CC99531CF1F9D678C8C94AAC17ADB813EE13A8D7EB33C",
        "output-locks.json": "3B870BA6463256875363DDC65B9D8412B51249BF18495BBBC022B9903AAE9790"}
    reads = set()
    historical = []
    for name, digest in expected.items():
        path = AUTHOR / name
        assert sha(path.read_bytes()) == digest, name
        reads.add(path)
    counts = {}
    for name in ("input-locks.json", "output-locks.json"):
        entries = json.loads((AUTHOR / name).read_bytes())["files"]
        counts[name] = len(entries)
        for entry in entries:
            path = ROOT / entry["path"]
            raw = path.read_bytes()
            if sha(raw) != entry["sha256"] and entry["path"] == "docs/workflow/continuation-20260919.md":
                # Sole read-only Git exception explicitly requested by root:
                # verify the old navigation lock, not the changing live entry.
                historical_raw = subprocess.check_output(["git", "show", "059a656:docs/workflow/continuation-20260919.md"], cwd=ROOT)
                assert sha(historical_raw) == entry["sha256"] and len(historical_raw) == entry["bytes"]
                historical.append({**entry, "git_ref": "059a656:docs/workflow/continuation-20260919.md", "role": "historical navigation only; current entry not a technical input"})
            else:
                assert sha(raw) == entry["sha256"] and len(raw) == entry["bytes"], entry["path"]
                reads.add(path)

    path = AUTHOR / "checks.py"
    tree = ast.parse(path.read_text(encoding="utf-8"))
    main_node = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "main")
    main_node.body.insert(-1, ast.parse("CAPTURE.update(locals())").body[0])
    ast.fix_missing_locations(tree)
    env = {"__file__": str(path), "__name__": "independent_optional_planning_replay", "CAPTURE": {}}
    exec(compile(tree, str(path), "exec"), env)
    env["HERE"] = HERE
    (HERE / "fixtures").mkdir(exist_ok=True)
    stdout = io.StringIO()
    with contextlib.redirect_stdout(stdout):
        env["main"]()
    state = env["CAPTURE"]
    author_result = json.loads((HERE / "results.json").read_bytes())
    assert author_result["passed_checks"] == 85 and author_result["failed_checks"] == 0
    assert state["run"].testsRun == 17 and state["run"].wasSuccessful()
    assert env["sha"](env["diff"]().encode()) == expected["candidate.patch"]
    assert author_result["candidate_LF"] == "22BDEA7229F552C79F3CC19873B31C92B8B7AC55DFE2A1DC516800AA1EA0EBD5"
    assert author_result["schema_candidate_LF"] == "52645CF5830AAF41A3E743FE73BC58F36AABD9C96AC634B8699F8B9AB101E47A"
    with contextlib.redirect_stdout(io.StringIO()):
        env["check_actual_append"]()
    actual8 = json.loads((HERE / "append8-results.json").read_bytes())
    assert actual8["rows"] == 8 and actual8["predicate_error_counts"] == {"original_v2_errors": 32, "candidate_v2_errors": 0, "candidate_v1_errors": 32}
    base, candidate = state["base"], state["candidate"]
    fixture, validate = env["fixture"], env["validate"]
    ns = state["ns"]
    tests = []
    def good(name, detail=None):
        tests.append({"name": name, "passed": True, "detail": detail})

    variants = [({}, False), ({"schema_version": 1, "acceptance_profile": candidate.M2_EXTERNAL_PROFILE}, False),
        ({"schema_version": "2", "acceptance_profile": candidate.M2_EXTERNAL_PROFILE}, False),
        ({"schema_version": 3, "acceptance_profile": candidate.M2_EXTERNAL_PROFILE}, False),
        ({"schema_version": 2}, False), ({"schema_version": 2, "acceptance_profile": "zh-external-screening-v2 "}, False),
        ({"schema_version": 2, "acceptance_profile": "ZH-EXTERNAL-SCREENING-V2"}, False),
        ({"schema_version": 2, "acceptance_profile": candidate.M2_EXTERNAL_PROFILE}, True)]
    for manifest, expected_route in variants:
        assert base._m2_external_route(manifest) == candidate._m2_external_route(manifest) == expected_route
    good("route-selector-unchanged-exact-version-profile-boundaries", {"cases": len(variants)})
    # Full reports only for the original one-paragraph synthetic fixture.
    for version, profile in ((1, candidate.M2_EXTERNAL_PROFILE), (2, "wrong-profile"), (2, candidate.M2_EXTERNAL_PROFILE + " ")):
        with fixture(ns, candidate) as fx:
            fx.manifest.update(schema_version=version, acceptance_profile=profile); fx.sync()
            a, b = validate(base, fx), validate(candidate, fx)
            assert a == b and len(env["planning_errors"](b)) == 4
            good("non-v2-route-full-small-report-remains-old-fail-closed", {"schema_version": version, "profile": profile})
    for field in env["FIELDS"]:
        with fixture(ns, candidate, blank=False) as fx:
            fx.item[field] = ""; fx.sync()
            a, b = validate(base, fx), validate(candidate, fx)
            assert len(env["planning_errors"](a)) == 1 and b["valid"] and not env["planning_errors"](b)
            assert fx.item[field] == ""
            env["v1"](fx)
            a, b = validate(base, fx), validate(candidate, fx)
            assert a == b and len(env["planning_errors"](b)) == 1
            good("mixed-single-empty-cell-v2-only-and-no-default-" + field)
        with fixture(ns, candidate) as fx:
            for bad in ("\t", "\u00a0", "\u200b", "\ufeff", "D ", "Low"):
                fx.item[field] = bad
                # Exact predicate test: control characters are not serialized
                # into an invalid TSV just to reach an enum check.
                fn = next(node for node in ast.parse(state["after"]).body if isinstance(node, ast.FunctionDef) and node.name == "validate_nomenclature")
                loop = next(node for node in fn.body if isinstance(node, ast.For) and ast.unparse(node.target) == "(item_id, row)")
                enum_if = next(node for node in loop.body if isinstance(node, ast.If) and f'row["{field}"] not in' in ast.get_source_segment(state["after"], node.test))
                code = compile(ast.fix_missing_locations(ast.Module(body=[copy.deepcopy(enum_if)], type_ignores=[])), "<exact enum predicate>", "exec")
                values = {"external_route": True, "row": fx.item, "prefix": "independent exact-value predicate", "errors": []}
                exec(code, values)
                assert len(values["errors"]) == 1
            good("only-exact-empty-not-whitespace-or-case-coercion-" + field, {"negative_values": 6})

    # Empty depth must still trigger the existing non-D literary-review warning,
    # rather than becoming a default D/low route. Execute that unchanged If AST.
    tree_after = ast.parse(state["after"])
    warning_if = next(node for node in ast.walk(tree_after) if isinstance(node, ast.If)
        and ast.unparse(node.test) == "disposition == 'not-applicable-low-risk-local' and depth != 'D'")
    warning_code = compile(ast.fix_missing_locations(ast.Module(body=[copy.deepcopy(warning_if)], type_ignores=[])), "<existing depth warning only>", "exec")
    warning_counts = {}
    for depth in ("", "A", "D"):
        values = {"disposition": "not-applicable-low-risk-local", "depth": depth, "warnings": [], "label": "independent warning branch"}
        exec(warning_code, values); warning_counts[depth] = len(values["warnings"])
    assert warning_counts == {"": 1, "A": 1, "D": 0}
    good("empty-depth-does-not-become-D-or-waive-existing-review-warning", warning_counts)

    # Recheck both previously excluded original methods under explicit UTF-8.
    # Retain their exact fixture lifecycle. No reset/fix is inserted between modes.
    two = ["test_positive_no_additional_external_uses_project_chain_with_old_n0_incomplete",
        "test_positive_reuse_and_new_research_require_real_package_links"]
    excluded = {}
    for label, module in (("base", base), ("candidate", candidate)):
        fixture_ns = env["fixture_namespace"](module)
        stream = io.StringIO()
        suite = unittest.TestSuite(fixture_ns["ExternalRouteTests"](name) for name in two)
        run = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
        log = stream.getvalue()
        (HERE / ("excluded-two-" + label + ".log")).write_text(log, encoding="utf-8")
        assert run.testsRun == 2 and len(run.errors) == 0 and len(run.failures) == 1
        assert "test_positive_reuse_and_new_research_require_real_package_links" in str(run.failures[0][0])
        assert "M2 NAME view requires the current accepted PROJECT P/C/A" in run.failures[0][1]
        excluded[label] = {"run": 2, "passed_methods": 1, "failed_subtests": 1, "errors": 0,
            "remaining_failure": str(run.failures[0][0]), "actual_log": "excluded-two-" + label + ".log"}
    good("original-two-methods-actual-UTF8-baseline-comparison-no-regression", excluded)

    # One real source file carries explicit proposal generation, not a runtime
    # consumer. Read identity only; never execute it or apply its proposed ratings.
    proposal = ROOT / "scripts/research/translation-preparation/project_eighteen_known.py"
    reads.add(proposal)
    assert "explicit routing proposals" in proposal.read_text(encoding="utf-8")
    good("proposal-generator-not-executed-or-used-as-default-ratings")
    before_tree, after_tree = ast.parse(state["before"]), ast.parse(state["after"])
    reverse = state["after"]
    for field in env["FIELDS"]:
        reverse = reverse.replace(f'if (not external_route or row["{field}"] != "") and row["{field}"] not in {{', f'if row["{field}"] not in {{', 1)
    assert ast.dump(before_tree, include_attributes=False) == ast.dump(ast.parse(reverse), include_attributes=False)
    good("whole-module-schema-columns-subject-source-NAME-PCA-seed-consumers-unchanged-beyond-four-predicates")
    after_protected = env["protected"]()
    assert state["protected_before"] == after_protected
    good("nineteen-formal-protected-inputs-unchanged", len(after_protected))
    save("independent-results.json", {"task_id": "/root/m3_final_delivery_verification_sol", "author_lock_counts_verified": counts,
        "historical_navigation_locks": historical, "author_checks_replayed": 85, "author_original_methods_replayed": 17,
        "independent_checks_passed": len(tests), "checks": tests, "excluded_two_actual_outcomes": excluded,
        "true_append8_scope": "32 enum predicates only, no complete source/origin/screening/PCA fixture or acceptance",
        "full_QA_real_guard_assembly_capture_runs": 0, "formal_writes": False,
        "protected_after": {path.relative_to(ROOT).as_posix(): digest for path, digest in after_protected.items()}})
    reads.add(Path(__file__))
    save("input-locks.json", {"schema_version": 1, "task_id": "/root/m3_final_delivery_verification_sol", "historical_git_inputs": historical,
        "files": [{"path": path.relative_to(ROOT).as_posix(), "sha256": sha(path.read_bytes()), "bytes": path.stat().st_size} for path in sorted(reads)]})
    print(json.dumps({"author_checks": 85, "original_17_passed": True, "additional_checks": len(tests),
        "excluded_two_per_base_candidate": "1 pass/1 existing fixture fail/0 errors under -X utf8", "inputs": len(reads), "historical_navigation": len(historical)}))


if __name__ == "__main__":
    main()
