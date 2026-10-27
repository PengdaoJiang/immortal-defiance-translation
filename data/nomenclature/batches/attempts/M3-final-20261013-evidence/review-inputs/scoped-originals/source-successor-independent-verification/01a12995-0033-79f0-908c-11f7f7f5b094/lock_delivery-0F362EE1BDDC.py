import hashlib
import json
from pathlib import Path


TASK_ID = "01a12995-0033-79f0-908c-11f7f7f5b094"
JOB = Path(__file__).resolve().parents[1]
REPO = JOB.parents[3]
FROZEN = REPO / "build/cli-construction/m3-frozen-delivery-and-source-20261011-do/job-02/candidate"
REPRO = JOB / "candidate-reproduction-01"
FROZEN_LOCK_PATH = FROZEN / "handoff-locks.json"
LOCAL_LOCK_PATH = REPRO / "handoff-locks.json"


def digest(path):
    data = path.read_bytes()
    return hashlib.sha256(data).hexdigest().upper(), len(data)


def checked_record(path, label, root):
    full = root / path
    sha, size = digest(full)
    return {"path": str(path).replace("\\", "/"), "sha256": sha, "bytes": size, "role": label}


def check_entries(entries, root, label):
    for entry in entries:
        full = root / Path(entry["path"])
        sha, size = digest(full)
        if sha != entry["sha256"] or size != entry["bytes"]:
            raise RuntimeError(f"{label} lock mismatch: {entry['path']}")


frozen_lock_sha, frozen_lock_size = digest(FROZEN_LOCK_PATH)
frozen_lock = json.loads(FROZEN_LOCK_PATH.read_text(encoding="utf-8"))
check_entries(frozen_lock["inputs"], REPO, "frozen input")
check_entries(frozen_lock["outputs"], FROZEN, "frozen output")

local_lock_sha, local_lock_size = digest(LOCAL_LOCK_PATH)
local_lock = json.loads(LOCAL_LOCK_PATH.read_text(encoding="utf-8"))
check_entries(local_lock["outputs"], REPRO, "reproduction output")

direct_input_specs = [
    (Path("AGENTS.md"), "workspace instructions"),
    (Path("build/cli-construction/m3-frozen-delivery-and-source-20261011-do/job-02/candidate/delivery.md"), "frozen candidate delivery statement"),
    (Path("build/cli-construction/m3-frozen-delivery-and-source-20261011-do/job-02/candidate/handoff-locks.json"), "frozen candidate input/output lock"),
    (Path("build/cli-construction/m3-frozen-delivery-and-source-20261011-do/job-02/prepare_source_candidate.py"), "frozen preparation script; local copy differs only at TASK_ID"),
    (Path("仙逆.txt"), "immutable Chinese baseline"),
    (Path("data/editorial/patches.json"), "current formal patch ledger"),
    (Path("build/zh-critical.txt"), "current formal critical text"),
    (Path("build/manifests/paragraphs.jsonl"), "current formal paragraph manifest"),
    (Path("build/manifests/source-units.jsonl"), "current formal source-unit manifest"),
    (Path("data/editorial/m2-chinese-nomenclature-snapshot.json"), "read-only M2 snapshot"),
    (Path("scripts/novel_pipeline.py"), "unchanged standard source pipeline"),
]
direct_inputs = [checked_record(p, role, REPO) for p, role in direct_input_specs]

outputs = []
for entry in local_lock["outputs"]:
    full = REPRO / Path(entry["path"])
    sha, size = digest(full)
    outputs.append({
        "path": (Path("candidate-reproduction-01") / Path(entry["path"])).as_posix(),
        "sha256": sha,
        "bytes": size,
        "role": "mechanically reproduced candidate output",
    })

local_artifacts = [
    (Path("verification.md"), "independent mechanical verification report"),
    (Path("prepare_source_candidate.py"), "local reproduction script; TASK_ID-only adaptation"),
    (Path("build/verify_candidate.py"), "task-specific deterministic verification code"),
    (Path("build/lock_delivery.py"), "task-specific input/output lock writer"),
    (Path("build/verification-results.json"), "read-only verification result"),
    (Path("build/patch-diff.json"), "exact patch and source-line differences"),
    (Path("build/source-unit-manifest-diff.json"), "exact source-unit manifest differences"),
]
for path, role in local_artifacts:
    sha, size = digest(JOB / path)
    outputs.append({"path": path.as_posix(), "sha256": sha, "bytes": size, "role": role})

groups = {
    "measures": 4,
    "persons": 14,
    "species": 4,
    "organizations": 4,
    "canglong-three": 2,
    "container-670": 1,
    "camp-1518": 1,
}

handoff = {
    "schema_version": 1,
    "task_id": TASK_ID,
    "identity_source": "this job's stdout.jsonl first thread.started.thread_id",
    "role": "independent mechanical verification of frozen M3 Chinese-source candidate",
    "status": "mechanically_verified_with_inherited_manifest_hash_differences_recorded",
    "accepted": False,
    "formal_installation": False,
    "formal_receipt_created": False,
    "new_literary_adjudication": False,
    "main_task_retains_formal_merge": True,
    "candidate_root": "build/cli-construction/m3-frozen-delivery-and-source-20261011-do/job-02/candidate/",
    "candidate_delivery": {
        "path": "build/cli-construction/m3-frozen-delivery-and-source-20261011-do/job-02/candidate/delivery.md",
        **{k: v for k, v in checked_record(Path("build/cli-construction/m3-frozen-delivery-and-source-20261011-do/job-02/candidate/delivery.md"), "frozen delivery", REPO).items() if k in ("sha256", "bytes")},
    },
    "candidate_handoff_lock": {
        "path": "build/cli-construction/m3-frozen-delivery-and-source-20261011-do/job-02/candidate/handoff-locks.json",
        "sha256": frozen_lock_sha,
        "bytes": frozen_lock_size,
    },
    "candidate_hashes": {
        "patches": frozen_lock["candidate_patch_ledger_sha256"],
        "critical": frozen_lock["candidate_critical_sha256"],
        "paragraphs": frozen_lock["candidate_paragraph_manifest_sha256"],
        "source_units": frozen_lock["candidate_source_unit_manifest_sha256"],
    },
    "source_patch_count": 30,
    "source_patch_groups": groups,
    "preparer_script": {
        "path": "build/cli-construction/m3-frozen-delivery-and-source-20261011-do/job-02/prepare_source_candidate.py",
        "sha256": "7449A0F12D013B138625BC91C68513B7B2489D599A1C34A318778CA393C71C46",
        "local_copy_path": "prepare_source_candidate.py",
        "local_copy_sha256": digest(JOB / "prepare_source_candidate.py")[0],
        "adaptation": "only line 21 TASK_ID changed; -B run used explicit job-local output root candidate-reproduction-01",
    },
    "frozen_lock_verification": {
        "lock_path": "build/cli-construction/m3-frozen-delivery-and-source-20261011-do/job-02/candidate/handoff-locks.json",
        "inputs_verified": len(frozen_lock["inputs"]),
        "outputs_verified": len(frozen_lock["outputs"]),
        "mismatches": 0,
        "inherited_inputs": frozen_lock["inputs"],
        "inherited_outputs": frozen_lock["outputs"],
    },
    "reproduction": {
        "root": "candidate-reproduction-01/",
        "handoff_lock_sha256": local_lock_sha,
        "handoff_lock_bytes": local_lock_size,
        "outputs_verified": len(local_lock["outputs"]),
        "output_files": local_lock["outputs"],
    },
    "inputs": direct_inputs,
    "outputs": outputs,
    "handoff_self_lock": "excluded because a file cannot contain its own final hash; see build/input-output-hash-lock.json",
}

handoff_path = JOB / "handoff-locks.json"
handoff_path.write_text(json.dumps(handoff, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
handoff_sha, handoff_size = digest(handoff_path)

io_lock = {
    "schema_version": 1,
    "task_id": TASK_ID,
    "identity_source": handoff["identity_source"],
    "inputs": direct_inputs,
    "inherited_frozen_candidate_lock": {
        "path": handoff["candidate_handoff_lock"]["path"],
        "sha256": frozen_lock_sha,
        "bytes": frozen_lock_size,
        "verified_input_count": len(frozen_lock["inputs"]),
        "verified_output_count": len(frozen_lock["outputs"]),
    },
    "outputs": outputs + [{
        "path": "handoff-locks.json",
        "sha256": handoff_sha,
        "bytes": handoff_size,
        "role": "job handoff and inherited input/output locks",
    }],
    "self_lock": "excluded because a file cannot contain its own final hash",
}
io_path = JOB / "build/input-output-hash-lock.json"
io_path.write_text(json.dumps(io_lock, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
print(json.dumps({
    "task_id": TASK_ID,
    "frozen_inputs_verified": len(frozen_lock["inputs"]),
    "frozen_outputs_verified": len(frozen_lock["outputs"]),
    "reproduction_outputs_verified": len(local_lock["outputs"]),
    "handoff_sha256": handoff_sha,
    "input_output_lock_sha256": digest(io_path)[0],
    "locked_outputs": len(outputs),
}, ensure_ascii=False))
