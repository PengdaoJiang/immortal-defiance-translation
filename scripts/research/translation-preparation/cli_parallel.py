"""User-authorized bounded CLI helpers; no service or acceptance logic.

Reuses the research project's codex-exec approach without its old model/scoring
pipeline or obsolete executable path. Defaults to a non-billable dry run.
The sole owner accounts across invocations: TP permits eight CLI helpers and
eleven total helpers; construction permits sixteen CLI/native helpers in total.
Each completed job is independently ready for handoff; no pair barrier.
Full access is invocation-local, authorized on 2026-10-03; it is NOT a filesystem
guarantee. Editorial scope and protected source rules remain in each task.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import threading
import time
import uuid

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from scripts.project_paths import Path
ROOT = Path(ROOT)
OUTPUT_ROOT = ROOT / "data/research/translation-preparation"
CONSTRUCTION_OUTPUT_ROOTS = tuple(ROOT / relative for relative in (
    "data/nomenclature/batches/attempts", "data/nomenclature/discovery/attempts",
    "data/alignment/batches/attempts", "data/editorial",
))
MAX_CLI_HELPERS = 8
MAX_CONSTRUCTION_HELPERS = 16
ACTIVE = {}
LOCK = threading.Lock()
STOP = threading.Event()


def now():
    return datetime.now(timezone.utc).isoformat()


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, value):
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(temporary, path)


def stop_process(proc):
    if proc.poll() is not None:
        return
    if os.name == "nt":
        subprocess.run(["taskkill.exe", "/PID", str(proc.pid), "/T", "/F"],
                       capture_output=True, creationflags=subprocess.CREATE_NO_WINDOW)
    else:
        proc.terminate()
    try:
        proc.wait(timeout=10)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait()


def reasoning_effort(args):
    return args.effort or ("max" if args.model == "gpt-6-luna" else "xhigh")


def command(args, job):
    effort = reasoning_effort(args)
    return [str(args.exe), "--no-daemon", "--ask-for-approval", "never", "exec",
            "--ignore-user-config", "--ephemeral", "--skip-git-repo-check",
            "--sandbox", "danger-full-access", "--model", args.model,
            "-c", f'model_reasoning_effort="{effort}"',
            "-c", 'service_tier="default"', "-c", "agents.enabled=false",
            "-c", 'web_search="live"',
            "--cd", str(job), "--output-last-message", str(job / "result.md"),
            "--json", "--color", "never", "-"]


def construction_entry():
    """Pass the entry's leading status/pause block, not every role's backlog."""
    path = ROOT / "docs/workflow/continuation-20260919.md"
    lines = path.read_text(encoding="utf-8-sig").splitlines(keepends=True)
    heading = "## 当前执行入口"
    starts = [i for i, line in enumerate(lines) if line.rstrip("\r\n") == heading]
    if len(starts) != 1:
        raise ValueError(f"{path}: expected exactly one {heading!r}; found {len(starts)}")
    start = starts[0]
    end = next((i for i in range(start + 1, len(lines))
                if lines[i].startswith(("## ", "### "))), len(lines))
    if not any(line.strip() for line in lines[start + 1:end]):
        raise ValueError(f"{path}: current status/pause boundary must precede task subsections")
    return "".join(lines[start:end]).rstrip()


def job_prompt(args, prompt_path, job):
    if args.workflow == "construction":
        entry = getattr(args, "construction_entry", None)
        if entry is None:
            entry = construction_entry()
        prefix = (
            f"先读并遵守 {ROOT / 'AGENTS.md'}；本任务已完整读过且同版的不重复全文读取，更新时核差异及相关条款。"
            f"下方只摘入 {ROOT / 'docs/workflow/continuation-20260919.md'} 的现行状态／暂停边界，"
            "其中相对链接按该页目录解析；不默认读取整页、其他角色待办或历史流水。"
            "只执行末尾本份任务，按其明确范围、准确输入版本及局部hold直达原件；"
            "输入或授权不明确时报告缺口，不自行扩大读取或施工。派工不解除现行暂停或局部hold，不自动恢复施工。\n"
            "主任务唯一派工及正式写入，最多16名辅助；辅助不派生、不互投prompt、不创建自动化。"
            "P→C→A保留三个真实不同任务身份，机械准备不赋予文学作者或审裁身份。\n"
            f"产物只写当前job目录 {job}；允许修改本job中本人尚未交审且未冻结的草稿。"
            "输入、他人稿、已交审稿和已冻结稿不得改写。"
            "prompt.txt、request.json及其.tmp、stdout.jsonl、stderr.log、result.md由宿主维护，禁止改写。\n"
            "不要用owner或继承环境ID代签；宿主只从thread.started记录本次真实身份。\n"
            "首次冻结、交审前使用现有领域原件及准确引用；build可起草，但未获领域位置时先交未冻结稿，"
            "由主任务归位、原作者确认后再冻结，不先锁临时地址。完成不自动接受。\n"
            "本次保留职责范围、完整处置、独立新增判断和未决；未变正文、旧P/C/A意见及整表引用已存准确原件，"
            "不逐层重嵌或另造全链展开副本。引用不代替实际阅读与审裁：仍按本职完整读有效锁链及相关实际用法。\n\n"
            f"【当前状态／权限边界】\n{entry}\n\n【本份短任务】\n"
        )
    else:
        prefix = (
            "本次临时CLI全权限由用户于2026-10-03明确授权；技术权限不扩大文学任务范围。\n"
            f"项目规则：{ROOT / 'AGENTS.md'}；必须遵守。现有主任务统一派工，不得再派生辅助、互投prompt或创建自动化。\n"
            "只执行下方指定的TP研究任务；旧施工、TP5及正式合并仍暂停。原文、正式表、补丁、收据、"
            "门禁、锁稿和通用研究源库不可修改，不读取或使用既有英文小说、英文命名先例。\n"
            f"本次产物只写当前工作目录 {job}，主任务另行受控整理；不得覆盖已有文件。"
            "prompt.txt、request.json及其.tmp、stdout.jsonl、stderr.log、result.md由宿主维护，不得改写。"
            "不要把owner或继承的环境ID当成自身身份；真实任务ID由宿主从thread.started事件记录。"
            "这是职责约束，不是全权限下的沙箱保证。允许为职责内查证读取其他已授权中文输入。"
            "不要发布、上传、推送、改全机/项目配置、创建或使用独立API key、购买额度或消费重置券。\n"
            "首次冻结、交审前使用现有领域原件及准确引用；build可起草，但未获领域位置时先交未冻结稿，"
            "由主任务归位、原作者确认后再冻结，不先锁临时地址。完成不自动接受。\n"
            "保留本次职责范围、完整处置、独立新增判断和未决；未变正文及旧意见引用已存准确原件，"
            "不机械重嵌整份P/C/旧A或整表，引用不减少应读应审范围。\n"
            "只有确实展示并阅读的原文才可计为实读；截断须补齐，缺证如实保留，不用退出码代替文学核查。\n\n"
        )
    return prefix + prompt_path.read_text(encoding="utf-8-sig")


def run_one(args, prompt_path, job):
    if STOP.is_set():
        return {"prompt": str(prompt_path), "status": "not_started"}
    job.mkdir()
    prompt = job_prompt(args, prompt_path, job)
    (job / "prompt.txt").write_text(prompt, encoding="utf-8")
    record = {"status": "running", "owner_task_id": args.owner,
              "started_at": now(), "prompt_path": str(prompt_path),
              "prompt_sha256": sha(job / "prompt.txt"), "task_id": None,
              "requested_model": args.model,
              "requested_effort": reasoning_effort(args), "workflow": args.workflow,
              "execution_access": "user-authorized invocation-local full access; scope is instruction-enforced",
              "args": command(args, job), "usage": [],
              "literary_status": ("unaccepted experimental output" if args.workflow == "tp"
                                  else "unaccepted construction output")}
    if args.workflow == "tp":
        record["source_scope_sha256"] = sha(ROOT / "data/research/translation-preparation/tp3-source-scope-v3.json")
    save(job / "request.json", record)
    started = time.monotonic()
    proc = None
    try:
        # Reuse ChatGPT sign-in, never silently fall back to an inherited API key.
        env = os.environ.copy()
        env["PYTHONUTF8"] = "1"
        for name in ("OPENAI_API_KEY", "CODEX_API_KEY"):
            env.pop(name, None)
        with (job / "stdout.jsonl").open("w", encoding="utf-8") as stdout, \
             (job / "stderr.log").open("w", encoding="utf-8") as stderr:
            with LOCK:
                if STOP.is_set():
                    raise RuntimeError("stopped before launch")
                proc = subprocess.Popen(record["args"], stdin=subprocess.PIPE,
                                        stdout=stdout, stderr=stderr, cwd=job, env=env,
                                        text=True, encoding="utf-8",
                                        creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0)
                ACTIVE[proc.pid] = proc
            record["pid"] = proc.pid
            save(job / "request.json", record)
            try:
                proc.communicate(prompt, timeout=args.timeout)
            except subprocess.TimeoutExpired:
                stop_process(proc)
                raise RuntimeError(f"timeout after {args.timeout} seconds; no automatic retry")
            record["exit_code"] = proc.returncode
        if STOP.is_set():
            raise RuntimeError("stopped by controller")
        if proc.returncode:
            raise RuntimeError(f"CLI exit {proc.returncode}; inspect stderr.log")
        completed = False
        identities = set()
        failure = False
        for line in (job / "stdout.jsonl").read_text(encoding="utf-8").splitlines():
            try:
                event = json.loads(line)
            except ValueError:
                continue
            if event.get("type") == "thread.started":
                identities.add(str(uuid.UUID(event["thread_id"])))
            if event.get("type") in ("turn.failed", "error"):
                failure = True
            if event.get("type") == "turn.completed":
                completed = True
                record["usage"].append(event.get("usage", {}))
        if len(identities) == 1:
            record["task_id"] = identities.pop()
        if failure or not completed or not record["task_id"] or not (job / "result.md").is_file():
            raise RuntimeError("missing real task identity, completed turn, or final output")
        if not (job / "result.md").read_text(encoding="utf-8").strip():
            raise RuntimeError("empty final output")
        record.update(status="completed", result_sha256=sha(job / "result.md"))
    except Exception as exc:
        record.update(status="failed", error=str(exc))
        if proc is not None:
            stop_process(proc)
    finally:
        if proc is not None:
            with LOCK:
                ACTIVE.pop(proc.pid, None)
        # A failed request can still have a real identity; retain it for diagnosis.
        log = job / "stdout.jsonl"
        if record["task_id"] is None and log.exists():
            identities = set()
            for line in log.read_text(encoding="utf-8", errors="replace").splitlines():
                try:
                    event = json.loads(line)
                    if event.get("type") == "thread.started":
                        identities.add(str(uuid.UUID(event["thread_id"])))
                except (ValueError, KeyError):
                    continue
            if len(identities) == 1:
                record["task_id"] = identities.pop()
        record.update(finished_at=now(), elapsed_seconds=round(time.monotonic() - started, 3))
        save(job / "request.json", record)
    return record


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("prompts", nargs="+", type=Path)
    ap.add_argument("--exe", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--owner", required=True, help="real coordinating Codex task UUID")
    ap.add_argument("--model", choices=["gpt-6-luna", "gpt-6.1-sol", "gpt-6-astra"], default="gpt-6-luna")
    ap.add_argument("--effort", choices=["low", "medium", "high", "xhigh", "max"],
                    help="model-supported effort; default: Luna=max, other models=xhigh")
    ap.add_argument("--workflow", choices=["tp", "construction"], default="tp")
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--timeout", type=int, default=1800)
    ap.add_argument("--execute", action="store_true", help="actually run the billable CLI calls")
    args = ap.parse_args()
    args.owner = str(uuid.UUID(args.owner))
    executable_name = args.exe.name.lower()
    args.exe = args.exe.resolve(strict=True)
    args.out = args.out.resolve()
    args.prompts = [p.resolve(strict=True) for p in args.prompts]
    if executable_name not in {"codex", "codex.exe"} or not args.exe.is_file():
        ap.error("--exe must name the installed Codex CLI executable")
    helper_limit = MAX_CLI_HELPERS if args.workflow == "tp" else MAX_CONSTRUCTION_HELPERS
    if not 1 <= args.workers <= helper_limit:
        ap.error(f"{args.workflow} workers must be 1..{helper_limit}")
    if not 1 <= len(args.prompts) <= helper_limit or len(set(args.prompts)) != len(args.prompts):
        ap.error(f"supply one to {helper_limit} distinct {args.workflow} prompts; this is not a bulk queue")
    if len(args.prompts) > args.workers:
        ap.error("prompts must not exceed workers; no hidden queued jobs")
    if args.timeout < 1 or args.timeout > 7200:
        ap.error("timeout must be 1..7200 seconds")
    domain_roots = (OUTPUT_ROOT,) if args.workflow == "tp" else CONSTRUCTION_OUTPUT_ROOTS
    work_root = ROOT / ("build/translation-preparation" if args.workflow == "tp"
                        else "build/cli-construction")
    output_roots = (*domain_roots, work_root)
    # Compare the resolved destination against the fixed logical domain roots:
    # a junction into archive/outside must not expand them. The designated build
    # work root may be absent after cleanup; execution creates a new run there.
    if not (any(root.is_dir() and args.out != root and args.out.is_relative_to(root)
                for root in domain_roots)
            or (args.out != work_root and args.out.is_relative_to(work_root))):
        allowed = ", ".join(root.relative_to(ROOT).as_posix() for root in output_roots)
        ap.error(f"output must be a new subdirectory of an existing domain or designated work root: {allowed}")
    if args.out.exists():
        ap.error("output already exists; never overwrite or automatically resume a run")
    # Legacy prompt paths remain readable sources. Each job retains the exact
    # submitted prompt.txt; archived inputs remain distinct from a new work run.
    prompt_roots = ((OUTPUT_ROOT, ROOT / "build/translation-preparation")
                    if args.workflow == "tp" else
                    (*CONSTRUCTION_OUTPUT_ROOTS, ROOT / "data/cli-construction", ROOT / "build/cli-construction"))
    for prompt in args.prompts:
        if not prompt.is_file() or not any(prompt.is_relative_to(root.resolve()) for root in prompt_roots):
            ap.error(f"prompts must be explicit {args.workflow} input files")
    if args.workflow == "construction":
        try:
            # Freeze the leading current status/pause block before login or job creation.
            args.construction_entry = construction_entry()
        except (OSError, ValueError) as exc:
            ap.error(str(exc))
    if not args.execute:
        print(json.dumps({"dry_run": True, "workers": args.workers,
                          "workflow": args.workflow,
                          "cross_invocation_limit": ("owner-enforced: CLI <= 8, all helpers <= 11"
                                                     if args.workflow == "tp" else
                                                     "owner-enforced: CLI <= 16, all helpers <= 16"),
                          "jobs": [{"prompt": str(p), "args": command(args, args.out / f"job-{i:02}")}
                                   for i, p in enumerate(args.prompts, 1)]}, ensure_ascii=False, indent=2))
        return
    auth = subprocess.run([str(args.exe), "login", "status"], capture_output=True,
                          text=True, encoding="utf-8", errors="replace",
                          creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0)
    if auth.returncode or "Logged in using ChatGPT" not in auth.stdout + auth.stderr:
        ap.error("ChatGPT subscription login is required; no API-key fallback")
    args.out.mkdir(parents=True, exist_ok=False)
    results = []
    controller_error = None
    pool = ThreadPoolExecutor(max_workers=args.workers)
    futures = {pool.submit(run_one, args, p, args.out / f"job-{i:02}"):
               args.out / f"job-{i:02}" for i, p in enumerate(args.prompts, 1)}
    try:
        for future in as_completed(futures):
            try:
                result = future.result()
            except Exception as exc:
                result = {"status": "failed", "error": type(exc).__name__ + ": " + str(exc)}
            results.append(result)
            notice = {k: result.get(k) for k in (
                "status", "task_id", "requested_model", "requested_effort", "elapsed_seconds", "error")}
            notice["request_path"] = str(futures[future] / "request.json")
            print(json.dumps(notice), flush=True)
    except (KeyboardInterrupt, Exception) as exc:
        controller_error = type(exc).__name__ + ": " + str(exc)
        STOP.set()
        with LOCK:
            running = list(ACTIVE.values())
        for proc in running:
            stop_process(proc)
    finally:
        pool.shutdown(wait=True, cancel_futures=True)
        results = []
        for f in futures:
            if f.cancelled():
                results.append({"status": "not_started"})
            elif f.exception() is not None:
                results.append({"status": "failed", "error": str(f.exception())})
            else:
                results.append(f.result())
        save(args.out / "summary.json", {"owner_task_id": args.owner, "workers": args.workers,
             "stopped": STOP.is_set(), "controller_error": controller_error,
             "finished_at": now(), "jobs": results,
             "note": "Execution evidence only; not literary coverage, acceptance, or per-request credit attribution."})
    ids = [r.get("task_id") for r in results if r.get("task_id")]
    success = (len(results) == len(args.prompts) == len(set(ids))
               and all(r["status"] == "completed" for r in results))
    raise SystemExit(0 if success else 1)


if __name__ == "__main__":
    main()
