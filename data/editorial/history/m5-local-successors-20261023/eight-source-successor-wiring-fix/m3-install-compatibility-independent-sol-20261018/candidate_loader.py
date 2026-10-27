"""Minimal private successor to the frozen 4829 candidate; no formal writes."""
from pathlib import Path
import ast
import difflib
import hashlib
import importlib.util
import sys
import types

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = next(parent for parent in HERE.parents if (parent / "project.json").is_file())
AUTHOR = HERE.parent / "m5-eight-source-successor-wiring-20261023"
BASE = "1FE6718045DB56B89AFBC4A75BAE386A8780EC3CC2C035CB2FB68EF20375F94C"
spec = importlib.util.spec_from_file_location("frozen_eight_source_loader_for_fix", AUTHOR / "candidate_loader.py")
old_loader = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = old_loader
spec.loader.exec_module(old_loader)

def candidate_source():
    before, previous = old_loader.candidate_source()
    assert hashlib.sha256(previous.encode()).hexdigest().upper() == "4829CD4CA250BE8671A3B90D36990BE37F759B618A7911CD0F33DA56F85573C4"
    candidate = previous
    edits = [
        ("_M1_SOURCE_RECONSTRUCTOR_CAPABILITY = object()\n\n\n", ""),
        ("    # An internal, invocation-local reconstruction capability, not an input\n"
         "    # boolean or caller-supplied validator callback. The ordinary no-delta path\n"
         "    # never creates or consumes it; current C/A remain independently mandatory.\n"
         "    return reconstruct, _M1_SOURCE_RECONSTRUCTOR_CAPABILITY\n",
         "    return reconstruct\n"),
        ('                if (not isinstance(_input_reconstructor, tuple) or len(_input_reconstructor) != 2\n'
         '                        or _input_reconstructor[1] is not _M1_SOURCE_RECONSTRUCTOR_CAPABILITY\n'
         '                        or not callable(_input_reconstructor[0])):\n'
         '                    raise PipelineError("M1 source inheritance lacks actual verified source/M1 evidence")\n'
         '                input_manifest_sha256 = _input_reconstructor[0](input_manifest, producer,\n'
         '                    (producer_receipt_id, review_receipt_id, adjudication_receipt_id))\n',
         '                input_manifest_sha256 = _m1_use_source_reconstructor(\n'
         '                    _input_reconstructor, input_manifest, producer,\n'
         '                    (producer_receipt_id, review_receipt_id, adjudication_receipt_id))\n'),
    ]
    for old, new in edits:
        assert candidate.count(old) == 1, old
        candidate = candidate.replace(old, new)
    marker = "def _is_timezone_aware_iso8601(value: Any) -> bool:\n"
    assert candidate.count(marker) == 1
    candidate = candidate.replace(marker, (HERE / "bind_issuer.py").read_text(encoding="utf-8").rstrip() + "\n\n\n" + marker)
    compile(candidate, "private-eight-source-binding-fix", "exec")
    return before, candidate

def load_candidate():
    sys.path.insert(0, str(ROOT / "scripts"))
    module = types.ModuleType("private_eight_source_binding_fix")
    module.__file__ = str(ROOT / "scripts/novel_pipeline.py")
    sys.modules[module.__name__] = module
    exec(compile(candidate_source()[1], module.__file__, "exec"), module.__dict__)
    return module

if __name__ == "__main__":
    before, candidate = candidate_source()
    previous = old_loader.candidate_source()[1]
    for name, base in [("candidate.patch", before), ("binding-only.patch", previous)]:
        patch = "".join(difflib.unified_diff(base.splitlines(True), candidate.splitlines(True), fromfile="a/scripts/novel_pipeline.py", tofile="b/scripts/novel_pipeline.py"))
        (HERE / name).write_text(patch, encoding="utf-8", newline="\n")
        print(name, hashlib.sha256(patch.encode()).hexdigest().upper())
    print("candidate LF", hashlib.sha256(candidate.encode()).hexdigest().upper())
