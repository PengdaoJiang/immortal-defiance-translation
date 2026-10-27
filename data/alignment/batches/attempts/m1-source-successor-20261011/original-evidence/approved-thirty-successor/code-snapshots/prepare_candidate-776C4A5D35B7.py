"""本次有限M1候选的隔离生成；标准函数原样，拒绝冻结后写入。"""
import csv
import io
import json
import sys
from collections import Counter, defaultdict
from copy import deepcopy
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path

sys.dont_write_bytecode = True
JOB = Path(__file__).resolve().parents[1]
REPO = Path(r".")
EXPECTED_JOB = REPO / "build/cli-construction/m1-approved-thirty-successor-20261011-dx/job-01"
assert JOB == EXPECTED_JOB.resolve()
sys.path.insert(0, str(REPO))
from scripts import novel_pipeline as p

TAG = "m3-thirty-20261011"
BASE = f"data/alignment/carryover/{TAG}"
OLD = "data/alignment/carryover/m3-local-three-20261006"
DO = "build/cli-construction/m3-frozen-delivery-and-source-20261011-do/job-02/candidate"
TASK = "01a129a8-9256-7811-967e-c3102c924add"
OLD_CRITICAL = "B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0"
NEW_CRITICAL = "D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A"
PATCH_HASH = "EDEE72D5AE94D31E4DEF6242BD83AC677088E9AA59F22135D3B976ED4B653586"
PIPE_HASH = "B614575A80AB01119019D0C228A26513F5DC1909D8489F4886DADA2D937E761A"
HOST_NAMES = {"prompt.txt", "request.json", "request.json.tmp", "stdout.jsonl", "stderr.log", "result.md"}
inputs = {}


def digest(path):
    return p.sha256_bytes(path.read_bytes())


def readj(path):
    return json.loads(path.read_text(encoding="utf-8"))


def readtsv(path):
    with path.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t")
        return list(reader.fieldnames), list(reader)


def target(rel):
    assert not (JOB / "handoff-locks.json").exists(), "冻结后禁止写入"
    out = (JOB / rel).resolve()
    out.relative_to(JOB)
    assert out != JOB and out.name not in HOST_NAMES
    out.parent.mkdir(parents=True, exist_ok=True)
    assert out.parent.resolve().is_relative_to(JOB)
    return out


def writej(rel, data, canonical=False):
    if canonical:
        target(rel).write_bytes(json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8"))
    else:
        p.write_json(target(rel), data)


def writejl(rel, rows):
    p.write_jsonl(target(rel), rows)


def writetsv(rel, header, rows):
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=header, delimiter="\t", lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    target(rel).write_bytes(stream.getvalue().encode("utf-8"))


def lock(rel, expected=None, purpose="直接只读依赖"):
    f = (REPO / rel).resolve()
    f.relative_to(REPO)
    got = digest(f)
    if expected is not None:
        assert got == expected, (rel, expected, got)
    if rel in inputs:
        assert inputs[rel]["sha256"] == got, ("读取期间漂移", rel)
    inputs[rel] = {"path": rel, "sha256": got, "bytes": f.stat().st_size, "purpose": purpose}
    return inputs[rel]


def say(data):
    print(json.dumps(data, ensure_ascii=False), flush=True)


def fields(a, b):
    return [k for k in sorted(set(a) | set(b)) if a.get(k) != b.get(k)]


def narrow_delta(old, new):
    start = 0
    while start < min(len(old), len(new)) and old[start] == new[start]:
        start += 1
    end_old, end_new = len(old), len(new)
    while end_old > start and end_new > start and old[end_old - 1] == new[end_new - 1]:
        end_old -= 1
        end_new -= 1
    return {"start_codepoint_0": start, "old_end_exclusive": end_old, "new_end_exclusive": end_new,
            "old": old[start:end_old], "new": new[start:end_new]}


def nested_values(obj):
    yield obj
    if isinstance(obj, dict):
        for value in obj.values():
            yield from nested_values(value)
    elif isinstance(obj, list):
        for value in obj:
            yield from nested_values(value)


def lock_artifact_links(document):
    for value in nested_values(document):
        if not isinstance(value, dict):
            continue
        for path_key, hash_key in (("path", "sha256"), ("mapping_path", "mapping_sha256")):
            rel, sha = value.get(path_key), value.get(hash_key)
            if isinstance(rel, str) and isinstance(sha, str) and (REPO / rel).is_file():
                lock(rel, sha, "旧锁稿直接引用；机器核锁，不转署全文阅读")


def main():
    assert not (JOB / "handoff-locks.json").exists()
    with (JOB / "stdout.jsonl").open(encoding="utf-8") as f:
        first_line = f.readline()
    first = json.loads(first_line)
    assert first == {"type": "thread.started", "thread_id": TASK}
    assert p.is_canonical_codex_task_id(TASK)
    writej(f"{BASE}/identity.json", {"task_id": TASK, "source": "本job stdout.jsonl首条thread.started",
           "event": first, "event_text_sha256": p.sha256_text(first_line.rstrip("\r\n")),
           "environment_identity_used": False})
    fixed = {
        "scripts/novel_pipeline.py": PIPE_HASH,
        "仙逆.txt": "0C71420FC041FAF60FF23CC4A1C10AB98A862BE243BC27D5F9CAB802F92012D3",
        "data/editorial/patches.json": "7A44AE5DE77FC6EAD45235B8E885F72B08D7EE810AD1F063808ECFCFF01CF4CA",
        "build/zh-critical.txt": OLD_CRITICAL,
        "data/governance/task-receipts.tsv": "5DCE6C7B54644F84F6F428B317549E92C8652B0158B233AC29C53A74366C8FC9",
        f"{DO}/handoff-locks.json": "18587319442054AEBC3B63510798B91E9FCA5E974217B28032966409533CBA5E",
        f"{DO}/candidate-patches.json": PATCH_HASH,
    }
    for rel, sha in fixed.items():
        lock(rel, sha)
    for rel in ["AGENTS.md", "project.json", "data/governance/schema.md", "data/alignment/zh-review.tsv",
                "scripts/pipeline_governance.py", "scripts/m3_m2_validation_reuse.py", "scripts/m2_recall_projection.py",
                "data/editorial/gate.json", "data/editorial/milestones.json",
                *p.M1_ALIGNMENT_INPUT_PATHS]:
        lock(rel)
    do_handoff = readj(REPO / DO / "handoff-locks.json")
    for ref in do_handoff["inputs"]:
        lock(ref["path"], ref["sha256"], "DO声明直接输入核锁；未据此声称全部文学阅读")
    for ref in do_handoff["outputs"]:
        lock(f"{DO}/{ref['path']}", ref["sha256"], "DO冻结输出核锁")
    lock(str(Path(DO).parent.as_posix()) + "/" + do_handoff["preparer_script"]["path_from_job_root"],
         do_handoff["preparer_script"]["sha256"], "DO脚本只核锁，未运行")
    for name in ["producer.md", "inheritance.md", "counter-review.md", "adjudication.md", "exact-diff.json",
                 "scope-inheritance.jsonl", "unresolvable-inheritance.json", "batch-index.json"]:
        lock(f"{OLD}/{name}", purpose="三字旧链直接继承证据")
    lineage = readj(REPO / DO / "source-patch-lineage.json")
    source_entries = lineage["patches"]
    impact = readj(REPO / DO / "source-version-impact.json")
    assert len(source_entries) == 30
    assert Counter(x["package"] for x in source_entries) == impact["patches_by_package"]
    assert len({x["stable_source_unit_id"] for x in source_entries}) == 29
    original_patches = readj(REPO / "data/editorial/patches.json")
    candidate_patches = readj(REPO / DO / "candidate-patches.json")
    assert candidate_patches["patches"][:len(original_patches["patches"])] == original_patches["patches"]
    added = candidate_patches["patches"][len(original_patches["patches"]):]
    assert added == [x["candidate_patch_record"] for x in source_entries]
    assert len(original_patches["patches"]) == 403 and len(added) == 30
    for entry in source_entries:
        assert len({entry[k] for k in ("producer_task_id", "counter_task_id", "adjudicator_task_id")}) == 3
        for name in ("proposal", "anchor", "counter_review", "adjudication"):
            lock(entry[name + "_path"], entry[name + "_sha256"], "实际采用源修P/C/A或精确载荷")
        proposal = readj(REPO / entry["proposal_path"])
        original = entry["original_producer_proposal_record"]
        if entry["package"] == "canglong-three":
            raw = next(x for x in proposal["proposals"] if x["proposal_id"] == entry["patch_id"])
            assert raw == entry["p_anchor_record"]
            assert (raw["old"], raw["new"], raw["baseline_source_line"], raw["reason"]) == (
                original["expected"], original["replacement"], original["source_line"], original["reason"])
        else:
            assert original in list(nested_values(proposal)), ("原P载荷不符", entry["patch_id"])
        anchor = readj(REPO / entry["anchor_path"])
        assert entry["p_anchor_record"] in list(nested_values(anchor)), ("原P锚不符", entry["patch_id"])
        a, b = original, entry["candidate_patch_record"]
        assert {k: v for k, v in a.items() if k not in {"status", "reason"}} == {
            k: v for k, v in b.items() if k not in {"status", "reason"}}
    for name in ["source-patch-lineage.json", "source-version-impact.json", "delivery.md", "non-source-dispositions.json"]:
        out = name.replace(".json", ".inherited.json").replace(".md", ".inherited.md")
        target(f"{BASE}/{out}").write_bytes((REPO / DO / name).read_bytes())
    container = next(x for x in source_entries if x["package"] == "container-670")
    atext = (REPO / container["adjudication_path"]).read_text(encoding="utf-8")
    exact_reason = next(line[2:] for line in atext.splitlines() if line.startswith("> SU-000666-"))
    do_reason = container["candidate_patch_record"]["reason"]
    assert do_reason != exact_reason
    assert do_reason.replace("‘", "“").replace("’", "”") == exact_reason
    writej(f"{BASE}/projection-observations.json", {
        "sourcepatch_execution_conflicts_found": [],
        "reason_exact_byte_differences": [{
            "patch_id": container["patch_id"], "field": "reason", "direct_adjudication_path": container["adjudication_path"],
            "adjudication_exact_reason": exact_reason, "do_candidate_reason": do_reason,
            "differing_characters": [{"index_0": i, "adjudication": a, "do": b}
                for i, (a, b) in enumerate(zip(exact_reason, do_reason)) if a != b],
            "disposition": "按任务保留EDEE候选；公开报告引号差异，准确定位和语义不变；不声称逐字相同，不代C/A作最终接受"}],
        "other_reasons": "DO是理由压缩表示，完整A与P/C锁随输入保留，不以压缩理由替代其限度",
        "dr_verification": "在途，未消费其结果或署属"})

    rh, registry = readtsv(REPO / "data/governance/task-receipts.tsv")
    raw_receipts_by_id = {row["receipt_id"]: row for row in registry}
    assert not any(row["receipt_id"].startswith("RCP-20261011-") for row in registry)
    zhhead, oldrows = readtsv(REPO / "data/alignment/zh-review.tsv")
    rows_before = {row["scope_id"]: row for row in oldrows}
    assert len(oldrows) == 2093 and Counter(r["review_status"] for r in oldrows) == {"approved": 2036, "unresolvable": 57}
    selected_ids = {r[k] for r in oldrows for k in ("producer_receipt_id", "review_receipt_id", "adjudication_receipt_id")}
    selected = [r for r in registry if r["receipt_id"] in selected_ids]
    assert len(selected) == 546
    writetsv(f"{BASE}/accepted-receipts.inherited.tsv", rh, selected)
    for row in selected:
        lock(row["output_path"], row["output_sha256"], "现行真实M1原链输出")
    receipts_old = p.validate_task_receipts()
    assert receipts_old["valid"], receipts_old["errors"][:10]
    config = p.load_config()
    p.validate_baseline_manifest(config)
    _, _, lines, stats = p.read_and_validate_baseline(config)
    records_before, log_before = p.apply_patches(lines, config)
    corpus_before = p.segment_corpus(records_before, lines, config)
    oldcritical = ("\r\n".join(r.text for r in records_before) + "\r\n").encode("utf-8")
    assert p.sha256_bytes(oldcritical) == OLD_CRITICAL
    scopes_before = {x["scope_id"]: x for x in p.chinese_alignment_scopes(corpus_before)}
    assert all(all(rows_before[sid][k] == v for k, v in scope.items()) for sid, scope in scopes_before.items())
    units_before = {u.source_unit_id: asdict(u) for u in corpus_before.units}
    old_unit_rows = [json.loads(line) for line in (REPO / "build/manifests/source-units.jsonl").read_text(encoding="utf-8").splitlines()]
    unit_discrepancies = []
    for row in old_unit_rows:
        standard = units_before[row["source_unit_id"]]
        changed = fields(row, standard)
        if changed:
            assert changed == ["critical_sha256"]
            unit_discrepancies.append({"scope_id": row["source_unit_id"], "root_derived_manifest_value": row["critical_sha256"],
                "standard_B571_value": standard["critical_sha256"], "current_governed_value": rows_before[row["source_unit_id"]]["source_critical_sha256"],
                "old_receipt_ids": [rows_before[row["source_unit_id"]][k] for k in ("producer_receipt_id", "review_receipt_id", "adjudication_receipt_id")]})
    assert [r["scope_id"] for r in unit_discrepancies] == ["SU-000169", "SU-000289", "SU-000298"]
    for x in unit_discrepancies:
        assert x["standard_B571_value"] == x["current_governed_value"]
    old_three = readj(REPO / OLD / "exact-diff.json")
    assert old_three["critical_candidate"] == OLD_CRITICAL
    three_patch_ids = ["PATCH-M1-M3-0079-L9017", "PATCH-M1-M3-0079-L17889", "PATCH-M1-M3-0079-L18517"]
    assert all(sum(q["patch_id"] == key for q in original_patches["patches"]) == 1 for key in three_patch_ids)
    writej(f"{BASE}/old-three-manifest-discrepancy.json", {
        "discrepancies": unit_discrepancies, "root_manifest_lock": inputs["build/manifests/source-units.jsonl"],
        "prior_three_patches_already_in_base": three_patch_ids, "new_patch_count_from_this_discrepancy": 0,
        "standard_before_critical_sha256": OLD_CRITICAL, "prior_three_exact_diff_lock": inputs[f"{OLD}/exact-diff.json"],
        "disposition": "旧派生清单差异保史；前态取标准B571重建与真实旧三字链，无新增修字"})
    batches = p.chinese_alignment_batches(corpus_before)
    assert len(batches) == 182
    before_manifests, old_chains = {}, {}
    for ordinal, batch in enumerate(batches, 1):
        bid = batch["batch_id"]
        old = rows_before[batch["scope_ids"][0]]
        # 继承原TSV字段，不能把验证器内部解析时间等运行态字段写回历史。
        chain = [raw_receipts_by_id[old[k]] for k in ("producer_receipt_id", "review_receipt_id", "adjudication_receipt_id")]
        assert all(r["stage"] == "M1" and r["scope_id"] == bid for r in chain)
        subject = p.chinese_alignment_batch_subject_sha256(batch["scope_ids"], rows_before)
        kwargs = dict(producer_receipt_id=chain[0]["receipt_id"], review_receipt_id=chain[1]["receipt_id"],
            adjudication_receipt_id=chain[2]["receipt_id"], dossier_path=chain[0]["output_path"], subject_sha256=subject)
        errors = p.validate_receipt_chain(receipts_old, stage="M1", scope_id=bid, **kwargs)
        assert not errors, (bid, errors)
        errors = p.validate_m1_alignment_batch_artifacts(corpus_before, batch=batch, rows_by_scope=rows_before, receipts=receipts_old, **kwargs)
        assert not errors, (bid, errors)
        manifest = p.chinese_alignment_batch_input_manifest(corpus_before, batch)
        assert p.canonical_payload_sha256(manifest) == chain[0]["input_sha256"]
        writej(f"{BASE}/manifests/{bid}.before.json", manifest, canonical=True)
        before_manifests[bid], old_chains[bid] = manifest, chain
        for receipt in chain:
            doc = readj(REPO / receipt["output_path"])
            lock_artifact_links(doc)
            if doc.get("input_manifest_path"):
                lock(doc["input_manifest_path"], receipt["input_sha256"], "原P锁定标准manifest")
        if ordinal % 30 == 0:
            say({"phase": "既有M1完整锁链核验", "batches": ordinal})
    say({"phase": "原182批真实链有效", "scopes": 2093})

    ih, oldissues = readtsv(REPO / "data/editorial/issues.tsv")
    sh, oldlinks = readtsv(REPO / "data/editorial/issue-scopes.tsv")
    newissues, newlinks = [], []
    delta_by_patch = {}
    for entry in source_entries:
        q = entry["candidate_patch_record"]
        d = narrow_delta(entry["old_critical_line"], entry["new_critical_line"])
        delta_by_patch[q["patch_id"]] = d
        assert q["issue_id"] not in {r["issue_id"] for r in oldissues}
        source_id = entry["stable_paragraph_id"]
        evidence = q["reason"] + " 完整裁定：" + entry["adjudication_path"]
        newissues.append(dict(issue_id=q["issue_id"], severity="medium", category="wrong-character", status="approved",
            source_location=str(q["source_line"]), observed=entry["old_critical_line"], proposal=entry["new_critical_line"],
            confidence="medium" if source_id in {"SU-001850-P0052", "SU-001448-P0054"} else "high",
            evidence_or_next_action=evidence,
            notes=f"{source_id}；既有源字A已裁，本次为M1后继候选；approved仅目标表示，待本次真实C/A及根受控安装。"))
        newlinks.append(dict(issue_id=q["issue_id"], scope_id=entry["stable_source_unit_id"], relation="repair-applied",
            notes=f"{source_id}，底本L{q['source_line']}：{'插入' if not d['old'] else d['old'] + '→'}{d['new']}；仅本锚，候选未安装；完整理由见{BASE}/inheritance.md。"))
    target("data/editorial/patches.json").write_bytes((REPO / DO / "candidate-patches.json").read_bytes())
    for rel, header, extra in [("data/editorial/issues.tsv", ih, newissues), ("data/editorial/issue-scopes.tsv", sh, newlinks)]:
        raw = (REPO / rel).read_bytes()
        assert raw.endswith(b"\n")
        nl = "\r\n" if b"\r\n" in raw else "\n"
        assert all(not any(c in str(v) for c in "\t\r\n") for row in extra for v in row.values())
        tail = "".join("\t".join(row[k] for k in header) + nl for row in extra).encode("utf-8")
        target(rel).write_bytes(raw + tail)
    target("data/editorial/typo-candidates.tsv").write_bytes((REPO / "data/editorial/typo-candidates.tsv").read_bytes())
    writej(f"{BASE}/minimal-additions.json", {"patches": added, "issues": newissues, "issue_scopes": newlinks,
        "candidate_only": True, "new_typo_candidates": [], "baseline_sha256": candidate_patches["baseline_sha256"]})
    p.ROOT = JOB
    approved = p.validate_patch_ledger(candidate_patches, config)
    records_after, log_after = p.apply_patches(lines, config)
    corpus_after = p.segment_corpus(records_after, lines, config)
    critical = ("\r\n".join(r.text for r in records_after) + "\r\n").encode("utf-8")
    assert p.sha256_bytes(critical) == NEW_CRITICAL
    target("build/zh-critical.txt").write_bytes(critical)
    assert p.chinese_alignment_batches(corpus_after) == batches
    assert p.structure_signature(corpus_before.volumes, corpus_before.units) == p.structure_signature(corpus_after.volumes, corpus_after.units)
    assert len(records_before) == len(records_after)
    changed_lines = []
    for a, b in zip(records_before, records_after):
        assert a.source_line == b.source_line and a.raw == b.raw
        if a.text != b.text:
            changed_lines.append(a.source_line)
    assert set(changed_lines) == {x["baseline_source_line"] for x in source_entries}
    scopes_after = {s["scope_id"]: s for s in p.chinese_alignment_scopes(corpus_after)}
    bp = {q.paragraph_id: asdict(q) for q in corpus_before.paragraphs + corpus_before.paratext_paragraphs}
    ap = {q.paragraph_id: asdict(q) for q in corpus_after.paragraphs + corpus_after.paratext_paragraphs}
    assert list(bp) == list(ap)
    changed_paragraphs = [key for key in bp if bp[key] != ap[key]]
    assert set(changed_paragraphs) == {x["stable_paragraph_id"] for x in source_entries}
    units_after = {u.source_unit_id: asdict(u) for u in corpus_after.units}
    assert list(units_after) == list(units_before)
    changed_units = [k for k in units_before if units_before[k] != units_after[k]]
    assert set(changed_units) == {x["stable_source_unit_id"] for x in source_entries}
    for sid in changed_units:
        assert set(fields(units_before[sid], units_after[sid])) <= {"critical_sha256", "character_count"}
    assert [asdict(x) for x in corpus_before.volumes] == [asdict(x) for x in corpus_after.volumes]
    exact = []
    for entry, impact_row in zip(source_entries, impact["changed_lines"]):
        pid, sid = entry["stable_paragraph_id"], entry["stable_source_unit_id"]
        before, after = bp[pid], ap[pid]
        assert set(fields(before, after)) == {"zh_critical", "critical_sha256", "patch_ids"}
        assert lines[entry["baseline_source_line"] - 1] == entry["full_baseline_line"]
        for key, text_key in [("full_baseline_line_sha256_utf8_without_eol", "full_baseline_line"),
                             ("old_critical_line_sha256_utf8_without_eol", "old_critical_line"),
                             ("new_critical_line_sha256_utf8_without_eol", "new_critical_line")]:
            assert entry[key] == p.sha256_text(entry[text_key])
        assert before["zh_critical"] == entry["old_critical_line"] and after["zh_critical"] == entry["new_critical_line"]
        assert before["critical_sha256"] == entry["old_paragraph_sha256"] == impact_row["old_paragraph_sha256"] == impact_row["old_line_sha256"]
        assert after["critical_sha256"] == entry["new_paragraph_sha256"] == impact_row["new_paragraph_sha256"] == impact_row["new_line_sha256"]
        assert scopes_before[sid]["source_critical_sha256"] == entry["old_source_unit_critical_sha256"] == impact_row["old_source_unit_critical_sha256"]
        assert scopes_after[sid]["source_critical_sha256"] == entry["new_source_unit_critical_sha256"] == impact_row["new_source_unit_critical_sha256"]
        assert (impact_row["patch_id"], impact_row["paragraph_id"], impact_row["source_unit_id"], impact_row["source_line"]) == (
            entry["patch_id"], pid, sid, entry["baseline_source_line"])
        q = entry["candidate_patch_record"]
        assert entry["full_baseline_line"].count(q["expected"]) == entry["expected_occurrences"] == 1
        assert before["patch_ids"] == []
        assert after["patch_ids"] == [entry["patch_id"]]
        exact.append({"patch_id": entry["patch_id"], "before": before, "after": after,
                      "character_delta": delta_by_patch[entry["patch_id"]], "adjudication_path": entry["adjudication_path"]})
    for filename, values in [
        ("paragraphs.jsonl", (asdict(q) for q in corpus_after.paragraphs)),
        ("source-units.jsonl", (asdict(q) for q in corpus_after.units)),
        ("volumes.jsonl", (asdict(q) for q in corpus_after.volumes)),
        ("paratext.jsonl", (asdict(q) for q in corpus_after.paratext_paragraphs)),
        ("patch-log.jsonl", log_after)]:
        writejl("build/manifests/" + filename, values)
        assert digest(JOB / "build/manifests" / filename) == digest(REPO / DO / "candidate-build/manifests" / filename)
    preserved_paragraphs = ["SU-001969-P0003", "SU-000506-P0002", "SU-000798-P0036",
        "SU-002021-P0001", "SU-001253-P0016", "SU-001518-P0030", "SU-001537-P0030", "SU-001114-P0018"]
    assert all(bp[pid] == ap[pid] for pid in preserved_paragraphs)
    by_scope = defaultdict(list)
    for entry in source_entries:
        by_scope[entry["stable_source_unit_id"]].append(entry)
    rows_after = deepcopy(rows_before)
    for sid, row in rows_after.items():
        row.update(scopes_after[sid])
        if sid in by_scope:
            row["issue_ids"] = ";".join([x for x in row["issue_ids"].split(";") if x] + [q["issue_id"] for q in by_scope[sid]])
            for entry in by_scope[sid]:
                d = delta_by_patch[entry["patch_id"]]
                row["notes"] += f" 本次已裁局部后继：{entry['stable_paragraph_id']}／L{entry['baseline_source_line']}，{'插入' if not d['old'] else d['old'] + '→'}{d['new']}。{entry['adjudicated_reason_used']}"
            row["notes"] += " 前述Read及既有校改仍归原接受链；本次只继承已裁源修，未重读整scope；原未决及其范围不变。"
        else:
            assert p.governed_subject_payload(row, exclude_status=False) == p.governed_subject_payload(rows_before[sid], exclude_status=False)
    assert Counter(r["review_status"] for r in rows_after.values()) == {"approved": 2036, "unresolvable": 57}
    unresolved = [sid for sid, row in rows_before.items() if row["review_status"] == "unresolvable"]
    assert set(unresolved) & set(by_scope) == {"SU-001103"}
    assert all(rows_before[sid] == rows_after[sid] for sid in unresolved if sid != "SU-001103")
    unresolved_links = [row for row in oldlinks if row["relation"] == "unresolved-source-condition"]
    assert len(unresolved_links) == 59
    writej(f"{BASE}/unresolvable-inheritance.json", {"scope_ids": unresolved, "scope_count": 57,
        "source_conditions": unresolved_links, "source_condition_count": 59,
        "changed_unresolvable_scope": {"scope_id": "SU-001103", "status_before": "unresolvable", "status_after": "unresolvable",
            "old_issue_ids": rows_before["SU-001103"]["issue_ids"], "candidate_issue_ids": rows_after["SU-001103"]["issue_ids"],
            "disposition": "人名两处已裁；原题名ISSUE-TITLE-0001未解，范围与终态保留"},
        "unchanged_unresolvable_payload_count": 56})
    common = {"path": f"{BASE}/inheritance.md", "sha256": digest(JOB / BASE / "inheritance.md")}
    batch_index, input_diffs, scope_inheritance, new_receipts, suggestions = [], [], [], [], []
    changed_subject_batches, neighbor_only, all_input_changed = [], [], []
    for ordinal, batch in enumerate(batches, 1):
        bid, sids = batch["batch_id"], batch["scope_ids"]
        before_manifest = before_manifests[bid]
        manifest = p.chinese_alignment_batch_input_manifest(corpus_after, batch)
        mpath = f"{BASE}/manifests/{bid}.candidate.json"
        writej(mpath, manifest, canonical=True)
        mh = p.canonical_payload_sha256(manifest)
        assert mh == digest(JOB / mpath) and mh != p.canonical_payload_sha256(before_manifest)
        subject = p.chinese_alignment_batch_subject_sha256(sids, rows_after)
        oldsubject = p.chinese_alignment_batch_subject_sha256(sids, rows_before)
        subject_payload = [{"scope_id": sid, "scope_subject_sha256": p.governed_subject_sha256(rows_after[sid], exclude_status=False)} for sid in sids]
        spath = f"{BASE}/subjects/{bid}.json"
        writej(spath, subject_payload, canonical=True)
        assert digest(JOB / spath) == subject
        if subject != oldsubject:
            changed_subject_batches.append(bid)
        deltas, mappings = [], []
        for before_input, after_input in zip(before_manifest["scope_inputs"], manifest["scope_inputs"]):
            sid = before_input["scope_id"]
            assert sid == after_input["scope_id"]
            delta_fields = fields(before_input, after_input)
            if delta_fields:
                all_input_changed.append(sid)
                delta = {"batch_id": bid, "scope_id": sid, "changed_fields": delta_fields,
                    "before": {k: before_input[k] for k in delta_fields}, "after": {k: after_input[k] for k in delta_fields}}
                input_diffs.append(delta)
                deltas.append(delta)
                if sid not in by_scope:
                    assert set(delta_fields) <= {"previous_scope", "following_scope"}
                    neighbor_only.append(sid)
            before_payload = p.governed_subject_payload(rows_before[sid], exclude_status=False)
            after_payload = p.governed_subject_payload(rows_after[sid], exclude_status=False)
            mapping = {"scope_id": sid, "batch_id": bid,
                "mode": "已裁源修实变，余项继承" if sid in by_scope else ("仅邻接manifest变化，文学载荷未变" if delta_fields else "文学载荷未变，仅全局锁重绑"),
                "before_scope_subject_sha256": p.governed_subject_sha256(rows_before[sid], exclude_status=False),
                "candidate_scope_subject_sha256": p.governed_subject_sha256(rows_after[sid], exclude_status=False),
                "changed_payload_fields": fields(before_payload, after_payload),
                "inherited_producer_receipt_id": rows_before[sid]["producer_receipt_id"],
                "inherited_review_receipt_id": rows_before[sid]["review_receipt_id"],
                "inherited_adjudication_receipt_id": rows_before[sid]["adjudication_receipt_id"],
                "inherited_dossier_path": rows_before[sid]["dossier_path"],
                "sourcepatch_ids_added": [x["patch_id"] for x in by_scope.get(sid, [])]}
            mappings.append(mapping)
            scope_inheritance.append(mapping)
        mapping_path = f"{BASE}/batches/{bid}.json"
        oldp = readj(REPO / old_chains[bid][0]["output_path"])
        writej(mapping_path, {"batch_id": bid, "scope_ids": sids, "prior_accepted_chain": old_chains[bid],
            "prior_batch_subject_sha256": oldsubject, "candidate_batch_subject_sha256": subject,
            "prior_manifest": {"path": f"{BASE}/manifests/{bid}.before.json", "sha256": p.canonical_payload_sha256(before_manifest)},
            "candidate_manifest": {"path": mpath, "sha256": mh},
            "prior_producer_inheritance_reference": oldp.get("inheritance"),
            "scope_inheritance": mappings, "scope_inputs_delta": deltas,
            "global_inputs_before": before_manifest["locked_inputs"], "global_inputs_after": manifest["locked_inputs"],
            "common_reasoning": common, "candidate_accepted": False, "old_reading_responsibility_unchanged": True})
        prodpath = f"data/alignment/batches/{bid}.{TAG}.production.json"
        scope_records = [{"scope_id": sid, "scope_subject_sha256": p.governed_subject_sha256(rows_after[sid], exclude_status=False),
            "source_critical_sha256": rows_after[sid]["source_critical_sha256"], "review_status": rows_after[sid]["review_status"],
            "issue_ids": [v for v in rows_after[sid]["issue_ids"].split(";") if v], "notes": rows_after[sid]["notes"]} for sid in sids]
        producer = {"schema_version": 1, "dossier_type": "m1-alignment-batch", "stage": "M1", "batch_id": bid,
            "input_manifest_sha256": mh, "subject_sha256": subject, "scope_records": scope_records, "producer_task_id": TASK,
            "input_manifest_path": mpath, "subject_payload_path": spath,
            "inheritance": {"mapping_path": mapping_path, "mapping_sha256": digest(JOB / mapping_path),
                "common_reasoning": common, "original_responsibility_unchanged": True,
                "new_work": "三十处既定源修的M1完整版本继承与当前输入重绑；旧阅读不改署。"},
            "candidate_status": "仅本次P完成；终态字段是拟装配载荷，待独立C与适格A，未正式接受"}
        assert not p._required_object_keys(producer, p.M1_ALIGNMENT_BATCH_DOSSIER_REQUIRED_KEYS, label=bid)
        errors = []
        indexed = p._records_by_declared_scope_set(scope_records, sids, label=bid, errors=errors)
        assert not errors
        projected = {}
        for sid, (_, rec) in indexed.items():
            assert not p._required_object_keys(rec, p.M1_ALIGNMENT_SCOPE_RECORD_REQUIRED_KEYS, label=sid)
            projected[sid] = {**scopes_after[sid], "review_status": rec["review_status"], "issue_ids": ";".join(rec["issue_ids"]), "notes": rec["notes"]}
            assert p.governed_subject_sha256(projected[sid], exclude_status=False) == rec["scope_subject_sha256"]
        assert p.chinese_alignment_batch_subject_sha256(sids, projected) == subject
        writej(prodpath, producer)
        rid = f"RCP-20261011-{1000 + ordinal:04d}"
        now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        new_receipts.append(dict(receipt_id=rid, task_id=TASK, role="producer", stage="M1", scope_id=bid,
            input_sha256=mh, output_path=prodpath, output_sha256=digest(JOB / prodpath), review_of_receipt_id="",
            context_policy="full-context", status="completed", created_at=now,
            notes="真实有限M1后继P；继承已裁30段及旧接受责任；仅候选，未登记，待独立C/A。"))
        batch_index.append({"ordinal": ordinal, "batch_id": bid, "scope_count": len(sids),
            "changed_scope_ids": [sid for sid in sids if sid in by_scope],
            "neighbor_only_scope_ids": [sid for sid in sids if sid in neighbor_only],
            "producer_receipt_id": rid, "producer_path": prodpath, "producer_sha256": digest(JOB / prodpath),
            "manifest_path": mpath, "manifest_sha256": mh, "subject_path": spath, "subject_sha256": subject,
            "inheritance_path": mapping_path, "inheritance_sha256": digest(JOB / mapping_path)})
        for oldreceipt in old_chains[bid]:
            suggestions.append({"original_receipt": oldreceipt, "proposed_lifecycle_status": "superseded",
                "proposed_notes": oldreceipt["notes"] + f" 本轮{TAG}在真实P/C/A完成并由根核准安装时由同batch后继替代；历史字节与身份保留。",
                "successor_producer_receipt_id": rid, "condition": "本次真实独立C/A及标准完整验证齐备；本建议尚未执行"})
        if ordinal % 30 == 0:
            say({"phase": "新P及标准manifest/subject准备", "batches": ordinal})
    assert len(scope_inheritance) == 2093 and sum(bool(x["changed_payload_fields"]) for x in scope_inheritance) == 29
    writejl(f"{BASE}/scope-inheritance.jsonl", scope_inheritance)
    writejl(f"{BASE}/governed-scope-payloads.jsonl", [p.governed_subject_payload(row, exclude_status=False) for row in rows_after.values()])
    writej(f"{BASE}/changed-scope-payloads.json", [{"scope_id": sid,
        "before": p.governed_subject_payload(rows_before[sid], exclude_status=False),
        "candidate": p.governed_subject_payload(rows_after[sid], exclude_status=False)} for sid in by_scope])
    writej(f"{BASE}/future-superseded-suggestions.json", {"executed": False, "scope": "仅当前546条M1链，其他阶段不动", "suggestions": suggestions})
    writej(f"{BASE}/batch-index.json", {"ordering": "现行chinese_alignment_batches标准顺序", "batches": batch_index})
    writej(f"{BASE}/exact-diff.json", {"paragraphs": exact, "changed_physical_source_lines": changed_lines,
        "changed_source_units": changed_units, "changed_batch_subjects": changed_subject_batches,
        "scope_input_deltas": input_diffs, "neighbor_only_scope_ids": neighbor_only,
        "global_inputs_before": before_manifests["M1-PT"]["locked_inputs"], "global_inputs_candidate": manifest["locked_inputs"],
        "critical_before": OLD_CRITICAL, "critical_candidate": NEW_CRITICAL,
        "preserved_specific_paragraph_ids": preserved_paragraphs, "scope_inputs_changed_count": len(all_input_changed)})
    receipt_path = f"{BASE}/producer-receipts.candidate.tsv"
    writetsv(receipt_path, rh, new_receipts)
    validated = p.validate_task_receipts(JOB / receipt_path)
    assert validated["valid"], validated["errors"]
    assert validated["receipt_count"] == 182 and validated["accepted_chains"] == 0
    assert all(row["role"] == "producer" and row["task_id"] == TASK for row in new_receipts)
    log_new = [r for r in log_after if r["patch_id"] in {x["patch_id"] for x in added}]
    assert len(log_new) == 30
    writej(f"{BASE}/input-locks.json", {"repository_root": str(REPO), "files": list(inputs.values()),
        "read_limit": "完整读七直接A及实际源修P/C载荷、DO三说明；其余旧链字节及治理映射机械核验，不冒全文阅读",
        "dr_consumed": False})
    for rel, ref in inputs.items():
        assert digest(REPO / rel) == ref["sha256"], ("输入漂移", rel)
    writej("build/pipeline-trial.json", {
        "candidate_accepted": False, "producer_task_id": TASK, "pipeline_sha256": PIPE_HASH,
        "standard_functions": ["validate_baseline_manifest", "read_and_validate_baseline", "validate_patch_ledger", "apply_patches",
            "segment_corpus", "chinese_alignment_scopes", "chinese_alignment_batches", "chinese_alignment_batch_input_manifest",
            "chinese_alignment_batch_subject_sha256", "governed_subject_payload", "governed_subject_sha256",
            "validate_task_receipts", "validate_receipt_chain（旧链）", "validate_m1_alignment_batch_artifacts（旧链）"],
        "write_isolation": str(JOB), "config_modified": False, "validator_modified": False,
        "standard_before_critical_sha256": OLD_CRITICAL, "standard_candidate_critical_sha256": NEW_CRITICAL,
        "candidate_patch_sha256": digest(JOB / "data/editorial/patches.json"),
        "old_accepted_batch_count": 182, "old_accepted_receipt_count": 546,
        "candidate_scope_count": 2093, "changed_scope_count": 29, "unchanged_governed_payload_count": 2064,
        "changed_paragraph_count": 30, "unchanged_paragraph_records_including_paratext": len(bp) - 30,
        "neighbor_only_scope_count": len(neighbor_only), "scope_inputs_changed_count": len(all_input_changed),
        "changed_batch_subject_count": len(changed_subject_batches), "changed_manifest_count": 182,
        "original_source_line_count": stats["physical_lines"], "generated_line_count": len(records_after),
        "source_unit_count": len(corpus_after.units), "body_paragraph_count": len(corpus_after.paragraphs),
        "source_structure_signature": p.structure_signature(corpus_after.volumes, corpus_after.units),
        "ids_order_boundaries_diplomatic_unchanged": True, "all_generated_manifests_equal_do_bytes": True,
        "patch_records_before": 403, "patch_records_candidate": 433,
        "applied_patch_records_before": len(log_before), "applied_patch_records_candidate": len(log_after),
        "new_patch_results": log_new, "candidate_approved_patch_count": len(approved),
        "old_issue_records_preserved": True, "old_issue_scope_records_preserved": True,
        "typo_candidates_byte_identical": digest(JOB / "data/editorial/typo-candidates.tsv") == digest(REPO / "data/editorial/typo-candidates.tsv"),
        "preserved_status_counts": dict(Counter(r["review_status"] for r in rows_after.values())),
        "preserved_unresolved_relation_count": 59, "producer_only_receipt_validation": {"valid": True, "receipt_count": 182, "accepted_chains": 0},
        "producer_to_assembler_payload_roundtrip": True, "old_source_unit_manifest_discrepancies": unit_discrepancies,
        "reason_typography_difference": f"{BASE}/projection-observations.json", "dr_verification_inherited": False,
        "not_executed": ["本次完整P/C/A接受验证（C/A尚未发生）", "本次最终validate_chinese_alignment",
            "m1-assemble正式装配", "M2/M3后继接受或全项目QA", "根目录正式写入"],
        "protected_input_files": len(inputs), "input_hashes_unchanged_after_run": True, "errors": []})
    say({"phase": "完整候选已生成，待本人最终核对冻结", "batches": 182, "changed_scopes": 29,
         "neighbor_only_scopes": len(neighbor_only), "changed_batch_subjects": len(changed_subject_batches),
         "critical": NEW_CRITICAL, "protected_input_files": len(inputs)})


if __name__ == "__main__":
    main()
