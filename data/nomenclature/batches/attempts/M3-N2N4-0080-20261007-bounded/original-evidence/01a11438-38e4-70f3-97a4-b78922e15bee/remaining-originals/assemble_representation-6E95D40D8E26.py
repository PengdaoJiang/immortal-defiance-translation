#!/usr/bin/env python3
"""Create the locked, meaning-preserving 0080 representation overlay."""

from __future__ import annotations

import hashlib
import json
import shutil
from pathlib import Path


JOB = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[4]

AH = Path("build/cli-construction/m3-0080-bounded-rework-producer-20261006-ah/job-01")
H = Path("build/cli-construction/m3-0080-local-followup-producer-20261007-h/job-01")
A_PATH = Path("data/nomenclature/batches/attempts/M3-N2N4-0080-20261007-local-final/adjudication.md")
COMMON_PATH = Path("data/cli-construction/m3-reviewed-representation-common-20261007.txt")

EXPECTED_INPUTS = {
    "AGENTS.md": "6BC8D9B1797D3D1E103A7297526D8BE58E6FA67D3B415C62B67251969B72985F",
    str(COMMON_PATH): "472CF3B90CB8BDC06427C0ED62280ADC5A2F69277EE80BC8AA578012E587D44F",
    str(A_PATH): "DC0B6C04291D7D8ABC4117405247F8314FF0431D2C28A671AE0B4CAF13F17A41",
    str(AH / "handoff-locks.json"): "B0ABDBC2C7EE150EA85BB6012A82FCFF7AA25AD44D81AAD4CB5B0A379C2BAA5F",
    str(AH / "producer.md"): "97EC39DBED9654BD283FE1358DBC3860A15BEBF4FFD93991EC79C996A3105ED8",
    str(AH / "item-decisions.jsonl"): "C8E7EE2E38DF71B88AA737DAB184913C44ADBB58ABF586B46EB11C55CD41EE86",
    str(AH / "use-delta.jsonl"): "6F93E66E16361512751E3B9F5CC240ED7BD4CA34FBAC39576D09CB59F71406B4",
    str(AH / "coverage-map.jsonl"): "9B91AC79CF2A581E3FE5FD69C52B7121B7FDA27A5829FE7F4DB5CF00457E4014",
    str(AH / "source-notes.md"): "BFFA7747A204C6AF0832AAA03C5620455C3F2CBC70001905A4E72CAF74642EF6",
    str(H / "handoff-locks.json"): "D68C595BFB8A06AA298F8DD01906DFD0725A885C0A4456A885942F89D17C1AEE",
    str(H / "input-locks.json"): "61DF4F948B52FBF620B9FD96511E218B77B30AC0520429BDD2BBC4BF5CA351CA",
    str(H / "producer.md"): "08DF1FBC9E7DFF78840145533151918A052322F24FFB33E69A59D1472F5A0888",
    str(H / "precise-delta.json"): "2311701D6C7DC9EA81D188717ED618E74AD4113FDCCD1668B91FE4C74099A508",
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def read_jsonl(path: Path):
    raw = path.read_bytes()
    text = raw.decode("utf-8")
    lines = text.splitlines(keepends=True)
    records = []
    for number, line in enumerate(lines, 1):
        body = line.rstrip("\r\n")
        if not body:
            raise ValueError(f"blank JSONL line at {path}:{number}")
        records.append((json.loads(body), line))
    return records


def write_jsonl(path: Path, records_and_lines) -> None:
    path.write_bytes("".join(line for _, line in records_and_lines).encode("utf-8"))


def json_bytes(value, ending: str) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")) + ending


def exact_use_overlay(base_path: Path, out_path: Path, operations):
    source = read_jsonl(base_path)
    by_id = {op["selector"]["delta_id"]: op for op in operations}
    if len(by_id) != len(operations):
        raise ValueError("duplicate use selector in precise delta")
    seen = {delta_id: 0 for delta_id in by_id}
    result = []
    changed = []
    for record, line in source:
        operation = by_id.get(record.get("delta_id"))
        if operation is None:
            result.append((record, line))
            continue
        delta_id = operation["selector"]["delta_id"]
        seen[delta_id] += 1
        if record != operation["before"]:
            raise ValueError(f"exact use before mismatch: {delta_id}")
        ending = line[len(line.rstrip("\r\n")):]
        after = operation["after"]
        result.append((after, json_bytes(after, ending)))
        changed.append(delta_id)
    if any(count != 1 for count in seen.values()):
        raise ValueError(f"use selectors not unique: {seen}")
    write_jsonl(out_path, result)
    return source, result, changed


def get_path(value, path):
    current = value
    for key in path:
        current = current[key]
    return current


def set_path(value, path, replacement):
    current = value
    for key in path[:-1]:
        current = current[key]
    current[path[-1]] = replacement


def exact_item_overlay(base_path: Path, out_path: Path, override_ops, field_ops):
    source = read_jsonl(base_path)
    item_counts = {}
    result_records = []
    changed_rows = set()
    override_hits = []
    field_hits = []
    for record, original_line in source:
        item_id = record.get("item_id")
        item_counts[item_id] = item_counts.get(item_id, 0) + 1
        row = json.loads(json.dumps(record, ensure_ascii=False))
        for op in override_ops:
            if item_id != op["item_id"]:
                continue
            field = op["field"]
            members = row[field]
            selected = [i for i, member in enumerate(members)
                        if member.get("delta_id") == op["member_selector"]["delta_id"]]
            if len(selected) != 1:
                raise ValueError(f"override selector not unique: {item_id}/{op['member_selector']}")
            index = selected[0]
            if members[index] != op["before"]:
                raise ValueError(f"exact item override before mismatch: {item_id}/{members[index].get('delta_id')}")
            members[index] = op["after"]
            override_hits.append((item_id, op["member_selector"]["delta_id"]))
            changed_rows.add(item_id)
        for op in field_ops:
            if item_id != op["item_id"]:
                continue
            current = get_path(row, op["field_path"])
            if current != op["before"]:
                raise ValueError(f"exact item field before mismatch: {item_id}/{op['field_path']}")
            set_path(row, op["field_path"], op["after"])
            field_hits.append((item_id, tuple(op["field_path"])))
            changed_rows.add(item_id)
        if row == record:
            result_records.append((record, original_line))
        else:
            ending = original_line[len(original_line.rstrip("\r\n")):]
            result_records.append((row, json_bytes(row, ending)))
    if any(count != 1 for count in item_counts.values()):
        raise ValueError("duplicate item_id in input item JSONL")
    if len(item_counts) != 280:
        raise ValueError(f"expected 280 items, got {len(item_counts)}")
    if len(override_hits) != 3 or len(field_hits) != 2:
        raise ValueError(f"unexpected item overlay hits: {override_hits}, {field_hits}")
    if changed_rows != {"NOM-000220", "NOM-000224", "NOM-000454", "NOM-002159"}:
        raise ValueError(f"unexpected changed item rows: {sorted(changed_rows)}")
    write_jsonl(out_path, result_records)
    return source, result_records, sorted(changed_rows), override_hits, field_hits


def substitute_once(source: str, before: str, after: str, expected: int, label: str) -> str:
    count = source.count(before)
    if count != expected:
        raise ValueError(f"{label}: expected {expected} exact occurrence(s), found {count}")
    return source.replace(before, after)


def load_current_task_id() -> str:
    event_path = JOB / "stdout.jsonl"
    first = event_path.read_text(encoding="utf-8").splitlines()[0]
    event = json.loads(first)
    if event.get("type") != "thread.started" or not event.get("thread_id"):
        raise ValueError("current identity must come from the first thread.started event")
    return event["thread_id"]


def nested_observation_count(coverage_records, use_by_id):
    count = 0
    for row, _ in coverage_records:
        selected = use_by_id.get(row.get("selected_delta_id"))
        if selected is None:
            raise ValueError(f"coverage selects absent use: {row.get('selected_delta_id')}")
        obs_span = row.get("span_0_based")
        selected_span = selected.get("span_0_based")
        if row.get("anchor") != selected.get("anchor") or not obs_span or not selected_span:
            continue
        if selected_span[0] <= obs_span[0] and obs_span[1] <= selected_span[1] and obs_span != selected_span:
            count += 1
    return count


def main() -> None:
    input_hashes = {}
    for relative, expected in EXPECTED_INPUTS.items():
        path = ROOT / relative
        actual = sha256(path)
        if actual != expected:
            raise ValueError(f"input hash mismatch for {relative}: {actual}")
        input_hashes[relative] = actual

    current_task_id = load_current_task_id()
    delta = read_json(ROOT / H / "precise-delta.json")
    if delta.get("producer_task_id") != "01a1140d-01d5-7872-b896-d4a11a3e9f7e":
        raise ValueError("unexpected overlay P identity")
    if len(delta["use_delta_replacements"]) != 8:
        raise ValueError("expected eight use replacements")
    if len(delta["item_override_replacements"]) != 3:
        raise ValueError("expected three item override replacements")
    if len(delta["item_field_replacements"]) != 2:
        raise ValueError("expected two item field replacements")
    if len(delta["text_replacements"]) != 2:
        raise ValueError("expected two prose synchronization replacements")

    base_dir = ROOT / AH
    merged_items_path = JOB / "item-decisions.jsonl"
    item_source, item_result, changed_item_ids, override_hits, field_hits = exact_item_overlay(
        base_dir / "item-decisions.jsonl",
        merged_items_path,
        delta["item_override_replacements"],
        delta["item_field_replacements"],
    )

    merged_uses_path = JOB / "use-delta.jsonl"
    use_source, use_result, changed_use_ids = exact_use_overlay(
        base_dir / "use-delta.jsonl",
        merged_uses_path,
        delta["use_delta_replacements"],
    )

    coverage_source = read_jsonl(base_dir / "coverage-map.jsonl")
    shutil.copyfile(base_dir / "coverage-map.jsonl", JOB / "coverage-map.jsonl")
    if sha256(JOB / "coverage-map.jsonl") != input_hashes[str(AH / "coverage-map.jsonl")]:
        raise ValueError("coverage map was not retained byte-for-byte")

    prose_counts = {}
    for operation in delta["text_replacements"]:
        source_path = base_dir / operation["file"]
        source_text = source_path.read_text(encoding="utf-8")
        updated = substitute_once(
            source_text,
            operation["before"],
            operation["after"],
            operation["expected_occurrences"],
            operation["file"],
        )
        output_name = "base-P-producer.md" if operation["file"] == "producer.md" else operation["file"]
        output_path = JOB / output_name
        output_path.write_bytes(updated.encode("utf-8"))
        prose_counts[operation["file"]] = operation["expected_occurrences"]

    item_records = [record for record, _ in item_result]
    use_records = [record for record, _ in use_result]
    coverage_records = [record for record, _ in coverage_source]
    item_ids = [row["item_id"] for row in item_records]
    use_ids = [row["delta_id"] for row in use_records]
    coverage_selected = {row["selected_delta_id"] for row in coverage_records}
    use_by_id = {row["delta_id"]: row for row in use_records}
    nested_count = nested_observation_count(coverage_source, use_by_id)
    r06_mappings = [row for row in coverage_records
                    if "NOM-000955" in row.get("item_ids", []) and row.get("inherited_candidate_id")]
    r06_candidate_ids = {row["inherited_candidate_id"] for row in r06_mappings}

    if len(item_records) != 280 or len(set(item_ids)) != 280:
        raise ValueError("final item coverage is not 280 unique records")
    if len(use_records) != 487 or len(set(use_ids)) != 487:
        raise ValueError("final selected-use coverage is not 487 unique records")
    if len(coverage_records) != 553 or len(coverage_selected) != 487:
        raise ValueError("final observation-to-output coverage mismatch")
    if nested_count != 67:
        raise ValueError(f"expected 67 nested observations after overlay, got {nested_count}")
    if len(r06_mappings) != 52 or len(r06_candidate_ids) != 52:
        raise ValueError("the 52 R06 original candidate mappings were not retained distinctly")

    six_keys = {
        "semantic_coverage", "ecological_niche", "sound", "morphology", "register", "false_association"
    }
    if any(set(row.get("six_tests", {})) != six_keys for row in item_records):
        raise ValueError("one or more item rows lack the original six tests")

    for assertion in delta["coverage"]["assert_original_records"]:
        matches = [row for row in coverage_records if row.get("delta_id") == assertion["delta_id"]]
        if len(matches) != 1:
            raise ValueError(f"coverage assertion selector is not unique: {assertion['delta_id']}")
        for key, value in assertion.items():
            if matches[0].get(key) != value:
                raise ValueError(f"coverage assertion failed: {assertion['delta_id']}/{key}")

    for delta_id, expected in delta["explicit_unchanged"].items():
        if use_by_id.get(delta_id) != expected:
            raise ValueError(f"explicitly unchanged use changed: {delta_id}")

    for item_id, member_id in (("NOM-000224", "D0337"), ("NOM-000454", "D0337"), ("NOM-000220", "D0424")):
        item = next(row for row in item_records if row["item_id"] == item_id)
        members = [row for row in item["local_use_overrides"] if row.get("delta_id") == member_id]
        expected_english = use_by_id[member_id]["english"]
        if len(members) != 1 or members[0].get("english") != expected_english:
            raise ValueError(f"item/use alignment failed: {item_id}/{member_id}")

    # Check the unchanged item rows were inherited without reserialization.
    source_item_lines = {row["item_id"]: line for row, line in item_source}
    output_item_lines = {row["item_id"]: line for row, line in item_result}
    unchanged_rows_byte_exact = [item_id for item_id in item_ids if item_id not in changed_item_ids
                                 and source_item_lines[item_id] == output_item_lines[item_id]]
    if len(unchanged_rows_byte_exact) != 276:
        raise ValueError(f"expected 276 item rows byte-identical to ah base, got {len(unchanged_rows_byte_exact)}")
    source_use_lines = {row["delta_id"]: line for row, line in use_source}
    output_use_lines = {row["delta_id"]: line for row, line in use_result}
    unchanged_use_ids = set(use_ids) - set(changed_use_ids)
    unchanged_use_byte_exact = [delta_id for delta_id in unchanged_use_ids
                                if source_use_lines[delta_id] == output_use_lines[delta_id]]
    if len(unchanged_use_byte_exact) != 479:
        raise ValueError(f"expected 479 use rows byte-identical to ah base, got {len(unchanged_use_byte_exact)}")

    task_id = current_task_id
    representation = f"""# M3-N2N4-0080 最终保义表示合成稿

本文件与同目录的 `item-decisions.jsonl`、`use-delta.jsonl`、`coverage-map.jsonl` 及 `source-notes.md` 共同构成可核对的完整合成表示。此任务只进行锁定P/A决定的精确投影，不承担文学P/C/A判断；本稿未accepted，不生成正式subject或receipt。

## 版本和责任链

- 当前机械合成任务：`{task_id}`，身份取本job `stdout.jsonl` 首条 `thread.started.thread_id`。
- 基稿P：`01a110b8-21ad-7fe1-92ef-641ea76943dd`；独立C：`01a113fc-9250-7151-9187-8e063bd7aa6e`。基稿及完整来源说明按本job `handoff-locks.json` 所列原路径和SHA锁引用。
- 局部续作P：`01a1140d-01d5-7872-b896-d4a11a3e9f7e`；其C：`01a11415-75be-72b0-b870-9898cc720330`。现行A为主任务 `01a0b8cd-4168-7bb2-a7fd-afa33b150d85`，只明确裁定采用F01—F05局部修订；其锁定原文及哈希列于handoff。
- 此次只把ah全稿与h的精确差分合为一份表示。每个未覆盖字段保留基稿值和原署属；八个用途记录、三个item override、两项item说明和两处正文同步逐项来自h P，按末A的明确裁定采用。此任务不将继承判断记为自己的文学结论。
- `base-P-producer.md`是基稿P说明的合成副本，仅按h的精确差分同步F01一句；原P身份和责任不变。其余局部解释以h P说明及末A为准；原始文件均由handoff锁定引用。
- 本表示所依赖的中文固定副本为D758；当前正式M1为B571，M2有限版本绑定仍待根任务完成。本合成不把D758冒作当前正式绑定，也不等待或伪签M2接受。

## 完整覆盖和实际变更

- `item-decisions.jsonl`：280项，含每项完整原决定、六项测试、来源/限制、局部用法、披露边界、未决及继承归属。此次仅更新四个item记录中由差分明示的五处字段；其余276行与ah基稿逐字节相同。P/A所述原253项未变判断继续继承，本任务没有重研这些判断。
- `use-delta.jsonl`：487个唯一局部选择。553条实际观察在`coverage-map.jsonl`逐条保留且文件字节完全相同；观察仍映射至487个输出，其中嵌套观察67条。完整短语输出消费内部称名一次，不把观察重复成另一个英文输出。
- F01 / D0337：最终英语为 `Uncle, am I nothing more to you than a body for Sister Wan'er to awaken in?`。保“在你眼中”的关系归因、周茹第一人称和婉儿借身体苏醒的关系；原词语span不变，末问号只兑现一次。
- F02 / D0424：最终选择覆盖完整短句 `你等着，你给许爷爷等着`，英语为 `Just you wait! I, Grandpa Xu, am telling you—just you wait!`。不再保留旧姓名片段`me, Grandpa Xu`作为并行输出。前句D0423 `你家许爷爷` → `me, your Grandpa Xu`完整不变；末叹号只兑现一次，逗号和引号留在短句外。
- F03 / D0503—D0505：英语`Lü Zihao`及955/956、candidate_id、route不变，说明改归苍松子的判断/话语，且不推定完全无声。D0532同保英语和接口，改为水道子独处自语、向不在场当前借名者遥指呼名；保第二人称呼语，不写成当面对话。
- F04 / D0041：英语`Zhou Yi—Brother Zhou—forget me`不变；role改为王林离去时重复告别称呼，撤去“临死”的增义。
- F05 / D0012：`Huan'er`不变；role改为师长对弟子的亲称。NOM-002159的`local_relationship_scope`与`six_tests.ecological_niche`同步记录266P37—41明确师徒、但不认证父子/血缘，也不把后段关系提前套用旧锚。D0013 `young master of the Ink-Wash Order`保留既有本地接口效力，不接受NOM-000395全项目译名。source-notes同步限定“少门主”语义。

## 保留的限度

- NOM-000676的1594P35仍为有界未决：保留`Ping'er`表层，撤出该处普通正向绑定；不改中文、不造别名，也不以此重开其他279项。
- NOM-000955/956的52条吕子浩映射、原candidate_id和route照继承。本包不裁王林人物身份。1132P27原主记录与1144P29“师叔祖吕子浩”对当前借名者的归因仍是待完整人物P协调的具体交叉接口，本包不选边。
- 来源URL、访问日期、页码、声源、条件、排除和各层署属沿锁定P/C/A原稿保留。没有新增外部研究或接受跨包词根；M3整体仍待真正P确认此合成表示、另一独立C核实际英语及适格A裁定。M2新版本绑定和正式M3 QA仍由根任务处理。本稿不是正式接受。
"""
    (JOB / "representation.md").write_text(representation, encoding="utf-8", newline="\n")

    validation = {
        "task_id": task_id,
        "task_id_source": "current job stdout.jsonl first thread.started.thread_id; read only",
        "status": "mechanical overlay verified; literary P confirmation and downstream review pending; not accepted",
        "input_hashes": input_hashes,
        "counts": {
            "items": len(item_records),
            "unique_items": len(set(item_ids)),
            "uses": len(use_records),
            "unique_uses": len(set(use_ids)),
            "coverage_observations": len(coverage_records),
            "unique_selected_outputs": len(coverage_selected),
            "nested_observations": nested_count,
            "R06_original_candidate_mappings": len(r06_mappings),
            "R06_unique_original_candidate_ids": len(r06_candidate_ids),
        },
        "precise_overlay": {
            "use_replacements": changed_use_ids,
            "item_override_replacements": override_hits,
            "item_field_replacements": [[item_id, list(path)] for item_id, path in field_hits],
            "unique_changed_item_records": changed_item_ids,
            "prose_sync_occurrences": prose_counts,
        },
        "inheritance_checks": {
            "item_rows_byte_identical_to_ah_base": len(unchanged_rows_byte_exact),
            "use_rows_byte_identical_to_ah_base": len(unchanged_use_byte_exact),
            "coverage_map_byte_identical_to_ah_base": True,
            "all_280_items_retain_exact_six_test_keys": True,
            "explicit_unchanged_D0423_and_D0013_match": True,
            "coverage_assertions_match_locked_delta": True,
            "all_553_observations_resolve_to_selected_use": True,
            "all_52_R06_candidate_ids_remain_distinct": True,
            "item_override_english_matches_selected_use": True,
        },
        "limits": [
            "Mechanical checks validate hashes, exact overlays, record counts and linkages, not literary correctness or formal package QA.",
            "The 253 previously unaffected literary decisions are inherited under the locked P/A account; they were not re-researched here.",
            "1594P35 remains unresolved; the 1132P27/1144P29 cross-package identity interface is not adjudicated here.",
            "No M2 acceptance, formal subject, receipt, M4, pilot translation or full translation is asserted.",
        ],
    }
    (JOB / "local-validation.json").write_text(
        json.dumps(validation, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n"
    )

    outputs = [
        "assemble_representation.py",
        "item-decisions.jsonl",
        "use-delta.jsonl",
        "coverage-map.jsonl",
        "base-P-producer.md",
        "source-notes.md",
        "representation.md",
        "local-validation.json",
    ]
    output_locks = [{"path": name, "sha256": sha256(JOB / name)} for name in outputs]
    direct_inputs = [{"path": relative.replace("\\", "/"), "sha256": digest}
                     for relative, digest in input_hashes.items()]
    lock = {
        "lock_version": 1,
        "package": "M3-N2N4-0080",
        "artifact_role": "mechanically merged complete representation; pending true P confirmation; not accepted",
        "created_on": "2026-10-07",
        "task": {
            "task_id": task_id,
            "role": "meaning-preserving representation assembly; no new literary judgment",
            "model": "GPT-6 Luna/max per task specification",
            "task_id_source": "this job stdout.jsonl first thread.started.thread_id; mutable host log is read-only",
        },
        "representation": "The locked ah 280-item/487-use/553-observation package, with the exact eight-use, three-item-override, two-item-explanation and two-prose replacements from the hash-locked h precise delta. Coverage is retained byte-for-byte. No formal subject or receipt is issued.",
        "literary_chain": {
            "base_producer_task_id": "01a110b8-21ad-7fe1-92ef-641ea76943dd",
            "base_counter_reviewer_task_id": "01a113fc-9250-7151-9187-8e063bd7aa6e",
            "followup_producer_task_id": "01a1140d-01d5-7872-b896-d4a11a3e9f7e",
            "followup_counter_reviewer_task_id": "01a11415-75be-72b0-b870-9898cc720330",
            "current_bounded_adjudicator_task_id": "01a0b8cd-4168-7bb2-a7fd-afa33b150d85",
            "current_adjudication_scope": "F01-F05 exact local overlay adopted; this does not formally accept the complete package or this assembled representation.",
        },
        "inputs": direct_inputs,
        "outputs": output_locks,
        "scope": {
            "active_item_count": 280,
            "selected_use_count": 487,
            "coverage_observation_count": 553,
            "nested_observation_count": nested_count,
            "R06_original_candidate_mapping_count": len(r06_mappings),
            "R06_unique_original_candidate_id_count": len(r06_candidate_ids),
            "use_replacements": changed_use_ids,
            "changed_item_records": changed_item_ids,
            "unresolved": [
                "1594P35 remains unresolved with its bounded Ping'er surface disposition.",
                "The 1132P27/1144P29 original-name versus current-borrowed-name cross-package interface remains for the complete-person P.",
            ],
        },
        "validation": {
            "path": "local-validation.json",
            "sha256": sha256(JOB / "local-validation.json"),
            "scope": "hashes, exact before/after replacements, preservation, counts, coverage and linkage only; no literary acceptance",
        },
        "source_binding": {
            "directory": "build/cli-construction/root-m3-read-source-20261007-a",
            "critical_text_sha256": "D7587CC49EF6DF29944F00F8FA821E2333D02A842CB28B13CF98A38037958D00",
            "paragraph_manifest_sha256": "86572BC3DFF9B2AE4E7BAECEB4906BBE2F93E4B9FA67DB209E07F6AD9DBB6FDB",
            "limit": "Inherited locked source for these literary decisions; current formal M1 is B571, and new M2 version binding remains root responsibility.",
        },
        "formal_subject_or_receipt": None,
        "next": "A real P confirms that the merged output preserves the locked literary decisions; a distinct independent C checks the actual English representation and retained review chain; an eligible A records the final disposition. Stop at M3.",
    }
    (JOB / "handoff-locks.json").write_text(
        json.dumps(lock, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n"
    )

    print(json.dumps({"task_id": task_id, "outputs": output_locks, "counts": validation["counts"]},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
