"""Private preflight components only; no complete source transaction claimed."""
from pathlib import Path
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
    assert hashlib.sha256(before.encode()).hexdigest().upper() == "25EF8C4BFCAF98AB9F8ED34D89101D4155FD002EB20223488AD839C930F5A8FE"
    marker = "def _m2_accepted_successor_evidence(\n"
    assert before.count(marker) == 1
    candidate = before.replace(marker, (HERE / "source_transaction_helpers.py").read_text(encoding="utf-8").rstrip() + "\n\n\n" + marker)
    compile(candidate, "private-source-transaction-components", "exec")
    return before, candidate

def load_candidate():
    sys.path.insert(0, str(ROOT / "scripts"))
    module = types.ModuleType("private_source_transaction_components")
    module.__file__ = str(ROOT / "scripts/novel_pipeline.py")
    sys.modules[module.__name__] = module
    exec(compile(candidate_source()[1], module.__file__, "exec"), module.__dict__)
    return module

if __name__ == "__main__":
    before, candidate = candidate_source()
    patch = "".join(difflib.unified_diff(before.splitlines(True), candidate.splitlines(True),
        fromfile="a/scripts/novel_pipeline.py", tofile="b/scripts/novel_pipeline.py"))
    (HERE / "component.patch").write_text(patch, encoding="utf-8", newline="\n")
    print("component.patch", hashlib.sha256(patch.encode()).hexdigest().upper())
    print("candidate LF", hashlib.sha256(candidate.encode()).hexdigest().upper())
