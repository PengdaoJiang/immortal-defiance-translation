"""Private in-memory successor, anchored to the sole installed repair base."""
from pathlib import Path
import ast
import difflib
import hashlib
import sys
import textwrap
import types
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = next(path for path in HERE.parents if (path / "project.json").is_file())
BASE = "1DBB3AF97F1B3CDD82C16F75181DEE764B9A94605B0E78B9212A79898BCDEFE8"

def candidate_source():
    raw = (ROOT / "scripts/novel_pipeline.py").read_bytes()
    assert hashlib.sha256(raw).hexdigest().upper() == BASE
    before = raw.decode("utf-8-sig").replace("\r\n", "\n")
    candidate = before
    def replace_function(name, transform):
        nonlocal candidate
        node = next(node for node in ast.parse(candidate).body if getattr(node, "name", "") == name)
        old = ast.get_source_segment(candidate, node)
        new = transform(old)
        assert old != new, name
        candidate = candidate.replace(old, new)
    marker = "def _m3_inherited_m2_input_sha256("
    assert candidate.count(marker) == 1
    candidate = candidate.replace(marker, (HERE / "manifest_reader.py").read_text(encoding="utf-8").rstrip() + "\n\n\n" + marker)
    replace_function("_m3_inherited_m2_input_sha256", lambda _: (HERE / "inherited_input.py").read_text(encoding="utf-8").rstrip())
    def source_proof(old):
        old = old.replace("    snapshot: dict[str, Any], receipts: dict[str, Any],\n",
            "    snapshot: dict[str, Any], receipts: dict[str, Any],\n"
            "    *, _m2_acceptance_reuse: tuple[M3M2AcceptanceReuseProof, object] | None = None,\n")
        needle = '''        *_, current_corpus, current_critical = _current_corpus_for_assembly()
        _m2_source_old_read_bindings(current_corpus, current_critical, snapshot, receipts,
            candidate_root=candidate_root, originals=originals)'''
        assert old.count(needle) == 1
        new = '''        if _m2_acceptance_reuse is None:
            *_, current_corpus, current_critical = _current_corpus_for_assembly()
            _m2_source_old_read_bindings(current_corpus, current_critical, snapshot, receipts,
                candidate_root=candidate_root, originals=originals)
        else:
            proof, scope = _m2_acceptance_reuse
            try:
                require_current_m3_m2_reuse(proof, scope=scope,
                    snapshot_path=M2_NOMENCLATURE_SNAPSHOT_PATH,
                    current_critical_sha256=snapshot["source_critical_sha256"],
                    code_paths=(Path(__file__), Path(_pipeline_governance.__file__),
                        Path(_m2_recall_projection.__file__), Path(__file__).with_name("m2_recovery_successor.py")))
            except M3M2AcceptanceReuseError as exc:
                raise PipelineError("M3 source inheritance cannot reuse the current guard: " + str(exc)) from exc
            inputs = load_json(_m2_locked_reference(producer["input_manifest"]))
            paths = _m1_source_input_references(inputs.get("accepted_successor"), snapshot["source_critical_sha256"])
            witness = load_json(paths[0]) if paths is not None else {}
            if (witness.get("before_critical_sha256") != old.get("source_critical_sha256")
                    or witness.get("after_critical_sha256") != snapshot.get("source_critical_sha256")):
                raise PipelineError("M3 source inheritance does not bind the same guard-validated source/M1 delta")'''
        return old.replace(needle, new)
    replace_function("_m2_accepted_successor_evidence", source_proof)
    def package(old):
        begin = old.index("    unsigned_path =")
        end = old.index('    inherited = producer["final_binding_and_inheritance"]', begin)
        unsigned = old[begin:end].rstrip()
        statement = '''    else:
        # This layout is itself signed by the actual accepted current P/C/A,
        # not an unsigned mechanical draft or a non-empty-text authorization.
        reference = confirmation.get("statement")
        statement_path = _m2_locked_reference({key: reference.get(key) for key in ("path", "sha256")}
            if isinstance(reference, dict) else reference)
        if not statement_path.read_text(encoding="utf-8").strip():
            raise PipelineError("current P statement must remain readable")
        actual = load_json(_m2_locked_reference({"path": producer_receipt.get("output_path"),
            "sha256": producer_receipt.get("output_sha256")}))
        if actual != producer:
            raise PipelineError("current confirmed P differs from its actual receipt bytes")
        chain = resolve_accepted_receipt_scope(receipts, stage="M3", scope_id=producer.get("batch_id"),
            subject_sha256=producer.get("subject_sha256"))
        aid = chain.get("adjudication_receipt_id")
        c = receipts.get("by_id", {}).get(aid, {}).get("review_of_receipt_id")
        if (not chain.get("valid") or receipts["by_id"].get(c, {}).get("review_of_receipt_id")
                != producer_receipt.get("receipt_id")):
            raise PipelineError("current statement requires this exact actual accepted M3 P/C/A")
        manifest = _m3_locked_input_manifest(producer, producer_receipt, producer["batch_id"])
        current_m2 = producer.get("final_binding_and_inheritance", {}).get("current_M2_snapshot", {})
        snapshot = load_json(_m2_locked_reference({key: current_m2.get(key) for key in ("path", "sha256")}))
        if (snapshot.get("status") != "captured" or manifest.get("m2_snapshot_sha256") != current_m2.get("sha256")
                or manifest.get("m2_chinese_projection_sha256") != snapshot.get("chinese_projection_sha256")):
            raise PipelineError("current statement M2 binding differs from its canonical input")
'''
        block = '    if "exact_unsigned_input_path" in confirmation or "exact_unsigned_input_sha256" in confirmation:\n'
        block += textwrap.indent(unsigned, "    ") + "\n" + statement
        old = old[:begin] + block + old[end:]
        needle = '    declared = inherited.get("current_literary_change_item_ids")'
        assert old.count(needle) == 1
        replacement = needle + '''
    if declared is None:
        scope = producer.get("current_source_successor_scope")
        declared = scope.get("item_ids") if isinstance(scope, dict) else None
        if (not isinstance(declared, list)
                or any(not isinstance(value, str) for value in declared)
                or any(not isinstance(inherited.get(key), list) or set(inherited[key]) != set(declared)
                    for key in ("M2_subject_changed_item_ids", "M3_subject_changed_item_ids"))):
            raise PipelineError("source successor does not declare its exact changed literary items")'''
        return old.replace(needle, replacement)
    replace_function("_m3_locked_package_predecessor_context", package)
    def caller(old):
        needle = '                    tables=tables, research_source_metadata=research_source_metadata,\n'
        assert old.count(needle) == 1
        return old.replace(needle, needle + '                    _m2_acceptance_reuse=_m2_acceptance_reuse,\n')
    replace_function("validate_m3_n2n4_batch_artifacts", caller)
    compile(candidate, str(ROOT / "scripts/novel_pipeline.py"), "exec")
    return before, candidate

def load_candidate():
    sys.path.insert(0, str(ROOT))
    module = types.ModuleType("private_m3_inheritance_view")
    module.__file__ = str(ROOT / "scripts/novel_pipeline.py")
    module.__package__ = "scripts"
    sys.modules[module.__name__] = module
    exec(compile(candidate_source()[1], module.__file__, "exec"), module.__dict__)
    return module

if __name__ == "__main__":
    before, candidate = candidate_source()
    patch = "".join(difflib.unified_diff(before.splitlines(True), candidate.splitlines(True),
        fromfile="a/scripts/novel_pipeline.py", tofile="b/scripts/novel_pipeline.py"))
    (HERE / "candidate.patch").write_text(patch, encoding="utf-8", newline="\n")
    print("candidate LF", hashlib.sha256(candidate.encode()).hexdigest().upper())
    print("patch", hashlib.sha256(patch.encode()).hexdigest().upper())
