from __future__ import annotations

import csv
import hashlib
import io
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[3]
P = ROOT / "build/cli-construction/m3-organizations-additions-local-rework-20261007-cx/job-01"
C = ROOT / "build/cli-construction/m3-resumed-four-counters-20261011-dd/job-02"
ROOT_A = ROOT / "data/nomenclature/batches/attempts/M3-organizations-additions-20261011-local-issues/adjudication.md"
CRITICAL_SHA = "B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0"
PARAGRAPHS_SHA = "4D6960D72CB039F5C23557820204448EAB82B8301E06C9F21AC8B3FEB40328BD"
M2_SHA = "D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA"
PROJECTION_SHA = "F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C"
WRONG_CRITICAL_SHA = "B57118A8A95AFE2F88562F6F3FE820AC99895927B1752D27B19FEE21139F1EB0"

INPUTS = [
    ("AGENTS.md", ROOT / "AGENTS.md", "6BC8D9B1797D3D1E103A7297526D8BE58E6FA67D3B415C62B67251969B72985F", "完整阅读；规则输入"),
    ("root_adjudication.md", ROOT_A, "2DB99EBCD4909C0DA51838D0AE811E0E8038106C5C45FEECF3B0B539E439E34D", "完整阅读；当前返修范围与E018重复处分"),
    ("direct_P/handoff-locks.json", P / "handoff-locks.json", "600C99F5B3EC74D04D64E7D5ECA2320494CBC03D127230F9D9090D88748F7B10", "核对受审版本、链路与输入锁"),
    ("direct_P/screening.md", P / "screening.md", "B6C071FEE59A31E446E21AD6CA34C7F8FF766061DF52EC9AF3B34145BC1B90EF", "完整阅读；复用既有中文解释及证据限度"),
    ("direct_P/candidate-dispositions.tsv", P / "candidate-dispositions.tsv", "CA0B6D991836D457EA662F0D29DDB8BDD0A4907B65AA1D9614B480974279C75B", "完整表作输入；逐项返修仅七行"),
    ("direct_P/payload-proposals.jsonl", P / "payload-proposals.jsonl", "6FD4E0E5B6001803F6893D018F3FBA6738103087140FDC16FF78D614599E9BD1", "R006/R009/R016载荷完整阅读；37条仅继承并计数"),
    ("direct_P/use-addenda.tsv", P / "use-addenda.tsv", "D65F5FE65A7BE60473EFB5E770DEFC753DAFEA8D134B63DB096BBA662648963D", "R040-U01/U02按锁继承；未重写"),
    ("direct_P/exact-diff.jsonl", P / "exact-diff.jsonl", "B2C5F250F31778CAB7D4DD7704B048BFB91BF39A7F9FFE32D587315C2916EA59", "只核锁；不重放旧过程差分"),
    ("direct_P/exact-diff.md", P / "exact-diff.md", "5A1FC96C0BC7D9F15D068809B17A5D472CF084D0631F681F3AAB411DEF25E345", "完整阅读；理解原差分范围"),
    ("direct_P/qa.json", P / "qa.json", "03A63F77D76670CF946DC67E0F10838EA81AD210F28E609993991838305543AE", "锁定并核对旧版本哈希误抄位置"),
    ("direct_C/handoff-locks.json", C / "handoff-locks.json", "960D67E47DF6B3F91ACF79E7260CB1A8C8E41F0C8594B58A01A77C79AC98DA8C", "核对独立C受审范围、差分和阅读界限"),
    ("direct_C/counter-review.md", C / "counter-review.md", "4751D104D75A90C26B7ED48728EFCF784FBAC39460D80A8D7A7A53492267B82A", "完整阅读"),
    ("direct_C/field-corrections.jsonl", C / "field-corrections.jsonl", "717D76C9D0C5FFD4DC9F487D4768C28EC345AE18A52289AF674EC72D317F7C4C", "完整阅读14条；按当前根A落实CF01—CF11，CF12—CF14仅作版本澄清"),
    ("direct_C/item-opinions.md", C / "item-opinions.md", "50C3DE167E2BE7ACA6C2407F9AB24D59EE3BFDB20448F04130943463CC6C4310", "只读七个受影响行及其接口意见"),
    ("direct_C/source-checks.md", C / "source-checks.md", "BDF205179086E52E00C8270158C03B6F0424060DB58955F9E008E3F60E60550A", "仅锁定继承外源链；本任务未重读或新增访问"),
    ("build/zh-critical.txt", ROOT / "build/zh-critical.txt", CRITICAL_SHA, "仅核完整文件哈希；本任务未全文阅读"),
    ("build/manifests/paragraphs.jsonl", ROOT / "build/manifests/paragraphs.jsonl", PARAGRAPHS_SHA, "只以稳定段落ID抽读下列35个zh_critical窗口"),
    ("data/editorial/m2-chinese-nomenclature-snapshot.json", ROOT / "data/editorial/m2-chinese-nomenclature-snapshot.json", M2_SHA, "仅核哈希；不重审M2"),
]

READ_IDS = (
    ["SU-000233-P0056", "SU-000250-P0027", "SU-000250-P0034", "SU-000258-P0042"]
    + [f"SU-000401-P{i:04d}" for i in range(17, 22)]
    + [f"SU-001071-P{i:04d}" for i in range(40, 49)]
    + ["SU-001498-P0018", "SU-001499-P0042", "SU-001502-P0019"]
    + ["SU-001802-P0050", "SU-001802-P0054", "SU-001802-P0057"]
    + [f"SU-001803-P{i:04d}" for i in range(1, 12)]
)
ROW_KEY_FIELD = "行键（仅本job）"
E018_NEW_DISPOSITION = "已登记；与罗天长老团的同指范围未决"
EXPECTED_AFFECTED = ["R006", "R009", "R016", "E006", "R037", "E018", "R043"]


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def rel(path: Path) -> str:
    return path.resolve().relative_to(ROOT.resolve()).as_posix()


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def encode_json(obj) -> bytes:
    return (json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def verify_inputs():
    records = []
    for name, path, expected, read_scope in INPUTS:
        actual = sha256_file(path)
        if actual != expected:
            raise RuntimeError(f"input hash mismatch: {name}: {actual} != {expected}")
        records.append({
            "name": name,
            "path": rel(path),
            "sha256": actual,
            "bytes": path.stat().st_size,
            "read_scope": read_scope,
            "read_only": True,
        })
    return records


def read_identity():
    stdout = JOB / "stdout.jsonl"
    with stdout.open("r", encoding="utf-8") as f:
        first = f.readline().strip()
    event = json.loads(first)
    if event.get("type") != "thread.started" or not event.get("thread_id"):
        raise RuntimeError("first stdout event is not the current thread.started record")
    return event


def load_table():
    path = P / "candidate-dispositions.tsv"
    raw = path.read_bytes()
    text = raw.decode("utf-8")
    newline = "\r\n" if b"\r\n" in raw else "\n"
    stream = io.StringIO(text, newline="")
    reader = csv.DictReader(stream, delimiter="\t")
    fields = reader.fieldnames
    rows = list(reader)
    if not fields or ROW_KEY_FIELD not in fields:
        raise RuntimeError("unexpected candidate-dispositions header")
    if len(rows) != 69 or len({r[ROW_KEY_FIELD] for r in rows}) != 69:
        raise RuntimeError("expected 69 unique candidate-disposition rows")
    counts = {
        "R": sum(r[ROW_KEY_FIELD].startswith("R") for r in rows),
        "E": sum(r[ROW_KEY_FIELD].startswith("E") for r in rows),
        "X": sum(r[ROW_KEY_FIELD].startswith("X") for r in rows),
    }
    if counts != {"R": 44, "E": 22, "X": 3}:
        raise RuntimeError(f"unexpected row classes: {counts}")
    original_lines = raw.splitlines(keepends=True)
    if len(original_lines) != 70:
        raise RuntimeError("table contains multiline or unexpected serialized rows")
    for row in rows:
        if any("\r" in v or "\n" in v or "\t" in v for v in row.values()):
            raise RuntimeError("embedded TSV delimiter/newline prevents exact row preservation")
    return fields, rows, newline, original_lines


def load_corrections():
    path = C / "field-corrections.jsonl"
    records = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    if len(records) != 14:
        raise RuntimeError(f"expected all 14 C correction records, found {len(records)}")
    by_key = {r["correction_key"]: r for r in records}
    if len(by_key) != 14:
        raise RuntimeError("duplicate correction key")
    applied = [by_key[f"CF{i:02d}"] for i in range(1, 12)]
    for record in applied:
        if record.get("source_sha256") != "CA0B6D991836D457EA662F0D29DDB8BDD0A4907B65AA1D9614B480974279C75B":
            raise RuntimeError(f"C correction not bound to the reviewed P table: {record['correction_key']}")
    return applied, [by_key[f"CF{i:02d}"] for i in range(12, 15)]


def apply_changes(fields, source_rows, c_corrections, root_text):
    rows = [dict(r) for r in source_rows]
    by_row = {r[ROW_KEY_FIELD]: r for r in rows}
    diff = []
    for c in c_corrections:
        row_key = c["row_key"]
        field = c["field"]
        row = by_row[row_key]
        if field not in fields or row.get(field) != c["old"]:
            raise RuntimeError(f"old-value mismatch for {c['correction_key']} {row_key}/{field}")
        row[field] = c["new"]
        diff.append({
            "diff_key": c["correction_key"],
            "row_key": row_key,
            "field": field,
            "old": c["old"],
            "new": c["new"],
            "basis": {
                "kind": "current-root-directed-use-of-independent-C-correction",
                "source_path": c["source_file"],
                "source_sha256": c["source_sha256"],
                "source_anchors": c.get("source_anchors"),
                "rationale": c["rationale"],
                "C_status": c["status"],
            },
        })

    e018 = by_row["E018"]
    old = e018["处分"]
    if old != "已登记；不等于罗天长老团":
        raise RuntimeError(f"unexpected E018 duplicate disposition: {old}")
    required_clause = "E018“处分”现值“已登记；不等于罗天长老团”"
    if required_clause not in root_text:
        raise RuntimeError("current root adjudication does not contain the E018 duplicate-disposition direction")
    e018["处分"] = E018_NEW_DISPOSITION
    diff.append({
        "diff_key": "ROOT-A-E018-DISPOSITION-SYNC",
        "row_key": "E018",
        "field": "处分",
        "old": old,
        "new": E018_NEW_DISPOSITION,
        "basis": {
            "kind": "direct-current-root-adjudication",
            "source_path": rel(ROOT_A),
            "source_sha256": sha256_file(ROOT_A),
            "source_section": "同一问题的直接重复载体；后继须与未知同指范围一致",
            "rationale": "删除“已证不等于”的重复断言；保留NOM-000823既有登记，实际同指范围仍未决。",
        },
    })
    if len(diff) != 12:
        raise RuntimeError("expected eleven C field suggestions plus the root-directed E018 disposition sync")
    row_order = {key: i for i, key in enumerate(EXPECTED_AFFECTED)}
    diff.sort(key=lambda item: (row_order[item["row_key"]], fields.index(item["field"])))
    return rows, diff


def serialize_table(fields, rows, newline):
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(
        stream,
        fieldnames=fields,
        delimiter="\t",
        lineterminator=newline,
        quoting=csv.QUOTE_MINIMAL,
        extrasaction="raise",
    )
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode("utf-8")


def verify_table_delta(source_rows, successor_rows, original_lines, successor_bytes, diff):
    source_by = {r[ROW_KEY_FIELD]: r for r in source_rows}
    final_by = {r[ROW_KEY_FIELD]: r for r in successor_rows}
    target_fields = {}
    for item in diff:
        target_fields.setdefault(item["row_key"], set()).add(item["field"])
    actual = []
    for key in source_by:
        before, after = source_by[key], final_by[key]
        changed = [field for field in before if before[field] != after[field]]
        if changed:
            for field in changed:
                actual.append((key, field, before[field], after[field]))
        allowed = target_fields.get(key, set())
        if set(changed) != allowed:
            raise RuntimeError(f"unexpected field set for {key}: {changed} != {sorted(allowed)}")
    expected = {(d["row_key"], d["field"], d["old"], d["new"]) for d in diff}
    if set(actual) != expected or len(actual) != 12:
        raise RuntimeError("successor table does not have exactly the 12 declared old/new field changes")
    if list(final_by) != list(source_by):
        raise RuntimeError("row order or row identities changed")

    lines = successor_bytes.splitlines(keepends=True)
    if len(lines) != len(original_lines):
        raise RuntimeError("successor table serialization changed row count")
    if lines[0] != original_lines[0]:
        raise RuntimeError("successor table header bytes changed")
    untouched = [k for k in source_by if k not in target_fields]
    for index, key in enumerate(source_by, start=1):
        if key not in target_fields and lines[index] != original_lines[index]:
            raise RuntimeError(f"untouched row bytes changed: {key}")
    return {
        "field_changes": 12,
        "affected_rows": EXPECTED_AFFECTED,
        "unaffected_rows_byte_identical": len(untouched),
        "header_byte_identical": True,
        "row_order_and_identity_preserved": True,
    }


def check_inherited_payloads():
    payload_path = P / "payload-proposals.jsonl"
    payload_lines = [line for line in payload_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    if len(payload_lines) != 37:
        raise RuntimeError(f"expected 37 inherited payload records, found {len(payload_lines)}")
    use_path = P / "use-addenda.tsv"
    with use_path.open("r", encoding="utf-8", newline="") as f:
        uses = list(csv.DictReader(f, delimiter="\t"))
    if len(uses) != 2:
        raise RuntimeError(f"expected two inherited R040 use records, found {len(uses)}")
    use_keys = [next(iter(row.values())) for row in uses]
    if set(use_keys) != {"R040-U01", "R040-U02"}:
        raise RuntimeError(f"unexpected R040 use keys: {use_keys}")
    return len(payload_lines), use_keys


def build_expected_outputs():
    input_records = verify_inputs()
    identity_event = read_identity()
    identity = {
        "source": "本job宿主 stdout.jsonl 第一行",
        "event": identity_event,
        "owner_or_inherited_environment_used": False,
    }

    root_text = ROOT_A.read_text(encoding="utf-8")
    p_handoff = load_json(P / "handoff-locks.json")
    p_qa = load_json(P / "qa.json")
    for location, value in [
        ("handoff.fixed_versions.critical_sha256", p_handoff["fixed_versions"]["critical_sha256"]),
        ("handoff.evidence_boundary.new_direct_read.sha256", p_handoff["evidence_boundary"]["new_direct_read"]["sha256"]),
        ("qa.fixed_versions.critical_sha256", p_qa["fixed_versions"]["critical_sha256"]),
    ]:
        if value != WRONG_CRITICAL_SHA:
            raise RuntimeError(f"expected the documented old F6F3 transcription at {location}, got {value}")
    critical_input = next(x for x in p_handoff["inputs"] if x["path"] == "build/zh-critical.txt")
    if critical_input["sha256"] != CRITICAL_SHA:
        raise RuntimeError("P's correct critical input lock does not match the physical file")

    c_corrections, metadata_corrections = load_corrections()
    fields, original_rows, newline, original_lines = load_table()
    final_rows, diff = apply_changes(fields, original_rows, c_corrections, root_text)
    table_bytes = serialize_table(fields, final_rows, newline)
    table_delta_qa = verify_table_delta(original_rows, final_rows, original_lines, table_bytes, diff)
    payload_count, use_keys = check_inherited_payloads()

    paragraph_path = ROOT / "build/manifests/paragraphs.jsonl"
    found_ids = set()
    with paragraph_path.open("r", encoding="utf-8") as f:
        for line in f:
            if any(paragraph_id in line for paragraph_id in READ_IDS):
                obj = json.loads(line)
                if obj.get("paragraph_id") in READ_IDS:
                    found_ids.add(obj["paragraph_id"])
    if found_ids != set(READ_IDS):
        missing = sorted(set(READ_IDS) - found_ids)
        raise RuntimeError(f"direct source anchors missing from locked paragraph manifest: {missing}")

    diff_bytes = b"".join(
        (json.dumps(item, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8")
        for item in diff
    )
    identity_bytes = encode_json(identity)
    table_path = JOB / "candidate-dispositions.tsv"
    diff_path = JOB / "field-diff.jsonl"

    producer = f"""# 组织新增七行说明的局部返修 P

日期：2026-10-11  
真实生产任务：{identity_event["thread_id"]}（仅取本 job stdout.jsonl 首条 thread.started）  
阶段与角色：M3 限定中文返修生产 P
执行配置：Luna/max（本任务指定）  
状态：待新的独立中文 C 与根 A 审理；未 accepted

## 受审链与范围

当前根裁定为 data/nomenclature/batches/attempts/M3-organizations-additions-20261011-local-issues/adjudication.md（SHA-256 {sha256_file(ROOT_A)}）。直接 P 为 01a11683-a07b-77e0-a839-9eb8f69698dd，handoff SHA-256 600C99F5B3EC74D04D64E7D5ECA2320494CBC03D127230F9D9090D88748F7B10；独立 C 为 01a1292c-315c-71f2-b497-2cc8d951ad39，handoff SHA-256 960D67E47DF6B3F91ACF79E7260CB1A8C8E41F0C8594B58A01A77C79AC98DA8C。按当前根裁定，仅同步 R006、R009、R016、E006、R037、E018、R043 七行；C 的 CF01—CF11 按根裁定落实，另将 E018 的重复“已证不等于”处分同步为同指范围未决。

## 七行处分

- R006 青木崖：250P34把青木崖明列在“我四派”成员中，组织义成立；258P42又以“所在之处”和异变从青木崖飘起表现驻地转指。保留组织／驻地双用，不悬置为可能仅是地名，不另造地点或沿革。
- R009 豸魔道：401P17—21直称其山门、门派、弟子与分散居处，并明说功法为虫修之术。字段归为组织／门派；“道”字不据以附加现实道教属性或创派史。
- R016 松云道：1802P57把“三道宗”定位置于杜青所述声源；1803P5—10才提出偷学／深厚背景的条件猜测，后者包含送上或传授功法的假设。两层分开，不登记王林实际门籍或确定传授关系。
- E006 五派联盟：保233P56的“五派联盟”称名与“四级修真国”描述，以及四派联盟的四个明列成员和实字。地域、历史及组织关系未证；不补造两者组织生态差异，也不自动合并或改数。
- R037 罗天长老团：保联盟总部发布封命、抵抗罗天修士一甲子、合条件者进罗天长老团三层关系。其敌我归属／称名冲突与NOM-000823的关系未裁；不以尚未实际入团证明制度不同，也不强并。
- E018 联盟长老团：保NOM-000823既有登记，但处分改为“与罗天长老团的同指范围未决”。1071P44只作R037争议锚，不作为823的新增直接正面锚；不再断言两者地点、来源、功能必异。
- R043 破灭宗：1498P18召破天宗宗主赴神宗、1499P42写其赴神宗、1502P19出现破灭宗宗主，同一宗主行动链强支持局部同指疑点。保持有界未决；无正式FORM与字形原因未裁不抹去该证据，也不校改底本、不新建第二宗。

## 差分与继承

candidate-dispositions.tsv 是完整 44 R／22 E／3 X 后继表。field-diff.jsonl 对照直接 P 的最终表，精确列出 12 个字段变化；其余 62 行逐行字节不变，受影响七行内的其它字段也不变。旧142条过程差分未作为补丁重放，没有新增行、对象或正式 ID；七个既有未决行及对象边界保留。

37条未接受、未分配正式ID的候选载荷只引用直接P锁定文件，保留其原生产责任；R040-U01与R040-U02两条白虎用法也只引用原 use-addenda.tsv，不重写、不把它们算作新增候选。既有外源链只引用直接P screening.md 与直接C source-checks.md 锁；本次没有新外源访问、正面源流主张、源日期改动或全量重审。

## 版本澄清

当前实际 build/zh-critical.txt SHA-256 为 {CRITICAL_SHA}；段落索引为 {PARAGRAPHS_SHA}，M2 snapshot 为 {M2_SHA}。F0CA 中文 projection 仅继承旧锁，未重算。旧P的 handoff 中 fixed_versions.critical_sha256 与 evidence_boundary.new_direct_read.sha256，以及旧P qa.json 的 fixed_versions.critical_sha256，三处把中段误写为 F6F3；正确值为实物及P输入锁中的 F6E3。旧P的handoff、QA及其它冻结稿均未改写，这只是新交接的元数据澄清，不是源版本变化。

## 实读窗口与有限 QA

本次按稳定ID直接读锁定 build/manifests/paragraphs.jsonl 中35段的 zh_critical：SU-000233-P0056；SU-000250-P0027/P0034；SU-000258-P0042；SU-000401-P0017—P0021；SU-001071-P0040—P0048；SU-001498-P0018；SU-001499-P0042；SU-001502-P0019；SU-001802-P0050/P0054/P0057；SU-001803-P0001—P0011。P的筛查主稿、七个受影响表行及R006/R009/R016完整载荷已读；C反审主稿、14条字段／版本建议及七行关联意见已读。全表仅按锁和逐字段比较继承，未重演其余文学判断；37条载荷、两条白虎用法和外源正文链不冒称本次重读。

有限QA核对输入哈希、正确critical哈希、稳定锚存在、44/22/3覆盖、37条载荷与两条用法锁、12项old/new、7个受影响行、其它行字节不变及旧误抄位置。未读全书或211整包，未穷尽排除，未查新外源，未改源文／patch、正式表、FORM、收据或任何上游输入。

## 后继状态

本 P 仅交付限定返修，仍待新的独立中文 C 反审及根 A 对锁定新链明确裁定；不代签 C/A，不预签 accepted。冻结 handoff 后停止于 M3。
"""
    producer_bytes = producer.encode("utf-8")

    expected_output_hashes = {
        "identity-evidence.json": sha256_bytes(identity_bytes),
        "producer.md": sha256_bytes(producer_bytes),
        "candidate-dispositions.tsv": sha256_bytes(table_bytes),
        "field-diff.jsonl": sha256_bytes(diff_bytes),
        "build_successor.py": sha256_file(JOB / "build_successor.py"),
    }
    qa = {
        "status": "passed-limited-mechanical-qa-not-literary-acceptance",
        "task_id": identity_event["thread_id"],
        "input_hashes_verified": len(input_records),
        "fixed_versions": {
            "critical_sha256": CRITICAL_SHA,
            "paragraphs_sha256": PARAGRAPHS_SHA,
            "m2_snapshot_sha256": M2_SHA,
            "chinese_projection_inherited_sha256": PROJECTION_SHA,
            "projection_recomputed": False,
            "source_changes_installed": False,
        },
        "table": {
            "rows": {"R": 44, "E": 22, "X": 3, "total": 69},
            **table_delta_qa,
            "diff_records": 12,
            "actual_diff_equals_declared_diff": True,
        },
        "inherited_unchanged": {
            "pending_payload_records": payload_count,
            "pending_payload_sha256": "6FD4E0E5B6001803F6893D018F3FBA6738103087140FDC16FF78D614599E9BD1",
            "R040_use_records": use_keys,
            "use_addenda_sha256": "D65F5FE65A7BE60473EFB5E770DEFC753DAFEA8D134B63DB096BBA662648963D",
            "copied_or_rewritten": False,
        },
        "source_window_checks": {
            "paragraph_manifest_sha256": PARAGRAPHS_SHA,
            "direct_window_count": len(READ_IDS),
            "all_stable_ids_resolved": True,
            "source_windows": READ_IDS,
            "whole_book_read": False,
        },
        "old_version_typo_locations_verified": [
            "direct P handoff-locks.json:fixed_versions.critical_sha256",
            "direct P handoff-locks.json:evidence_boundary.new_direct_read.sha256",
            "direct P qa.json:fixed_versions.critical_sha256",
        ],
        "scope_limits": {
            "old_142_diff_replayed": False,
            "new_external_access": False,
            "exhaustive_exclusion_review": False,
            "full_211_reopened": False,
            "formal_ids_assigned": 0,
            "accepted": False,
        },
        "generated_artifact_hashes": expected_output_hashes,
    }
    qa_bytes = encode_json(qa)
    outputs = {
        JOB / "identity-evidence.json": identity_bytes,
        JOB / "producer.md": producer_bytes,
        table_path: table_bytes,
        diff_path: diff_bytes,
        JOB / "qa.json": qa_bytes,
    }
    return {
        "identity_event": identity_event,
        "identity": identity,
        "input_records": input_records,
        "source_rows": original_rows,
        "final_rows": final_rows,
        "diff": diff,
        "payload_count": payload_count,
        "use_keys": use_keys,
        "metadata_corrections": metadata_corrections,
        "qa": qa,
        "outputs": outputs,
    }


def write_or_check_outputs(outputs, write: bool):
    for path, content in outputs.items():
        if write:
            path.write_bytes(content)
        elif not path.exists() or path.read_bytes() != content:
            raise RuntimeError(f"prepared output is missing or differs from deterministic rebuild: {path.name}")


def prepare():
    result = build_expected_outputs()
    write_or_check_outputs(result["outputs"], write=True)
    print(json.dumps({
        "phase": "prepared-only",
        "task_id": result["identity_event"]["thread_id"],
        "artifact_sha256": {
            path.name: sha256_bytes(content) for path, content in result["outputs"].items()
        },
        "qa": result["qa"]["table"],
    }, ensure_ascii=False, indent=2))


def finalize():
    result = build_expected_outputs()
    write_or_check_outputs(result["outputs"], write=False)
    outputs = result["outputs"]
    artifact_records = []
    for path, content in outputs.items():
        artifact_records.append({
            "path": rel(path),
            "sha256": sha256_bytes(content),
            "bytes": len(content),
            "description": path.name,
        })
    script_path = JOB / "build_successor.py"
    artifact_records.append({
        "path": rel(script_path),
        "sha256": sha256_file(script_path),
        "bytes": script_path.stat().st_size,
        "description": "标准库构建与有限QA脚本",
    })
    lock = {
        "task_id": result["identity_event"]["thread_id"],
        "role": "M3限定中文返修生产P",
        "model_profile": "Luna/max（任务指定）",
        "stage": "M3",
        "date": "2026-10-11",
        "frozen_at": datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
        "status": "frozen-production-for-independent-chinese-counter-review-not-accepted",
        "accepted": False,
        "identity_source": {
            "path": "本job宿主stdout.jsonl首行",
            "event": result["identity_event"],
            "identity_artifact": "identity-evidence.json",
            "owner_or_inherited_environment_used": False,
        },
        "review_chain": {
            "current_root_adjudication": {
                "task_id": "01a0b8cd-4168-7bb2-a7fd-afa33b150d85",
                "path": rel(ROOT_A),
                "sha256": sha256_file(ROOT_A),
            },
            "direct_P": {
                "task_id": "01a11683-a07b-77e0-a839-9eb8f69698dd",
                "job_path": "build/cli-construction/m3-organizations-additions-local-rework-20261007-cx/job-01",
                "handoff_sha256": "600C99F5B3EC74D04D64E7D5ECA2320494CBC03D127230F9D9090D88748F7B10",
            },
            "direct_C": {
                "task_id": "01a1292c-315c-71f2-b497-2cc8d951ad39",
                "job_path": "build/cli-construction/m3-resumed-four-counters-20261011-dd/job-02",
                "handoff_sha256": "960D67E47DF6B3F91ACF79E7260CB1A8C8E41F0C8594B58A01A77C79AC98DA8C",
            },
            "next_required": "由新且独立的中文C审阅本锁定返修P；根A随后审阅锁定的新P/C链并明确裁定。",
        },
        "scope": {
            "successor_table_rows": {"R": 44, "E": 22, "X": 3, "total": 69},
            "changed_field_records": 12,
            "affected_rows": EXPECTED_AFFECTED,
            "adopted_C_field_corrections": [f"CF{i:02d}" for i in range(1, 12)],
            "additional_root_directed_sync": "E018.处分",
            "bounded_unresolved_rows_preserved": ["R004", "R021", "R036", "R037", "R042", "R043", "R044"],
            "pending_payloads": 37,
            "formal_ids_assigned": 0,
            "new_objects": 0,
        },
        "fixed_versions": {
            "critical_sha256": CRITICAL_SHA,
            "paragraphs_sha256": PARAGRAPHS_SHA,
            "m2_snapshot_sha256": M2_SHA,
            "chinese_projection_inherited_sha256": PROJECTION_SHA,
            "projection_recomputed": False,
            "source_changes_installed": False,
        },
        "version_clarification": {
            "actual_critical_sha256": CRITICAL_SHA,
            "old_wrong_value": WRONG_CRITICAL_SHA,
            "old_wrong_locations": [
                "direct P handoff-locks.json:fixed_versions.critical_sha256",
                "direct P handoff-locks.json:evidence_boundary.new_direct_read.sha256",
                "direct P qa.json:fixed_versions.critical_sha256",
            ],
            "actual_input_and_correct_P_input_hash": CRITICAL_SHA,
            "old_locks_and_qa_modified": False,
            "disposition": "旧稿的三处误抄只在本新handoff澄清；它不是另一源版本或源文变化。",
        },
        "evidence_boundary": {
            "direct_chinese_read": {
                "path": "build/manifests/paragraphs.jsonl",
                "sha256": PARAGRAPHS_SHA,
                "field": "zh_critical",
                "stable_paragraph_ids": READ_IDS,
                "count": len(READ_IDS),
                "critical_file_full_read": False,
            },
            "direct_artifact_read": {
                "P": [
                    "screening.md完整",
                    "candidate-dispositions.tsv中七个受影响行全部字段",
                    "payload-proposals.jsonl的R006/R009/R016完整载荷",
                    "exact-diff.md完整",
                    "handoff-locks.json锁与版本范围",
                ],
                "C": [
                    "counter-review.md完整",
                    "field-corrections.jsonl的CF01—CF14",
                    "item-opinions.md中七个受影响行及接口意见",
                    "handoff-locks.json锁与阅读范围",
                ],
                "external_source_checks": "仅以锁继承；未重读正文或新增访问。",
            },
            "not_read_or_repeated": [
                "其余P表行的文学判断未重审",
                "其余34条候选载荷未作语义重读",
                "旧142条过程差分未机械重放",
                "全书、组织211整包与穷尽负面排查未执行",
            ],
        },
        "inherited_unchanged": {
            "candidate_payloads": {
                "path": "build/cli-construction/m3-organizations-additions-local-rework-20261007-cx/job-01/payload-proposals.jsonl",
                "sha256": "6FD4E0E5B6001803F6893D018F3FBA6738103087140FDC16FF78D614599E9BD1",
                "count": 37,
                "disposition": "仅按原锁引用；原生产责任保留；不表示接受。",
            },
            "R040_uses": {
                "path": "build/cli-construction/m3-organizations-additions-local-rework-20261007-cx/job-01/use-addenda.tsv",
                "sha256": "D65F5FE65A7BE60473EFB5E770DEFC753DAFEA8D134B63DB096BBA662648963D",
                "keys": ["R040-U01", "R040-U02"],
                "disposition": "仅按原锁引用；保留原P责任与既有用法范围。",
            },
            "external_research_chain": {
                "P_screening": {
                    "path": "build/cli-construction/m3-organizations-additions-local-rework-20261007-cx/job-01/screening.md",
                    "sha256": "B6C071FEE59A31E446E21AD6CA34C7F8FF766061DF52EC9AF3B34145BC1B90EF",
                    "responsibility": "直接P任务01a11683-a07b-77e0-a839-9eb8f69698dd。",
                },
                "C_source_checks": {
                    "path": "build/cli-construction/m3-resumed-four-counters-20261011-dd/job-02/source-checks.md",
                    "sha256": "BDF205179086E52E00C8270158C03B6F0424060DB58955F9E008E3F60E60550A",
                    "responsibility": "直接C任务01a1292c-315c-71f2-b497-2cc8d951ad39；只按锁继承。",
                },
                "new_external_access": False,
            },
        },
        "inputs": result["input_records"],
        "qa": {
            "path": "build/cli-construction/m3-two-small-final-producers-20261011-dg/job-02/qa.json",
            "sha256": sha256_bytes(outputs[JOB / "qa.json"]),
            "status": result["qa"]["status"],
        },
        "artifacts": artifact_records,
        "governance_boundary": {
            "accepted": False,
            "formal_receipt_written": False,
            "formal_tables_changed": False,
            "source_or_patches_changed": False,
            "formal_IDs_assigned": 0,
            "English_candidates_created": False,
            "M3_passed": False,
            "new_C_or_A_signed": False,
        },
        "excluded_host_managed_files": [
            "prompt.txt", "request.json", "request.json.tmp", "stdout.jsonl", "stderr.log", "result.md"
        ],
        "no_upstream_mutation": True,
        "freeze_rule": "本handoff写入即冻结本job返修P；后续仅由新的独立C与根A审理，写入后停止。",
    }
    handoff_bytes = encode_json(lock)
    handoff_path = JOB / "handoff-locks.json"
    handoff_path.write_bytes(handoff_bytes)
    print(json.dumps({
        "phase": "frozen",
        "task_id": result["identity_event"]["thread_id"],
        "handoff_sha256": sha256_bytes(handoff_bytes),
        "handoff_bytes": len(handoff_bytes),
        "artifacts": artifact_records,
        "qa": result["qa"]["table"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--freeze":
        finalize()
    else:
        prepare()




