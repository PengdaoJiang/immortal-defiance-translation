"""Compare the frozen and optimized algorithms on actual inputs, in isolated processes."""
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
import types
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as p
from tests import reference_apply_patches as reference


def digest(rows):
    hasher = hashlib.sha256()
    for row in rows:
        hasher.update(json.dumps(row, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
        hasher.update(b"\n")
    return hasher.hexdigest()


def run(root, algorithm):
    p.ROOT, p.CONFIG_PATH = root, root / "project.json"
    implementations = {"reference": types.FunctionType(reference.reference_apply_patches.__code__, vars(p)),
                       "global-only": types.FunctionType(reference.global_count_reference_apply_patches.__code__, vars(p)),
                       "line-anchor": types.FunctionType(reference.line_anchor_reference_apply_patches.__code__, vars(p)),
                       "optimized": p.apply_patches}
    implementation = implementations[algorithm]
    logs, patch_seconds = [], []
    def apply(*args):
        start = time.perf_counter()
        records, log = implementation(*args)
        patch_seconds.append(time.perf_counter() - start)
        logs.extend(log)
        return records, log
    start = time.perf_counter()
    with mock.patch.object(p, "apply_patches", side_effect=apply):
        config, _, _, records, corpus, critical = p._current_corpus_for_assembly()
    elapsed = time.perf_counter() - start
    evidence = {
        "critical_sha256": critical,
        "records_sha256": digest(asdict(row) for row in records),
        "patch_log_sha256": digest(logs),
        "units_sha256": digest(asdict(row) for row in corpus.units),
        "paragraphs_sha256": digest(asdict(row) for row in corpus.paragraphs),
        "paratext_sha256": digest(asdict(row) for row in corpus.paratext_paragraphs),
        "volumes_sha256": digest(asdict(row) for row in corpus.volumes),
        "coverage_sha256": digest([corpus.coverage]),
    }
    print(json.dumps({"algorithm": algorithm, "preparation_seconds": elapsed,
                      "patch_seconds": sum(patch_seconds), "records": len(records), "units": len(corpus.units),
                      "paragraphs": len(corpus.paragraphs), "applied_patches": len(logs),
                      "evidence": evidence}, ensure_ascii=False))


def main():
    with tempfile.TemporaryDirectory(prefix="patch-equivalence-benchmark-") as directory:
        root = Path(directory)
        config = json.loads((ROOT / "project.json").read_text(encoding="utf-8"))
        names = {"project.json", config["source_path"], config["patches_path"], config["cleaning_log_path"],
                 "data/source/baseline.json", "data/editorial/issues.tsv"}
        for name in names:
            target = root / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, target)
        results = []
        # Reverse the candidate pair on the second pass to balance run order.
        for algorithm in ("reference", "global-only", "line-anchor", "optimized", "optimized", "line-anchor"):
            start = time.perf_counter()
            result = subprocess.run([sys.executable, "-B", str(Path(__file__).resolve()),
                                     "--run", str(root), algorithm], capture_output=True,
                                    text=True, encoding="utf-8", check=True)
            result = json.loads(result.stdout)
            result["process_seconds_including_evidence_hashes"] = time.perf_counter() - start
            results.append(result)
        assert all(result["evidence"] == results[0]["evidence"] for result in results), "Actual source outputs or provenance differ"
        medians = {name: statistics.median(row["preparation_seconds"] for row in results if row["algorithm"] == name)
                   for name in ("reference", "global-only", "line-anchor", "optimized")}
        print(json.dumps({"results": results, "all_output_and_provenance_hashes_equal": True,
                          "median_preparation_seconds": medians,
                          "speedup_source_preparation": medians["reference"] / medians["optimized"],
                          "speedup_line_anchor_vs_global_count": medians["global-only"] / medians["line-anchor"],
                          "speedup_hit_row_incremental": medians["line-anchor"] / medians["optimized"]},
                         ensure_ascii=False, indent=2))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--run":
        run(Path(sys.argv[2]), sys.argv[3])
    else:
        main()
