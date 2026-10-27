"""Read-only byte/identity/anchor checks. No generation, installation or literary ruling."""

import argparse
import csv
import hashlib
import json
from pathlib import Path
import re


def digest(data):
    return hashlib.sha256(data).hexdigest().upper()


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def first_identity(path):
    with path.open(encoding="utf-8-sig") as stream:
        event = json.loads(next(stream))
    assert event["type"] == "thread.started", str(path)
    return event["thread_id"]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--preflight", action="store_true")
    args = parser.parse_args()
    job = Path(__file__).resolve().parent
    root = job.parents[3]
    manifest = read_json(job / "input-locks.json")
    groups = ("locks", "historical_read_scope_locks_hash_only", "protected_prestate_hash_only")
    input_count = 0
    for group in groups:
        for lock in manifest[group]:
            assert digest((root / lock["path"]).read_bytes()) == lock["sha256"], lock["path"]
            input_count += 1

    cj = root / "build/cli-construction/m3-artifacts-minimum-chinese-local-20261007-cj/job-01"
    cv = root / "build/cli-construction/m3-four-ready-downstream-counters-20261007-cv/job-01"
    upstream = read_json(cj / "proposed-local-repair.json")
    counter = read_json(cv / "delta-dispositions.json")
    payload = read_json(job / "proposed-two-notes.json")
    own_id = first_identity(job / "stdout.jsonl")
    assert own_id == payload["producer_task_id"]
    assert first_identity(cj / "stdout.jsonl") == upstream["producer_task_id"]
    assert first_identity(cv / "stdout.jsonl") == counter["counter_reviewer_task_id"]
    assert len({own_id, upstream["producer_task_id"], counter["counter_reviewer_task_id"]}) == 3

    changes = payload["item_note_changes"]
    assert [x["item_id"] for x in changes] == ["NOM-001793", "NOM-002290"]
    with (root / "data/nomenclature/items.tsv").open(encoding="utf-8-sig", newline="") as stream:
        formal = {row["item_id"]: row for row in csv.DictReader(stream, delimiter="\t")
                  if row["item_id"] in {x["item_id"] for x in changes}}
    all_basis = set()
    delta_count = 0
    for change in changes:
        item_id = change["item_id"]
        p = next(x for x in upstream["item_note_changes"] if x["item_id"] == item_id)
        c = next(x for x in counter["item_note_reviews"]
                 if x["review_id"] == change["upstream_delta_id"])
        assert c["reviewed_delta"] == p
        assert change["field"] == "notes"
        assert change["old_value"].encode() == formal[item_id]["notes"].encode() == p["old_value"].encode()
        assert change["cj_proposed_old_value"].encode() == p["new_value"].encode()
        candidate = change["cj_proposed_old_value"].encode()
        for delta in change["exact_successor_delta"]:
            before, after = delta["old_text"].encode(), delta["new_text"].encode()
            assert candidate.count(before) == delta["occurrences"] == 1
            candidate = candidate.replace(before, after, 1)
            delta_count += 1
        assert candidate == change["new_value"].encode(), item_id
        all_basis.update(change["basis"])

    evidence = (job / "source-evidence.md").read_text(encoding="utf-8")
    pattern = (r"^### (SU-\d{6}-P\d{4})\n"
               r"manifest_line: (\d+); source_line: (\d+)\n"
               r"critical_sha256: ([A-F0-9]{64})\n```text\n([^\n]*)\n```$")
    excerpts = re.findall(pattern, evidence, flags=re.MULTILINE)
    wanted = {"SU-000279-P0058"}
    wanted.update(f"SU-000772-P{i:04d}" for i in range(31, 38))
    wanted.update(f"SU-000780-P{i:04d}" for i in range(67, 78))
    assert len(excerpts) == len(wanted) == 19
    assert {x[0] for x in excerpts} == wanted
    located = {}
    with (root / "build/manifests/paragraphs.jsonl").open(encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, 1):
            row = json.loads(line)
            if row["paragraph_id"] in wanted | all_basis:
                located[row["paragraph_id"]] = (line_number, row)
    assert set(located) == wanted | all_basis
    critical_bytes = (root / "build/zh-critical.txt").read_bytes()
    for anchor, manifest_line, source_line, sha, text in excerpts:
        line_number, row = located[anchor]
        data = text.encode("utf-8")
        assert line_number == int(manifest_line)
        assert row["source_line"] == int(source_line)
        assert data == row["zh_critical"].encode("utf-8")
        assert digest(data) == sha == row["critical_sha256"]
        assert critical_bytes.count(data) == 1, anchor
    for anchor in all_basis:
        row = located[anchor][1]
        assert digest(row["zh_critical"].encode("utf-8")) == row["critical_sha256"]

    subject_sha = digest((job / "proposed-two-notes.json").read_bytes())
    frozen_count = 0
    if not args.preflight:
        producer = (job / "producer.md").read_text(encoding="utf-8")
        assert re.findall(r"^subject_sha256: ([A-F0-9]{64})$", producer, re.MULTILINE) == [subject_sha]
        handoff = read_json(job / "handoff-locks.json")
        assert handoff["task_id"] == own_id
        assert handoff["subject_sha256"] == subject_sha
        assert handoff["canonical_input_manifest"]["sha256"] == digest((job / "input-locks.json").read_bytes())
        for lock in handoff["outputs"]:
            path = (job / lock["path"]).resolve()
            assert path.parent == job
            data = path.read_bytes()
            assert len(data) == lock["bytes"]
            assert digest(data) == lock["sha256"], lock["path"]
            frozen_count += 1

    print(json.dumps({
        "status": "byte-checks-pass",
        "input_and_protected_file_locks": input_count,
        "formal_old_values_and_cj_values": len(changes),
        "exact_replacements": delta_count,
        "source_excerpt_hashes_and_unique_critical_locations": len(excerpts),
        "listed_basis_anchors_located_and_hashed": len(all_basis),
        "current_and_historical_identity_records": 3,
        "frozen_output_locks": frozen_count,
        "input_manifest_sha256": digest((job / "input-locks.json").read_bytes()),
        "subject_sha256": subject_sha,
        "writes": 0,
        "literary_acceptance_checked": False
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
