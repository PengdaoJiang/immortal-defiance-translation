"""Read-only verification of this one-group proposal; never an M2 acceptance check."""
import copy
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(r".")
JOB = Path(__file__).resolve().parent
PJOB = ROOT / "build/cli-construction/resume-m2-3053-source-carrier-20261004-l/job-01"
P_ID = "01a105a2-10ab-7c23-b3e3-8748497b6fbe"
C_ID = "01a105b5-5386-7ca0-bf1c-113449b83734"
GROUP = "M2-SCREEN-L499B-0209"
ITEM = "NOM-003053"
checks = []
input_locks = {}


def digest(raw):
    return hashlib.sha256(raw).hexdigest().upper()


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def check(name, condition):
    assert condition, name
    checks.append(name)


def lock(path, expected=None):
    value = digest(path.read_bytes())
    if expected:
        check("SHA256 " + str(path.relative_to(ROOT)), value == expected.upper())
    input_locks[path.relative_to(ROOT).as_posix()] = value
    return value


def canonical(value):
    return digest(json.dumps(value, ensure_ascii=False, sort_keys=True,
                             separators=(",", ":")).encode("utf-8"))


def formatted(value):
    return digest((json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))


def first_event(path):
    with path.open("rb") as stream:
        raw = stream.readline()
    value = json.loads(raw)
    check("thread.started " + str(path.parent.name), value["type"] == "thread.started")
    return value["thread_id"], digest(raw)


plocks = read_json(PJOB / "artifact-locks.json")
lock(PJOB / "artifact-locks.json")
for entry in plocks["job_artifacts"]:
    lock(PJOB / entry["path"], entry["sha256"])
for entry in plocks["locked_local_reasoning_and_adjudication"]:
    lock(ROOT / entry["path"], entry["sha256"])
for entry in plocks["unchanged_input_locks"]:
    if entry["path"].startswith("build/"):
        lock(ROOT / entry["path"], entry["sha256_before_and_after"])

preq = read_json(PJOB / "request.json")
creq = read_json(JOB / "request.json")
pid, p_event_hash = first_event(PJOB / "stdout.jsonl")
cid, c_event_hash = first_event(JOB / "stdout.jsonl")
check("distinct real tasks", pid == P_ID and cid == C_ID and pid != cid)
check("P completed and request agrees", preq["status"] == "completed" and preq["exit_code"] == 0 and preq["task_id"] == pid)
check("P requested Luna/max", (preq["requested_model"], preq["requested_effort"]) == ("gpt-6-luna", "max"))
check("C requested Astra/xhigh", (creq["requested_model"], creq["requested_effort"]) == ("gpt-6-astra", "xhigh"))
lock(PJOB / "request.json")
# request.prompt_sha256 locks the host-expanded job prompt, not the short source.
lock(PJOB / "prompt.txt", preq["prompt_sha256"])
lock(JOB / "prompt.txt", creq["prompt_sha256"])
lock(Path(preq["prompt_path"]))
lock(Path(creq["prompt_path"]))
lock(ROOT / "AGENTS.md")

patch = read_json(JOB / "selection-corrected.patch.json")
ppatch = read_json(PJOB / "selection-proposal.patch.json")
base_path = ROOT / patch["input"]["path"]
lock(base_path, patch["input"]["sha256_before"])
base = read_json(base_path)
original_group = next(g for g in base["dispositions"] if g["group_id"] == GROUP)
check("single-member target", original_group["item_ids"] == [ITEM] and len(original_group["inherited_chain"]["members"]) == 1)
check("canonical before", canonical(original_group) == patch["input"]["target_group_sha256_before_canonical_sorted_json"])
check("scope and identity", patch["scope"] == ppatch["scope"] and patch["counter_review_task_id"] == cid and patch["reviewed_producer_task_id"] == pid)

prefix = "dispositions[group_id=" + GROUP + "]"
paths = [prefix + ".required_claim_ids",
         prefix + ".inherited_chain.members[item_id=" + ITEM + "].claim_ids",
         prefix + ".inherited_chain.members[item_id=" + ITEM + "].source_ids",
         prefix + ".in_book_interpretation", prefix + ".limits"]
check("exact five fields", [x["path"] for x in patch["changes"]] == paths)
check("P selection decisions retained", patch["changes"][:3] == ppatch["changes"][:3])
after = copy.deepcopy(base)
group = next(g for g in after["dispositions"] if g["group_id"] == GROUP)
member = group["inherited_chain"]["members"][0]
targets = [(group, "required_claim_ids"), (member, "claim_ids"), (member, "source_ids"),
           (group, "in_book_interpretation"), (group, "limits")]
for change, (container, field) in zip(patch["changes"], targets):
    check("exact before " + field, container[field] == change["before"])
    container[field] = copy.deepcopy(change["after"])

check("one group changed", [b["group_id"] for a, b in zip(base["dispositions"], after["dispositions"]) if a != b] == [GROUP])
undo = copy.deepcopy(after)
ug = next(g for g in undo["dispositions"] if g["group_id"] == GROUP)
um = ug["inherited_chain"]["members"][0]
utargets = [(ug, "required_claim_ids"), (um, "claim_ids"), (um, "source_ids"),
            (ug, "in_book_interpretation"), (ug, "limits")]
for change, (container, field) in zip(patch["changes"], utargets):
    container[field] = change["before"]
check("all other fields exactly unchanged", undo == base)
check("retained claim and source only", group["required_claim_ids"] == member["claim_ids"] == ["ZHOR-012903"] and member["source_ids"] == ["SRC-M2-L499B-030"])
check("new text not attributed verbatim to old C", all("本次来源收口C" in group[f] and "非旧C原文" in group[f] and "C成员行（原样）=" not in group[f] for f in ("in_book_interpretation", "limits")))
check("old rationale remains historical", group["rationale"] == original_group["rationale"])

# Independently reproduce the P prospective hashes without touching its proposal.
pafter = copy.deepcopy(base)
pg = next(g for g in pafter["dispositions"] if g["group_id"] == GROUP)
pm = pg["inherited_chain"]["members"][0]
for i, change in enumerate(ppatch["changes"]):
    if i < 3:
        container, field = [(pg, "required_claim_ids"), (pm, "claim_ids"), (pm, "source_ids")][i]
        check("P before " + field, container[field] == change["before"])
        container[field] = change["after"]
    else:
        field = ["in_book_interpretation", "limits"][i - 3]
        check("P unique fragment " + field, pg[field].count(change["before"]) == 1)
        pg[field] = pg[field].replace(change["before"], change["after"])
check("P prospective whole file", formatted(pafter) == ppatch["input"]["sha256_hypothetical_after_exact_existing_json_format"])
check("P prospective target group", canonical(pg) == ppatch["input"]["target_group_sha256_after_canonical_sorted_json"])

origins = ROOT / "build/cli-construction/root-m2-combined-20261004-m/nomenclature/chinese-origins.tsv"
sources = ROOT / "build/cli-construction/root-m2-combined-20261004-m/research/sources.tsv"
items = ROOT / "build/cli-construction/root-m2-combined-20261004-m/nomenclature/items.tsv"
lock(items)
row_locks = {}
for file, identifiers in [(origins, ["ZHOR-012902", "ZHOR-012903"]), (sources, ["SRC-M2-L499B-029", "SRC-M2-L499B-030"]), (items, [ITEM])]:
    for identifier in identifiers:
        rows = [line for line in file.read_bytes().splitlines(keepends=True) if line.startswith((identifier + "\t").encode())]
        check("one raw row " + identifier, len(rows) == 1)
        row_locks[identifier] = digest(rows[0])
with origins.open(encoding="utf-8-sig", newline="") as stream:
    id_to_source = {r["claim_id"]: r["source_id"] for r in csv.DictReader(stream, delimiter="\t")}
ref_counts = {}
for label, obj in [("before", base), ("after", after)]:
    selected = {claim for g in obj["dispositions"] for claim in g.get("required_claim_ids", [])}
    member_sources = [s for g in obj["dispositions"] for m in g.get("inherited_chain", {}).get("members", []) for s in m.get("source_ids", [])]
    ref_counts[label] = {"selected_claims_using_029": sorted(c for c in selected if id_to_source.get(c) == "SRC-M2-L499B-029"), "member_source_029_count": member_sources.count("SRC-M2-L499B-029")}
check("029 exits selected required claims and member sources", ref_counts["before"] == {"selected_claims_using_029": ["ZHOR-012902"], "member_source_029_count": 1} and ref_counts["after"] == {"selected_claims_using_029": [], "member_source_029_count": 0})

critical = ROOT / "build/zh-critical.txt"
paragraphs = ROOT / "build/manifests/paragraphs.jsonl"
lock(critical, "D7587CC49EF6DF29944F00F8FA821E2333D02A842CB28B13CF98A38037958D00")
lock(paragraphs, "86572BC3DFF9B2AE4E7BAECEB4906BBE2F93E4B9FA67DB209E07F6AD9DBB6FDB")
lock(ROOT / "data/nomenclature/discovery/r1-20261004-buddhist-bounded.counter-review.md", "412E6DB380F8D036864512BCBAAC85968C039741DE573C3929BEE4AE0B4DAB7D")
anchors = {}
critical_text = critical.read_text(encoding="utf-8")
with paragraphs.open(encoding="utf-8") as stream:
    for raw in stream:
        if '"SU-001600"' not in raw:
            continue
        row = json.loads(raw)
        if 35 <= row["ordinal"] <= 56:
            check("paragraph " + row["paragraph_id"], digest(row["zh_critical"].encode()) == row["critical_sha256"] and row["zh_critical"] in critical_text)
            anchors[row["paragraph_id"]] = row["critical_sha256"]
check("exact anchor", anchors[patch["scope"]["anchor"]] == patch["scope"]["anchor_sha256"])
check("22-paragraph reading window", len(anchors) == 22)
for rel, value in input_locks.items():
    check("unchanged on reread " + rel, digest((ROOT / rel).read_bytes()) == value)

result = {
    "schema_version": 1,
    "status": "read-only mechanical checks passed; literary disposition is in counter-review.md; not M2 acceptance",
    "producer_task_id": pid, "counter_review_task_id": cid,
    "thread_started_line_sha256": {"P": p_event_hash, "C": c_event_hash},
    "input_locks": input_locks,
    "target_raw_row_sha256_including_line_ending": row_locks,
    "d758_read_window_paragraph_sha256": anchors,
    "changed_group_ids": [GROUP], "changed_fields": paths,
    "global_scan_limit": "Mechanical ID/reference counts and structural equality only; no additional literary reading or review of other groups.",
    "source_029_current_reference_counts": ref_counts,
    "corrected_prospective_locks": {"whole_input_dispositions_json_indent2_plus_LF": formatted(after), "target_group_canonical_sorted_compact_json": canonical(group)},
    "unchanged_claim_and_source_tables": True,
    "member_projection": "left as input history; root must recompute from its real merged candidate and attach current P/C/A",
    "writes_by_this_script": [],
    "checks": checks,
}
print(json.dumps(result, ensure_ascii=False, indent=2))
