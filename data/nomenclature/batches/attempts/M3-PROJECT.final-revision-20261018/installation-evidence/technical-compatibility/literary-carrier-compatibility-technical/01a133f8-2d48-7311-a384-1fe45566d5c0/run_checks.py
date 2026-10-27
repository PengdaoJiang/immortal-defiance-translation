"""Reproduce this isolated technical candidate's tests and read-only samples.

Writes only this job. Reproduce in a copy after delivery freeze; do not run any
writer in an already locked job. No real receipt or acceptance is created.
"""
import ast
import collections
import csv
import difflib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

JOB = Path(__file__).resolve().parent
REPO = JOB.parents[3]
CANDIDATE = JOB / "candidate"
UPSTREAM = REPO / "build/cli-construction/m3-promotion-representation-technical-20261013/job-01"
ASTRA = REPO / "build/native-construction/m3-final-combination-astra-20261013"
CULTURE = REPO / "build/native-construction/m3-p-culture-techniques-20261013/final-standard-check-20261013"
SPECIES = REPO / "build/native-construction/m3-p-species-artifacts-20261013"
NAMES = REPO / "build/native-construction/m3-p-names-titles-20261013/carrier-source-confirmation-20261013"
sys.dont_write_bytecode = True
sys.path[:0] = [str(CANDIDATE), str(CANDIDATE / "tests")]
from scripts import novel_pipeline as p
from verify_patches import verify as verify_patches


def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def main():
    identity = json.loads((JOB / "stdout.jsonl").read_text(encoding="utf-8").splitlines()[0])
    assert identity["type"] == "thread.started"
    task_id = identity["thread_id"]
    inputs = {}
    if (JOB / "input-locks.json").exists():
        previous = json.loads((JOB / "input-locks.json").read_text(encoding="utf-8"))
        for row in previous["files"]:
            path = REPO / row["path"]
            assert p.sha256_bytes(path.read_bytes()) == row["sha256"], ("locked input drift", row["path"])
            inputs[row["path"]] = row

    def locked(path):
        path = path.resolve()
        raw = path.read_bytes()
        key = path.relative_to(REPO).as_posix()
        record = {"path": key, "sha256": p.sha256_bytes(raw), "bytes": len(raw)}
        if key in inputs: assert inputs[key] == record, ("input drift", key)
        inputs[key] = record
        return raw

    def load(path):
        return json.loads(locked(path))

    def rows(path):
        return [json.loads(line) for line in locked(path).decode("utf-8").splitlines() if line.strip()]

    def tsv(path):
        return list(csv.DictReader(io.StringIO(locked(path).decode("utf-8")), delimiter="\t"))

    fixed = {
        UPSTREAM / "output-locks.json": "236B06053A3A929AA580B06C559F2E3D001959AB664583A738230458A863C8D7",
        UPSTREAM / "candidate/scripts/novel_pipeline.py": "F1772427E1CC6EF3E264C450A4577437926AA72D357C7B51A08AF524D65B7B0E",
        REPO / "scripts/novel_pipeline.py": "C1C084B790F4A75990EFA5B9AAC39B3918BD85D989605A63E6317FBB35F87750",
        CULTURE / "promotion-representation-output-locks.json": "F3A6B3C031AA8C35BA6A38F290B8539FA80DC5202BA3ECF9E68EA30F1BAEC7C6",
        SPECIES / "final-standard-bounded-followup-20261013/promotion-representation-delta.jsonl": "76E588DB8005BF0334A9DF478381B2A896CEDEF6240B5E007DFFD737D3E72C24",
        NAMES / "output-locks.json": "BC1D8435088513D53113578AE4FBE91BD333EA1878C973C886B797E2A8DAB17E",
    }
    for path, expected in fixed.items(): assert p.sha256_bytes(locked(path)) == expected, path
    for path in (REPO / "AGENTS.md", UPSTREAM / "handoff.md", UPSTREAM / "pipeline.patch",
                 UPSTREAM / "termbase-policy.patch", UPSTREAM / "candidate/tests/test_promotion_representation.py",
                 CULTURE / "promotion-representation-proposal.md", NAMES / "producer-confirmation.md",
                 NAMES / "source-application.md", SPECIES / "final-standard-bounded-followup-20261013/handoff.md",
                 SPECIES / "nom138-representation-20261013/nom138-representation.md"):
        locked(path)

    manifest_checks = []
    for manifest, base in ((UPSTREAM / "output-locks.json", UPSTREAM),
                           (CULTURE / "promotion-representation-input-locks.json", REPO),
                           (CULTURE / "promotion-representation-output-locks.json", REPO),
                           (NAMES / "input-locks.json", REPO), (NAMES / "output-locks.json", REPO)):
        records = load(manifest)["files"]
        for row in records:
            raw = locked(base / row["path"])
            assert p.sha256_bytes(raw) == row["sha256"], (manifest, row["path"])
            if "bytes" in row: assert len(raw) == row["bytes"]
        manifest_checks.append({"path": manifest.relative_to(REPO).as_posix(), "files_checked": len(records),
                                "scope": "byte locks checked; no literary re-review of unrelated attachments"})

    proposal = rows(CULTURE / "promotion-representation-deltas.jsonl")
    proposal += rows(SPECIES / "final-standard-bounded-followup-20261013/promotion-representation-delta.jsonl")
    expected_carrier = rows(SPECIES / "nom138-representation-20261013/conditional-carrier-addition.jsonl")[0]
    v5 = ASTRA / "all-scopes-v5/candidate-root"
    tables = {name: tsv(v5 / f"nomenclature/{name}.tsv") for name in ("items", "rendering-candidates", "forms", "english-precedents")}
    terms = {name: tsv(v5 / f"termbase/{name}.tsv") for name in p.TERMBASE_TABLE_SCHEMAS}
    metadata = {row["source_id"]: row for row in tsv(v5 / "research/sources.tsv")}
    owners = {row["item_id"]: row for row in tables["items"]}
    packages = {}
    compatibility = []
    v7 = ASTRA / "standard-packages-representations-v7/installation-root"
    # Mirror only the small exact evidence/carrier inputs into a temporary
    # technical workspace; formal paths and declaration bytes stay unchanged.
    with tempfile.TemporaryDirectory(prefix="real-interface-only-", dir=JOB) as tmp:
        root = Path(tmp)
        for delta in proposal:
            batch_id = delta.get("batch_id") or f"M3-N2N4-20261011-{delta['package'].upper()}"
            if batch_id not in packages:
                packages[batch_id] = load(v7 / f"data/nomenclature/batches/attempts/{batch_id}.final-20261013.producer.json")
            standard = packages[batch_id]
            record = next(row for row in standard["item_records"] if row["item_id"] == delta["item_id"])
            declaration = delta["after"]
            assert record["n4_system_review"]["promotion_representation"] == declaration
            for ref in declaration["evidence"]:
                raw = locked(REPO / ref["path"]); assert p.sha256_bytes(raw) == ref["sha256"]
                target = root / ref["path"]; target.parent.mkdir(parents=True, exist_ok=True); target.write_bytes(raw)
            if "conditional_carrier_key" in declaration:
                assert record["actual_uses"]["conditional_carrier"] == expected_carrier
                for ref in standard["attachments"]:
                    if Path(ref["formal_target_path"]).name == "conditional-forms-and-local-limits.jsonl":
                        raw = locked(REPO / ref["candidate_local_path"])
                        assert p.sha256_bytes(raw) == ref["sha256"]
                        target = root / ref["formal_target_path"]; target.parent.mkdir(parents=True, exist_ok=True); target.write_bytes(raw)
            with mock.patch.object(p, "ROOT", root):
                errors = p._validate_m3_promotion_representation(declaration, item=owners[delta["item_id"]],
                    approved_renderings=[row for row in tables["rendering-candidates"]
                                         if row["item_id"] == delta["item_id"] and row["status"] == "approved"],
                    termbase_tables=terms, producer_task_id=declaration["producer_task_id"], label=delta["item_id"],
                    nomenclature_tables=tables, item_record=record, producer_attachments=standard["attachments"])
            compatibility.append({"item_id": delta["item_id"], "batch_id": batch_id, "errors": errors,
                "exact_original_P_declaration_preserved": True,
                "scope": "read-only interface sample; no P/C/A registry or project acceptance constructed"})
    assert len(compatibility) == 47

    applications = rows(NAMES / "N2-pinyin-source-disposition.jsonl")
    precedents = {row["precedent_id"]: row for row in tables["english-precedents"]}
    source_checks = []
    for app in applications:
        row = precedents[app["precedent_id"]]; source = metadata[app["source_id"]]
        errors = []
        for key in ("item_id", "english_form", "source_id"):
            if app[key] != row[key]: errors.append(f"ENPR {key} mismatch")
        for appkey, sourcekey in (("source_language", "language"), ("source_kind", "source_kind"), ("accessed_at", "accessed_at")):
            if app[appkey] != source[sourcekey]: errors.append(f"source {sourcekey} mismatch")
        if row["evidence_type"] != "analytical-equivalent" or row["status"] != "verified": errors.append("ENPR evidence/status mismatch")
        if not p._is_chinese_orthographic_reference(source): errors.append("metadata ineligible")
        source_checks.append({"item_id": app["item_id"], "precedent_id": app["precedent_id"], "errors": errors,
            "scope": "read-only exact ENPR/source application; proper-name route awaits real final same-version P/C/A"})
    assert len(source_checks) == 273
    # Lossless grouping separates all differing fields, including source order.
    groups = collections.defaultdict(list)
    for app in applications:
        common = {k: v for k, v in app.items() if k not in ("item_id", "precedent_id", "english_form")}
        groups[json.dumps(common, ensure_ascii=False, sort_keys=True)].append(
            {k: app[k] for k in ("item_id", "precedent_id", "english_form")})
    write_json(JOB / "source-application-read-map.json", [{"common": json.loads(common), "exact_bindings": bindings}
                                                       for common, bindings in groups.items()])

    stream = io.StringIO()
    suite = unittest.defaultTestLoader.discover(str(CANDIDATE / "tests"), pattern="test_*.py")
    result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
    regression_path = REPO / "tests/test_nomenclature.py"
    tree = ast.parse(locked(regression_path).decode("utf-8"))
    tree.body = [node for node in tree.body if isinstance(node, (ast.Import, ast.ImportFrom, ast.ClassDef))]
    namespace = {"__file__": str(regression_path), "ROOT": CANDIDATE, "pipeline": p, "__name__": "isolated_regressions"}
    exec(compile(tree, str(regression_path), "exec"), namespace)
    class IsolatedRegressions(namespace["NomenclatureTests"]):
        @classmethod
        def setUpClass(cls):
            cls.first_source_unit = "SU-000001"; cls.context_anchor = "SU-000001-P0001"
    (CANDIDATE / "data").mkdir(exist_ok=True)
    regression_names = ["test_m2_subject_excludes_later_canonical_owner_but_m3_includes_it",
        "test_m3_research_packages_follow_explicit_dossier_membership",
        "test_m3_subject_locks_status_source_metadata_and_owner_promotion",
        "test_m3_json_contract_checks_membership_not_literary_templates"]
    regression = unittest.TextTestRunner(stream=stream, verbosity=2).run(
        unittest.TestSuite(IsolatedRegressions(name) for name in regression_names))
    (JOB / "test-results.txt").write_text(stream.getvalue(), encoding="utf-8", newline="\n")

    unchanged = []
    code_changes = {}
    after_raw = (CANDIDATE / "scripts/novel_pipeline.py").read_bytes()
    def nodes(raw):
        lines = raw.splitlines(keepends=True)
        return {n.name: b"".join(lines[n.lineno-1:n.end_lineno]) for n in ast.parse(raw).body
                if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}
    for name in ("baseline", "upstream"):
        before_raw = (JOB / name / "scripts/novel_pipeline.py").read_bytes()
        before, after = nodes(before_raw), nodes(after_raw)
        changed = [key for key in before if before[key] != after.get(key)]
        added = sorted(set(after) - set(before))
        code_changes[name] = {"changed_top_level_definitions": changed, "added_top_level_definitions": added,
            "before_sha256": p.sha256_bytes(before_raw), "after_sha256": p.sha256_bytes(after_raw)}
        for key in before:
            if key not in changed: unchanged.append({"comparison": name, "name": key, "sha256": p.sha256_bytes(before[key])})
        for relative, dest in (("scripts/novel_pipeline.py", f"pipeline-from-{name}.patch"),
                               ("docs/editorial/termbase-policy.md", f"termbase-policy-from-{name}.patch")):
            before_text = (JOB / name / relative).read_bytes().decode("utf-8")
            after_text = (CANDIDATE / relative).read_bytes().decode("utf-8")
            patch = "".join(difflib.unified_diff(before_text.splitlines(keepends=True), after_text.splitlines(keepends=True),
                                              fromfile=f"a/{relative}", tofile=f"b/{relative}"))
            (JOB / dest).write_bytes(patch.encode("utf-8"))
    assert code_changes["baseline"]["changed_top_level_definitions"] == ["validate_m3_n2n4_batch_artifacts", "validate_nomenclature"]
    assert code_changes["upstream"]["changed_top_level_definitions"] == ["_validate_m3_promotion_representation", "validate_m3_n2n4_batch_artifacts", "validate_nomenclature"]
    patch_checks = verify_patches(JOB)
    write_json(JOB / "patch-check.json", patch_checks)
    assert all(row["check_exit"] == 0 and row.get("apply_exit") == 0
               and all(row["applied_bytes_equals_candidate"].values()) for row in patch_checks)
    protected = ("nomenclature_item_subject_sha256", "m3_item_promotion_projection", "m3_n2n4_batch_subject_sha256",
        "m3_n2n4_batch_input_manifest_sha256", "require_m2_external_acceptance_for_m3")
    for key in protected: assert nodes((JOB / "baseline/scripts/novel_pipeline.py").read_bytes())[key] == nodes(after_raw)[key]
    modules = []
    for name in ("pipeline_governance.py", "m2_recall_projection.py", "m3_m2_validation_reuse.py", "m2_recovery_successor.py"):
        before = (JOB / "baseline/scripts" / name).read_bytes()
        assert before == (CANDIDATE / "scripts" / name).read_bytes() == locked(REPO / "scripts" / name)
        modules.append({"path": f"scripts/{name}", "sha256": p.sha256_bytes(before)})
    original_test = ast.parse(locked(UPSTREAM / "candidate/tests/test_promotion_representation.py"))
    current_test = ast.parse((CANDIDATE / "tests/test_promotion_representation.py").read_bytes())
    def test_methods(tree):
        cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "PromotionRepresentationTests")
        return {n.name: ast.dump(n) for n in cls.body if isinstance(n, ast.FunctionDef) and n.name.startswith("test_")}
    assert test_methods(original_test) == test_methods(current_test)
    write_json(JOB / "unchanged-code-locks.json", {"protected_functions": list(protected),
        "unchanged_top_level_byte_locks": unchanged, "support_modules": modules, "code_changes": code_changes,
        "upstream_16_test_method_ASTs_unchanged": True})
    all_inputs_unchanged = all(p.sha256_bytes((REPO / row["path"]).read_bytes()) == row["sha256"] for row in inputs.values())
    write_json(JOB / "input-locks.json", {"task_id": task_id, "identity_source": "own stdout.jsonl thread.started.thread_id",
        "read_scope": "Explicit job inputs and interfaces; manifest attachments hashed only unless specified; no whole literary adjudication",
        "files": sorted(inputs.values(), key=lambda row: row["path"])})
    report = {"task_id": task_id, "status": "isolated technical candidate only; not installed, accepted, or a literary P/C/A",
        "tests": {"run": result.testsRun, "failures": len(result.failures), "errors": len(result.errors)},
        "existing_regressions": {"run": regression.testsRun, "failures": len(regression.failures), "errors": len(regression.errors)},
        "real_47_interface_checks": compatibility, "real_273_source_application_checks": source_checks,
        "manifest_byte_checks": manifest_checks, "all_input_locks_unchanged": all_inputs_unchanged,
        "input_lock_count": len(inputs), "code_changes": code_changes,
        "patch_checks": patch_checks,
        "patch_application": "Both exact byte-preserving patches checked and actually applied in disposable local git dirs with per-command core.autocrlf=false; no repository or global config changed.",
        "M2_guard": "Real schema2 missing-acceptance negative test; never mocked; no claim of formal project M2 validation",
        "test_fixtures": "Synthetic schema1 M2 and test-only P/C/A receipts under temporary job dirs; actual code checks chain/registry/subject/bytes; whole fixtures remain invalid because M2/N0 absent",
        "real_samples": "Original P values and candidate v5/v7 interfaces only. No project acceptance statuses manufactured.",
        "professional_counts": "Only the unchanged English/multilingual professional predicate increments either professional counter. Chinese orthographic support increments neither.",
        "unsupported_formats": "Unknown structural table relation IDs, missing FORM conditions or their hash-locked exact attachment, and absent/nonobject/exact-route-unjustified N2 are rejected or receive no route authorization; no semantic inference or fields added to 273 items.",
        "protected_functions": list(protected), "support_modules": modules}
    write_json(JOB / "qa.json", report)
    print(stream.getvalue())
    print(json.dumps({k: report[k] for k in ("tests", "existing_regressions", "input_lock_count", "all_input_locks_unchanged", "code_changes")}, ensure_ascii=False))
    print("Real samples:",len(compatibility),"N4 errors:",sum(bool(r["errors"]) for r in compatibility),
          ";",len(source_checks),"N2 binding errors:",sum(bool(r["errors"]) for r in source_checks))
    return 0 if result.wasSuccessful() and regression.wasSuccessful() and all_inputs_unchanged and not any(r["errors"] for r in compatibility + source_checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
