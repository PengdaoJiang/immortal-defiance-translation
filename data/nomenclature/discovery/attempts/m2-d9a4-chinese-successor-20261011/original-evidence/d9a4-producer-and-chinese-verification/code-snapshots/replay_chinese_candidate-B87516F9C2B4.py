#!/usr/bin/env python3
"""Isolated replay adapter for the EM Chinese candidate continuation.

The source script is left untouched. Only its two historical B571 input paths
are redirected to the byte-identical AY witness, and __file__ is rebound to
this job so its generated files stay under this job's build directory.
The source script still obtains identity exclusively from this job's first
stdout.jsonl thread.started record.
"""

from __future__ import annotations

import hashlib
import os
from pathlib import Path


SOURCE_REL = Path(
    "build/cli-construction/m2-unmaterialized-chinese-adoptions-20261011-em/"
    "job-01/build/continue_chinese_candidate.py"
)
SOURCE_SHA256 = "436A013EADC06653D29F4B1C39047487079CCC79892D9D55B4AD5949C661B2AE"
OLD_CRITICAL = (
    'CURRENT_CRITICAL = Path("build/zh-critical.txt")',
    'CURRENT_CRITICAL = Path("build/cli-construction/m3-resume-natural-producers-20261007-ay/job-01/build/inputs/zh-critical.txt")',
)
OLD_MANIFEST = (
    'CURRENT_MANIFEST = Path("build/manifests/paragraphs.jsonl")',
    'CURRENT_MANIFEST = Path("build/cli-construction/m3-resume-natural-producers-20261007-ay/job-01/build/inputs/paragraphs.jsonl")',
)


def main() -> None:
    script = Path(__file__).resolve()
    repo = next(
        (parent for parent in script.parents
         if (parent / "AGENTS.md").is_file()
         and (parent / "scripts" / "novel_pipeline.py").is_file()),
        None,
    )
    if repo is None:
        raise RuntimeError("could not locate repository root")

    source_path = repo / SOURCE_REL
    source_bytes = source_path.read_bytes()
    actual_sha256 = hashlib.sha256(source_bytes).hexdigest().upper()
    if actual_sha256 != SOURCE_SHA256:
        raise RuntimeError(f"declared EM script hash mismatch: {actual_sha256}")
    source = source_bytes.decode("utf-8")
    for before, after in (OLD_CRITICAL, OLD_MANIFEST):
        if source.count(before) != 1:
            raise RuntimeError(f"expected exactly one script path to adapt: {before}")
        source = source.replace(before, after, 1)

    os.chdir(repo)
    namespace = {
        "__name__": "__main__",
        "__file__": str(script),
        "__package__": None,
    }
    exec(compile(source, str(script), "exec"), namespace)


if __name__ == "__main__":
    main()
