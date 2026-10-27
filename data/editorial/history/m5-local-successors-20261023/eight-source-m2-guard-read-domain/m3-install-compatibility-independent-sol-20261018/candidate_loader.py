"""One existing read-context branch only; no second pipeline source copy."""
from pathlib import Path
import ast
import difflib
import hashlib
import sys
import types

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = next(path for path in HERE.parents if (path / "project.json").is_file())
BASE_RAW = "14E7964610211AF0D08FC5CBC6E1644B2107C9D8F288DB18939BF19281E3B2AE"

def source():
    raw = (ROOT / "scripts/novel_pipeline.py").read_bytes()
    assert hashlib.sha256(raw).hexdigest().upper() == BASE_RAW
    before = raw.decode("utf-8-sig").replace("\r\n", "\n")
    node = next(node for node in ast.parse(before).body if getattr(node, "name", "") == "_m2_source_predecessor_reads")
    old = ast.get_source_segment(before, node)
    needle = "                return original_open(raw, mode, buffering=buffering, encoding=encoding, errors=errors, newline=newline)"
    assert old.count(needle) == 1
    new = old.replace(needle,
        "                # Re-enter the observer on the exact physical old path,\n"
        "                # then expose the same read-only memory domain as the\n"
        "                # other bound inputs, not a foreign-path descriptor.\n"
        "                raw = raw.read_bytes()")
    candidate = before.replace(old, new)
    assert candidate != before
    compile(candidate, str(ROOT / "scripts/novel_pipeline.py"), "exec")
    return before, candidate

def load_candidate():
    sys.path.insert(0, str(ROOT))
    module = types.ModuleType("private_m2_guard_read_domain")
    module.__file__ = str(ROOT / "scripts/novel_pipeline.py")
    module.__package__ = "scripts"
    sys.modules[module.__name__] = module
    exec(compile(source()[1], module.__file__, "exec"), module.__dict__)
    return module

if __name__ == "__main__":
    before, candidate = source()
    patch = "".join(difflib.unified_diff(before.splitlines(True), candidate.splitlines(True),
        fromfile="a/scripts/novel_pipeline.py", tofile="b/scripts/novel_pipeline.py"))
    (HERE / "candidate.patch").write_text(patch, encoding="utf-8", newline="\n")
    print("candidate LF " + hashlib.sha256(candidate.encode()).hexdigest().upper())
    print("patch " + hashlib.sha256(patch.encode()).hexdigest().upper())
