"""In-memory exact private successor; no complete source copy or formal writes."""
from pathlib import Path
import ast
import difflib
import hashlib
import sys
import types
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = next(parent for parent in HERE.parents if (parent / "project.json").is_file())
BASE = "1978CAEEBBA6B5BB7CEB6F2AED667886E181906B0B18F24FEA94CAAC7B1BDEF7"

def candidate_source():
    raw = (ROOT / "scripts/novel_pipeline.py").read_bytes()
    assert hashlib.sha256(raw).hexdigest().upper() == BASE
    before = raw.decode("utf-8-sig").replace("\r\n", "\n")
    marker = "def validate_m2_external_screening("
    assert before.count(marker) == 1
    candidate = before.replace(marker, (HERE / "historical_reader.py").read_text(encoding="utf-8").rstrip() + "\n\n\n" + marker)
    node = next(node for node in ast.parse(candidate).body if getattr(node, "name", "") == "validate_m2_external_screening")
    old = ast.get_source_segment(candidate, node)
    new = old.replace('receipts: dict[str, Any] | None = None) -> dict[str, Any]:',
        'receipts: dict[str, Any] | None = None,\n                                    corpus: Corpus | None = None) -> dict[str, Any]:')
    needle = '        group_keys = {"group_id",'
    assert new.count(needle) == 1
    new = new.replace(needle, '        read_group_evidence, verify_group_evidence = _m2_screening_evidence_reader(\n'
        '            corpus, critical_sha256, manifest, document, receipts, input_count=len(inputs), item_count=len(item_owners))\n' + needle)
    needle = '                evidence_path = _m2_locked_reference(ref)\n'
    assert new.count(needle) == 1
    new = new.replace(needle, '                evidence_path = read_group_evidence(ref)\n')
    needle = '        result.update(\n            valid=not errors,\n'
    assert new.count(needle) == 1
    new = new.replace(needle, '        verify_group_evidence()\n' + needle)
    assert new != old
    candidate = candidate.replace(old, new)
    needle = '            research_sources_path=effective_research_sources_path, receipts=receipts)\n'
    assert candidate.count(needle) == 1
    candidate = candidate.replace(needle, '            research_sources_path=effective_research_sources_path, receipts=receipts, corpus=corpus)\n')
    compile(candidate, "private-historical-critical-evidence", "exec")
    return before, candidate

def load_candidate():
    sys.path.insert(0, str(ROOT / "scripts"))
    module = types.ModuleType("private_historical_critical_evidence")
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
