"""Continue the one private increment; do not apply to formal code."""
from pathlib import Path
import ast
import difflib
import hashlib
import sys
import types
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = next(parent for parent in HERE.parents if (parent / "project.json").is_file())
BASE = "552FD26135F5926ACC8E232500D1233FC7294DEB8C0D396D4C029561620E3A07"

def candidate_source():
    raw = (ROOT / "scripts/novel_pipeline.py").read_bytes()
    assert hashlib.sha256(raw).hexdigest().upper() == BASE
    before = raw.decode("utf-8-sig").replace("\r\n", "\n")
    helpers = (HERE.parent / "source_transaction_helpers.py").read_text(encoding="utf-8")
    assert helpers.count("    return old_corpus, old_critical, source_inputs\n") == 1
    helpers = helpers.replace("    return old_corpus, old_critical, source_inputs\n", "    return old_corpus, old_critical, source_inputs, alignment\n")
    helpers = helpers.replace(
        ") -> tuple[Corpus, str, tuple[Path, Path, Path]]:\n", ") -> tuple[Corpus, str, tuple[Path, Path, Path], dict[str, Any]]:\n")
    helpers += "\n\n" + (HERE / "old_source_reads.py").read_text(encoding="utf-8")
    marker = "def _m2_accepted_successor_evidence(\n"
    assert before.count(marker) == 1
    candidate = before.replace(marker, helpers.rstrip() + "\n\n\n" + marker)
    # Both lifecycle states are real historical output identities, not current
    # acceptance. P1 closes the changed predecessor scopes as stale.
    needle = 'historical[0].get("status") not in {"completed", "superseded"}'
    assert candidate.count(needle) == 1
    candidate = candidate.replace(needle, 'historical[0].get("status") not in {"completed", "superseded", "stale"}')
    # Existing signed source-successor P/C/A may retain `repaired` rather than
    # relabeling the governed record approved. Only this fully checked source
    # path gains that terminal reading; each whole batch still needs its exact
    # accepted chain and matching subject/artifacts below.
    for function_name in ("validate_chinese_alignment", "assemble_m1_alignment_ledger"):
        node = next(node for node in ast.parse(candidate).body if getattr(node, "name", "") == function_name)
        old_function = ast.get_source_segment(candidate, node)
        new_function = old_function.replace("CHINESE_REVIEW_FINAL_STATUSES", "final_statuses")
        needle = "    input_reconstructor = _m1_alignment_reconstructor(corpus, receipts, source_inputs)\n"
        assert new_function.count(needle) == 1
        new_function = new_function.replace(needle, needle + '    final_statuses = CHINESE_REVIEW_FINAL_STATUSES | ({"repaired"} if input_reconstructor is not None else set())\n')
        if function_name == "validate_chinese_alignment":
            new_function = new_function.replace('        if scope_status == "approved":\n',
                '        if scope_status == "approved" or (scope_status == "repaired" and input_reconstructor is not None):\n')
            new_function = new_function.replace('f"{scope_id}: cannot be approved while active unresolved issue {issue_id} is linked"',
                'f"{scope_id}: cannot be {scope_status} while active unresolved issue {issue_id} is linked"')
        candidate = candidate.replace(old_function, new_function)
    tree = ast.parse(candidate)
    nodes = {node.name: node for node in tree.body if isinstance(node, ast.FunctionDef)}
    old = ast.get_source_segment(candidate, nodes["_m2_accepted_successor_evidence"])
    needle = '            or old.get("status") != "captured"\n            or old.get("source_critical_sha256") != snapshot.get("source_critical_sha256")):'
    assert old.count(needle) == 1
    new = old.replace(needle, '            or old.get("status") != "captured"):')
    needle = '        raise PipelineError("M2 successor evidence does not identify its exact captured predecessor")\n'
    new = new.replace(needle, needle + '    if old.get("source_critical_sha256") != snapshot.get("source_critical_sha256"):\n'
        '        *_, current_corpus, current_critical = _current_corpus_for_assembly()\n'
        '        _m2_source_old_read_bindings(current_corpus, current_critical, snapshot, receipts,\n'
        '            candidate_root=candidate_root, originals=originals)\n')
    candidate = candidate.replace(old, new)
    old = ast.get_source_segment(candidate, ast.parse(candidate).body[[getattr(node, "name", "") for node in ast.parse(candidate).body].index("_assemble_m2_external_repair")])
    start = old.index("    if accepted_successor:\n        current = validate_nomenclature(corpus, critical)\n")
    end = old.index('    by_id = {row["receipt_id"]: row for row in proposed}', start)
    predecessor_block = old[start:end]
    assert predecessor_block.rstrip().endswith("_prepare_m2_accepted_successor_registry(official, proposed, originals)")
    new = old[:start] + old[end:]
    new = new.replace("    alignment = validate_chinese_alignment(corpus)\n", "", 1)
    check = '    if not foundation.get("valid") or not alignment.get("valid") or not alignment.get("complete_for_translation") or not all(decisions[key] and locks["verified"].get(key) for key in core_decisions):\n        raise PipelineError("M2 v2 transaction cannot weaken M0 or relabel incomplete M1")\n'
    assert new.count(check) == 1
    new = new.replace(check, "")
    marker = '    with tempfile.TemporaryDirectory(prefix="m2-v2-transaction-", dir=candidate_root) as name:\n'
    assert new.count(marker) == 1
    branch = '    if accepted_successor and json.loads(originals[M2_NOMENCLATURE_SNAPSHOT_PATH]).get("source_critical_sha256") not in {None, critical}:\n'
    branch += '        with _m2_source_predecessor_reads(corpus, critical, doc, receipts,\n'
    branch += '                candidate_root=candidate_root, originals=originals) as source_context:\n'
    branch += '            prior_corpus, prior_critical, source_inputs, alignment = source_context\n'
    branch += '            _m2_validate_accepted_predecessor(prior_corpus, prior_critical, official, proposed, originals)\n'
    branch += '    else:\n        alignment = validate_chinese_alignment(corpus)\n'
    branch += '        if accepted_successor:\n            _m2_validate_accepted_predecessor(corpus, critical, official, proposed, originals)\n'
    branch += check + marker
    new = new.replace(marker, branch)
    candidate = candidate.replace(old, new)
    compile(candidate, "private-source-transaction-integration", "exec")
    return before, candidate

def load_candidate():
    sys.path.insert(0, str(ROOT / "scripts"))
    module = types.ModuleType("private_source_transaction_integration")
    module.__file__ = str(ROOT / "scripts/novel_pipeline.py")
    sys.modules[module.__name__] = module
    exec(compile(candidate_source()[1], module.__file__, "exec"), module.__dict__)
    return module

if __name__ == "__main__":
    before, candidate = candidate_source()
    patch = "".join(difflib.unified_diff(before.splitlines(True), candidate.splitlines(True),
        fromfile="a/scripts/novel_pipeline.py", tofile="b/scripts/novel_pipeline.py"))
    (HERE / "candidate.patch").write_text(patch, encoding="utf-8", newline="\n")
    print("candidate.patch", hashlib.sha256(patch.encode()).hexdigest().upper())
    print("candidate LF", hashlib.sha256(candidate.encode()).hexdigest().upper())
