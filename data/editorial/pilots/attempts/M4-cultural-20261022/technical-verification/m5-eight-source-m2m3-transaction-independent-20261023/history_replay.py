"""Replay only the frozen ten real-shape rejection arguments, to this folder."""
from pathlib import Path
import ast
import hashlib
import json
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = next(parent for parent in HERE.parents if (parent / "project.json").is_file())
AUTHOR = ROOT / "build/native-construction/m3-install-compatibility-independent-sol-20261018/m5-eight-source-m2m3-transaction-20261023/integration-candidate"
sys.path.insert(0, str(AUTHOR))
source_path = AUTHOR / "m1-history-boundaries.py"
raw = source_path.read_bytes()
locks = json.loads((AUTHOR / "output-locks.json").read_bytes())
expected = next(row for row in locks["files"] if row["path"].endswith("/m1-history-boundaries.py"))
assert hashlib.sha256(raw).hexdigest().upper() == expected["sha256"]
tree = ast.parse(raw.decode("utf-8-sig"))
for node in tree.body:
    if isinstance(node, ast.ImportFrom) and node.module == "prepare_m1_poststate":
        node.names = [alias for alias in node.names if alias.name != "HERE"]
env = dict(__name__="independent_real_history_rejections", __file__=str(source_path), HERE=HERE)
exec(compile(tree, str(source_path), "exec"), env, env)
env["main"]()
result = json.loads((HERE / "m1-history-boundaries.json").read_bytes())
assert len(result["cases"]) == 10 and all(row["rejected"] for row in result["cases"])
assert all(row["repaired_without_source_precheck_is_not_terminal"] for row in result["route_checks"])
