"""Independent bounded registry-preparer checks, not literary/stage acceptance.

Frozen author's tests run in memory; their temporary fixtures are redirected to
this directory. New tests reuse the existing A/B offline scopes, never a future
production scope/receipt allocation. No assembly, QA or guard is called.
"""
from __future__ import annotations
import ast
import contextlib
import copy
import hashlib
import io
import json
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[5]
HERE = Path(__file__).resolve().parent
AUTHOR = ROOT / "build/native-construction/m3-install-compatibility-independent-sol-20261018/m5-new16-m3-new-package-20261024"


def sha(raw):
    return hashlib.sha256(raw).hexdigest().upper()


def save(name, value):
    (HERE / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    expected = {"REPORT.md": "8E461D4A8A8F18D7C2DEC19503CBE68415B0C47C094598CFBD743D2551491AEC",
        "candidate.patch": "8337B72D1BD151B091A631BE57FC58239DA927A69489C2485B66A1AE1E03977A",
        "output-locks.json": "3DEB7F12C26E04D732CAE17E3E5E1B419ACCF12CC9BBD88842E73AE95961F8F3"}
    read_paths = set()
    for name, digest in expected.items():
        path = AUTHOR / name
        assert sha(path.read_bytes()) == digest, name
        read_paths.add(path)
    counts = {}
    for name in ("input-locks.json", "output-locks.json"):
        lock_path = AUTHOR / name
        read_paths.add(lock_path)
        entries = json.loads(lock_path.read_bytes())["files"]
        counts[name] = len(entries)
        for entry in entries:
            path = ROOT / entry["path"]
            raw = path.read_bytes()
            assert sha(raw) == entry["sha256"] and len(raw) == entry["bytes"], entry["path"]
            read_paths.add(path)

    check_path = AUTHOR / "checks.py"
    tree = ast.parse(check_path.read_text(encoding="utf-8"))
    # Redirect only the legacy tests' temporary directory. Preserve every test
    # and production call; record already-computed locals before stdout.
    class TempDirectoryOnly(ast.NodeTransformer):
        def visit_Call(self, node):
            self.generic_visit(node)
            if (isinstance(node.func, ast.Name) and node.func.id == "str"
                    and len(node.args) == 1 and isinstance(node.args[0], ast.Name)
                    and node.args[0].id == "HERE"):
                node.args[0] = ast.Name(id="INDEPENDENT_HERE", ctx=ast.Load())
            return node
    tree = TempDirectoryOnly().visit(tree)
    main_node = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "main")
    main_node.body.insert(-1, ast.parse("CAPTURE.update(locals())").body[0])
    ast.fix_missing_locations(tree)
    env = {"__file__": str(check_path), "__name__": "independent_new_package_author_replay", "CAPTURE": {}, "INDEPENDENT_HERE": HERE}
    exec(compile(tree, str(check_path), "exec"), env)
    stdout = io.StringIO()
    with contextlib.redirect_stdout(stdout):
        env["main"]()
    replay = json.loads(stdout.getvalue())
    state = env["CAPTURE"]
    candidate, base, legacy = state["candidate"], env["base"], state["legacy"]
    assert replay["results"]["legacy_methods_run"] == 10 and replay["results"]["legacy_success"]
    assert replay["results"]["narrow_checks_passed"] == 9
    assert replay["results"]["candidate_lf_sha256"] == "C8E729BDD85E24D495751A4938FF26558C0E66D297ED67D53820576F5CDB756B"
    save("author-replay-results.json", replay["results"])
    read_paths.update(ROOT / entry["path"] for entry in replay["inputs"]["files"])

    checks = []
    def passed(name, detail=None):
        checks.append({"name": name, "passed": True, "detail": detail})
    def reject(name, fn, expected_text=None):
        try:
            fn()
        except candidate.PipelineError as exc:
            if expected_text is not None:
                assert expected_text in str(exc), (name, str(exc))
            passed(name, str(exc))
        else:
            raise AssertionError("not rejected: " + name)

    # Existing test-suite scopes and chains: preparer-only fixtures. These
    # synthetic rows are NOT passed to an artifact/stage acceptance validator.
    incoming = legacy.chain(700, "M3", "M3-N2N4-A")
    project = legacy.chain(710, "M3", "PROJECT")
    inherited = legacy.chain(720, "M3", "M3-N2N4-B")
    official = [*copy.deepcopy(inherited), *copy.deepcopy(project)]
    proposal = copy.deepcopy(official)
    for row in proposal:
        if row["scope_id"] == "PROJECT":
            row.update(status="superseded", notes="offline preparer-only current PROJECT closure")
    proposal.extend(copy.deepcopy(incoming))
    dossier = lambda scope, status="accepted", stage="M3": {**dict.fromkeys(base.NOMENCLATURE_TABLE_SCHEMAS["dossiers"], ""), "stage": stage, "research_batch_id": scope, "status": status}
    normal_dos = [dossier("M3-N2N4-B")]
    fixed_official_dos = candidate.NOMENCLATURE_DIR / "dossiers.tsv"
    other_candidate_dos = state["real_candidate"].parent / "nomenclature/dossiers.tsv"
    actual_reader = candidate._read_exact_tsv_rows

    def run(official_rows=None, proposed_rows=None, formal_dos=None, *, dos_open_fault=None):
        observed = []
        def read(path, *args, **kwargs):
            observed.append(path)
            if path == state["old_registry"]:
                return copy.deepcopy(official if official_rows is None else official_rows)
            if path == state["real_candidate"]:
                return copy.deepcopy(proposal if proposed_rows is None else proposed_rows)
            if path == other_candidate_dos:
                raise AssertionError("candidate DOS must never determine historical issuance")
            assert path == fixed_official_dos, path
            assert kwargs.get("require_rows") is True
            if dos_open_fault is not None:
                original_open = Path.open
                def opened(open_path, *open_args, **open_kwargs):
                    if open_path == fixed_official_dos:
                        if isinstance(dos_open_fault, Exception):
                            raise dos_open_fault
                        return io.StringIO(dos_open_fault)
                    return original_open(open_path, *open_args, **open_kwargs)
                with patch.object(Path, "open", opened):
                    return actual_reader(path, *args, **kwargs)
            return copy.deepcopy(normal_dos if formal_dos is None else formal_dos)
        with patch.object(candidate, "_read_exact_tsv_rows", read):
            result = candidate._prepare_m3_successor_registry(state["real_candidate"],
                registry_path=state["old_registry"], snapshot=legacy.control(project, "captured"),
                pilot={"status": "not-started"}, style={"status": "not-started"})
        return result, observed

    result, observed = run()
    assert result[1] == incoming and result[2] == {"M3-N2N4-A"}
    assert fixed_official_dos in observed and other_candidate_dos not in observed
    assert base._tsv_rows_text(base.TASK_RECEIPT_HEADER, inherited).split("\n", 1)[1] in result[0]
    passed("preparer-fixture-reads-only-formal-DOS-new-undeclared-scope-keeps-old-package", {"not_new19_acceptance": True})
    for status in ("accepted", "superseded", "proposed"):
        reject("formal-DOS-only-" + status + "-declaration-not-never-issued",
            lambda status=status: run(formal_dos=[*normal_dos, dossier("  M3-N2N4-A  ", status)]), "requires one current accepted")

    for disposition in ("rework-required", "unresolved"):
        failed_chain = legacy.chain(730, "M3", "M3-N2N4-A")
        failed_chain[-1]["status"] = disposition
        old = [*copy.deepcopy(official), *failed_chain]
        new = [*copy.deepcopy(proposal[:-3]), *copy.deepcopy(failed_chain), *copy.deepcopy(incoming)]
        reject("historical-" + disposition + "-without-DOS-not-never-issued", lambda old=old, new=new: run(old, new), "requires one current accepted")
    for offset in (0, 1, 2):
        residue = legacy.chain(730, "M3", "M3-N2N4-A")[offset]
        residue["status"] = "stale"
        old = [*copy.deepcopy(official), residue]
        new = [*copy.deepcopy(proposal[:-3]), copy.deepcopy(residue), *copy.deepcopy(incoming)]
        reject("single-history-" + residue["role"] + "-residue-not-never-issued", lambda old=old, new=new: run(old, new), "requires one current accepted")

    unclosed = copy.deepcopy(proposal)
    unclosed[:len(official)] = copy.deepcopy(official)
    reject("new-scope-does-not-waive-current-M3-PROJECT-closure", lambda: run(proposed_rows=unclosed), "close exactly")
    unrelated = copy.deepcopy(proposal)
    unrelated[0].update(status="stale", notes="attempted unrelated package closure")
    reject("new-scope-cannot-close-unaffected-existing-package", lambda: run(proposed_rows=unrelated), "dependent-chain closure")
    header = "\t".join(base.NOMENCLATURE_TABLE_SCHEMAS["dossiers"]) + "\n"
    for name, fault, error in (("missing", FileNotFoundError("independent missing formal DOS"), "is missing"),
            ("bad-header", "not\tthe\tschema\n", "header must"),
            ("header-only", header, "at least one"),
            ("bad-row-shape", header + "too\tfew\n", "expected")):
        reject("formal-DOS-" + name + "-has-no-empty-fallback", lambda fault=fault: run(dos_open_fault=fault), error)

    # Ensure no caller or declaration/coverage function changed with this patch.
    names = ("assemble_m3_naming_system", "_m3_candidate_file_bindings", "_prepare_m3_receipt_merge", "m3_n2n4_batches")
    before_nodes = {node.name: node for node in ast.parse(state["source"]).body if isinstance(node, (ast.FunctionDef, ast.ClassDef))}
    after_nodes = {node.name: node for node in ast.parse(state["candidate_source"]).body if isinstance(node, (ast.FunctionDef, ast.ClassDef))}
    for name in names:
        assert ast.dump(before_nodes[name], include_attributes=False) == ast.dump(after_nodes[name], include_attributes=False)
    caller = ast.unparse(after_nodes["assemble_m3_naming_system"])
    assert "accepted_batch_ids != expected_batch_ids" in caller
    assert "incoming_receipt_ids != exact_batch_chain_ids" in caller
    assert "candidate_report.get('chinese_projection_sha256') != frozen_projection_sha256" in caller
    passed("unchanged-caller-retains-complete-declared-set-three-row-chains-current-M2-and-inherited-responsibility", {"AST_functions": names, "not_full_assembly": True})
    after = {path: sha((ROOT / path).read_bytes()) for path in replay["results"]["protected_before"]}
    assert after == replay["results"]["protected_before"]
    result = {"task_id": "/root/m3_final_delivery_verification_sol", "author_locks_verified": counts,
        "author_legacy_methods_passed": 10, "author_narrow_checks_passed": 9, "independent_passed": len(checks),
        "checks": checks, "fixture_boundary": "Existing offline A/B registry-preparer fixtures only; no actual new19 scope or P/C/A acceptance tested.",
        "new_M2_capture_or_new_M3_canonical_used": False, "full_QA_guard_source_M1_assemble_capture_runs": 0,
        "formal_files_written": False, "protected_after": after}
    save("independent-results.json", result)
    read_paths.update((check_path, Path(__file__)))
    save("input-locks.json", {"schema_version": 1, "task_id": "/root/m3_final_delivery_verification_sol", "files": [
        {"path": path.relative_to(ROOT).as_posix(), "sha256": sha(path.read_bytes()), "bytes": len(path.read_bytes())} for path in sorted(read_paths)]})
    print(json.dumps({"legacy": 10, "author_narrow": 9, "independent": len(checks), "input_files": len(read_paths), "protected_unchanged": True}))


if __name__ == "__main__":
    main()
