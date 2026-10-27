"""Offline contract tests: never launch Codex, log in, or call a model."""
from contextlib import redirect_stderr, redirect_stdout
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
from types import SimpleNamespace
import unittest
from unittest import mock
import uuid


HELPER = Path(__file__).resolve().parents[1] / "scripts/research/translation-preparation/cli_parallel.py"
SPEC = importlib.util.spec_from_file_location("cli_parallel_under_test", HELPER)
cli = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(cli)
OWNER = "01a0b8cd-4168-7bb2-a7fd-afa33b150d85"
WORKER = "01a1008c-0e25-7130-90f3-698ce297fe55"


class CliParallelTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="cli-parallel-offline-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.tp = self.root / "build/translation-preparation"
        self.construction = self.root / "build/cli-construction"
        for relative in ("data/research/translation-preparation", "build/translation-preparation",
                         "data/cli-construction", "build/cli-construction"):
            (self.root / relative).mkdir(parents=True)
        self.exe = self.root / "codex.exe"
        self.exe.touch()  # A fixture, never executed.
        self.scope = self.root / "data/research/translation-preparation/tp3-source-scope-v3.json"
        self.scope.write_text("{}", encoding="utf-8")
        self.continuation = self.root / "docs/workflow/continuation-20260919.md"
        self.continuation.parent.mkdir(parents=True)
        self.current_entry = (
            "## 当前执行入口\n\nM1/M2仅中文；M1、M2分别通过后才进入M3英语命名，M4/TP5不启动。\n"
            "研究者可知全书，不把知道后文当错；生产、反审、裁定各用不同真实任务ID。\n"
            "禁止使用《仙逆》既有英译及小说平台目录；M3允许合格专业英文文献。\n\n"
            "### 本职小节\n\n子标题内容保留。"
        )
        self.continuation.write_text("# Fixture\n前言历史不纳入。\n\n" + self.current_entry +
                                     "\n\n## 历史断点\n后续历史不纳入。\n", encoding="utf-8")
        for name, value in (("ROOT", self.root), ("OUTPUT_ROOT", self.tp),
                            ("CONSTRUCTION_OUTPUT_ROOT", self.construction)):
            self.patch(cli, name, value)
        self.login = self.patch(cli.subprocess, "run", side_effect=AssertionError("real login forbidden"))
        self.popen = self.patch(cli.subprocess, "Popen", side_effect=AssertionError("real CLI forbidden"))
        cli.STOP.clear()
        cli.ACTIVE.clear()
        self.addCleanup(cli.STOP.clear)
        self.addCleanup(cli.ACTIVE.clear)

    def patch(self, target, name, *args, **kwargs):
        patcher = mock.patch.object(target, name, *args, **kwargs)
        value = patcher.start()
        self.addCleanup(patcher.stop)
        return value

    def prompts(self, workflow="tp", count=1, build=False):
        parent = ((self.tp if workflow == "tp" else self.construction) if build else
                  self.root / ("data/research/translation-preparation" if workflow == "tp"
                               else "data/cli-construction"))
        paths = [parent / f"prompt-{i:02}.txt" for i in range(1, count + 1)]
        for path in paths:
            path.write_text("只执行本职；输入版本fixture-v1；未解决问题如实保留。", encoding="utf-8")
        return paths

    def argv(self, workflow="tp", count=1, build=False):
        out = (self.tp if workflow == "tp" else self.construction) / "run"
        return ["cli_parallel.py", *map(str, self.prompts(workflow, count, build)),
                "--exe", str(self.exe), "--out", str(out), "--owner", OWNER,
                "--workers", str(count), "--workflow", workflow]

    def invoke(self, argv, expected=None):
        output = io.StringIO()
        with mock.patch.object(sys, "argv", argv), redirect_stdout(output), redirect_stderr(io.StringIO()):
            if expected is None:
                cli.main()
            else:
                with self.assertRaises(SystemExit) as raised:
                    cli.main()
                self.assertEqual(raised.exception.code, expected)
        return output.getvalue()

    def args(self, workflow="tp", model="gpt-6-luna", effort=None):
        return SimpleNamespace(workflow=workflow, model=model, effort=effort,
                               exe=self.exe, owner=OWNER, timeout=30)

    def fake_process(self, args, **kwargs):
        job = Path(kwargs["cwd"])
        proc = mock.Mock(pid=1234, returncode=0)
        proc.poll.return_value = 0

        def communicate(prompt, timeout):
            kwargs["stdout"].write(json.dumps({"type": "thread.started", "thread_id": WORKER}) + "\n")
            kwargs["stdout"].write(json.dumps({"type": "turn.completed", "usage": {"input_tokens": 10}}) + "\n")
            (job / "result.md").write_text("Simulated, unaccepted result.", encoding="utf-8")

        proc.communicate.side_effect = communicate
        return proc

    def test_dry_run_defaults_and_bounded_counts(self):
        for workflow in ("tp", "construction"):
            for count in (1, 5, 8):
                with self.subTest(workflow=workflow, count=count):
                    argv = self.argv(workflow, count)
                    if workflow == "tp":
                        argv = argv[:-2]  # Omission still defaults to TP.
                    report = json.loads(self.invoke(argv))
                    self.assertEqual(report["workflow"], workflow)
                    self.assertEqual(len(report["jobs"]), count)
                    self.assertIn('model_reasoning_effort="max"', report["jobs"][0]["args"])
                    self.assertIn("all helpers <= " + ("11" if workflow == "tp" else "8"),
                                  report["cross_invocation_limit"])
                    self.assertFalse((self.tp / "run").exists())
                    self.assertFalse((self.construction / "run").exists())
        self.login.assert_not_called()
        self.popen.assert_not_called()

    def test_all_models_and_efforts_preserve_execution_flags(self):
        for model in ("gpt-6-luna", "gpt-6.1-sol", "gpt-6-astra"):
            for effort in (None, "low", "medium", "high", "xhigh", "max"):
                with self.subTest(model=model, effort=effort):
                    argv = self.argv("construction") + ["--model", model]
                    if effort:
                        argv += ["--effort", effort]
                    command = json.loads(self.invoke(argv))["jobs"][0]["args"]
                    self.assertEqual(command[command.index("--model") + 1], model)
                    resolved = effort or ("max" if model == "gpt-6-luna" else "xhigh")
                    for flag in (f'model_reasoning_effort="{resolved}"', 'web_search="live"',
                                 'service_tier="default"', "agents.enabled=false",
                                 "--ignore-user-config", "--ephemeral"):
                        self.assertIn(flag, command)
                    self.assertEqual(command[command.index("--sandbox") + 1], "danger-full-access")
                    self.assertEqual(command[command.index("--ask-for-approval") + 1], "never")
        self.login.assert_not_called()
        self.popen.assert_not_called()

    def test_build_prompts_are_allowed_in_each_workflow(self):
        for workflow in ("tp", "construction"):
            self.assertEqual(json.loads(self.invoke(self.argv(workflow, build=True)))["workflow"], workflow)

    def test_construction_embeds_only_the_exact_current_section(self):
        self.assertEqual(cli.construction_entry(), self.current_entry)
        prompt = self.prompts("construction")[0]
        text = cli.job_prompt(self.args("construction"), prompt, self.construction / "job")
        self.assertIn(self.current_entry, text)
        self.assertEqual(text.count(self.current_entry), 1)
        self.assertEqual(text.count("M4/TP5不启动"), 1)  # Boundary is inherited, not duplicated.
        self.assertIn("### 本职小节", text)
        self.assertIn("无需重新读取该页或其历史", text)
        self.assertIn("禁止使用《仙逆》既有英译及小说平台目录；M3允许合格专业英文文献", text)
        self.assertNotIn("前言历史不纳入", text)
        self.assertNotIn("后续历史不纳入", text)
        self.assertNotIn("## 历史断点", text)
        self.assertTrue(text.endswith(prompt.read_text(encoding="utf-8")))
        # A current section at EOF is also valid, including its nested headings.
        self.continuation.write_text(self.current_entry, encoding="utf-8")
        self.assertEqual(cli.construction_entry(), self.current_entry)

    def test_missing_or_duplicate_current_heading_rejected_before_dry_run_or_execute(self):
        invalid = ("# No current section\n", "### 当前执行入口\n",
                   "## 当前执行入口（旧版）\n", self.current_entry + "\n## 当前执行入口\n重复。\n")
        for source in invalid:
            self.continuation.write_text(source, encoding="utf-8")
            for execute in (False, True):
                with self.subTest(source=source, execute=execute):
                    argv = self.argv("construction") + (["--execute"] if execute else [])
                    self.invoke(argv, 2)
                    self.assertFalse((self.construction / "run").exists())
        self.login.assert_not_called()
        self.popen.assert_not_called()

    def test_construction_allows_only_own_unsubmitted_unfrozen_draft_edits(self):
        prompt = self.prompts("construction")[0]
        text = cli.job_prompt(self.args("construction"), prompt, self.construction / "job")
        prefix = text.split("【宿主摘入的现行入口】", 1)[0]
        self.assertIn("允许修改本job中本人尚未交审且未冻结的草稿", prefix)
        self.assertIn("输入、他人稿、已交审稿和已冻结稿不得改写", prefix)
        self.assertIn("prompt.txt、request.json及其.tmp、stdout.jsonl、stderr.log、result.md由宿主维护，禁止改写", prefix)
        self.assertNotIn("不得覆盖已有文件", prefix)
        tp_text = cli.job_prompt(self.args(), self.prompts()[0], self.tp / "job")
        self.assertIn("主任务另行受控整理；不得覆盖已有文件", tp_text)
        self.assertNotIn("允许修改本job中本人", tp_text)
        self.login.assert_not_called()
        self.popen.assert_not_called()

    def test_rejects_invalid_or_queued_inputs_without_login(self):
        for workflow in ("tp", "construction"):
            base = self.argv(workflow)
            wrong_prompt = self.prompts("construction" if workflow == "tp" else "tp")[0]
            wrong_out = (self.construction if workflow == "tp" else self.tp) / "wrong-run"
            root_out = self.tp if workflow == "tp" else self.construction
            cases = [self.argv(workflow, 9), base + ["--workers", "9"],
                     base[:2] + [base[1]] + base[2:] + ["--workers", "2"],
                     self.argv(workflow, 2) + ["--workers", "1"],
                     base + ["--out", str(root_out)], base + ["--out", str(wrong_out)],
                     base[:1] + [str(wrong_prompt)] + base[2:],
                     base + ["--effort", "unsupported"],
                     base + ["--out", str(root_out / ".." / "escaped-run")]]
            existing = root_out / "existing"
            existing.mkdir()
            cases.append(base + ["--out", str(existing)])
            for index, argv in enumerate(cases):
                with self.subTest(workflow=workflow, case=index):
                    self.invoke(argv, 2)
        self.login.assert_not_called()
        self.popen.assert_not_called()

    def test_construction_prompt_and_record_do_not_inherit_tp_scope(self):
        self.scope.unlink()  # Construction must work without any TP source binding.
        prompt = self.prompts("construction")[0]
        job = self.construction / "single-job"
        self.popen.side_effect = self.fake_process
        with mock.patch.dict(cli.os.environ, {"OPENAI_API_KEY": "fixture", "CODEX_API_KEY": "fixture"}):
            record = cli.run_one(self.args("construction", "gpt-6.1-sol", "high"), prompt, job)
        self.assertEqual(record["status"], "completed")
        self.assertEqual(record["task_id"], WORKER)
        self.assertNotEqual(record["task_id"], OWNER)
        self.assertEqual(record["requested_effort"], "high")
        self.assertEqual(record["literary_status"], "unaccepted construction output")
        self.assertNotIn("source_scope_sha256", record)
        text = (job / "prompt.txt").read_text(encoding="utf-8")
        for required in ("AGENTS.md", "continuation-20260919.md", "当前执行入口", "M4/TP5不启动",
                         "M1、M2分别通过", "不把知道后文当错", "thread.started", "不同真实任务ID"):
            self.assertIn(required, text)
        for obsolete in ("旧施工、TP5及正式合并仍暂停", "三源", "五源", "16次"):
            self.assertNotIn(obsolete, text)
        env = self.popen.call_args.kwargs["env"]
        self.assertNotIn("OPENAI_API_KEY", env)
        self.assertNotIn("CODEX_API_KEY", env)
        self.assertFalse((job / "request.json.tmp").exists())

    def test_tp_keeps_its_prompt_and_scope_binding(self):
        self.continuation.unlink()  # TP must not acquire any dependency on this page.
        self.assertEqual(json.loads(self.invoke(self.argv()))["workflow"], "tp")
        self.popen.side_effect = self.fake_process
        job = self.tp / "single-job"
        record = cli.run_one(self.args(), self.prompts()[0], job)
        self.assertEqual(record["status"], "completed")
        self.assertEqual(record["source_scope_sha256"], cli.sha(self.scope))
        self.assertEqual(record["literary_status"], "unaccepted experimental output")
        self.assertIn("旧施工、TP5及正式合并仍暂停", (job / "prompt.txt").read_text(encoding="utf-8"))

    def test_missing_worker_identity_never_falls_back_to_owner(self):
        def without_identity(args, **kwargs):
            proc = self.fake_process(args, **kwargs)

            def communicate(prompt, timeout):
                kwargs["stdout"].write('{"type":"turn.completed","usage":{}}\n')
                (Path(kwargs["cwd"]) / "result.md").write_text("Simulated result.", encoding="utf-8")

            proc.communicate.side_effect = communicate
            return proc

        self.popen.side_effect = without_identity
        record = cli.run_one(self.args("construction"), self.prompts("construction")[0],
                             self.construction / "missing-identity")
        self.assertEqual(record["status"], "failed")
        self.assertIsNone(record["task_id"])

    def test_non_chatgpt_auth_rejected_without_launch_or_output(self):
        self.login.side_effect = None
        self.login.return_value = subprocess.CompletedProcess([], 0, "Logged in using API key", "")
        self.invoke(self.argv("construction") + ["--execute"], 2)
        self.popen.assert_not_called()
        self.assertFalse((self.construction / "run").exists())

    def test_construction_main_with_only_simulated_process_and_no_resume(self):
        self.scope.unlink()
        self.login.side_effect = None
        self.login.return_value = subprocess.CompletedProcess([], 0, "Logged in using ChatGPT", "")
        self.popen.side_effect = self.fake_process
        argv = self.argv("construction") + ["--model", "gpt-6.1-sol", "--effort", "medium", "--execute"]
        notice = json.loads(self.invoke(argv, 0))
        record_path = self.construction / "run/job-01/request.json"
        record = json.loads(record_path.read_text(encoding="utf-8"))
        self.assertEqual(notice["request_path"], str(record_path))
        self.assertEqual(record["workflow"], "construction")
        self.assertEqual(record["requested_effort"], "medium")
        self.assertEqual(record["task_id"], WORKER)
        self.assertNotIn("source_scope_sha256", record)
        self.invoke(argv, 2)  # Existing run rejected before another auth check or launch.
        self.login.assert_called_once()
        self.popen.assert_called_once()

    def test_eight_jobs_report_individually_and_exception_does_not_cancel_peers(self):
        self.login.side_effect = None
        self.login.return_value = subprocess.CompletedProcess([], 0, "Logged in using ChatGPT", "")
        first_notice = threading.Event()
        notices = []

        def job(args, prompt, destination):
            index = int(destination.name.split("-")[1])
            if index == 1:
                raise OSError("simulated setup or final-save exception")
            if not first_notice.wait(timeout=5):
                raise AssertionError("controller waited for the group before notifying")
            return {"status": "completed", "task_id": str(uuid.UUID(int=index))}

        def notify(text, **kwargs):
            notices.append(json.loads(text))
            first_notice.set()

        with mock.patch.object(cli, "run_one", side_effect=job), mock.patch("builtins.print", side_effect=notify):
            self.invoke(self.argv("construction", 8) + ["--execute"], 1)
        self.assertEqual(len(notices), 8)
        self.assertEqual(notices[0]["status"], "failed")
        self.assertTrue(all(notice["request_path"].endswith("request.json") for notice in notices))
        summary = json.loads((self.construction / "run/summary.json").read_text(encoding="utf-8"))
        self.assertEqual(sum(row["status"] == "completed" for row in summary["jobs"]), 7)
        self.assertFalse(summary["stopped"])
        self.assertIsNone(summary["controller_error"])
        self.popen.assert_not_called()


if __name__ == "__main__":
    unittest.main()
