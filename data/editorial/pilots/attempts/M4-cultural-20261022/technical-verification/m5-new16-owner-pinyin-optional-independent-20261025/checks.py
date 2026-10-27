"""Bounded independent optional-owner-pinyin review. No full stage QA.

The frozen author's 19 tests run unchanged in memory, with temporary TSVs
redirected here. Additional negative fixtures do not allocate production IDs,
assert literary relationships, or fake an acceptance chain.
"""
from __future__ import annotations
import ast
import contextlib
import copy
import hashlib
import io
import json
from pathlib import Path
import tempfile

ROOT = Path(__file__).resolve().parents[5]
HERE = Path(__file__).resolve().parent
AUTHOR = ROOT / "build/native-construction/m3-install-compatibility-independent-sol-20261018/m5-new16-owner-pinyin-optional-20261025"


def sha(raw):
    return hashlib.sha256(raw).hexdigest().upper()


def save(name, value):
    (HERE / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    expected = {"REPORT.md": "1B1CA7443FED4C66C7616B15B5842AA26CDD2D4D4D7A121F2137469193C73F09",
        "candidate.patch": "2E9E514A7DA833BB4E4EC147114D53F33012C6438F78747016FE2267550ED8EA",
        "checks.py": "D06DE8136FFA500B5C2FAAFABB214EED25FEEBC94CF58BEDE08430ABE3F2C460",
        "results.json": "E09F8E8BAFF5160BA8DC255ECA8E9DE6B62A2E24228D9BA059B5641B9691B63F",
        "input-locks.json": "264660767DD9AECBE3EAB212AF41431A2F002D0DC6390DED04DBC490CF14E82E",
        "output-locks.json": "6B16646258CBDDE02881F3B40EDB022ADC4D0E26106E318396EBE467F918BAE7"}
    reads = set()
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
            assert sha(raw) == entry["sha256"] and len(raw) == entry["bytes"], entry["path"]
            reads.add(path)

    path = AUTHOR / "checks.py"
    tree = ast.parse(path.read_text(encoding="utf-8"))
    main_node = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "main")
    main_node.body.insert(-1, ast.parse("CAPTURE.update(locals())").body[0])
    ast.fix_missing_locations(tree)
    env = {"__file__": str(path), "__name__": "independent_optional_owner_pinyin_replay", "CAPTURE": {}}
    exec(compile(tree, str(path), "exec"), env)
    env["HERE"] = HERE  # Only the author's temporary fixture directory uses HERE.
    stdout = io.StringIO()
    with contextlib.redirect_stdout(stdout):
        env["main"]()
    replay = json.loads(stdout.getvalue())
    state = env["CAPTURE"]
    candidate, base = state["candidate"], env["base"]
    assert replay["results"]["passed"] == 19
    assert replay["results"]["candidate_lf_sha256"] == "730EB8FC370427D63CCBC8A299A4D37DD305E349EA21413DB45F0A1C0F8377D0"
    save("author-replay-results.json", replay["results"])
    reads.update(ROOT / entry["path"] for entry in replay["inputs"]["files"])
    checks = []
    def good(name, detail=None):
        checks.append({"name": name, "passed": True, "detail": detail})

    # Independent exact application of the frozen zero-context one-line diff.
    diff = (AUTHOR / "candidate.patch").read_text(encoding="utf-8").splitlines(keepends=True)
    assert len(diff) == 5 and diff[2] == "@@ -1805 +1805 @@\n"
    lines = state["source"].splitlines(keepends=True)
    assert lines[1804] == diff[3][1:]
    lines[1804] = diff[4][1:]
    assert "".join(lines) == state["candidate_source"]
    before_tree, after_tree = ast.parse(state["source"]), ast.parse(state["candidate_source"])
    # Reverse exactly that tuple element; the complete AST must be restored,
    # including non-function schema/constants, all validators and callers.
    owner = next(node for node in after_tree.body if isinstance(node, ast.FunctionDef) and node.name == "validate_termbase")
    tuples = [node for node in ast.walk(owner) if isinstance(node, ast.Tuple)
        and ast.unparse(node) == "(id_field, zh_field, 'category', 'en_preferred', 'status')"]
    assert len(tuples) == 1
    tuples[0].elts.insert(2, ast.Constant(value="pinyin"))
    assert ast.dump(before_tree, include_attributes=False) == ast.dump(after_tree, include_attributes=False)
    good("exact-patch-and-whole-module-AST-one-owner-required-tuple-element-only")

    # Small actual eight-owner data, same seven source units/295 paragraphs.
    # Only one deliberately invalid field/relationship is changed per test.
    with tempfile.TemporaryDirectory(prefix="independent-owner-fixture-", dir=HERE) as temp:
        directory = Path(temp)
        def report(values):
            state["write_fixture"](directory, values)
            return candidate.validate_termbase({}, state["corpus"], "", [], state["records"], termbase_dir=directory)
        def reject(name, mutate, text):
            values = copy.deepcopy(state["mini"])
            mutate(values)
            result = report(values)
            assert not result["valid"] and any(text in error for error in result["errors"]), (name, result["errors"])
            good(name, result["errors"])
        for table, id_field in (("entities", "entity_id"), ("terms", "term_id")):
            reject(table + "-duplicate-ID-still-rejected", lambda values, table=table: values[table].append(copy.deepcopy(values[table][0])), "duplicate " + id_field)
            reject(table + "-invalid-ID-still-rejected", lambda values, table=table, id_field=id_field: values[table][0].__setitem__(id_field, "invalid"), "invalid " + id_field)
            reject(table + "-invalid-category-still-rejected", lambda values, table=table: values[table][0].__setitem__("category", "not-an-allowed-category"), "unsupported category")
            reject(table + "-invalid-status-still-rejected", lambda values, table=table: values[table][0].__setitem__("status", "accepted"), "unsupported status")
            reject(table + "-unknown-first-source-unit-still-rejected", lambda values, table=table: values[table][0].__setitem__("first_source_unit", "SU-999999"), "unknown first_source_unit")
            zh_field = "zh_canonical" if table == "entities" else "zh"
            reject(table + "-actual-source-anchor-still-rejected", lambda values, table=table, zh_field=zh_field: values[table][0].__setitem__(zh_field, "独立负例并不存在于此原文"), "does not occur in recorded first unit")

        entity, term = state["mini"]["entities"][0], state["mini"]["terms"][0]
        alias = dict.fromkeys(base.TERMBASE_TABLE_SCHEMAS["aliases"], "")
        alias.update(alias_id="ALIAS-0001", entity_id="ENT-9999", relation_type=sorted(base.ALIAS_RELATION_TYPES)[0],
            zh_alias=entity["zh_canonical"], en_alias=entity["en_preferred"], valid_from_unit=entity["first_source_unit"], status="approved")
        reject("empty-owner-pinyin-does-not-waive-alias-FK", lambda values: values["aliases"].append(alias), "unknown entity_id")
        variant = dict.fromkeys(base.TERMBASE_TABLE_SCHEMAS["term-variants"], "")
        variant.update(term_variant_id="TERMVAR-0001", term_id="TERM-9999", zh_variant=term["zh"],
            relation_type=sorted(base.TERM_VARIANT_RELATION_TYPES)[0], first_source_unit=term["first_source_unit"], status="approved")
        reject("empty-owner-pinyin-does-not-waive-term-variant-FK", lambda values: values["term-variants"].append(variant), "unknown term_id")
        relation = dict.fromkeys(base.TERMBASE_TABLE_SCHEMAS["relations"], "")
        relation.update(relation_id="REL-0001", subject_entity_id=entity["entity_id"], object_entity_id="ENT-9999",
            relation_type=sorted(base.ENTITY_RELATION_TYPES)[0], valid_from_unit=entity["first_source_unit"], status="approved")
        reject("empty-owner-pinyin-does-not-waive-relation-FK", lambda values: values["relations"].append(relation), "unknown object_entity_id")
        restored = report(copy.deepcopy(state["mini"]))
        assert restored["valid"] and restored["canonical_owners"] == 8
        good("actual-eight-owner-fixture-restores-after-every-negative-with-no-PCA-change")

    original_name, original_rendering = state["name"], state["rendering"]
    selected = state["check_selected"]
    errors = selected({**original_name, "pinyin_form": " \t "}, original_rendering)
    assert any("pinyin strategy requires pinyin_form" in error for error in errors)
    good("selected-pinyin-whitespace-only-form-still-rejected", errors)
    errors = selected(original_name, {**original_rendering, "strategy": "semantic-calque"})
    assert any("strategy disagrees" in error for error in errors)
    good("selected-pinyin-REND-strategy-mismatch-still-rejected", errors)
    for count in (0, 2):
        branch_env = {**vars(candidate), "row": original_name, "errors": [], "prefix": "independent-selected-branch-only",
            "final_name_analyses": env["Counter"](), "final_name_strategy": {}, "final_name_pinyin": {}}
        exec(state["name_code"], branch_env)
        branch_env["final_name_analyses"][original_name["item_id"]] = count
        branch_env.update(row=original_rendering, item=state["record"]["exact_current_projection"]["item"])
        exec(state["render_code"], branch_env)
        assert any("exactly one approved name analysis" in error for error in branch_env["errors"])
        good("selected-pinyin-approved-NAME-count-" + str(count) + "-still-rejected", branch_env["errors"])
    assert not selected(original_name, original_rendering)
    good("actual-selected-pinyin-branch-restores-and-remains-independent-of-owner-metadata")

    assert sha(state["producer_path"].read_bytes()) == "8DA42A88F4322A7DA3056CBD71760CFCA3A691D315786242D4997CA585752113"
    assert [row["receipt_id"] for row in (state["actual_p"], state["actual_c"], state["actual_a"])] == replay["results"]["actual_PCA"]
    after = {relative: sha((ROOT / relative).read_bytes()) for relative in replay["results"]["protected_before"]}
    assert after == replay["results"]["protected_before"]
    save("independent-results.json", {"task_id": "/root/m3_final_delivery_verification_sol", "author_locks_verified": counts,
        "author_checks_passed": 19, "independent_checks_passed": len(checks), "checks": checks,
        "actual_PCA": replay["results"]["actual_PCA"], "small_source_scope": replay["results"]["small_source_scope"],
        "protected_after": after, "full_QA_guard_source_M1_assemble_capture_runs": 0, "formal_files_written": False,
        "boundary": "Eight exact owners only in small five-table fixture; selected NAME/REND production AST branches, not complete nomenclature QA or permission."})
    reads.add(Path(__file__))
    save("input-locks.json", {"schema_version": 1, "task_id": "/root/m3_final_delivery_verification_sol", "files": [
        {"path": path.relative_to(ROOT).as_posix(), "sha256": sha(path.read_bytes()), "bytes": path.stat().st_size} for path in sorted(reads)]})
    print(json.dumps({"author": 19, "independent": len(checks), "inputs": len(reads), "protected_unchanged": True}))


if __name__ == "__main__":
    main()
