"""Extract only the actual public wrapper; never import/execute the pipeline."""
from __future__ import annotations

import ast
import difflib
import importlib.util
from pathlib import Path
import sys
from typing import Any, Callable
import unittest
from unittest import mock

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))

spec = importlib.util.spec_from_file_location("receipt_reader_fixture", HERE / "test_full_receipt_reader_candidate.py")
fixture = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fixture)

PATH = ROOT / "scripts/novel_pipeline.py"
SOURCE = PATH.read_text(encoding="utf-8")
node = next(node for node in ast.parse(SOURCE).body
            if isinstance(node, ast.FunctionDef) and node.name == "validate_task_receipts")
OLD = ast.get_source_segment(SOURCE, node) + "\n"
NEW = OLD.replace(
    "    receipt_path: Path | None = None,\n",
    "    receipt_path: Path | None = None,\n    *,\n"
    "    byte_reader: Callable[[str], bytes] | None = None,\n", 1,
).replace("        workspace_root=ROOT,\n", "        workspace_root=ROOT,\n"
          '        **({"byte_reader": byte_reader} if byte_reader is not None else {}),\n', 1)
assert SOURCE.count(OLD) == 1 and NEW != OLD
REVISED = SOURCE.replace(OLD, NEW, 1)
PATCH = "".join(difflib.unified_diff(SOURCE.splitlines(keepends=True), REVISED.splitlines(keepends=True),
                fromfile="a/scripts/novel_pipeline.py", tofile="b/scripts/novel_pipeline.py"))


def wrapper(root, registry, validator):
    environment = {"Path": Path, "Any": Any, "Callable": Callable,
                   "ROOT": root, "TASK_RECEIPTS_PATH": registry,
                   "_governance_validate_task_receipts": validator}
    exec(compile(ast.parse(NEW), "isolated public receipt wrapper", "exec"), environment)
    return environment["validate_task_receipts"]


class PublicReceiptReaderTests(unittest.TestCase):
    def setUp(self):
        fixture.selected_fixture.SelectedReceiptTests.setUp(self)

    def test_default_call_shape_is_unchanged(self):
        validator = mock.Mock(return_value={"fixture": "default"})
        entry = wrapper(self.root, self.registry, validator)
        self.assertEqual(entry(), {"fixture": "default"})
        validator.assert_called_once_with(self.registry, workspace_root=self.root)

    def test_explicit_reader_is_forwarded_exactly(self):
        reader = lambda name: b"fixture"
        validator = mock.Mock(return_value={"fixture": "explicit"})
        entry = wrapper(self.root, self.registry, validator)
        self.assertEqual(entry(byte_reader=reader), {"fixture": "explicit"})
        validator.assert_called_once_with(self.registry, workspace_root=self.root, byte_reader=reader)

    def test_actual_candidate_governance_reads_missing_old_paths_and_default_still_fails(self):
        entry = wrapper(self.root, self.registry, fixture.candidate.validate_task_receipts)
        baseline = entry()
        self.assertTrue(baseline["valid"])
        view, _ = fixture.FullReceiptReaderTests.frozen(self, remove_originals=True)
        self.assertEqual(entry(byte_reader=view.read_bytes), baseline)
        view.verify()
        self.assertFalse(entry()["valid"])

    def test_saved_patch_is_exact(self):
        self.assertEqual((HERE / "public-receipt-reader.patch").read_text(encoding="utf-8"), PATCH)


if __name__ == "__main__":
    if sys.argv[1:] == ["--print-patch"]:
        print(PATCH, end="")
    else:
        unittest.main()
