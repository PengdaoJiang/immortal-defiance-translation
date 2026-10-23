"""Replace one reader function in memory; preserve installed critical fix."""
from pathlib import Path
import ast
import difflib
import hashlib
import sys
import types
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = next(parent for parent in HERE.parents if (parent / "project.json").is_file())
BASE = "1C5E094A72D59170A4C3B5073A452ECFCCEB92B7CC7D57F2C5258FE13788C870"
def candidate_source():
    raw = (ROOT / "scripts/novel_pipeline.py").read_bytes()
    assert hashlib.sha256(raw).hexdigest().upper() == BASE
    before = raw.decode("utf-8-sig").replace("\r\n", "\n")
    function = next(node for node in ast.parse(before).body if getattr(node, "name", "") == "_m2_screening_evidence_reader")
    old = ast.get_source_segment(before, function)
    replacement = (HERE / "replacement.py").read_text(encoding="utf-8").rstrip()
    candidate = before.replace(old, replacement)
    marker = "def _m2_source_old_read_bindings("
    assert candidate.count(marker) == 1
    candidate = candidate.replace(marker, (HERE / "generated_metadata.py").read_text(encoding="utf-8").rstrip() + "\n\n\n" + marker)
    node = next(node for node in ast.parse(candidate).body if getattr(node, "name", "") == "_m2_source_old_read_bindings")
    old = ast.get_source_segment(candidate, node)
    new = old.replace("tuple[dict[Path, bytes], Corpus, str, tuple[Path, Path, Path], dict[str, Any], list[dict[str, str]]]:",
        "tuple[dict[Path, bytes | Path], Corpus, str, tuple[Path, Path, Path], dict[str, Any], list[dict[str, str]]]:")
    needle = '    expected = {TASK_RECEIPTS_PATH, GATE_PATH, CHINESE_REVIEW_STATUS_PATH, ROOT / "build/zh-critical.txt",\n'
    assert new.count(needle) == 1
    new = new.replace(needle, '    metadata = _m2_source_generated_metadata(old_corpus, corpus, source_inputs[2])\n'
        '    for ref in metadata:\n        bindings[ROOT / ref["logical"]] = ROOT / ref["path"]\n' + needle)
    new = new.replace('*(ROOT / logical for logical in M1_ALIGNMENT_INPUT_PATHS)}',
        '*(ROOT / logical for logical in M1_ALIGNMENT_INPUT_PATHS), *(ROOT / ref["logical"] for ref in metadata)}')
    new = new.replace('len(bindings) != 8:', 'len(bindings) != 10:').replace('exactly eight bound inputs', 'exactly ten bound inputs')
    needle = '    return bindings, old_corpus, old_critical, source_inputs, alignment, watched'
    assert new.count(needle) == 1
    new = new.replace(needle, '    watched.extend({"path": ref["path"], "sha256": ref["sha256"]} for ref in metadata)\n'
        '    watched.extend({"path": ref["logical"], "sha256": ref["current_sha256"]} for ref in metadata)\n' + needle)
    new = new.replace('"""Bind eight historical reads to actual pre-source bytes, never new rows."""',
        '"""Bind ten exact old reads, including checked metadata original paths."""')
    candidate = candidate.replace(old, new)
    node = next(node for node in ast.parse(candidate).body if getattr(node, "name", "") == "_m2_source_predecessor_reads")
    old = ast.get_source_segment(candidate, node)
    needle = '            return io.BytesIO(raw) if "b" in mode else io.StringIO(raw.decode(encoding or "utf-8", errors=errors or "strict"), newline=newline)'
    assert old.count(needle) == 1
    new = old.replace(needle, '            if isinstance(raw, Path):\n'
        '                return original_open(raw, mode, buffering=buffering, encoding=encoding, errors=errors, newline=newline)\n' + needle)
    new = new.replace('Route exactly eight locked old reads', 'Route exactly ten locked old reads')
    candidate = candidate.replace(old, new)
    assert candidate != before
    compile(candidate, "private-generated-source-evidence", "exec")
    return before, candidate
def load_candidate():
    sys.path.insert(0, str(ROOT / "scripts"))
    module = types.ModuleType("private_generated_source_evidence")
    module.__file__ = str(ROOT / "scripts/novel_pipeline.py")
    sys.modules[module.__name__] = module
    exec(compile(candidate_source()[1], module.__file__, "exec"), module.__dict__)
    return module
if __name__ == "__main__":
    before, candidate = candidate_source()
    patch = "".join(difflib.unified_diff(before.splitlines(True), candidate.splitlines(True), fromfile="a/scripts/novel_pipeline.py", tofile="b/scripts/novel_pipeline.py"))
    (HERE / "candidate.patch").write_text(patch, encoding="utf-8", newline="\n")
    print("patch", hashlib.sha256(patch.encode()).hexdigest().upper())
    print("candidate LF", hashlib.sha256(candidate.encode()).hexdigest().upper())
