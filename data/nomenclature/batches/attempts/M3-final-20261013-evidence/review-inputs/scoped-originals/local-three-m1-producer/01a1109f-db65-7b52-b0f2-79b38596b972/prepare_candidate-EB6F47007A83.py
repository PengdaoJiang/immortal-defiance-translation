"""本次三字候选的可重现装配；只写本job，直接调用未改标准函数。"""
import csv
import io
import json
import sys
from copy import deepcopy
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path

sys.dont_write_bytecode = True
JOB = Path(__file__).resolve().parents[1]
REPO = Path(r".")
sys.path.insert(0, str(REPO))
from scripts import novel_pipeline as p

TAG = "m3-local-three-20261006"
BASE = f"data/alignment/carryover/{TAG}"
MECH = "build/cli-construction/m3-local-chinese-combined-preparation-20261006-y/job-01"
OLD = "data/alignment/carryover/r1-source-merge-30-20261003"
EXPECTED_HANDOFF = "CF17B4F7CD448FD981AB5E2030B02E246BE100266426F1E3DDC8ACA50462F07D"
EXPECTED_CRITICAL = "B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0"


def readj(path):
    return json.loads(path.read_text(encoding="utf-8"))


def readtsv(path):
    with path.open(encoding="utf-8", newline="") as f:
        rd = csv.DictReader(f, delimiter="\t")
        return list(rd.fieldnames), list(rd)


def digest(path):
    return p.sha256_bytes(path.read_bytes())


def target(rel):
    out = (JOB / rel).resolve()
    out.relative_to(JOB)
    out.parent.mkdir(parents=True, exist_ok=True)
    return out


def writej(rel, obj, canonical=False):
    if canonical:
        # 与canonical_payload_sha256逐字节相同，不附换行。
        text = json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        target(rel).write_bytes(text.encode("utf-8"))
    else:
        p.write_json(target(rel), obj)


def writetsv(rel, header, rows):
    s = io.StringIO(newline="")
    w = csv.DictWriter(s, fieldnames=header, delimiter="\t", lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    target(rel).write_bytes(s.getvalue().encode("utf-8"))


def say(value):
    print(json.dumps(value, ensure_ascii=False), flush=True)


def same_fields(a, b):
    return [k for k in sorted(set(a) | set(b)) if a.get(k) != b.get(k)]


def main():
    assert not (JOB / "handoff-locks.json").exists(), "已冻结，不得重写"
    first = json.loads((JOB / "stdout.jsonl").open(encoding="utf-8").readline())
    assert first["type"] == "thread.started"
    task = first["thread_id"]
    assert task == "01a1109f-db65-7b52-b0f2-79b38596b972"
    assert p.is_canonical_codex_task_id(task)
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    stamp = JOB / "build/production-time.json"
    if stamp.exists():
        now = readj(stamp)["created_at"]
    else:
        writej("build/production-time.json", {"created_at": now})
    writej(f"{BASE}/identity.json", {"task_id": task, "source": "stdout.jsonl首条thread.started", "event": first})

    inputs = {}

    def lock(rel, expected=None, purpose="本次直接依赖"):
        f = REPO / rel
        got = digest(f)
        if expected is not None:
            assert got == expected, (rel, expected, got)
        if rel in inputs:
            assert inputs[rel]["sha256"] == got, ("输入在读取期间漂移", rel)
        inputs[rel] = {"path": rel, "sha256": got, "bytes": f.stat().st_size, "purpose": purpose}
        return inputs[rel]

    lock(f"{MECH}/handoff-locks.json", EXPECTED_HANDOFF)
    mech = readj(REPO / MECH / "handoff-locks.json")
    for row in mech["dependency_locks"] + mech["output_locks"]:
        lock(row["path"], row["sha256"], "指定机械前件实际输入或输出")
    proposals = readj(REPO / MECH / "m1-patch-candidates.json")
    lock("data/governance/schema.md")
    lock("project.json")
    lock("scripts/pipeline_governance.py")
    lock("scripts/m3_m2_validation_reuse.py")
    lock("scripts/m2_recall_projection.py")
    for name in ("counter-review.md", "adjudication.md", "producer-readable-original.md", "runtime-identity-binding.json"):
        lock(f"{OLD}/{name}", purpose="现行已接受M1的共同责任及接受理由，原字节继承")
    m3p = "build/cli-construction/m3-0079-literary-producer-20261006-m/job-01"
    m3c = "build/cli-construction/m3-0079-literary-counter-20261006-r/job-01"
    for base, expected, files in (
        (m3p, "0FA1A45A8A818D10AE48D154AD7C3A1DC8C76984DF3D8BDA8B690346451DD0A7", ["producer.md"]),
        (m3c, "36CB632207B11136883AB75DA004FC46103F12867F04AA9BD9866481E6102B0D", ["counter-review.md", "counter-review.json"]),
    ):
        lock(f"{base}/handoff-locks.json", expected)
        for name in files:
            lock(f"{base}/{name}", purpose="0079已锁中文局部请求；仅使用指定请求部分")
    assert inputs[f"{m3p}/producer.md"]["sha256"] == "F9AEEA8A0F5902C26BC19C0131BED33A221106356AB5C8563FABECFC9B6B8955"
    assert inputs[f"{m3c}/counter-review.md"]["sha256"] == "136B866AB41E0E28B6ABA42A7AC72E5C42F38FB49A93DD6C166414E99EEE0C11"
    assert inputs[f"{m3c}/counter-review.json"]["sha256"] == "AF10A243D52F1579D8007D250CE38DCE3E8D79886E70DCC713D26EF9F9B19954"

    rh, registry = readtsv(REPO / "data/governance/task-receipts.tsv")
    zhhead, oldrows = readtsv(REPO / "data/alignment/zh-review.tsv")
    rows_before = {r["scope_id"]: r for r in oldrows}
    reg_by_id = {r["receipt_id"]: r for r in registry}
    selected_ids = {r[k] for r in oldrows for k in ("producer_receipt_id", "review_receipt_id", "adjudication_receipt_id")}
    selected = [r for r in registry if r["receipt_id"] in selected_ids]
    assert len(selected) == 546 and len(oldrows) == 2093
    writetsv(f"{BASE}/accepted-receipts.tsv", rh, selected)
    protection = {}
    # 只核旧工件字节，不读不相关文学历史。
    for row in registry:
        rel = row["output_path"]
        f = REPO / rel
        if f.exists():
            protection[rel] = {"path": rel, "sha256": digest(f), "bytes": f.stat().st_size}
    for row in selected:
        lock(row["output_path"], row["output_sha256"], "现行182批接受链原工件")
    validated_old = p.validate_task_receipts(JOB / BASE / "accepted-receipts.tsv")
    assert validated_old["valid"], validated_old["errors"]
    assert validated_old["accepted_chains"] == 182
    for i in range(1001, 1183):
        assert f"RCP-20261006-{i:04d}" not in reg_by_id
    for i in list(range(2001, 2183)) + list(range(3001, 3183)):
        assert f"RCP-20261006-{i:04d}" not in reg_by_id

    config = p.load_config()
    p.validate_baseline_manifest(config)
    _, _, lines, baseline_stats = p.read_and_validate_baseline(config)
    records_before, log_before = p.apply_patches(lines, config)
    corpus_before = p.segment_corpus(records_before, lines, config)
    current_critical = ("\r\n".join(r.text for r in records_before) + "\r\n").encode("utf-8")
    assert p.sha256_bytes(current_critical) == proposals["current_critical_sha256"]
    assert current_critical == (REPO / "build/zh-critical.txt").read_bytes()
    scopes_before = {s["scope_id"]: s for s in p.chinese_alignment_scopes(corpus_before)}
    batches = p.chinese_alignment_batches(corpus_before)
    assert len(batches) == 182
    for sid, scope in scopes_before.items():
        assert all(rows_before[sid][k] == v for k, v in scope.items())

    before_manifests = {}
    old_chains = {}
    for ordinal, batch in enumerate(batches, 1):
        bid = batch["batch_id"]
        row = rows_before[batch["scope_ids"][0]]
        chain = [reg_by_id[row[k]] for k in ("producer_receipt_id", "review_receipt_id", "adjudication_receipt_id")]
        for sid in batch["scope_ids"]:
            assert all(rows_before[sid][k] == row[k] for k in ("producer_receipt_id", "review_receipt_id", "adjudication_receipt_id", "dossier_path"))
        subject = p.chinese_alignment_batch_subject_sha256(batch["scope_ids"], rows_before)
        kwargs = dict(producer_receipt_id=chain[0]["receipt_id"], review_receipt_id=chain[1]["receipt_id"], adjudication_receipt_id=chain[2]["receipt_id"], dossier_path=chain[0]["output_path"], subject_sha256=subject)
        errors = p.validate_receipt_chain(validated_old, stage="M1", scope_id=bid, **kwargs)
        assert not errors, (bid, errors)
        errors = p.validate_m1_alignment_batch_artifacts(corpus_before, batch=batch, rows_by_scope=rows_before, receipts=validated_old, **kwargs)
        assert not errors, (bid, errors)
        manifest = p.chinese_alignment_batch_input_manifest(corpus_before, batch)
        assert p.canonical_payload_sha256(manifest) == chain[0]["input_sha256"]
        writej(f"{BASE}/manifests/{bid}.before.json", manifest, canonical=True)
        before_manifests[bid] = manifest
        old_chains[bid] = chain
        oldp = readj(REPO / chain[0]["output_path"])
        mapping = oldp.get("inheritance", {})
        if mapping.get("mapping_path"):
            lock(mapping["mapping_path"], mapping["mapping_sha256"], "现行已接受P的直接继承映射；不递归展开早期历史")
        for receipt in chain[1:]:
            doc = readj(REPO / receipt["output_path"])
            for key in ("readable_review", "readable_adjudication"):
                if key in doc:
                    lock(doc[key]["path"], doc[key]["sha256"], "现行C/A共同接受理由")
        if ordinal % 30 == 0:
            say({"phase": "已接受链与当前manifest核验", "batches": ordinal})
    say({"phase": "182现行接受链已核同", "scope_count": len(oldrows)})

    protection.update({k: {x: v[x] for x in ("path", "sha256", "bytes")} for k, v in inputs.items()})
    writej("build/protected-before.json", {"repository_root": str(REPO), "files": list(protection.values())})
    writej(f"{BASE}/input-locks.json", {"repository_root": str(REPO), "files": list(inputs.values()), "read_limit": "链与字节核验覆盖182批；文学新读仅三处及指定邻文，历史全文责任沿已接受链继承"})

    rationale = {
        9017: "六欲魔君以气息判断境阶并说距婴变一步，邻文称这等修为；仅将该处化身后期的身改神，保观察者、惊疑及未到婴变，不把随即被否定的婴变丹猜测写成事实。",
        17889: "同段成功化神、他的修为及失珠后降至元婴构成境阶连续关系；仅将该处化身中期的身改神，保没了此珠的条件及第二元神的日后意义。",
        18517: "同段先婴变期修士后每一个婴便期修士，前段又为婴变中期；仅将后一便改变，保中年男子自信及未见此人的限度。",
    }
    patches_before = readj(REPO / "data/editorial/patches.json")
    patches_after = deepcopy(patches_before)
    additions = []
    for prop in sorted(proposals["patch_candidates"], key=lambda x: x["source_line"]):
        new = {**prop, "status": "approved", "reason": rationale[prop["source_line"]]}
        assert new["patch_id"] not in {q["patch_id"] for q in patches_before["patches"]}
        additions.append(new)
    patches_after["patches"].extend(additions)
    # 保留原JSON每个已有字节，仅在patches数组结尾追加三记录。
    rawpatch = (REPO / "data/editorial/patches.json").read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in rawpatch else "\n"
    close_at = rawpatch.rfind(nl + "  ]")
    assert close_at > 0 and len(readj(REPO / "data/editorial/patches.json")["patches"]) == 400
    formatted = [("\n".join("    " + s for s in json.dumps(q, ensure_ascii=False, indent=2).splitlines())).replace("\n", nl) for q in additions]
    candidate_patch_bytes = (rawpatch[:close_at] + "," + nl + ("," + nl).join(formatted) + rawpatch[close_at:]).encode("utf-8")
    assert json.loads(candidate_patch_bytes) == patches_after
    target("data/editorial/patches.json").write_bytes(candidate_patch_bytes)
    ih, oldissues = readtsv(REPO / "data/editorial/issues.tsv")
    sh, oldlinks = readtsv(REPO / "data/editorial/issue-scopes.tsv")
    anchors = {a["baseline_line"]: a for a in proposals["affected_anchors"]}
    newissues, newlinks = [], []
    for q in additions:
        a = anchors[q["source_line"]]
        assert q["issue_id"] not in {x["issue_id"] for x in oldissues}
        newissues.append(dict(issue_id=q["issue_id"], severity="medium", category="wrong-character", status="approved", source_location=str(q["source_line"]), observed=q["expected"], proposal=q["replacement"], confidence="high", evidence_or_next_action=rationale[q["source_line"]], notes=f"{a['paragraph_id']}；仅一字；本次候选目标状态，待独立C/A及根安装；详见{BASE}/inheritance.md。"))
        newlinks.append(dict(issue_id=q["issue_id"], scope_id=a["source_unit_id"], relation="repair-applied", notes=f"{a['paragraph_id']}：仅{q['expected']}→{q['replacement']}；保原声源和条件；本次候选目标状态，待独立C/A及根安装。"))
    for rel, header, extra in (("data/editorial/issues.tsv", ih, newissues), ("data/editorial/issue-scopes.tsv", sh, newlinks)):
        raw = (REPO / rel).read_bytes()
        assert raw.endswith(b"\n")
        line_end = "\r\n" if b"\r\n" in raw else "\n"
        tail = "".join("\t".join(r[k] for k in header) + line_end for r in extra).encode("utf-8")
        target(rel).write_bytes(raw + tail)
    target("data/editorial/typo-candidates.tsv").write_bytes((REPO / "data/editorial/typo-candidates.tsv").read_bytes())
    writej(f"{BASE}/minimal-additions.json", {"target_status_only": "approved与repair-applied是待C/A安装的目标状态，当前未接受", "baseline_sha256": patches_after["baseline_sha256"], "patches": additions, "issues": newissues, "issue_scopes": newlinks})

    p.ROOT = JOB
    records_after, log_after = p.apply_patches(lines, config)
    corpus_after = p.segment_corpus(records_after, lines, config)
    critical_after = ("\r\n".join(r.text for r in records_after) + "\r\n").encode("utf-8")
    assert p.sha256_bytes(critical_after) == EXPECTED_CRITICAL
    target("build/zh-critical.candidate.txt").write_bytes(critical_after)
    scopes_after = {s["scope_id"]: s for s in p.chinese_alignment_scopes(corpus_after)}
    assert p.chinese_alignment_batches(corpus_after) == batches
    assert p.structure_signature(corpus_after.volumes, corpus_after.units) == p.structure_signature(corpus_before.volumes, corpus_before.units)
    before_para = {q.paragraph_id: asdict(q) for q in corpus_before.paragraphs + corpus_before.paratext_paragraphs}
    after_para = {q.paragraph_id: asdict(q) for q in corpus_after.paragraphs + corpus_after.paratext_paragraphs}
    assert list(before_para) == list(after_para)
    changed_para = [k for k in before_para if before_para[k] != after_para[k]]
    assert set(changed_para) == {a["paragraph_id"] for a in anchors.values()}
    paragraph_diffs = []
    for key in changed_para:
        old, new = before_para[key], after_para[key]
        assert set(same_fields(old, new)) == {"zh_critical", "critical_sha256", "patch_ids"}
        assert len(old["zh_critical"]) == len(new["zh_critical"])
        chars = [{"unicode_index_zero_based": i, "before": a, "after": b} for i, (a, b) in enumerate(zip(old["zh_critical"], new["zh_critical"])) if a != b]
        assert len(chars) == 1
        a = anchors[old["source_line"]]
        assert old["critical_sha256"] == a["before_paragraph_sha256"]
        assert new["critical_sha256"] == a["candidate_paragraph_sha256"]
        assert scopes_after[a["source_unit_id"]]["source_critical_sha256"] == a["candidate_scope_sha256"]
        paragraph_diffs.append({"paragraph_id": key, "before": old, "after": new, "character_delta": chars})
    context_ranges = {"SU-000169": (89, 104), "SU-000289": (21, 29), "SU-000298": (20, 29)}
    context = [q for q in before_para.values() if q["source_unit_id"] in context_ranges and context_ranges[q["source_unit_id"]][0] <= q["ordinal"] <= context_ranges[q["source_unit_id"]][1]]
    writej(f"{BASE}/local-context.json", {"reading_date": "2026-10-06", "source_id": "SRC-LOCAL-PARAGRAPHS", "source_file": inputs["build/manifests/paragraphs.jsonl"], "paragraphs": context, "rationale_path": f"{BASE}/inheritance.md"})

    rows_after = deepcopy(rows_before)
    q_by_scope = {anchors[q["source_line"]]["source_unit_id"]: q for q in additions}
    scope_index = []
    for sid, oldrow in rows_before.items():
        row = rows_after[sid]
        row.update(scopes_after[sid])
        if sid in q_by_scope:
            q = q_by_scope[sid]
            row["issue_ids"] = ";".join([x for x in row["issue_ids"].split(";") if x] + [q["issue_id"]])
            row["notes"] += f" 本次局部修订：L{q['source_line']}仅{q['expected']}→{q['replacement']}。{rationale[q['source_line']]} 前述Read及既有校改为原接受链札记，本次未重读整scope。"
        else:
            assert p.governed_subject_payload(row, exclude_status=False) == p.governed_subject_payload(oldrow, exclude_status=False)
        scope_index.append({"scope_id": sid, "mode": "三字局部新增，余项继承" if sid in q_by_scope else "未变接受载荷继承，非本次新读", "before_scope_subject_sha256": p.governed_subject_sha256(oldrow, exclude_status=False), "after_scope_subject_sha256": p.governed_subject_sha256(row, exclude_status=False), "changed_payload_fields": same_fields(p.governed_subject_payload(oldrow, exclude_status=False), p.governed_subject_payload(row, exclude_status=False)), "inherited_producer_receipt_id": oldrow["producer_receipt_id"], "inherited_review_receipt_id": oldrow["review_receipt_id"], "inherited_adjudication_receipt_id": oldrow["adjudication_receipt_id"], "inherited_dossier_path": oldrow["dossier_path"]})
    unresolved = [sid for sid, r in rows_before.items() if r["review_status"] == "unresolvable"]
    assert len(unresolved) == 57
    assert all(rows_before[sid] == rows_after[sid] for sid in unresolved)
    p.write_jsonl(target(f"{BASE}/scope-inheritance.jsonl"), scope_index)
    p.write_jsonl(target(f"{BASE}/governed-scope-payloads.jsonl"), [p.governed_subject_payload(r, exclude_status=False) for r in rows_after.values()])
    writej(f"{BASE}/unresolvable-inheritance.json", {"scope_ids": unresolved, "scope_count": 57, "source_conditions": [r for r in oldlinks if r["relation"] == "unresolved-source-condition"], "disposition": "全部原载荷和关系逐字段保留，本次未解决任何一项"})
    common_lock = {"path": f"{BASE}/inheritance.md", "sha256": digest(JOB / BASE / "inheritance.md")}
    scope_by_id = {s["scope_id"]: s for s in scope_index}
    receipts, batch_index, input_diffs = [], [], []
    old_subjects_changed = []
    for ordinal, batch in enumerate(batches, 1):
        bid, sids = batch["batch_id"], batch["scope_ids"]
        before_manifest = before_manifests[bid]
        manifest = p.chinese_alignment_batch_input_manifest(corpus_after, batch)
        manifest_path = f"{BASE}/manifests/{bid}.candidate.json"
        writej(manifest_path, manifest, canonical=True)
        mh = p.canonical_payload_sha256(manifest)
        assert mh == digest(JOB / manifest_path)
        assert mh != p.canonical_payload_sha256(before_manifest)
        subject = p.chinese_alignment_batch_subject_sha256(sids, rows_after)
        old_subject = p.chinese_alignment_batch_subject_sha256(sids, rows_before)
        if old_subject != subject:
            old_subjects_changed.append(bid)
        scope_inputs_delta = []
        for a, b in zip(before_manifest["scope_inputs"], manifest["scope_inputs"]):
            assert a["scope_id"] == b["scope_id"]
            fields = same_fields(a, b)
            if fields:
                delta = {"scope_id": a["scope_id"], "changed_fields": fields, "before": {k: a[k] for k in fields}, "after": {k: b[k] for k in fields}}
                scope_inputs_delta.append(delta)
                input_diffs.append({"batch_id": bid, **delta})
        mapping_path = f"{BASE}/batches/{bid}.json"
        mapping = {"batch_id": bid, "scope_ids": sids, "prior_accepted_chain": old_chains[bid], "prior_batch_subject_sha256": old_subject, "candidate_batch_subject_sha256": subject, "prior_manifest": {"path": f"{BASE}/manifests/{bid}.before.json", "sha256": p.canonical_payload_sha256(before_manifest)}, "candidate_manifest": {"path": manifest_path, "sha256": mh}, "scope_inheritance": [scope_by_id[sid] for sid in sids], "scope_inputs_delta": scope_inputs_delta, "global_inputs_before": before_manifest["locked_inputs"], "global_inputs_after": manifest["locked_inputs"], "common_reasoning": common_lock, "original_responsibility_unchanged": True, "candidate_accepted": False}
        writej(mapping_path, mapping)
        prod_path = f"data/alignment/batches/{bid}.{TAG}.production.json"
        scope_records = [{"scope_id": sid, "scope_subject_sha256": p.governed_subject_sha256(rows_after[sid], exclude_status=False), "source_critical_sha256": rows_after[sid]["source_critical_sha256"], "review_status": rows_after[sid]["review_status"], "issue_ids": [v for v in rows_after[sid]["issue_ids"].split(";") if v], "notes": rows_after[sid]["notes"]} for sid in sids]
        producer = {"schema_version": 1, "dossier_type": "m1-alignment-batch", "stage": "M1", "batch_id": bid, "input_manifest_sha256": mh, "subject_sha256": subject, "scope_records": scope_records, "producer_task_id": task, "input_manifest_path": manifest_path, "inheritance": {"mapping_path": mapping_path, "mapping_sha256": digest(JOB / mapping_path), "common_reasoning": common_lock, "original_responsibility_unchanged": True, "new_work": "三处中文局部修订及现行182批输入重绑；未变文学判断保原链，不认领旧Read。"}, "candidate_status": "待独立C/A，未正式接受；终态字段仅为目标载荷"}
        assert not p._required_object_keys(producer, p.M1_ALIGNMENT_BATCH_DOSSIER_REQUIRED_KEYS, label=bid)
        check_errors = []
        indexed = p._records_by_declared_scope_set(scope_records, sids, label=bid, errors=check_errors)
        assert not check_errors
        for sid, (_, record) in indexed.items():
            assert not p._required_object_keys(record, p.M1_ALIGNMENT_SCOPE_RECORD_REQUIRED_KEYS, label=sid)
            projected = {**scopes_after[sid], "review_status": record["review_status"], "issue_ids": ";".join(record["issue_ids"]), "notes": record["notes"]}
            assert p.governed_subject_sha256(projected, exclude_status=False) == record["scope_subject_sha256"]
        writej(prod_path, producer)
        rid = f"RCP-20261006-{1000 + ordinal:04d}"
        receipts.append(dict(receipt_id=rid, task_id=task, role="producer", stage="M1", scope_id=bid, input_sha256=mh, output_path=prod_path, output_sha256=digest(JOB / prod_path), review_of_receipt_id="", context_policy="full-context", status="completed", created_at=now, notes="本次真实M1生产P；三字局部修订与旧接受责任继承；候选未登记，待真实C/A。"))
        batch_index.append({"ordinal": ordinal, "batch_id": bid, "scope_count": len(sids), "changed_scope_ids": [sid for sid in sids if sid in q_by_scope], "producer_receipt_id": rid, "producer_path": prod_path, "producer_sha256": digest(JOB / prod_path), "manifest_path": manifest_path, "manifest_sha256": mh, "subject_sha256": subject, "inheritance_path": mapping_path, "inheritance_sha256": digest(JOB / mapping_path)})
        if ordinal % 30 == 0:
            say({"phase": "标准候选manifest与生产JSON", "batches": ordinal})
    assert set(old_subjects_changed) == {a["batch_id"] for a in anchors.values()}
    receipt_path = f"{BASE}/producer-receipts.candidate.tsv"
    writetsv(receipt_path, rh, receipts)
    validated_p = p.validate_task_receipts(JOB / receipt_path)
    assert validated_p["valid"], validated_p["errors"]
    assert validated_p["accepted_chains"] == 0 and validated_p["receipt_count"] == 182
    writej(f"{BASE}/batch-index.json", {"ordering": "chinese_alignment_batches标准顺序，首批序号1", "batches": batch_index})
    writej(f"{BASE}/exact-diff.json", {"global_inputs_before": before_manifests[batches[0]["batch_id"]]["locked_inputs"], "global_inputs_after": manifest["locked_inputs"], "paragraphs": paragraph_diffs, "scope_payload_deltas": [x for x in scope_index if x["changed_payload_fields"]], "scope_input_deltas": input_diffs, "changed_batch_subjects": old_subjects_changed, "changed_manifests": 182, "changed_scopes": 3, "inherited_scopes": 2090, "critical_before": proposals["current_critical_sha256"], "critical_candidate": EXPECTED_CRITICAL})
    writej("build/pipeline-trial.json", {"candidate_accepted": False, "pipeline_sha256": inputs["scripts/novel_pipeline.py"]["sha256"], "functions": ["validate_baseline_manifest", "read_and_validate_baseline", "apply_patches（内部validate_patch_ledger）", "segment_corpus", "chinese_alignment_scopes", "chinese_alignment_batches", "chinese_alignment_batch_input_manifest", "chinese_alignment_batch_subject_sha256", "governed_subject_sha256", "validate_task_receipts", "validate_receipt_chain（既有链）", "validate_m1_alignment_batch_artifacts（既有链）"], "root_before": str(REPO), "root_candidate": str(JOB), "relocation": "仅本进程p.ROOT重定位至本job；配置只读，函数与验证器原样；不运行正式事务", "baseline_validated": True, "critical_before": proposals["current_critical_sha256"], "critical_candidate": EXPECTED_CRITICAL, "old_accepted_receipts": 546, "old_accepted_batches_validated": 182, "producer_only_receipts_valid": validated_p["valid"], "producer_only_receipt_count": 182, "candidate_accepted_chains": 0, "candidate_scope_count": 2093, "unchanged_scope_payload_count": 2090, "changed_paragraph_count": 3, "unchanged_paragraph_records": len(before_para) - 3, "preserved_unresolvable_count": 57, "candidate_manifest_count": 182, "changed_scope_input_count": len(input_diffs), "new_patch_results": [r for r in log_after if r["patch_id"] in {q["patch_id"] for q in additions}], "patch_records_before": len(patches_before["patches"]), "patch_records_after": len(patches_after["patches"]), "applied_patch_records_before": len(log_before), "applied_patch_records_after": len(log_after), "not_executed": ["本轮完整P/C/A链校验（C/A尚未发生）", "本轮validate_chinese_alignment完整接受验证", "m1-assemble", "全库入口与M2/M3验证", "根目录任何安装或正式写入"], "errors": []})
    for rel, old in protection.items():
        assert digest(REPO / rel) == old["sha256"], ("受保护输入漂移", rel)
    writej("build/protected-after.json", {"protected_file_count": len(protection), "all_byte_hashes_unchanged": True, "compared_against": "build/protected-before.json", "comparison_sha256": digest(JOB / "build/protected-before.json")})
    say({"phase": "候选已生成，尚待P最终核对冻结", "batches": 182, "scopes": 2093, "new_patch_count": 3, "candidate_critical": EXPECTED_CRITICAL, "protected_files": len(protection)})


if __name__ == "__main__":
    main()
