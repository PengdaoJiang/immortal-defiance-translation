"""Isolated runtime witnesses: relocation changes comparisons, not evidence."""
from __future__ import annotations

import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest import mock

from scripts import novel_pipeline as pipeline


class BaselineRelocationTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="editorial-relocation-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve() / "frozen"
        self.original = Path(temporary.name).resolve() / "absent-original"
        self.relative_job = Path("build/cli-construction/isolated/job-01")
        self.job = self.root / self.relative_job
        self.job.mkdir(parents=True)
        self.archive = self.root / "data/research/adjudication.md"
        self.archive.parent.mkdir(parents=True)
        self.archive.write_bytes(b"Isolated historical adjudication.\n")
        (self.job / "adjudication.md").write_bytes(self.archive.read_bytes())
        result = "Completed adjudication.md\n"
        (self.job / "result.md").write_bytes(result.encode())
        self.task = "aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee"
        self.events = [
            {"type": "thread.started", "thread_id": self.task},
            {"type": "item.completed", "item": {
                "type": "command_execution", "command": "hash adjudication.md",
                "status": "completed", "exit_code": 0,
                "aggregated_output": pipeline.sha256_bytes(self.archive.read_bytes())}},
            {"type": "item.completed", "item": {"type": "agent_message", "text": result}},
            {"type": "turn.completed"},
        ]
        self.request = {
            "status": "completed", "exit_code": 0, "task_id": self.task,
            "result_sha256": pipeline.sha256_bytes(result.encode()),
            "args": ["codex", "--cd", str(self.original / self.relative_job),
                     "--output-last-message", str(self.original / self.relative_job / "result.md")],
        }
        self.patch = mock.patch.object(pipeline, "ROOT", self.root)
        self.patch.start()
        self.addCleanup(self.patch.stop)
        self.sync()

    def ref(self, path):
        return {"path": path.relative_to(self.root).as_posix(),
                "sha256": pipeline.sha256_bytes(path.read_bytes())}

    def sync(self):
        (self.job / "request.json").write_bytes(json.dumps(self.request).encode())
        (self.job / "stdout.jsonl").write_bytes(
            ("\n".join(json.dumps(event) for event in self.events) + "\n").encode())
        runtime = {key: self.ref(self.job / name) for key, name in (
            ("request", "request.json"), ("stdout", "stdout.jsonl"),
            ("result", "result.md"), ("artifact", "adjudication.md"))}
        self.adjudication = {"task_id": self.task, "artifact": self.ref(self.archive),
                             "runtime_evidence": runtime}
        self.evidence = {(ref["path"], ref["sha256"]) for ref in runtime.values()}

    def validate(self):
        pipeline._validate_m2_inherited_adjudicator_runtime(self.adjudication, self.evidence)

    def assert_path_rejected(self):
        with self.assertRaisesRegex(pipeline.PipelineError, "job/result path differs"):
            self.validate()

    def set_paths(self, job, result):
        self.request["args"][2] = job
        self.request["args"][4] = result
        self.sync()

    def test_current_and_historical_roots_both_pass(self):
        self.validate()
        self.request["args"][2] = str(self.job)
        self.request["args"][4] = str(self.job / "result.md")
        self.sync()
        self.validate()

    def test_other_actual_clone_passes_without_reading_or_rewriting_origin(self):
        before = {path: path.read_bytes() for path in self.root.rglob("*") if path.is_file()}
        self.assertFalse(self.original.exists())
        self.validate()
        other = self.root.with_name("another-clone")
        shutil.copytree(self.root, other)
        with mock.patch.object(pipeline, "ROOT", other):
            self.validate()
        self.assertEqual(
            {path.relative_to(self.root): raw for path, raw in before.items()},
            {path.relative_to(other): path.read_bytes() for path in other.rglob("*") if path.is_file()},
        )
        self.assertFalse(self.original.exists())
        self.assertEqual(before, {path: path.read_bytes() for path in before})

    def test_windows_drives_unc_and_posix_roots_are_host_independent(self):
        relative = self.relative_job.as_posix()
        for root in ("C:/old/project", "D:/new checkout", "/home/runner/work/book/book",
                     "//server/share/project"):
            with self.subTest(root=root):
                self.set_paths(f"{root}/{relative}", f"{root}/{relative}/result.md")
                self.validate()
        self.set_paths("Z:\\repo\\" + relative.replace("/", "\\"),
                       "Z:/repo/" + relative + "/result.md")
        self.validate()

    def test_historical_path_case_follows_its_flavor_not_the_current_host(self):
        relative = self.relative_job.as_posix()
        self.set_paths("C:/Old/" + relative.upper(), "c:/old/" + relative + "/RESULT.MD")
        self.validate()
        self.set_paths("/old/" + relative.upper(), "/old/" + relative.upper() + "/RESULT.MD")
        self.assert_path_rejected()

    def test_complete_project_relative_paths_pass(self):
        relative = self.relative_job.as_posix()
        for job, result in ((relative, relative + "/result.md"),
                            (relative.replace("/", "\\"), relative + "/result.md")):
            with self.subTest(job=job):
                self.set_paths(job, result)
                self.validate()

    def test_mixed_roots_drives_flavors_and_absolute_relative_pairs_rejected(self):
        relative = self.relative_job.as_posix()
        for job, result in (
            (f"C:/first/{relative}", f"C:/second/{relative}/result.md"),
            (f"C:/repo/{relative}", f"D:/repo/{relative}/result.md"),
            (f"/first/{relative}", f"/second/{relative}/result.md"),
            (f"C:/repo/{relative}", f"/repo/{relative}/result.md"),
            (f"/repo/{relative}", relative + "/result.md"),
            (relative, f"/repo/{relative}/result.md"),
        ):
            with self.subTest(job=job, result=result):
                self.set_paths(job, result)
                self.assert_path_rejected()

    def test_wrong_job_result_basename_traversal_and_ambiguous_roots_rejected(self):
        relative = self.relative_job.as_posix()
        for job, result in (
            (relative.replace("job-01", "job-02"), relative + "/result.md"),
            (relative, relative + "/other.md"),
            (relative, "result.md"),
            ("job-01", "result.md"),
            (f"/repo/../repo/{relative}", f"/repo/{relative}/result.md"),
            (relative, relative + "/../job-01/result.md"),
            ("C:" + relative, "C:" + relative + "/result.md"),
            ("\\" + relative, "\\" + relative + "/result.md"),
            ("extra/" + relative, "extra/" + relative + "/result.md"),
            ("/repo/not-" + relative, "/repo/not-" + relative + "/result.md"),
            (relative + "\0", relative + "/result.md"),
        ):
            with self.subTest(job=job, result=result):
                self.set_paths(job, result)
                self.assert_path_rejected()

    def test_invocation_flags_remain_unique_and_required(self):
        original = list(self.request["args"])
        for args in (original + ["--cd", original[2]], original[:3],
                     [*original[:3], "--output-last-message"]):
            with self.subTest(args=args):
                self.request["args"] = args
                self.sync()
                with self.assertRaisesRegex(pipeline.PipelineError, "does not identify its job/result"):
                    self.validate()

    def test_copy_hash_task_event_and_delivery_checks_stay_enforced(self):
        for mutation, message in (
            ("hash", "evidence missing or drifted"),
            ("task", "runtime task_id"),
            ("event", "runtime task_id"),
            ("delivery", "delivered artifact message"),
            ("attestation", "exact completed artifact hash"),
            ("result_hash", "lock its completed result"),
            ("evidence", "absent from dispositions.evidence"),
            ("archive", "differs from its archived adjudication"),
        ):
            with self.subTest(mutation=mutation):
                request_before = json.dumps(self.request)
                events_before = json.dumps(self.events)
                if mutation == "task":
                    self.request["task_id"] = "bbbbbbbb-bbbb-cccc-dddd-eeeeeeeeeeee"
                if mutation == "event":
                    self.events[-1]["type"] = "turn.failed"
                if mutation == "delivery":
                    self.events[-2]["item"]["text"] = "Different message"
                if mutation == "attestation":
                    self.events[1]["item"]["aggregated_output"] = "0" * 64
                if mutation == "result_hash":
                    self.request["result_sha256"] = "0" * 64
                self.sync()
                if mutation == "hash":
                    (self.job / "request.json").write_bytes(b"drift")
                if mutation == "evidence":
                    self.evidence.clear()
                if mutation == "archive":
                    self.archive.write_bytes(b"Different archived output.\n")
                    self.adjudication["artifact"] = self.ref(self.archive)
                with self.assertRaisesRegex(pipeline.PipelineError, message):
                    self.validate()
                self.request = json.loads(request_before)
                self.events = json.loads(events_before)
                self.archive.write_bytes((self.job / "adjudication.md").read_bytes())
                self.sync()


if __name__ == "__main__":
    unittest.main()
