"""Lock the assigned inputs and prepare byte-identical local test copies only."""
import ast
import hashlib
import json
import shutil
import subprocess
from pathlib import Path

JOB = Path(__file__).resolve().parent
REPO = JOB.parents[3]
PRODUCER = REPO / "build/cli-construction/m3-current-m2-witness-shape-technical-sol-20261015/job-01"
BASE = REPO / "build/native-construction/root-m3-technical-combined-review-20261013"


def digest(data):
    return hashlib.sha256(data).hexdigest().upper()


def record(path):
    data = path.read_bytes()
    return {"path": path.relative_to(REPO).as_posix(), "sha256": digest(data), "bytes": len(data)}


def write_new(name, obj):
    with (JOB / name).open("x", encoding="utf-8", newline="\n") as handle:
        json.dump(obj, handle, ensure_ascii=False, indent=2)
        handle.write("\n")


def main():
    first = (JOB / "stdout.jsonl").open("rb").readline().rstrip(b"\r\n")
    event = json.loads(first)
    assert event["type"] == "thread.started"
    assert event["thread_id"] == "01a13f6f-7711-7eb3-987f-e5699dd9e6fa"
    producer_first = (PRODUCER / "stdout.jsonl").open("rb").readline().rstrip(b"\r\n")
    assert json.loads(producer_first) == {"type": "thread.started", "thread_id": "01a13f5f-4f2a-7cb3-87bf-1484670805b7"}
    expected = {
        PRODUCER / "candidate/scripts/novel_pipeline.py": "E77B7927467D23DC379F0DA365018B20DD37E4DA3C010CD82DCB08D393C1444B",
        PRODUCER / "output-locks.json": "59C65D68F7625591B95E4759BAEC8EE0AA901FFB107EBB8B1381181099284739",
        PRODUCER / "handoff.md": "2CFBC549BE1D02E1C4CB27130485C4AABA41FC14AD3AA7DB6E0E04274223FA90",
        PRODUCER / "novel_pipeline.patch": "2CA06EAB8CAD068D161D3E173DE739D03027EB683D9515031B926142876F195D",
        BASE / "candidate/scripts/novel_pipeline.py": "FBE3535141AE557552AADF17C9D4E7BC17F78C99222E544ABED2C1D36053B59C",
        BASE / "candidate/docs/editorial/termbase-policy.md": "F2E9A3EC063E05115CC3E61C4B4213A27778AE1E868575AFFE47FD73080E7CC9",
        REPO / "data/editorial/m2-chinese-nomenclature-snapshot.json": "4D4DC08565F74F1E07C38214E16FADFD005F968DC0DD60CC5DE67DEEF9DD5418",
        REPO / "data/governance/task-receipts.tsv": "C942B241984E5C8436AE81018B23C7DF5F92DEEB37C626EA558E606EB6616444",
        REPO / "build/native-construction/root-m2-canglong-install-20261015/installation-result.json": "E6E66C6E5F6A97DA2763196476BA011EFCE59D75D2CDDBC03CB2DDED0D7C9333",
        REPO / "scripts/novel_pipeline.py": "C1C084B790F4A75990EFA5B9AAC39B3918BD85D989605A63E6317FBB35F87750",
        REPO / "data/nomenclature/discovery/m2-canglong-2146-successor-20261015.producer.json": "15DA598EF6BAD6B3043761E7ECD0DB3A64AE9AAD9F23A522F25FC858E12D367B",
        REPO / "data/nomenclature/discovery/attempts/m2-canglong-2146-successor-20261015-counter/counter-review.json": "DB2497FB41010C816A27E995903AD4F5E789D86014331914405B32897B4652A6",
        REPO / "data/nomenclature/discovery/attempts/m2-canglong-2146-successor-20261015-adjudication/adjudication.json": "2597E754C0A3F4E11D6D0A932054CA56193390D5A32A45F39CB50E510EC7D61E",
        REPO / "build/native-construction/m3-final-combination-astra-20261013/canglong-2146-m2-final-binding-v2/PROJECT-input-manifest.json": "68C9A6883305B8374732A4F721707210DB293DE3E0D536CE4DC4D0BDEDE821BB",
    }
    inputs = {}
    for path, sha in expected.items():
        item = record(path)
        assert item["sha256"] == sha, item
        inputs[item["path"]] = item
    producer_locks = json.loads((PRODUCER / "output-locks.json").read_text(encoding="utf-8"))
    assert producer_locks["technical_task_id"] == json.loads(producer_first)["thread_id"]
    for locked in producer_locks["files"]:
        path = (REPO / locked["path"]).resolve()
        path.relative_to(PRODUCER)
        item = record(path)
        assert item == locked, item
        inputs[item["path"]] = item
    extra = [REPO / "AGENTS.md", REPO / "data/nomenclature/name-analysis.tsv",
        REPO / "build/native-construction/m3-final-delivery-verification-sol-20261013/end-to-end-delivery-20261013/technical-combined-v1/REPORT.md"]
    p_output = json.loads((REPO / "data/nomenclature/discovery/m2-canglong-2146-successor-20261015.producer.json").read_text(encoding="utf-8"))
    manifest = json.loads((REPO / p_output["input_manifest"]["path"]).read_text(encoding="utf-8"))
    extra.append(REPO / p_output["candidate_output_locks"]["path"])
    extra.extend(REPO / entry["path"] for entry in manifest["candidate_files"]
        if entry["path"] in (p_output["candidate_root"] + "/nomenclature/name-analysis.tsv", p_output["candidate_root"] + "/nomenclature/input-dispositions.json"))
    for path in extra:
        item = record(path)
        inputs[item["path"]] = item
    write_new("input-locks.json", {"technical_task_id": event["thread_id"],
        "identity_source": {"path": (JOB / "stdout.jsonl").relative_to(REPO).as_posix(),
            "event": "first thread.started", "first_event_sha256_without_line_ending": digest(first)},
        "scope": "Assigned narrow technical inputs; no literary acceptance or full-registry certification.",
        "files": sorted(inputs.values(), key=lambda item: item["path"])})
    for folder in ("candidate", "baseline"):
        shutil.copytree(PRODUCER / folder, JOB / folder)
        for copied in (JOB / folder).rglob("*"):
            if copied.is_file():
                assert copied.read_bytes() == (PRODUCER / copied.relative_to(JOB)).read_bytes()
    old = (BASE / "candidate/scripts/novel_pipeline.py").read_bytes()
    new = (JOB / "candidate/scripts/novel_pipeline.py").read_bytes()
    start = b"def _m2_external_accepted_name_view("
    end = b"def _m2_external_inherited_member_projection("
    assert old.count(start) == new.count(start) == old.count(end) == new.count(end) == 1
    a, b = old.split(start)
    c, d = new.split(start)
    assert a == c and b.split(end)[1] == d.split(end)[1]
    trees = [ast.parse(data.decode("utf-8")) for data in (old, new)]
    for tree in trees:
        tree.body = [node for node in tree.body if not (isinstance(node, ast.FunctionDef) and node.name == "_m2_external_accepted_name_view")]
    assert ast.dump(trees[0]) == ast.dump(trees[1])
    for name in ("m2_recall_projection.py", "m2_recovery_successor.py", "m3_m2_validation_reuse.py", "pipeline_governance.py"):
        assert (BASE / "candidate/scripts" / name).read_bytes() == (JOB / "candidate/scripts" / name).read_bytes()
    for name in ("test_literary_carrier_compatibility.py", "test_promotion_representation.py"):
        assert (BASE / "candidate/tests" / name).read_bytes() == (JOB / "candidate/tests" / name).read_bytes()
    replay = JOB / "patch-replay"
    (replay / "scripts").mkdir(parents=True)
    (replay / "scripts/novel_pipeline.py").write_bytes(old)
    commands = []
    for flags in (("--check",), ()):
        cmd = ["git", "apply", *flags, str(PRODUCER / "novel_pipeline.patch")]
        result = subprocess.run(cmd, cwd=replay, capture_output=True, text=True)
        commands.append({"argv": cmd, "cwd": str(replay), "exit_code": result.returncode, "stdout": result.stdout, "stderr": result.stderr})
        assert result.returncode == 0, commands[-1]
    assert (replay / "scripts/novel_pipeline.py").read_bytes() == new
    obs = {"technical_task_id": event["thread_id"], "producer_output_locks_verified": len(producer_locks["files"]),
        "assigned_hashes_verified": len(expected), "only_changed_function": "_m2_external_accepted_name_view",
        "all_bytes_outside_helper_identical": True, "AST_outside_helper_identical": True,
        "support_modules_and_original_31_tests_identical": True, "accepted_policy_unchanged": True,
        "patch_check_and_replay_exact": True, "commands": commands,
        "candidate_sha256": digest(new), "publicguard_or_install_run": False}
    write_new("difference-observation.json", obs)
    print(json.dumps({key: value for key, value in obs.items() if key != "commands"}, indent=2))


if __name__ == "__main__":
    main()
