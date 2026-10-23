"""One exact private source-locator delta; do not copy or write formal source."""
from pathlib import Path
import ast
import difflib
import hashlib
import sys
import types

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = next(parent for parent in HERE.parents if (parent / "project.json").is_file())
BASE = "CC39B78F6223A66421A1008DBFFD1208FC2834897F1F151B0B6746B2DD5F854C"

def candidate_source():
    raw = (ROOT / "scripts/novel_pipeline.py").read_bytes()
    assert hashlib.sha256(raw).hexdigest().upper() == BASE, "formal code changed"
    before = raw.decode("utf-8-sig").replace("\r\n", "\n")
    assert hashlib.sha256(before.encode()).hexdigest().upper() == "5A26EC2E61986C60452BB27ACF7388790322DA8483692FD801E5393853C6E70B"
    marker = "def _is_timezone_aware_iso8601(value: Any) -> bool:\n"
    assert before.count(marker) == 1
    candidate = before.replace(marker, (HERE / "standard_source_inputs.py").read_text(encoding="utf-8").rstrip() + "\n\n\n" + marker)
    old = "    input_reconstructor = (_m1_source_successor_reconstructor(corpus, receipts, source_inputs)\n                           if source_inputs is not None else None)"
    assert candidate.count(old) == 2
    candidate = candidate.replace(old, "    input_reconstructor = _m1_alignment_reconstructor(corpus, receipts, source_inputs)")
    compile(candidate, "private-standard-source-inputs", "exec")
    return before, candidate

def load_candidate():
    sys.path.insert(0, str(ROOT / "scripts"))
    module = types.ModuleType("private_standard_source_inputs")
    module.__file__ = str(ROOT / "scripts/novel_pipeline.py")
    sys.modules[module.__name__] = module
    exec(compile(candidate_source()[1], module.__file__, "exec"), module.__dict__)
    return module

if __name__ == "__main__":
    before, candidate = candidate_source()
    patch = "".join(difflib.unified_diff(before.splitlines(True), candidate.splitlines(True),
        fromfile="a/scripts/novel_pipeline.py", tofile="b/scripts/novel_pipeline.py"))
    (HERE / "candidate.patch").write_text(patch, encoding="utf-8", newline="\n")
    print("patch", hashlib.sha256(patch.encode()).hexdigest().upper())
    print("candidate LF", hashlib.sha256(candidate.encode()).hexdigest().upper())
