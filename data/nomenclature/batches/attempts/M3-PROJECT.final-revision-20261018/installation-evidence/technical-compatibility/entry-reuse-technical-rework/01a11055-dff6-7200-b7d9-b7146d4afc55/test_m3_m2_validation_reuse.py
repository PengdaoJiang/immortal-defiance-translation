"""Bounded tests for the proposed reuse helper and in-memory pipeline diff.

No test runs or replaces the real M2 acceptance guard. The guard call site is
checked structurally; file-read and proof fixtures below are synthetic.
"""

from __future__ import annotations

import ast
import copy
import hashlib
import importlib.util
import json
import os
import re
import sys
import tempfile
import types
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PIPELINE_PATH = ROOT / "scripts" / "novel_pipeline.py"
PATCH_PATH = HERE / "m3-entry-reuse.patch"
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))

import m3_m2_validation_reuse as reuse  # noqa: E402


def _strict_patch(source: str, patch_text: str) -> tuple[str, int]:
    old = source.splitlines(keepends=True)
    diff = patch_text.splitlines(keepends=True)
    out: list[str] = []
    cursor = 0
    index = 0
    hunks = 0
    while index < len(diff):
        match = re.match(r"@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@", diff[index])
        if not match:
            if index >= 2:
                raise AssertionError(f"unexpected patch line {index + 1}: {diff[index]!r}")
            index += 1
            continue
        start = int(match[1]) - 1
        if start < cursor:
            raise AssertionError("patch hunks overlap or move backwards")
        out.extend(old[cursor:start])
        cursor = start
        index += 1
        old_count = new_count = 0
        while index < len(diff) and not diff[index].startswith("@@ "):
            entry = diff[index]
            if entry.startswith(("--- a/", "+++ b/")):
                raise AssertionError("unexpected file boundary inside patch")
            if entry.startswith((" ", "-")):
                if cursor >= len(old) or old[cursor] != entry[1:]:
                    actual = old[cursor] if cursor < len(old) else "<EOF>"
                    raise AssertionError(f"patch context mismatch: {actual!r} != {entry[1:]!r}")
                cursor += 1
                old_count += 1
            if entry.startswith((" ", "+")):
                out.append(entry[1:])
                new_count += 1
            if not entry.startswith((" ", "+", "-", "\\")):
                raise AssertionError(f"invalid patch line: {entry!r}")
            index += 1
        if old_count != int(match[2] or 1) or new_count != int(match[4] or 1):
            raise AssertionError(f"hunk counts differ: {old_count}/{new_count}")
        hunks += 1
    out.extend(old[cursor:])
    return "".join(out), hunks


def _top_level_function(source: str, name: str) -> ast.FunctionDef:
    tree = ast.parse(source)
    return next(
        node for node in tree.body
        if isinstance(node, ast.FunctionDef) and node.name == name
    )


PIPELINE_SOURCE = PIPELINE_PATH.read_text(encoding="utf-8")
PATCHED_SOURCE, HUNK_COUNT = _strict_patch(
    PIPELINE_SOURCE, PATCH_PATH.read_text(encoding="utf-8")
)
compile(PATCHED_SOURCE, str(PIPELINE_PATH), "exec")

# Import the whole candidate module in memory. Its __file__ remains the root
# path, so code-lock tests do not attest an installed candidate file.
sys.modules["scripts.m3_m2_validation_reuse"] = reuse
candidate = types.ModuleType("m3_entry_reuse_candidate_pipeline")
candidate.__file__ = str(PIPELINE_PATH)
sys.modules[candidate.__name__] = candidate
exec(compile(PATCHED_SOURCE, str(PIPELINE_PATH), "exec"), candidate.__dict__)


def _candidate_code_paths() -> tuple[Path, ...]:
    return (
        Path(candidate.__file__),
        Path(candidate._pipeline_governance.__file__),
        Path(candidate._m2_recall_projection.__file__),
        Path(candidate.__file__).with_name("m2_recovery_successor.py"),
    )


def _make_fixture(directory: Path):
    snapshot_path = directory / "snapshot.json"
    dependency_path = directory / "receipt-artifact.json"
    critical = "C" * 64
    projection = "A" * 64
    snapshot_path.write_text(
        json.dumps(
            {
                "schema_version": 2,
                "status": "captured",
                "source_critical_sha256": critical,
                "chinese_projection_sha256": projection,
            }
        ),
        encoding="utf-8",
    )
    dependency_path.write_text("synthetic accepted receipt artifact\n", encoding="utf-8")
    read_set = reuse.M3M2GuardReadSet()
    with read_set:
        snapshot_path.read_bytes()
        with dependency_path.open("rb"):
            pass
        (directory / "optional-not-present.json").exists()
    dependencies = read_set.freeze()
    binding = reuse.m3_m2_snapshot_binding(snapshot_path)
    code_paths = _candidate_code_paths()
    proof = reuse.M3M2AcceptanceReuseProof(
        snapshot_path=binding[0],
        snapshot_sha256=binding[1],
        chinese_projection_sha256=binding[2],
        source_critical_sha256=binding[3],
        current_critical_sha256=critical,
        dependency_signatures=dependencies,
        code_sha256s=reuse.m3_m2_reuse_code_sha256s(code_paths),
        scope=object(),
        _seal=reuse._M3_M2_REUSE_PROOF_SEAL,
    )
    return snapshot_path, dependency_path, critical, proof, code_paths


def _manifest(
    *,
    snapshot_path: Path,
    critical: str,
    proof: object,
    scope: object,
    item_owners: dict[str, dict[str, str]],
    tables: dict[str, list[dict[str, str]]],
) -> str:
    return candidate.m3_n2n4_batch_input_manifest_sha256(
        "M3-N2N4-TEST",
        ["NOM-000005"],
        item_owners=item_owners,
        tables=tables,
        m2_snapshot_path=snapshot_path,
        _m2_acceptance_reuse=(proof, scope),
        _current_critical_sha256=critical,
    )


class GuardReadSetTests(unittest.TestCase):
    def test_observes_open_and_existence_checks_and_restores_path_methods(self):
        with tempfile.TemporaryDirectory(dir=HERE) as tmp:
            root = Path(tmp)
            existing = root / "evidence.json"
            missing = root / "optional.json"
            existing.write_text("evidence\n", encoding="utf-8")
            original_methods = (Path.open, Path.exists, Path.is_file, Path.glob)
            read_set = reuse.M3M2GuardReadSet()
            with read_set:
                existing.read_text(encoding="utf-8")
                self.assertTrue(existing.is_file())
                self.assertFalse(missing.exists())
            frozen = read_set.freeze()
            self.assertEqual(
                (Path.open, Path.exists, Path.is_file, Path.glob),
                original_methods,
            )
            self.assertEqual(
                {path for path, _ in frozen.dependencies},
                {os.path.normcase(os.path.abspath(existing)), os.path.normcase(os.path.abspath(missing))},
            )
            reuse.assert_m3_m2_guard_dependencies_unchanged(frozen)
            missing.write_text("new dependency\n", encoding="utf-8")
            with self.assertRaisesRegex(reuse.M3M2AcceptanceReuseError, "drifted"):
                reuse.assert_m3_m2_guard_dependencies_unchanged(frozen)

    def test_a_read_dependency_change_rejects_the_candidate_manifest(self):
        with tempfile.TemporaryDirectory(dir=HERE) as tmp:
            snapshot_path, dependency, critical, proof, _ = _make_fixture(Path(tmp))
            errors: list[str] = []
            tables = {
                name: candidate._load_nomenclature_table(name, errors)
                for name in candidate.NOMENCLATURE_TABLE_SCHEMAS
            }
            self.assertEqual(errors, [])
            owners = {row["item_id"]: row for row in tables["items"]}
            digest = _manifest(
                snapshot_path=snapshot_path,
                critical=critical,
                proof=proof,
                scope=proof.scope,
                item_owners=owners,
                tables=tables,
            )
            self.assertRegex(digest, r"[0-9A-F]{64}")
            dependency.write_text("changed accepted receipt artifact\n", encoding="utf-8")
            with self.assertRaisesRegex(candidate.PipelineError, "file read by the current M2 guard has drifted"):
                _manifest(
                    snapshot_path=snapshot_path,
                    critical=critical,
                    proof=proof,
                    scope=proof.scope,
                    item_owners=owners,
                    tables=tables,
                )

    def test_change_between_guard_capture_and_freeze_prevents_a_read_set(self):
        with tempfile.TemporaryDirectory(dir=HERE) as tmp:
            path = Path(tmp) / "guard-input.json"
            path.write_text("before\n", encoding="utf-8")
            read_set = reuse.M3M2GuardReadSet()
            with read_set:
                path.read_text(encoding="utf-8")
                path.write_text("changed after guard read\n", encoding="utf-8")
            with self.assertRaisesRegex(reuse.M3M2AcceptanceReuseError, "drifted"):
                read_set.freeze()

    def test_glob_membership_changes_are_bound_through_the_scanned_directory(self):
        with tempfile.TemporaryDirectory(dir=HERE) as tmp:
            directory = Path(tmp) / "projection"
            directory.mkdir()
            (directory / "one.jsonl").write_text("one\n", encoding="utf-8")
            read_set = reuse.M3M2GuardReadSet()
            with read_set:
                self.assertEqual([item.name for item in directory.glob("*.jsonl")], ["one.jsonl"])
            frozen = read_set.freeze()
            (directory / "two.jsonl").write_text("two\n", encoding="utf-8")
            with self.assertRaisesRegex(reuse.M3M2AcceptanceReuseError, "drifted"):
                reuse.assert_m3_m2_guard_dependencies_unchanged(frozen)


class ProofAndIntegrationTests(unittest.TestCase):
    def test_no_callback_factory_and_fixed_guard_precedes_proof_mint(self):
        self.assertFalse(hasattr(candidate, "capture_m3_m2_acceptance_reuse"))
        self.assertNotIn("Callable", (HERE / "m3_m2_validation_reuse.py").read_text(encoding="utf-8"))
        function = _top_level_function(PATCHED_SOURCE, "validate_nomenclature")
        guard_call_index = None
        proof_call_index = None
        for index, node in enumerate(ast.walk(function)):
            if isinstance(node, ast.With) and any(
                isinstance(child, ast.Call)
                and isinstance(child.func, ast.Name)
                and child.func.id == "require_m2_external_acceptance_for_m3"
                for statement in node.body
                for child in ast.walk(statement)
            ):
                guard_call_index = node.lineno
            if any(
                isinstance(child, ast.Call)
                and isinstance(child.func, ast.Name)
                and child.func.id == "M3M2AcceptanceReuseProof"
                for child in ast.walk(node)
            ):
                proof_call_index = node.lineno
        self.assertIsNotNone(guard_call_index)
        self.assertIsNotNone(proof_call_index)
        self.assertLess(guard_call_index, proof_call_index)
        manifest = _top_level_function(PATCHED_SOURCE, "m3_n2n4_batch_input_manifest_sha256")
        manifest_source = ast.get_source_segment(PATCHED_SOURCE, manifest) or ""
        self.assertIn("if _m2_acceptance_reuse is not None:", manifest_source)
        self.assertIn("elif snapshot.get(\"schema_version\") == 2:", manifest_source)
        self.assertIn("require_m2_external_acceptance_for_m3(m2_snapshot_path)", manifest_source)

    def test_proof_rejects_dictionary_scope_and_current_critical_mismatch(self):
        with tempfile.TemporaryDirectory(dir=HERE) as tmp:
            snapshot_path, _, critical, proof, _ = _make_fixture(Path(tmp))
            with self.assertRaisesRegex(reuse.M3M2AcceptanceReuseError, "pipeline's current-guard proof"):
                reuse.require_current_m3_m2_reuse(
                    {"valid": True},  # type: ignore[arg-type]
                    scope=proof.scope,
                    snapshot_path=snapshot_path,
                    current_critical_sha256=critical,
                    code_paths=_candidate_code_paths(),
                )
            with self.assertRaisesRegex(reuse.M3M2AcceptanceReuseError, "another validation call"):
                reuse.require_current_m3_m2_reuse(
                    proof,
                    scope=object(),
                    snapshot_path=snapshot_path,
                    current_critical_sha256=critical,
                    code_paths=_candidate_code_paths(),
                )
            with self.assertRaisesRegex(reuse.M3M2AcceptanceReuseError, "critical-text version"):
                reuse.require_current_m3_m2_reuse(
                    proof,
                    scope=proof.scope,
                    snapshot_path=snapshot_path,
                    current_critical_sha256="D" * 64,
                    code_paths=_candidate_code_paths(),
                )

    def test_code_dependency_drift_rejects_a_synthetic_proof(self):
        with tempfile.TemporaryDirectory(dir=HERE) as tmp:
            root = Path(tmp)
            snapshot_path = root / "snapshot.json"
            code_path = root / "guard-code.py"
            critical = "C" * 64
            snapshot_path.write_text(
                json.dumps(
                    {
                        "schema_version": 2,
                        "status": "captured",
                        "source_critical_sha256": critical,
                        "chinese_projection_sha256": "A" * 64,
                    }
                ),
                encoding="utf-8",
            )
            code_path.write_text("code-v1\n", encoding="utf-8")
            binding = reuse.m3_m2_snapshot_binding(snapshot_path)
            code_paths = (code_path, *_candidate_code_paths())
            proof = reuse.M3M2AcceptanceReuseProof(
                snapshot_path=binding[0],
                snapshot_sha256=binding[1],
                chinese_projection_sha256=binding[2],
                source_critical_sha256=binding[3],
                current_critical_sha256=critical,
                dependency_signatures=(),
                code_sha256s=reuse.m3_m2_reuse_code_sha256s(code_paths),
                scope=object(),
                _seal=reuse._M3_M2_REUSE_PROOF_SEAL,
            )
            code_path.write_text("code-v2\n", encoding="utf-8")
            with self.assertRaisesRegex(reuse.M3M2AcceptanceReuseError, "validation code has drifted"):
                reuse.require_current_m3_m2_reuse(
                    proof,
                    scope=proof.scope,
                    snapshot_path=snapshot_path,
                    current_critical_sha256=critical,
                    code_paths=code_paths,
                )
    def test_supplied_proof_fails_closed_on_snapshot_schema_state_and_path(self):
        with tempfile.TemporaryDirectory(dir=HERE) as tmp:
            root = Path(tmp)
            snapshot_path, _, critical, proof, _ = _make_fixture(root)
            errors: list[str] = []
            tables = {
                name: candidate._load_nomenclature_table(name, errors)
                for name in candidate.NOMENCLATURE_TABLE_SCHEMAS
            }
            owners = {row["item_id"]: row for row in tables["items"]}
            original = json.loads(snapshot_path.read_text(encoding="utf-8"))
            for change, message in (
                ({"schema_version": 1}, "captured schema-v2"),
                ({"status": "stale"}, "captured schema-v2"),
            ):
                snapshot_path.write_text(json.dumps({**original, **change}), encoding="utf-8")
                with self.assertRaisesRegex(candidate.PipelineError, message):
                    _manifest(
                        snapshot_path=snapshot_path,
                        critical=critical,
                        proof=proof,
                        scope=proof.scope,
                        item_owners=owners,
                        tables=tables,
                    )
            alternate_path = root / "alternate-snapshot.json"
            alternate_path.write_text(json.dumps(original), encoding="utf-8")
            with self.assertRaisesRegex(candidate.PipelineError, "snapshot path, schema, state, or content"):
                _manifest(
                    snapshot_path=alternate_path,
                    critical=critical,
                    proof=proof,
                    scope=proof.scope,
                    item_owners=owners,
                    tables=tables,
                )

    def test_normal_m3_candidate_changes_are_not_compared_to_formal_m2_tables(self):
        with tempfile.TemporaryDirectory(dir=HERE) as tmp:
            snapshot_path, _, critical, proof, _ = _make_fixture(Path(tmp))
            errors: list[str] = []
            tables = {
                name: candidate._load_nomenclature_table(name, errors)
                for name in candidate.NOMENCLATURE_TABLE_SCHEMAS
            }
            self.assertEqual(errors, [])
            owners = {row["item_id"]: row for row in tables["items"]}
            candidate_owners = copy.deepcopy(owners)
            candidate_tables = copy.deepcopy(tables)
            candidate_owners["NOM-000005"]["canonical_owner_id"] = "ENT-0801"
            candidate_owners["NOM-000005"]["research_status"] = "approved"
            analysis = next(row for row in candidate_tables["name-analysis"] if row["item_id"] == "NOM-000005")
            analysis.update(pinyin_form="Synthetic M3 proposal", recommended_strategy="pinyin", status="approved")
            candidate_tables["english-precedents"].append(
                    {**candidate_tables["english-precedents"][0], "precedent_id": "ENPR-999999", "source_id": "SRC-SYNTHETIC"}
            )
            digest = _manifest(
                snapshot_path=snapshot_path,
                critical=critical,
                proof=proof,
                scope=proof.scope,
                item_owners=candidate_owners,
                tables=candidate_tables,
            )
            self.assertRegex(digest, r"[0-9A-F]{64}")

    def test_manifest_subject_protocol_and_formal_assembly_are_unchanged(self):
        before = _top_level_function(PIPELINE_SOURCE, "m3_n2n4_batch_input_manifest_sha256")
        after = _top_level_function(PATCHED_SOURCE, "m3_n2n4_batch_input_manifest_sha256")
        before_return = next(node for node in before.body if isinstance(node, ast.Return))
        after_return = next(node for node in after.body if isinstance(node, ast.Return))
        self.assertEqual(ast.dump(before_return.value), ast.dump(after_return.value))
        original_functions = {
            node.name: node for node in ast.parse(PIPELINE_SOURCE).body
            if isinstance(node, ast.FunctionDef)
        }
        patched_functions = {
            node.name: node for node in ast.parse(PATCHED_SOURCE).body
            if isinstance(node, ast.FunctionDef)
        }
        self.assertEqual(
            ast.dump(original_functions["assemble_m3_naming_system"]),
            ast.dump(patched_functions["assemble_m3_naming_system"]),
        )
        self.assertIn("validate_m3_n2n4_batch_artifacts(", PATCHED_SOURCE)


if __name__ == "__main__":
    unittest.main(verbosity=2)
