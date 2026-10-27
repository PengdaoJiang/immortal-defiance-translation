"""One-off OFFLINE simulation. All model output and UUIDs below are fixtures.

Never launches Codex or any subprocess. Not literary evidence or acceptance.
"""
import argparse
import contextlib
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import threading
import time
import types
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
HELPER = ROOT / "scripts/research/translation-preparation/cli_parallel.py"
EXE = Path("[local-profile]/AppData/Local/OpenAI/Codex/bin/be3fd7e5c1969ff6/codex.exe")
OWNER = "00000000-0000-4000-8000-000000000001"
PROMPTS = sorted((ROOT / "data/research/translation-preparation").glob("*.txt"))[:9]
assert len(PROMPTS) == 9 and len(set(PROMPTS)) == 9
assert EXE.is_file()
SOURCE = HELPER.read_bytes()
SOURCE_HASH = hashlib.sha256(SOURCE).hexdigest()
CODE = compile(SOURCE, str(HELPER), "exec")
M = types.ModuleType("offline_cli_parallel_under_test")
M.__file__ = str(HELPER)
exec(CODE, M.__dict__)
RESULTS = []
REAL_REPLACE = M.os.replace
REAL_RUN_ONE = M.run_one
REAL_SAVE = M.save
FORBIDDEN_CALLS = []


def forbidden(*args, **kwargs):
    FORBIDDEN_CALLS.append(str(args[0])[:150] if args else "no args")
    raise AssertionError("REAL SUBPROCESS/LOGIN IS FORBIDDEN IN THIS TEST")


def main_exit():
    try:
        M.main()
        return 0
    except SystemExit as exc:
        return exc.code


def dry_case(label, count, workers, model="gpt-6-luna", duplicate=False, existing=False, expected=0):
    out = HERE / label
    if existing:
        out.mkdir()
    before = set(HERE.rglob("*"))
    prompts = PROMPTS[:count]
    if duplicate:
        prompts = [PROMPTS[0], PROMPTS[0]]
    argv = [str(HELPER), "--exe", str(EXE), "--owner", OWNER,
            "--out", str(out), "--workers", str(workers), "--model", model]
    argv.extend(map(str, prompts))
    stdout, stderr = io.StringIO(), io.StringIO()
    with patch.object(sys, "argv", argv), contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
        code = main_exit()
    assert code == expected, (label, code, stderr.getvalue())
    assert set(HERE.rglob("*")) == before, label + " wrote during dry run/rejection"
    assert out.exists() == existing
    row = {"case": label, "exit": code, "passed": True, "new_output_directory": False}
    if expected == 0:
        doc = json.loads(stdout.getvalue())
        assert doc["dry_run"] is True and len(doc["jobs"]) == count
        effort = "max" if model == "gpt-6-luna" else "xhigh"
        for job in doc["jobs"]:
            cmd = job["args"]
            assert cmd[cmd.index("--model") + 1] == model
            assert f'model_reasoning_effort="{effort}"' in cmd
            assert "agents.enabled=false" in cmd
        row.update(jobs=count, model=model, effort=effort)
    else:
        row["rejection"] = stderr.getvalue().strip().splitlines()[-1]
    RESULTS.append(row)


class Notices(io.StringIO):
    def __init__(self, first_notice, state):
        super().__init__()
        self.pending = ""
        self.notices = []
        self.first_notice = first_notice
        self.state = state

    def write(self, s):
        result = super().write(s)
        self.pending += s
        while "\n" in self.pending:
            line, self.pending = self.pending.split("\n", 1)
            if not line.strip():
                continue
            notice = json.loads(line)
            assert "request_path" in notice
            assert Path(notice["request_path"]).is_relative_to(HERE)
            self.notices.append(notice)
            if len(self.notices) == 1:
                self.state["finished_at_first_notice"] = self.state["finished"]
                self.first_notice.set()
        return result


def mock_case(label, model, failure=None):
    out = HERE / label
    assert not out.exists()
    M.STOP.clear()
    M.ACTIVE.clear()
    state = {"launched": 0, "finished": 0, "max_live": 0, "live": 0,
             "replace_count": 0, "request_replace_count": 0, "mock_login_calls": 0,
             "notice_wait_timeouts": 0}
    state_lock = threading.Lock()
    expected_launches = 7 if failure == "setup_exception" else 8
    launch_barrier = threading.Barrier(expected_launches, timeout=5)
    first_notice = threading.Event()
    capture = Notices(first_notice, state)

    def mock_login(cmd, **kwargs):
        assert cmd == [str(EXE.resolve()), "login", "status"]
        state["mock_login_calls"] += 1
        return types.SimpleNamespace(returncode=0, stdout="Logged in using ChatGPT (SIMULATED)", stderr="")

    def checked_replace(src, dst):
        src, dst = Path(src), Path(dst)
        assert src.is_relative_to(out) and dst.is_relative_to(out)
        assert src.parent == dst.parent and src.name == dst.name + ".tmp"
        json.loads(src.read_text(encoding="utf-8"))
        if dst.exists():
            json.loads(dst.read_text(encoding="utf-8"))
        REAL_REPLACE(src, dst)
        assert not src.exists()
        with state_lock:
            state["replace_count"] += 1
            if dst.name == "request.json":
                state["request_replace_count"] += 1

    class FakeProcess:
        def __init__(self, cmd, **kwargs):
            self.job = Path(kwargs["cwd"])
            assert self.job.is_relative_to(out)
            assert cmd[0] == str(EXE.resolve())
            assert kwargs["env"].get("OPENAI_API_KEY") is None
            assert kwargs["env"].get("CODEX_API_KEY") is None
            self.index = int(self.job.name.split("-")[-1])
            self.pid = 900000 + self.index
            self.returncode = None
            self.stdout = kwargs["stdout"]
            self.stderr = kwargs["stderr"]
            with state_lock:
                state["launched"] += 1
                state["live"] += 1
                state["max_live"] = max(state["max_live"], state["live"])

        def communicate(self, prompt, timeout=None):
            assert isinstance(prompt, str) and timeout == 10
            launch_barrier.wait()
            if self.index != 1:
                if not first_notice.wait(3):
                    with state_lock:
                        state["notice_wait_timeouts"] += 1
                time.sleep(self.index * 0.012)
            self.stdout.write(json.dumps({"type": "thread.started", "thread_id":
                f"00000000-0000-4000-8000-{self.index:012d}"}) + "\n")
            if failure == "cli_exit" and self.index == 1:
                self.returncode = 7
                self.stderr.write("SIMULATED CLI failure; no CLI was launched\n")
            else:
                self.stdout.write(json.dumps({"type": "turn.completed", "usage": {"simulated": True}}) + "\n")
                (self.job / "result.md").write_text("SIMULATED FIXTURE ONLY; not a model response.\n", encoding="utf-8")
                self.returncode = 0
            self.stdout.flush()
            with state_lock:
                state["live"] -= 1
                state["finished"] += 1
            return None, None

        def poll(self):
            return self.returncode

        def wait(self, timeout=None):
            assert self.returncode is not None
            return self.returncode

        def terminate(self):
            raise AssertionError("healthy peers must not be terminated")

        def kill(self):
            raise AssertionError("healthy peers must not be killed")

    def wrapped_run_one(args, prompt, job):
        if failure == "setup_exception" and job.name == "job-01":
            raise OSError("SIMULATED job setup failure")
        return REAL_RUN_ONE(args, prompt, job)

    def wrapped_save(path, value):
        if (failure == "final_save_exception" and path.parent.name == "job-01"
                and path.name == "request.json" and value.get("status") == "completed"):
            raise OSError("SIMULATED final request save failure")
        return REAL_SAVE(path, value)

    args = argparse.Namespace(prompts=PROMPTS[:8], exe=EXE, out=out, owner=OWNER,
                              model=model, workers=8, timeout=10, execute=True)
    # No --execute CLI invocation. Only imported main() with all process APIs mocked.
    with patch.object(M.argparse.ArgumentParser, "parse_args", return_value=args), \
         patch.object(M.subprocess, "run", side_effect=mock_login), \
         patch.object(M.subprocess, "Popen", side_effect=FakeProcess), \
         patch.object(M.os, "replace", side_effect=checked_replace), \
         patch.object(M, "run_one", side_effect=wrapped_run_one), \
         patch.object(M, "save", side_effect=wrapped_save), \
         contextlib.redirect_stdout(capture):
        code = main_exit()
    summary = json.loads((out / "summary.json").read_text(encoding="utf-8"))
    assert code == (1 if failure else 0)
    assert len(capture.notices) == 8 and len(summary["jobs"]) == 8
    assert len({n["request_path"] for n in capture.notices}) == 8
    assert sum(r["status"] == "completed" for r in summary["jobs"]) == (7 if failure else 8)
    assert sum(r["status"] == "failed" for r in summary["jobs"]) == (1 if failure else 0)
    assert summary["stopped"] is False and summary["controller_error"] is None
    assert not M.STOP.is_set() and not M.ACTIVE
    assert state["launched"] == expected_launches and state["max_live"] == expected_launches
    assert state["finished_at_first_notice"] < expected_launches
    assert state["notice_wait_timeouts"] == 0
    assert state["mock_login_calls"] == 1
    assert not list(out.rglob("*.tmp"))
    for notice in capture.notices:
        if notice["status"] == "completed":
            req = json.loads(Path(notice["request_path"]).read_text(encoding="utf-8"))
            assert req["status"] == "completed" and req["requested_model"] == model
            assert req["requested_effort"] == ("max" if model == "gpt-6-luna" else "xhigh")
    (out / "simulated-notices.json").write_text(json.dumps(capture.notices, indent=2), encoding="utf-8")
    RESULTS.append({"case": label, "passed": True, "simulated_only": True, "exit": code,
                    "failure_injected": failure, "notices": len(capture.notices),
                    "completed": sum(r["status"] == "completed" for r in summary["jobs"]),
                    "failed": sum(r["status"] == "failed" for r in summary["jobs"]), **state})


with patch.object(subprocess, "run", side_effect=forbidden), patch.object(subprocess, "Popen", side_effect=forbidden):
    for model in ("gpt-6-luna", "gpt-6-astra"):
        for count in (1, 5, 8):
            dry_case(f"dry-{model}-{count}", count, count, model)
    dry_case("reject-nine-prompts", 9, 8, expected=2)
    dry_case("reject-nine-workers", 1, 9, expected=2)
    dry_case("reject-duplicate", 2, 2, duplicate=True, expected=2)
    dry_case("reject-hidden-queue", 5, 4, expected=2)
    dry_case("reject-existing-output", 1, 1, existing=True, expected=2)
    mock_case("simulated-eight-luna", "gpt-6-luna")
    mock_case("simulated-eight-astra", "gpt-6-astra")
    mock_case("simulated-one-cli-failure", "gpt-6-luna", "cli_exit")
    mock_case("simulated-setup-exception", "gpt-6-luna", "setup_exception")
    mock_case("simulated-final-save-exception", "gpt-6-astra", "final_save_exception")

assert not FORBIDDEN_CALLS
assert hashlib.sha256(HELPER.read_bytes()).hexdigest() == SOURCE_HASH, "helper changed during validation"
REPORT = {"simulation_only": True, "helper_sha256": SOURCE_HASH, "syntax_compile": "passed",
          "real_subprocess_or_login_calls": len(FORBIDDEN_CALLS), "cases": RESULTS,
          "limitations": ["No installed CLI or actual model was executed.",
                          "Global cross-invocation concurrency remains owner-enforced, not machine-tested here.",
                          "Atomic replacement was observed per write; no power-loss or filesystem-fault test.",
                          "A setup exception may leave no request.json; final-save failure may leave an earlier running record, while notice/summary report failed."]}
(HERE / "validation-results.json").write_text(json.dumps(REPORT, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps(REPORT, ensure_ascii=False, indent=2))
