"""Reuse two frozen pure components against the current base; no production callsites."""
from pathlib import Path
import ast
import difflib
import hashlib

HERE = Path(__file__).resolve().parent
ROOT = next(parent for parent in HERE.parents if (parent / "project.json").is_file())
PRIOR = HERE.parent / "m5-four-source-install-readiness-20261022/implementation-candidate"
BASE = "2F1E4756C3CF095283610E34351C9CCAAA9DA281B48956A213B8D82DBBDA2F48"

def candidate_source():
    raw = (ROOT / "scripts/novel_pipeline.py").read_bytes()
    assert hashlib.sha256(raw).hexdigest().upper() == BASE
    before = raw.decode("utf-8").replace("\r\n", "\n")
    assert hashlib.sha256(before.encode()).hexdigest().upper() == "A526A100273B233ED842F8E7727B88C40A6C89C6619328E7F9251FD9DA5DD6DA"
    helpers = (PRIOR / "source_delta_helpers.py").read_text(encoding="utf-8")
    old = '''    if (header != {key: value for key, value in after.items() if key != "patches"}
            or header != {key: value for key, value in reviewed.items() if key != "patches"}):'''
    new = '''    reviewed_header = {key: value for key, value in reviewed.items() if key != "patches"}
    if (header != {key: value for key, value in after.items() if key != "patches"}
            or not {"schema_version", "baseline_sha256", "application_model"} <= reviewed_header.keys()
            or any(key not in header or value != header[key] for key, value in reviewed_header.items())):'''
    assert helpers.count(old) == 1
    helpers = helpers.replace(old, new)
    marker = "def _is_timezone_aware_iso8601(value: Any) -> bool:\n"
    assert before.count(marker) == 1
    after = before.replace(marker, helpers.rstrip() + "\n\n\n" + marker)
    compile(after, "private-source-components", "exec")
    old, new = ast.parse(before), ast.parse(after)
    added = {"_source_anchored_patch_delta", "_m1_reconstruct_unchanged_input_sha256"}
    new.body = [node for node in new.body if not (isinstance(node, ast.FunctionDef) and node.name in added)]
    assert ast.dump(new, include_attributes=False) == ast.dump(old, include_attributes=False)
    return before, after, helpers

if __name__ == "__main__":
    before, after, _ = candidate_source()
    patch = ''.join(difflib.unified_diff(before.splitlines(keepends=True), after.splitlines(keepends=True),
                     fromfile="a/scripts/novel_pipeline.py", tofile="b/scripts/novel_pipeline.py"))
    (HERE / "components.patch").write_text(patch, encoding="utf-8", newline="\n")
    print(hashlib.sha256(after.encode()).hexdigest().upper())
