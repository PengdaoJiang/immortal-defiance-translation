"""Single actual invocation recorder; all installation uses the standard pipeline."""
from __future__ import annotations

import datetime as dt
import hashlib
import json
from pathlib import Path
import sys
import traceback

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
import novel_pipeline as pipeline

BUNDLE = ROOT / "build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/m5-new16-m3-install-ready-20261025"
REPORT = Path(__file__).with_suffix(".json")


def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def identity(path):
    raw = path.read_bytes()
    return {"sha256": hashlib.sha256(raw).hexdigest().upper(), "bytes": len(raw)}


def json_extra(value):
    if isinstance(value, (dt.datetime, dt.date)):
        return value.isoformat()
    if isinstance(value, Path):
        return value.resolve().relative_to(ROOT).as_posix()
    raise TypeError(f"Unsupported actual result value: {type(value).__name__}")


def persist(record):
    # Retain the complete returned value, including datetime-bearing receipt maps.
    serializable = json.loads(json.dumps(record, ensure_ascii=False, default=json_extra))
    pipeline.write_json(REPORT, serializable)


if REPORT.exists():
    raise SystemExit("Actual invocation record already exists; inspect it, never replay.")

if identity(ROOT / "scripts/novel_pipeline.py")["sha256"] != "2799AB9A732A754378FE1B8BFDCEBF3AF1F143FADC5AAAC49FD1B645AC310EA2":
    raise SystemExit("Pipeline identity changed before actual call.")

bindings = json.loads((BUNDLE / "candidate-bindings.json").read_text(encoding="utf-8"))["bindings"]
if len(bindings) != 15:
    raise SystemExit("Expected exact 15 candidate bindings.")
for name, count in (("input-locks.json", 46), ("output-locks.json", 9)):
    entries = json.loads((BUNDLE / name).read_text(encoding="utf-8"))["files"]
    if len(entries) != count:
        raise SystemExit(f"Unexpected lock count: {name}")
    for item in entries:
        actual = identity(ROOT / item["path"])
        if actual["sha256"] != item["sha256"] or actual["bytes"] != item["bytes"]:
            raise SystemExit(f"Changed exact input: {item['path']}")
for item in bindings:
    if identity(ROOT / item["storage_path"])["sha256"] != item["sha256"]:
        raise SystemExit(f"Changed binding: {item['path']}")

formal_paths = [ROOT / item["path"] for item in bindings] + [
    pipeline.TASK_RECEIPTS_PATH, pipeline.M2_NOMENCLATURE_SNAPSHOT_PATH,
    pipeline.M3_NAMING_SNAPSHOT_PATH, pipeline.PILOT_APPROVAL_PATH,
    pipeline.STYLE_FREEZE_PATH, pipeline.GATE_PATH,
]
if len(set(formal_paths)) != 21:
    raise SystemExit("Expected 21 distinct formal before/after paths.")

record = {
    "task_id": "01a0b8cd-4168-7bb2-a7fd-afa33b150d85",
    "operation": "actual standard assemble_m3_naming_system",
    "scope_id": "M3-N2N4-M5-NEW16-20261024",
    "started_at": now(),
    "state": "started; no result asserted",
    "candidate_bindings": identity(BUNDLE / "candidate-bindings.json"),
    "successor_registry": identity(BUNDLE / "successor-registry.tsv"),
    "pipeline": identity(ROOT / "scripts/novel_pipeline.py"),
    "before_files": {p.relative_to(ROOT).as_posix(): identity(p) for p in formal_paths},
}
persist(record)
print("Actual M3 transaction started; complete result will be saved.", flush=True)
try:
    result = pipeline.assemble_m3_naming_system(
        BUNDLE / "data",
        successor_registry_path=BUNDLE / "successor-registry.tsv",
        candidate_bindings=bindings,
    )
except BaseException as exc:
    record.update(state="raised", finished_at=now(), exception_type=type(exc).__name__,
                  exception=str(exc), traceback=traceback.format_exc(),
                  exception_report=getattr(exc, "report", None))
    record["after_files"] = {p.relative_to(ROOT).as_posix(): identity(p) for p in formal_paths}
    persist(record)
    print(json.dumps({"state": record["state"], "exception": str(exc),
                      "record": REPORT.relative_to(ROOT).as_posix()}, ensure_ascii=False), flush=True)
    raise
else:
    record.update(state="returned", finished_at=now(), actual_result=result)
    record["after_files"] = {p.relative_to(ROOT).as_posix(): identity(p) for p in formal_paths}
    persist(record)
    print(json.dumps({"state": record["state"], "valid": result.get("valid"),
                      "accepted_m3_batches": result.get("accepted_m3_batches"),
                      "m3_batch_total": result.get("m3_batch_total"),
                      "errors": len(result.get("errors", [])),
                      "warnings": len(result.get("warnings", [])),
                      "formal_write_count": result.get("formal_write_count"),
                      "record": REPORT.relative_to(ROOT).as_posix()}, ensure_ascii=False), flush=True)
