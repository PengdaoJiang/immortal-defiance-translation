"""Explicit frozen TP inputs only; disposable SQLite, no corpus or model calls."""
from contextlib import redirect_stderr, redirect_stdout
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest
from unittest import mock


AREA = Path(__file__).resolve().parents[1] / "scripts/research/translation-preparation"


def load(name):
    spec = importlib.util.spec_from_file_location("tp_test_" + name, AREA / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


source = load("source_read")
with mock.patch.dict(sys.modules, {"source_read": source}):
    native_audit = load("audit_tp3_reading")
    cli_audit = load("audit_cli_tp3_reading")


class HistoricalTPInputsTests(unittest.TestCase):
    def setUp(self):
        area = tempfile.TemporaryDirectory(prefix="tp-historical-inputs-")
        self.addCleanup(area.cleanup)
        self.root = Path(area.name).resolve()
        for module in (source, native_audit, cli_audit):
            patcher = mock.patch.object(module, "ROOT", self.root)
            patcher.start()
            self.addCleanup(patcher.stop)
        patcher = mock.patch.object(cli_audit, "BUILD", self.root / "build/translation-preparation")
        patcher.start()
        self.addCleanup(patcher.stop)
        self.snapshot = self.root / "data/source/history/frozen.txt"
        self.snapshot.parent.mkdir(parents=True)
        self.text = "原实验的准确中文。"
        self.snapshot.write_bytes((self.text + "\r\n").encode())
        self.registry = self.root / "data/source/history/registry.sqlite3"
        with sqlite3.connect(self.registry) as database:
            database.execute("CREATE TABLE units(unit_id TEXT, ordinal INTEGER)")
            database.execute("CREATE TABLE paragraphs(paragraph_id TEXT, unit_id TEXT, text TEXT, "
                             "text_sha256 TEXT, snapshot_line INTEGER, char_start INTEGER)")
            database.execute("INSERT INTO units VALUES ('SU-000001', 1)")
            database.execute("INSERT INTO paragraphs VALUES (?, ?, ?, ?, 1, 0)",
                ("SU-000001-P0001", "SU-000001", self.text,
                 hashlib.sha256(self.text.encode()).hexdigest().upper()))
        database.close()
        self.batch = {"batch_id": "B001", "start": 1, "end": 1}
        self.scope = {"source_sha256": source.sha(self.snapshot), "registry_sha256": source.sha(self.registry),
                      "batches": [self.batch]}
        scope_path = self.root / "data/research/translation-preparation/tp3-source-scope-v3.json"
        self.write(scope_path, self.scope)
        self.inputs = ["--registry", str(self.registry), "--snapshot", str(self.snapshot)]
        self.build = self.root / "build/translation-preparation"
        self.build.mkdir(parents=True)
        (self.root / "build/zh-critical.txt").write_text("Different current source must never substitute.", encoding="utf-8")

    def write(self, path, value):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(value, ensure_ascii=False), encoding="utf-8")

    def invoke(self, module, arguments, exit_code=None):
        output = io.StringIO()
        with mock.patch.object(sys, "argv", [module.__file__, *arguments]), \
                redirect_stdout(output), redirect_stderr(io.StringIO()):
            if exit_code is None:
                module.main()
            else:
                with self.assertRaises(SystemExit) as raised:
                    module.main()
                self.assertEqual(raised.exception.code, exit_code)
        return output.getvalue()

    def test_all_three_entrypoints_require_explicit_historical_inputs(self):
        before = set(self.root.rglob("*"))
        for module in (source, native_audit, cli_audit):
            self.invoke(module, [], 2)
        self.assertEqual(before, set(self.root.rglob("*")))
        self.assertFalse(hasattr(source, "DB"))
        self.assertFalse(hasattr(source, "SNAPSHOT"))

    def test_window_reads_only_exact_supplied_snapshot_and_read_only_registry(self):
        output = self.invoke(source, [*self.inputs, "--window", "1", "1"])
        self.assertIn("SU-000001-P0001 " + self.text, output)
        with source.connect(self.registry) as database:
            with self.assertRaises(sqlite3.OperationalError):
                database.execute("DELETE FROM paragraphs")
        database.close()

    def test_missing_or_drifted_inputs_never_use_current_source_or_create_database(self):
        missing = self.registry.with_name("missing.sqlite3")
        with self.assertRaisesRegex(ValueError, "unavailable"):
            source.validate_source_inputs(missing, self.snapshot, self.scope)
        with self.assertRaises(sqlite3.OperationalError):
            source.connect(missing)
        self.assertFalse(missing.exists())
        for name in ("source_sha256", "registry_sha256"):
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, name):
                source.validate_source_inputs(self.registry, self.snapshot, {**self.scope, name: "A" * 64})
        self.snapshot.write_text("Changed input", encoding="utf-8")
        self.invoke(source, [*self.inputs, "--window", "1", "1"], 2)

    def test_prepare_uses_frozen_snapshot_not_live_build_text(self):
        self.write(self.root / "data/research/translation-preparation/sample-design-v1.json", {
            "source_sha256": self.scope["source_sha256"], "owner_task_id": "fixture", "date": "2026-10-02",
            "development": {"D1": [1, 1]}, "validation": {"V1": [1, 1]}})
        self.invoke(source, [*self.inputs, "--prepare"])
        output = self.build / "samples-v1"
        self.assertIn(self.text, (output / "D1.txt").read_text(encoding="utf-8"))
        self.assertEqual(json.loads((output / "manifest.json").read_bytes())["source_sha256"], self.scope["source_sha256"])

    def test_native_audit_uses_explicit_inputs_without_private_or_dynamic_execution(self):
        self.write(self.build / "tp3-v3/b001-production.json", {})
        report = self.root / "docs/research/translation-preparation/tp3-b001-production.md"
        report.parent.mkdir(parents=True)
        report.write_text("Fixture only", encoding="utf-8")
        # Explicit input options do not match the old literal command form;
        # only whole paragraphs actually displayed may establish exposure.
        command = "python source_read.py --registry exact.sqlite3 --snapshot exact.txt --window 1 1"
        events = [
            {"timestamp": "2026-10-02T00:00:00Z", "type": "response_item", "payload": {
                "type": "custom_tool_call", "name": "exec", "call_id": "read1",
                "input": "await tools.exec_command(" + json.dumps({"cmd": command}) + ")"}},
            {"timestamp": "2026-10-02T00:00:01Z", "type": "response_item", "payload": {
                "type": "custom_tool_call_output", "call_id": "read1",
                "output": "SU-000001-P0001 " + self.text}}]
        session = self.root / "fixture-session.jsonl"
        session.write_text("\n".join(json.dumps(event) for event in events), encoding="utf-8")
        out = self.build / "native-audit.json"
        self.invoke(native_audit, [*self.inputs, "--batch", "B001", "--session", str(session),
            "--before", "2026-10-03T00:00:00Z", "--out", str(out)])
        self.assertEqual(json.loads(out.read_bytes())["displayed_paragraphs"], 1)

    def test_cli_audit_uses_explicit_inputs_and_rejects_source_drift_before_output(self):
        job = self.build / "job-01"
        job.mkdir()
        self.write(job / "request.json", {"task_id": "fixture", "status": "completed"})
        events = [{"type": "thread.started", "thread_id": "fixture"}, {"type": "turn.completed"},
            {"type": "item.completed", "item": {"type": "command_execution", "id": "one", "exit_code": 0,
                "command": "python source_read.py --registry exact.sqlite3 --snapshot exact.txt --window 1 1",
                "aggregated_output": "SU-000001-P0001 " + self.text}}]
        (job / "stdout.jsonl").write_text("\n".join(json.dumps(event) for event in events), encoding="utf-8")
        out = self.build / "cli-audit.json"
        arguments = [*self.inputs, "--job", str(job), "--batch", "B001", "--out", str(out)]
        self.invoke(cli_audit, arguments, 0)
        self.assertEqual(json.loads(out.read_bytes())["displayed_paragraphs"], 1)
        self.snapshot.write_text("Changed input", encoding="utf-8")
        other = out.with_name("rejected.json")
        self.invoke(cli_audit, [*arguments[:-1], str(other)], 2)
        self.assertFalse(other.exists())


if __name__ == "__main__":
    unittest.main()
