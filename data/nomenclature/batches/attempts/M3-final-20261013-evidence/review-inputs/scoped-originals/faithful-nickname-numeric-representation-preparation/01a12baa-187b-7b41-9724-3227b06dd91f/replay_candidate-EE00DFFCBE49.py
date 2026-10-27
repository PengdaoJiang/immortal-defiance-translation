from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile


HERE = Path(__file__).resolve().parent


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def repo_root(explicit: str | None) -> Path:
    if explicit:
        root = Path(explicit).resolve()
        if not (root / "scripts" / "novel_pipeline.py").is_file():
            raise SystemExit(f"--repo does not contain scripts/novel_pipeline.py: {root}")
        return root
    for parent in HERE.parents:
        if (parent / "scripts" / "novel_pipeline.py").is_file():
            return parent
    raise SystemExit("repository root not found; pass --repo")


def verify_candidate_files() -> None:
    lock = json.loads((HERE / "output-locks.json").read_text(encoding="utf-8"))
    entries = lock["files"]
    for entry in entries:
        path = HERE / entry["path"]
        if not path.is_file():
            raise SystemExit(f"missing candidate artifact: {entry['path']}")
        if path.stat().st_size != entry["bytes"] or sha256(path) != entry["sha256"]:
            raise SystemExit(f"candidate artifact lock mismatch: {entry['path']}")
    payload = "".join(
        f'{entry["path"]}\t{entry["sha256"]}\t{entry["bytes"]}\n'
        for entry in sorted(entries, key=lambda value: value["path"])
    ).encode("utf-8")
    if hashlib.sha256(payload).hexdigest() != lock["candidate_tree_sha256"]:
        raise SystemExit("candidate output tree lock mismatch")


def verify_inputs(root: Path) -> None:
    lock = json.loads((HERE / "input-locks.json").read_text(encoding="utf-8"))
    for entry in lock["files"]:
        path = root / entry["path"]
        if not path.is_file():
            raise SystemExit(f"missing locked input: {entry['path']}")
        if path.stat().st_size != entry["bytes"] or sha256(path) != entry["sha256"]:
            raise SystemExit(f"locked input changed: {entry['path']}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Replay the local representation candidate patch and focused tests.")
    parser.add_argument("--repo", help="repository root; discovered from this job when omitted")
    args = parser.parse_args()

    verify_candidate_files()
    root = repo_root(args.repo)
    verify_inputs(root)
    source = root / "scripts" / "novel_pipeline.py"

    with tempfile.TemporaryDirectory(prefix=".representation-replay-", dir=HERE) as temp:
        work = Path(temp)
        candidate_script = work / "scripts" / "novel_pipeline.py"
        candidate_script.parent.mkdir(parents=True)
        candidate_script.write_bytes(source.read_bytes().replace(b"\r\n", b"\n"))
        patch = HERE / "novel_pipeline.py.patch"
        work_relative_to_repo = work.resolve().relative_to(root.resolve()).as_posix()
        subprocess.run(
            ["git", "apply", "--check", "--directory=" + work_relative_to_repo, str(patch)],
            cwd=root,
            check=True,
        )
        subprocess.run(
            ["git", "apply", "--directory=" + work_relative_to_repo, str(patch)],
            cwd=root,
            check=True,
        )

        env = os.environ.copy()
        env["NOVEL_PIPELINE_CANDIDATE"] = str(candidate_script)
        env["PYTHONPATH"] = str(root) + os.pathsep + env.get("PYTHONPATH", "")
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        result = subprocess.run(
            [sys.executable, str(HERE / "test_candidate.py")],
            cwd=HERE,
            env=env,
            check=False,
        )
        return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
