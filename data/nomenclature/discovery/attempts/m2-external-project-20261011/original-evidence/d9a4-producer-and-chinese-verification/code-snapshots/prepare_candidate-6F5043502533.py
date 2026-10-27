from __future__ import annotations

import csv
import hashlib
import json
import re
import shutil
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path


JOB = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[4]
EM_JOB = ROOT / "build/cli-construction/m2-unmaterialized-chinese-adoptions-20261011-em/job-01"
EM_BASE = EM_JOB / "build/chinese-successor-candidate/candidate"
OUT = JOB / "build/candidate-root"
M1_INSTALL = ROOT / "build/cli-construction/root-m1-thirty-install-20261011/installation-result.json"
CRITICAL = ROOT / "build/zh-critical.txt"
PARAGRAPHS = ROOT / "build/manifests/paragraphs.jsonl"
VOLUMES = ROOT / "build/manifests/volumes.jsonl"
UNITS = ROOT / "build/manifests/source-units.jsonl"
ADDITIONS = EM_BASE / "chinese-successors/m2-screening-additions-37.jsonl"
FIELD_DIFF = EM_BASE / "chinese-successors/field-diff.jsonl"
SEVEN_TABLE = EM_BASE / "chinese-successors/organizations-seven-bounded-dispositions.tsv"
M3_A = ROOT / "data/nomenclature/batches/attempts/M3-organizations-additions-20261011-chinese-final/adjudication.md"
M3_SEVEN_A = ROOT / "data/nomenclature/batches/attempts/M3-organizations-additions-20261011-seven-final/adjudication.md"
ID_MAP = ROOT / "data/nomenclature/discovery/m3-organizations-37-id-reservation-20261011.json"
PRIOR_SNAPSHOT = ROOT / "data/editorial/history/m2-chinese-nomenclature-snapshot-BFBA13B4CB45886F0826C70F2175E8B247F8B7D82703F7534088AEC3DE3A6DEC.json"
FORMAL_RECEIPTS = ROOT / "data/governance/task-receipts.tsv"

EXPECTED_CRITICAL = "D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A"
EXPECTED_INSTALL = "DEB695309E2754810DDA13DABC2B7AC48433CB9430A2E141079BEF4BE0504B31"
EXPECTED_PARAGRAPHS = "EBE43470FE1D43775AB76999A4E1C69BE93487AC96F20287F88C80C5C70C9204"
EXPECTED_EM_HANDOFF = "F4E7FD837C61D254418C6E952A9CEF4F5C9B72DD025E1A7D2E16D5DA79239081"
EXPECTED_EM_OUTPUT_LOCKS = "39BFAE61223D803B311A6E70F14AF487BF76643EA0D9182164B3B0B2FA2C4D28"
EXPECTED_EM_DELIVERY = "C2BDA43CBB67DDFB1B02B70DD29FC51E12EA268550FDC6A5184DAA26F9B12DD8"
EXPECTED_EM_VERIFICATION = "96D7F7C9D50AE0E5BF95CCC118DC22066893DD10234EE8DE0961A40CEE26E450"
EXPECTED_EM_INPUT_LOCKS = "5579E6F09D083BA5192AA64AFE0099A93C946A87406A901DBFD2F5756F4A07DB"
EXPECTED_M3_A = "9401730D18118DF5B6C1B0DFC54B86E11D112503F75D2D3E491A59A6E0D733E3"
EXPECTED_M3_SEVEN_A = "C5D174117369B7CB958AC37AA9E7CBE105937430077322FD5E4588D4B001A427"
EXPECTED_SEVEN_TABLE = "9AC99DE435C88D0FCADFDDAC17504AAFB0E66829CE1218F4D5496A9D89034B23"
EXPECTED_ID_MAP = "5D77F3420A8774C3D7534261D47BF0E8507FD03FC09684804F36F4350649AC01"
EXPECTED_PRIOR_SNAPSHOT = "BFBA13B4CB45886F0826C70F2175E8B247F8B7D82703F7534088AEC3DE3A6DEC"
TASK_RECEIPT_ID = "RCP-20261011-5001"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def sha_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest().upper()


def ref(path: Path) -> dict[str, str]:
    resolved = path.resolve()
    resolved.relative_to(ROOT.resolve())
    if not resolved.is_file():
        raise FileNotFoundError(path)
    return {"path": resolved.relative_to(ROOT.resolve()).as_posix(), "sha256": sha(resolved)}


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def read_jsonl(path: Path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def read_tsv(path: Path):
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, delimiter="\t")
        return list(reader.fieldnames or []), list(reader)


def write_tsv(path: Path, header: list[str], rows: list[dict[str, str]]) -> None:
    old = path.read_bytes() if path.exists() else b""
    bom = old.startswith(b"\xef\xbb\xbf")
    import io

    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=header, delimiter="\t", lineterminator="\n", extrasaction="raise")
    writer.writeheader()
    writer.writerows(rows)
    payload = buffer.getvalue().encode("utf-8")
    path.write_bytes((b"\xef\xbb\xbf" if bom else b"") + payload)


def write_json(path: Path, document) -> None:
    path.write_text(json.dumps(document, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def expand_anchor(expression: str) -> list[str]:
    """Expand the stable paragraph shorthand used by the locked M3 A payload."""
    match = re.fullmatch(r"(SU-[0-9]{6})(#heading|-P([0-9]{4}))?(.*)", expression)
    if not match:
        raise ValueError(f"unrecognized A anchor: {expression!r}")
    unit, head, initial, tail = match.groups()
    if head == "#heading":
        if tail:
            raise ValueError(f"unexpected heading suffix: {expression!r}")
        return [f"{unit}#heading"]
    if initial is None:
        raise ValueError(f"paragraph number missing: {expression!r}")
    current = int(initial)
    result = [f"{unit}-P{current:04d}"]
    offset = 0
    while offset < len(tail):
        if tail[offset] == "/":
            part = re.match(r"/(?:P)?([0-9]{4})", tail[offset:])
            if not part:
                raise ValueError(f"bad paragraph list: {expression!r}")
            current = int(part.group(1))
            result.append(f"{unit}-P{current:04d}")
            offset += part.end()
        elif tail[offset] in "—–-":
            part = re.match(r"[—–-](?:P)?([0-9]{4})", tail[offset:])
            if not part:
                raise ValueError(f"bad paragraph range: {expression!r}")
            end = int(part.group(1))
            if end < current or end - current > 1000:
                raise ValueError(f"unsafe paragraph range: {expression!r}")
            result.extend(f"{unit}-P{number:04d}" for number in range(current + 1, end + 1))
            current = end
            offset += part.end()
        else:
            raise ValueError(f"unparsed anchor suffix {tail[offset:]!r} in {expression!r}")
    return result


DEPTH = {
    3359: "C", 3360: "C", 3361: "C", 3362: "B", 3363: "B", 3364: "C", 3365: "C", 3366: "B",
    3367: "C", 3368: "C", 3369: "C", 3370: "B", 3371: "C", 3372: "B", 3373: "B", 3374: "C",
    3375: "C", 3376: "C", 3377: "C", 3378: "B", 3379: "C", 3380: "B", 3381: "B", 3382: "C",
    3383: "C", 3384: "C", 3385: "C", 3386: "C", 3387: "C", 3388: "C", 3389: "C", 3390: "C",
    3391: "B", 3392: "B", 3393: "B", 3394: "B", 3395: "B",
}
CULTURAL_DENSITY = {
    3359: "medium", 3360: "medium", 3361: "high", 3362: "medium", 3363: "low", 3364: "medium", 3365: "medium",
    3366: "medium", 3367: "medium", 3368: "medium", 3369: "medium", 3370: "medium", 3371: "medium", 3372: "medium",
    3373: "medium", 3374: "medium", 3375: "medium", 3376: "medium", 3377: "medium", 3378: "high", 3379: "low",
    3380: "medium", 3381: "medium", 3382: "medium", 3383: "low", 3384: "low", 3385: "low", 3386: "low", 3387: "low",
    3388: "low", 3389: "low", 3390: "low", 3391: "medium", 3392: "high", 3393: "high", 3394: "high", 3395: "high",
}
RISK = {
    3359: "medium", 3360: "high", 3361: "high", 3362: "high", 3363: "high", 3364: "medium", 3365: "medium", 3366: "high",
    3367: "medium", 3368: "medium", 3369: "medium", 3370: "high", 3371: "medium", 3372: "high", 3373: "high", 3374: "medium",
    3375: "medium", 3376: "medium", 3377: "high", 3378: "high", 3379: "high", 3380: "high", 3381: "high", 3382: "high",
    3383: "high", 3384: "high", 3385: "high", 3386: "high", 3387: "high", 3388: "high", 3389: "high", 3390: "high",
    3391: "high", 3392: "high", 3393: "high", 3394: "high", 3395: "high",
}

P_LIMITS = {
    "R001": "只确认南斗城三教共同执掌；不据“教”字推出现实宗教、教义或历史。",
    "R002": "只确认本处城池联合执掌；与其他灭魂术语、供香火用法分开。",
    "R003": "保留完整称名；有限精确查询未得结果不等于证明无历史来源或无借用。",
    "R005": "四派成员以本段明列为限；不与五派联盟合并、改数或推成立年代。",
    "R006": "组织称名成立；另保驻地／势力转指，不新增地点或机构沿革。",
    "R009": "保留整体专名和虫修、分散门派描写；不由“道”字推出现实道教或创派史。",
    "R016": "三大道宗定位归杜青声源；偷学、背景、送法及传授关系仍是有条件猜测。",
    "R022": "只取五行背景下的水族；不把“五行水”先切为独立词块，不推五支或古族制度。",
    "R024": "只指散灵带领的脱困群体自命共同体；不与既有太古仙族或散灵宗同指。",
    "R025": "规范表层为“吕家”；与许、刘同属向家分支的本段关系保留，不并东临家族或许家。",
    "R027": "地望限定寻灵星；不补未裁家族沿革。",
    "R028": "限云动星赵家；不与另一项同表层“赵家”合并。",
    "R029": "限千幻星许家的人物话语；不由同姓推其他许家关系。",
    "R030": "限冉云星孙家及本段所见支系，不扩为家族史。",
    "R031": "本地赵家保持独立对象；不与云动星赵家合并。",
    "R034": "限封仙奖励语境中的公孙家；不并早段同形但不同身份的公孙家。",
    "R035": "限计都所述大天尊宋家一脉；“始古”限定原话关系，不扩大宋家谱系。",
    "R038": "规范表层为“朱雀圣族”；“朱雀一族”登记为局部同指表层。ZHOR-004303只属既有朱雀一脉，不迁入本项；不并四圣宗、朱雀一脉或神鸟实体。",
    "R039": "保留本地角色所说的玄武一族神通传承；不把四象称名自动补成现实谱系。",
    "R040": "白虎族三处语境分开：老朱雀的反事实盘算、白虎战将自述大术、虎灵心绪中的先祖图景；不由大术显化或心绪景象证明三者同指及血缘，不另建对象。",
    "R041": "保留本地所称青龙族及秘术来源语境；不将角色推想升为叙述者确认的现实或血缘事实。",
}


def main() -> None:
    if ROOT.name != "immortal-defiance-translation":
        raise RuntimeError(f"unexpected repository root: {ROOT}")
    if not EM_BASE.is_dir():
        raise FileNotFoundError(EM_BASE)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    if OUT.exists():
        resolved_out = OUT.resolve()
        resolved_out.relative_to(JOB.resolve())
        if resolved_out != OUT.resolve() or resolved_out.name != "candidate-root":
            raise RuntimeError("candidate refresh target is not the exact job-owned candidate-root")
        shutil.copytree(EM_BASE, OUT, dirs_exist_ok=True)
    else:
        shutil.copytree(EM_BASE, OUT)

    for path, expected in ((M1_INSTALL, EXPECTED_INSTALL), (PARAGRAPHS, EXPECTED_PARAGRAPHS),
                           (M3_A, EXPECTED_M3_A), (M3_SEVEN_A, EXPECTED_M3_SEVEN_A),
                           (SEVEN_TABLE, EXPECTED_SEVEN_TABLE), (ID_MAP, EXPECTED_ID_MAP),
                           (PRIOR_SNAPSHOT, EXPECTED_PRIOR_SNAPSHOT)):
        if sha(path) != expected:
            raise RuntimeError(f"locked input drift: {path}")
    if sha(EM_JOB / "build/chinese-successor-candidate/handoff-locks.json") != EXPECTED_EM_HANDOFF:
        raise RuntimeError("EM handoff lock drift")
    if sha(EM_JOB / "build/chinese-successor-candidate/output-locks.json") != EXPECTED_EM_OUTPUT_LOCKS:
        raise RuntimeError("EM output lock drift")
    if sha(EM_JOB / "build/chinese-successor-candidate/delivery.md") != EXPECTED_EM_DELIVERY:
        raise RuntimeError("EM delivery drift")
    if sha(EM_JOB / "build/chinese-successor-candidate/verification.json") != EXPECTED_EM_VERIFICATION:
        raise RuntimeError("EM verification drift")
    if sha(EM_JOB / "build/input-locks.json") != EXPECTED_EM_INPUT_LOCKS:
        raise RuntimeError("EM input-lock drift")
    if sha(M3_A) != EXPECTED_M3_A or sha(M3_SEVEN_A) != EXPECTED_M3_SEVEN_A:
        raise RuntimeError("M3 Chinese adjudication drift")
    if sha(CRITICAL) != EXPECTED_CRITICAL:
        raise RuntimeError("current critical text is not D9A4")
    install = read_json(M1_INSTALL)
    if not install.get("formal_M1_complete") or install.get("source_critical_sha256") != EXPECTED_CRITICAL:
        raise RuntimeError("D9A4 is not the installed, formally complete M1 source")
    task_events = [json.loads(line) for line in (JOB / "stdout.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    started = next((event for event in task_events if event.get("type") == "thread.started"), None)
    if not started or not re.fullmatch(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", started.get("thread_id", "")):
        raise RuntimeError("current job lacks a canonical thread.started identity")
    task_id = started["thread_id"]

    # Current critical paragraph evidence for all 37 actual additions.
    paragraph_rows = [json.loads(line) for line in PARAGRAPHS.read_text(encoding="utf-8").splitlines()]
    paragraphs = {row["paragraph_id"]: row for row in paragraph_rows}
    units = {row["source_unit_id"]: row for row in read_jsonl(UNITS)}
    volumes = {row["volume_id"]: row for row in read_jsonl(VOLUMES)}
    additions = read_jsonl(ADDITIONS)
    if len(additions) != 37 or [x["input_id"] for x in additions] != [f"item:NOM-{n:06d}" for n in range(3359, 3396)]:
        raise RuntimeError("actual additions sidecar differs from the root-mapped 37 inputs")

    # Verify that the mechanically prepared field deltas are exactly present before P edits.
    diff_rows = read_jsonl(FIELD_DIFF)
    tables_dir = OUT / "nomenclature"
    table_headers: dict[str, list[str]] = {}
    table_rows: dict[str, list[dict[str, str]]] = {}
    for filename in ("items.tsv", "forms.tsv", "name-analysis.tsv", "chinese-origins.tsv"):
        header, rows = read_tsv(tables_dir / filename)
        table_headers[filename] = header
        table_rows[filename] = rows
    id_fields = {"items.tsv": "item_id", "forms.tsv": "form_id", "name-analysis.tsv": "name_analysis_id", "chinese-origins.tsv": "claim_id"}
    selected_cn_name_fields = {"item_id", "structure_type", "surname_zh", "given_name_zh", "literal_elements", "allusion_or_resonance", "relationship_scope", "disclosure_constraint", "status", "review_receipt_id", "notes"}
    prepared_by_table: dict[str, dict[str, dict[str, str]]] = {
        filename: {row[id_fields[filename]]: row for row in table_rows[filename]} for filename in table_rows
    }
    for change in diff_rows:
        filename = change["table"]
        if filename not in prepared_by_table:
            continue
        key = change["row_key"]
        if change["field"] == "candidate row addition":
            if key not in prepared_by_table[filename] or prepared_by_table[filename][key] != change["new"]:
                raise RuntimeError(f"mechanical candidate row differs from locked field diff: {filename}/{key}")
        elif change["field"] == "row":
            row = prepared_by_table[filename].get(key)
            if row is None:
                raise RuntimeError(f"mechanical candidate row absent: {filename}/{key}")
            keys = selected_cn_name_fields if filename == "name-analysis.tsv" else set(change["new"])
            if any(row.get(field) != change["new"].get(field) for field in keys):
                raise RuntimeError(f"prepared Chinese row differs from locked field diff: {filename}/{key}")
        elif change["field"] == "append-only proposed claim successor":
            if key not in prepared_by_table[filename]:
                raise RuntimeError(f"append-only claim successor absent: {key}")
        elif key not in prepared_by_table[filename] or prepared_by_table[filename][key].get(change["field"]) != change.get("new"):
            raise RuntimeError(f"mechanical field delta differs from locked field diff: {filename}/{key}/{change['field']}")

    item_rows = table_rows["items.tsv"]
    item_by_id = {row["item_id"]: row for row in item_rows}
    source_refs = ref(ADDITIONS)
    m3_a_ref = ref(M3_A)
    seven_ref = ref(SEVEN_TABLE)
    local_manifest_ref = ref(PARAGRAPHS)
    source_registry_ref = ref(OUT / "research/sources.tsv")
    r040_ref = ref(OUT / "chinese-successors/organizations-R040-use-addenda.tsv")
    p_rows: list[dict] = []
    groups: list[dict] = []
    local_claim_rows: list[dict[str, str]] = []
    selected_anchor_total = 0

    for addition in additions:
        item_id = addition["input_id"].split(":", 1)[1]
        number = int(item_id.split("-")[1])
        payload = addition["A_adopted_chinese_payload"]
        local_key = addition["candidate_local_key"]
        row = item_by_id[item_id]
        # The adopted payload's display label can include a locative qualifier or
        # slash-separated alternatives. The actual candidate row's zh_form is the
        # canonical concept layer; P confirms it from the current local anchor.
        canonical = row["zh_form"]
        if row["kind"] != "organization":
            raise RuntimeError(f"unexpected organization kind for {item_id}")
        expanded: list[str] = []
        for expression in payload["稳定锚"]:
            expanded.extend(expand_anchor(expression))
        expanded = list(dict.fromkeys(expanded))
        if row["context_anchor"] not in expanded:
            expanded.insert(0, row["context_anchor"])
        for anchor in expanded:
            if anchor not in paragraphs:
                raise RuntimeError(f"current D9A4 anchor missing: {item_id}/{anchor}")
        first_literal = next((anchor for anchor in expanded if canonical in paragraphs[anchor]["zh_critical"]), None)
        if first_literal is None:
            raise RuntimeError(f"canonical surface is absent from all adjudicated D9A4 anchors: {item_id}/{canonical}")
        first_record = paragraphs[first_literal]
        row["zh_form"] = canonical
        row["kind"] = "organization"
        row["first_source_unit"] = first_record["source_unit_id"]
        row["context_anchor"] = first_literal
        row["source_status"] = "clean"
        row["alignment_issue_ids"] = ""
        row["depth"] = DEPTH[number]
        row["cultural_density"] = CULTURAL_DENSITY[number]
        involved_units = {paragraphs[a]["source_unit_id"] for a in expanded if a in paragraphs}
        involved_volumes = {units[u]["volume_id"] for u in involved_units}
        if len(expanded) == 1:
            recurrence = "single"
        elif len(involved_units) == 1:
            recurrence = "chapter"
        elif len(involved_volumes) == 1:
            recurrence = "volume"
        elif len(involved_volumes) == len(volumes):
            recurrence = "whole-book"
        else:
            recurrence = "cross-volume"
        row["recurrence_scope"] = recurrence
        row["mistranslation_risk"] = RISK[number]
        row["research_status"] = "inventoried"
        row["canonical_owner_id"] = ""

        p_limit = P_LIMITS.get(local_key, "仅确认此局部组织称名及其已裁最低书内义；不据透明字面外推现实身份、历史源流或未证关系。")
        anchors_for_claim = expanded
        quoted = "；".join(f"{a}：{paragraphs[a]['zh_critical'].strip()}" for a in anchors_for_claim)
        if "\t" in quoted or "\n" in quoted or "\r" in quoted:
            raise RuntimeError(f"unsafe local evidence text for {item_id}")
        old_note = row["notes"]
        # Convert the EM's provisional annotations into this P's exact D9A4 finding.
        old_note = old_note.replace("裁定类别建议（待适用后续确认）：", "本P确认类别：")
        old_note = old_note.replace("新增候选登记字段：", "本P确认登记字段：")
        old_note = old_note.replace("候选新增登记字段：", "本P确认登记字段：")
        old_note = old_note.replace("拟新增登记字段：", "本P确认登记字段：")
        old_note = re.sub(r"锚点核对：.*?(?=；筛查输入：)", f"D9A4首个字面锚：{first_literal}，逐项核对当前批判文本。", old_note)
        old_note = re.sub(r"候选表层仅为锚中可核的字面选择，canonical form及别名关系仍待真实M2 P确认。?", "本P已确认规范中文表层与必要表层关系。", old_note)
        old_note = re.sub(r"仍待独立M2 P/C/A与subject binding", "本P已完成生产判断；仍待独立中文C/A及最终PROJECT版本绑定", old_note)
        old_note = re.sub(r"仍待独立M2 P/C/A", "本P已完成生产判断；仍待独立中文C/A", old_note)
        old_note = re.sub(r"待独立M2 P/C/A", "本P已完成生产判断；仍待独立中文C/A", old_note)
        confirmation = (
            f"【本P确认／D9A4】规范表层“{canonical}”，kind=organization；当前首个字面称名锚为{first_literal}。"
            f"P据锁定M3中文A、当前段落及随附稳定用法锚确认本书最低义；{p_limit}"
            "此为生产者判断，research_status保留inventoried，须由另一真实C与第三适格A审裁；不表示正式接受，也不包含英语名称选择。"
        )
        row["notes"] = (old_note.rstrip("；。 ") + "；" + confirmation) if old_note else confirmation

        evidence = [source_refs, m3_a_ref, local_manifest_ref, source_registry_ref]
        if local_key in {"R006", "R009", "R016"}:
            evidence.append(seven_ref)
        if local_key == "R040":
            evidence.append(r040_ref)
        evidence = sorted({(x["path"], x["sha256"]): x for x in evidence}.values(), key=lambda x: x["path"])
        local_locks = [{"anchor": a, "sha256": paragraphs[a]["critical_sha256"]} for a in sorted(expanded)]
        selected_anchor_total += len(local_locks)
        group_id = f"M2-SCREEN-ORG-NEW-{number:06d}"
        group = {
            "group_id": group_id,
            "input_ids": [f"item:{item_id}"],
            "mode": "no-additional-external",
            "item_ids": [item_id],
            "required_claim_ids": [],
            "rationale": (
                f"本P逐项核对D9A4当前首锚及锁定A列出的实际局部用法，确认{canonical}为独立组织类称名并采用A裁最低义。"
                f"本输入不提出新的正面外部源流结论；所引既有字词背景仅按原适用限度保留。{p_limit}"
                "该处置不是穷尽上游来源搜索或“无来源”证明。"
            ),
            "in_book_interpretation": (
                f"最低本书义：{payload['最小本书义']}；建议类别经本P核定为organization。"
                f"声源与条件：{payload['声源与适用边界']}；必要关系：{payload['必要关系']}"
            ),
            "limits": (
                f"本组仅限当前小说已锚定的表层、声源、条件与同指边界。{p_limit}"
                "不从幻想指称、透明复合词或有限检索结果推出古代来源、直接借用、完整制度或现实身份；若C/A发现既有边界外的新正面文化判断，应针对该具体结论另行取证审理。"
            ),
            "evidence": evidence,
            "local_anchors": local_locks,
            "destination": None,
            "identity_change": True,
        }
        groups.append(group)
        claim_id = f"ZHOR-{20262 + (number - 3358):06d}"
        local_claim_rows.append({
            "claim_id": claim_id,
            "item_id": item_id,
            "claim_type": "novel-sense",
            "lineage": "uncertain",
            "claim_text": (
                f"D9A4当前正文在所引锚点将“{canonical}”用作{payload['建议类别']}称名；本条仅记录{payload['最小本书义']}"
                "，不据此主张现实身份、古代源流、直接借用或超出本书语境的同指关系。"
            ),
            "source_id": "SRC-LOCAL-CRITICAL",
            "locator": "；".join(anchors_for_claim),
            "evidence_excerpt_or_fact": quoted,
            "accessed_at": "2026-10-11",
            "evidence_receipt_id": "",
            "status": "supported",
            "notes": f"本M2 PROJECT P仅为D9A4正文中的局部用法提供直接证据；独立C/A待审；对应输入组{group_id}。不作为外部源流结论。",
        })
        p_rows.append({
            "input_id": addition["input_id"],
            "candidate_local_key": local_key,
            "item_id": item_id,
            "canonical_zh": canonical,
            "kind": "organization",
            "first_literal_anchor": first_literal,
            "depth": row["depth"],
            "cultural_density": row["cultural_density"],
            "recurrence_scope": recurrence,
            "mistranslation_risk": row["mistranslation_risk"],
            "local_meaning": payload["最小本书义"],
            "speaker_and_limits": payload["声源与适用边界"],
            "p_disposition": p_limit,
            "local_anchor_locks": local_locks,
            "group_id": group_id,
            "local_claim_id": claim_id,
        })

    if set(DEPTH) != set(range(3359, 3396)) or set(CULTURAL_DENSITY) != set(DEPTH) or set(RISK) != set(DEPTH):
        raise RuntimeError("37 structured fields are not total")
    if not (len(p_rows) == len(groups) == len(local_claim_rows) == 37):
        raise RuntimeError("37-item production is incomplete")
    write_tsv(tables_dir / "items.tsv", table_headers["items.tsv"], item_rows)

    # Exact canonical and alias determinations required by this PROJECT P.
    if item_by_id["NOM-003381"]["zh_form"] != "吕家" or item_by_id["NOM-003392"]["zh_form"] != "朱雀圣族":
        raise RuntimeError("required Chinese canonical decisions drifted")
    forms_path = tables_dir / "forms.tsv"
    forms_header, forms = read_tsv(forms_path)
    if "FORM-000554" in {row["form_id"] for row in forms}:
        raise RuntimeError("FORM-000554 is already allocated in the candidate")
    forms.append({
        "form_id": "FORM-000554",
        "item_id": "NOM-003392",
        "zh_form": "朱雀一族",
        "relation_type": "alias-surface",
        "first_source_unit": "SU-001391",
        "context_anchor": "SU-001391-P0047",
        "source_status": "clean",
        "alignment_issue_ids": "",
        "notes": "本P按同一老朱雀的连续本地自称，将“朱雀一族”登记为NOM-003392规范表层“朱雀圣族”的局部同指表层；P0047为本表层首锚，P0050及SU-001393-P0034/P0035为后续同组语境。仅限此声源内的族群称名；不并朱雀一脉、四圣宗或神鸟实体，不迁用ZHOR-004303星象结论。此P行仍待独立中文C/A。",
    })
    write_tsv(forms_path, forms_header, forms)

    # The three required Chinese name structures remain proposed until their independent M2 C/A.
    names_path = tables_dir / "name-analysis.tsv"
    names_header, names = read_tsv(names_path)
    name_by_id = {row["name_analysis_id"]: row for row in names}
    superseded_name_rows = {
        "NAME-001033": "NAME-001299",
        "NAME-000832": "NAME-001298",
        "NAME-000804": "NAME-001297",
    }
    for old_id, successor_id in superseded_name_rows.items():
        old = name_by_id.get(old_id)
        successor = name_by_id.get(successor_id)
        if old is None or successor is None or old["item_id"] != successor["item_id"]:
            raise RuntimeError(f"name structure successor linkage is incomplete: {old_id}->{successor_id}")
        old["status"] = "superseded"
        note = f"当前D9A4中文PROJECT候选由{successor_id}接续；本历史行其余字段及原锁定N1证据不改，后继仍待独立C/A。"
        if note not in old["notes"]:
            old["notes"] = (old["notes"].rstrip("；。 ") + "；" + note) if old["notes"] else note
    name_p_notes = {
        "NAME-001297": "本P确认中文结构为“第二＋分身”的title，不新立人物；按SU-000987章题与SU-000988-P0015以后披露，属主王林不得提前写入章题。云妖／贝罗来历不得改变本分身属主。状态仍为proposed，review_receipt_id留空，待独立C/A。",
        "NAME-001298": "本P确认“小兰”为司马墨称妹妹的nickname，不据此拆作姓—名或兰花释名；记忆与白绢女影的梦道条件及其发声未决均保留，不预断复活或客观纪实。状态仍为proposed，review_receipt_id留空，待独立C/A。",
        "NAME-001299": "本P确认“乾风”为姓乾、单字名风的中文结构；所据为锁定D9A4段落中的人物姓名、乾家称谓与“乾某”交叉内证。字音、寓意、出生取名、赐改名及具体父系传承未证，不由姓界补定。状态仍为proposed，review_receipt_id留空，待独立C/A。",
    }
    for row in names:
        if row["name_analysis_id"] in name_p_notes:
            row["status"] = "proposed"
            row["review_receipt_id"] = ""
            row["notes"] = row["notes"].rstrip("；。 ") + "；" + name_p_notes[row["name_analysis_id"]]
    if {row["name_analysis_id"] for row in names if row["name_analysis_id"] in name_p_notes} != set(name_p_notes):
        raise RuntimeError("the three assigned Chinese name-structure successors are not all present")
    write_tsv(names_path, names_header, names)

    # Add local novel-use evidence only; no external positive claim or source record is added.
    origins_path = tables_dir / "chinese-origins.tsv"
    origins_header, origins = read_tsv(origins_path)
    existing_origin_ids = {row["claim_id"] for row in origins}
    expected_claim_ids = {row["claim_id"] for row in local_claim_rows}
    if expected_claim_ids & existing_origin_ids or min(int(x.split("-")[1]) for x in expected_claim_ids) != 20263:
        raise RuntimeError("new local-origin claim IDs collide or do not follow the locked 020262 maximum")
    origins.extend(local_claim_rows)
    write_tsv(origins_path, origins_header, origins)

    # Add all 37 actual additions to the full existing PROJECT screen; preserve all old groups.
    screen_path = tables_dir / "input-dispositions.json"
    screen = read_json(screen_path)
    if screen["source_critical_sha256"] != "B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0":
        raise RuntimeError("unexpected EM predecessor screen source version")
    if len(screen["dispositions"]) != 2118:
        raise RuntimeError("unexpected predecessor group census")
    if screen["prior_snapshot"].get("sha256") != "135F8451A6D25AE9E1E4EED02CD1F2163C44EEF7C9AD6F447D093A1FB5FE1AE1":
        raise RuntimeError("unexpected predecessor prior-snapshot in EM base")
    if any(set(group["input_ids"]) & {x["input_id"] for x in additions} for group in screen["dispositions"]):
        raise RuntimeError("a root-mapped actual addition already appears in old screen")
    screen["source_critical_sha256"] = EXPECTED_CRITICAL
    screen["prior_snapshot"] = {
        "path": "data/editorial/history/m2-chinese-nomenclature-snapshot-BFBA13B4CB45886F0826C70F2175E8B247F8B7D82703F7534088AEC3DE3A6DEC.json",
        "sha256": EXPECTED_PRIOR_SNAPSHOT,
    }
    migration = screen["tp_source_migration"]
    migration["to_critical_sha256"] = EXPECTED_CRITICAL
    install_ref = ref(M1_INSTALL)
    if install_ref not in migration["evidence"]:
        migration["evidence"].append(install_ref)
    migration["rationale"] = (
        "保留TP AF047→D758→B571的既有总裁与三字链历史；本次只把当前迁移端点接到已安装并正式通过M1的D9A4，依据root-M1三十处安装记录。"
        "现有有效A/C不重审；此迁移不复读427条TP材料。"
    )
    # Rebind only whole-file corpus-manifest references that named the exact
    # B571 predecessor. Stable paragraph locks themselves were separately
    # compared above; no inherited source/review artifact is rewritten.
    current_manifest_refs = {
        "build/zh-critical.txt": ref(CRITICAL),
        "build/manifests/paragraphs.jsonl": ref(PARAGRAPHS),
        "build/manifests/source-units.jsonl": ref(UNITS),
    }
    manifest_rebind_counts = Counter()
    for group in screen["dispositions"]:
        for evidence_ref in group["evidence"]:
            current_ref = current_manifest_refs.get(evidence_ref["path"])
            if current_ref and evidence_ref["sha256"] != current_ref["sha256"]:
                evidence_ref["sha256"] = current_ref["sha256"]
                manifest_rebind_counts[evidence_ref["path"]] += 1
    screen["dispositions"].extend(groups)
    screen["notes"] = (
        "D9A4当前M2 PROJECT P候选：完整保留既有3765个输入／2118组及各自锁定理由、独立链和有限排除范围；" 
        "逐一纳入根映射的37个实际新增输入，增加37个单对象no-additional-external组及D9A4本地用法证据。"
        "只将旧证据中的整份critical／paragraph／source-unit manifest哈希接至已安装D9A4；稳定锚逐项实测未变，原P/C/A和来源文件字节不改。"
        "不新增正面外部源流结论；有限排除继承既有C/A与实查范围，不宣称逐项重读或无上游来源。"
        "仍待独立C/A及根正式归档、标准接受。"
    )
    write_json(screen_path, screen)

    # Bind candidate tables and predecessor lifecycle to the exact installed M1 version.
    manifest_path = tables_dir / "manifest.json"
    manifest = read_json(manifest_path)
    manifest["source_critical_sha256"] = EXPECTED_CRITICAL
    manifest["screening_evidence"] = ref(screen_path)
    manifest["chinese_research_complete"] = False
    manifest["notes"] = (
        "M2 v2 PROJECT P候选，源版本精确绑定已安装D9A4；当前完整屏查已含既有3765输入和37项实际新增。"
        "该声明不等于M2接受；独立C/A、正式PROJECT接收与根标准QA未完成。"
    )
    write_json(manifest_path, manifest)

    version_path = OUT / "source-version-binding.json"
    version = read_json(version_path)
    version["current_formal"] = {
        "critical_sha256": EXPECTED_CRITICAL,
        "m1_installation_result": install_ref,
        "m1_formal_complete": True,
        "m2_prior_snapshot_sha256": EXPECTED_PRIOR_SNAPSHOT,
        "m2_prior_snapshot_status": "stale; exact prior witness only",
        "predecessor_chinese_projection_sha256": "F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C",
    }
    version["current_m2_project_candidate"] = {
        "producer_task_id": task_id,
        "producer_receipt_id_reserved": TASK_RECEIPT_ID,
        "source_critical_sha256": EXPECTED_CRITICAL,
        "prior_snapshot": screen["prior_snapshot"],
        "independent_counter_review": "not yet performed",
        "adjudication": "not yet performed",
        "formal_acceptance": False,
    }
    version["notes"] = (
        "原B571/D82与‘D9A4未安装’字段保留为EM派工时的历史事实；本候选不追改该历史。"
        "本版本另行绑定2026-10-11真实安装的D9A4 M1及BFBA stale prior snapshot；当前M2仅为P候选。"
    )
    write_json(version_path, version)

    # Preserve all historical receipt lifecycle statuses because inherited
    # Chinese claims and name reviews cite the old P/C outputs and the old A
    # remains a valid adjudication of its own B571/D82 subject. Candidate notes
    # identify that chain as non-current; a later controlled formal replacement
    # must bind the new subject without rewriting these historical artifacts.
    receipt_path = OUT / "task-receipts.tsv"
    shutil.copyfile(FORMAL_RECEIPTS, receipt_path)
    receipt_header, receipt_rows = read_tsv(receipt_path)
    old_lifecycle = {
        "RCP-20261007-4001": "历史P任务仍为completed；其B571输入不绑定当前D9A4及37新增输入。原稿、任务身份与收据链不改。",
        "RCP-20261007-4002": "历史C任务仍为completed；其反审对象是旧B571 P稿。原稿、任务身份与收据链不改。",
        "RCP-20261007-4003": "历史A仍accepted于旧B571／D82 subject；该裁定不覆盖当前D9A4及37新增输入。当前候选不能继承其subject接受；原裁定输出、任务身份、输入hash与链边不改。",
    }
    historical_status = {
        "RCP-20261007-4001": "completed",
        "RCP-20261007-4002": "completed",
        "RCP-20261007-4003": "accepted",
    }
    seen_old = set()
    for row in receipt_rows:
        if row["receipt_id"] in old_lifecycle:
            if row["status"] != historical_status[row["receipt_id"]]:
                raise RuntimeError(f"historical PROJECT receipt status changed unexpectedly: {row['receipt_id']}")
            row["notes"] = old_lifecycle[row["receipt_id"]]
            seen_old.add(row["receipt_id"])
    if seen_old != set(old_lifecycle):
        raise RuntimeError("old PROJECT lifecycle chain missing from copied full registry")
    write_tsv(receipt_path, receipt_header, receipt_rows)

    # Correct prior witness bytes: BFBA is stale and is not replaced by the older D82 capture.
    shutil.copyfile(PRIOR_SNAPSHOT, OUT / "m2/current-snapshot.json")
    if sha(OUT / "m2/current-snapshot.json") != EXPECTED_PRIOR_SNAPSHOT:
        raise RuntimeError("candidate does not carry the exact BFBA prior snapshot")

    # Verify the exact 020256 JSON-string TSV representation remains reversible and unchanged.
    origin_by_id = {row["claim_id"]: row for row in origins}
    old_020256 = next(x["candidate_row"] for x in read_jsonl(OUT / "chinese-successors/origin-successors-sidecar-only.jsonl") if x["candidate_row"]["claim_id"] == "ZHOR-020256")
    serialized_cell = origin_by_id["ZHOR-020256"]["evidence_excerpt_or_fact"]
    if json.loads('"' + serialized_cell + '"') != old_020256["evidence_excerpt_or_fact"]:
        raise RuntimeError("ZHOR-020256 serialized TSV evidence is not a reversible exact JSON string")
    official_origins = {row["claim_id"]: row for row in read_tsv(ROOT / "data/nomenclature/chinese-origins.tsv")[1]}
    if origin_by_id["ZHOR-004197"] != official_origins["ZHOR-004197"]:
        raise RuntimeError("historical ZHOR-004197 bytes/fields were modified")

    # Full old-screen anchor locks are compared mechanically to the installed D9A4 manifests.
    context_sha = {key: value["critical_sha256"] for key, value in paragraphs.items()}
    for collection, key in ((read_jsonl(ROOT / "build/manifests/source-units.jsonl"), "source_unit_id"),
                            (read_jsonl(ROOT / "build/manifests/volumes.jsonl"), "volume_id")):
        for entry in collection:
            text = entry.get("heading_critical", "")
            if text:
                context_sha[f"{entry[key]}#heading"] = sha_text(text)
    for entry in read_jsonl(ROOT / "build/manifests/paratext.jsonl"):
        anchor = entry.get("paragraph_id") or entry.get("paratext_id")
        text = entry.get("zh_critical", "")
        if anchor and text:
            context_sha[anchor] = sha_text(text)
    old_screen = read_json(EM_BASE / "nomenclature/input-dispositions.json")
    old_anchor_total = 0
    old_anchor_mismatches = []
    for group in old_screen["dispositions"]:
        for lock in group["local_anchors"]:
            old_anchor_total += 1
            if context_sha.get(lock["anchor"]) != lock["sha256"]:
                old_anchor_mismatches.append(lock["anchor"])
    if old_anchor_mismatches:
        raise RuntimeError(f"old local anchor hashes drift under D9A4: {old_anchor_mismatches[:10]}")
    source_impact = read_json(OUT / "source-version-successor/source-version-impact.json")
    changed_ids = {entry["paragraph_id"] for entry in source_impact["changed_lines"]}
    if len(changed_ids) != 30 or source_impact["candidate_source_version"]["candidate_critical_sha256"] != EXPECTED_CRITICAL:
        raise RuntimeError("source-version impact is not the installed 30-paragraph D9A4 successor")
    existing_local_claim_intersections = [
        row["claim_id"] for row in origins
        if row["claim_id"] not in expected_claim_ids and row["source_id"] == "SRC-LOCAL-CRITICAL"
        and any(anchor in row["locator"] for anchor in changed_ids)
    ]
    existing_context_intersections = [
        row["item_id"] for row in item_rows if row["item_id"] not in {x["item_id"] for x in p_rows}
        and row["context_anchor"] in changed_ids
    ]

    # Preserve the two later-stage nomenclature tables and formal source registry exactly.
    byte_checks = {}
    for filename in ("english-precedents.tsv", "rendering-candidates.tsv", "n0-inventory-coverage.tsv"):
        source = ROOT / "data/nomenclature" / filename
        candidate = tables_dir / filename
        byte_checks[filename] = {"root_sha256": sha(source), "candidate_sha256": sha(candidate), "byte_identical": source.read_bytes() == candidate.read_bytes()}
    byte_checks["research/sources.tsv"] = {
        "formal_sha256": sha(ROOT / "data/research/sources.tsv") if (ROOT / "data/research/sources.tsv").exists() else None,
        "candidate_sha256": sha(OUT / "research/sources.tsv"),
        "EM_recorded_byte_identical": read_json(OUT / "byte-preservation.json")["source_registry"]["byte_identical"],
    }

    old_item_count = len(item_rows) - 37
    if old_item_count != 3338 or len(origins) != 8933:
        raise RuntimeError(f"unexpected candidate counts after local claims: items={len(item_rows)}, origins={len(origins)}")
    if sha(OUT / "chinese-successors/organizations-seven-bounded-dispositions.tsv") != EXPECTED_SEVEN_TABLE:
        raise RuntimeError("wrong seven-row disposition artifact (must be exact 69-row final file)")

    # Human-readable P draft is persisted before the read-only standard candidate check.
    table = [
        "| NOM | 当前规范表层 | D9A4首字面锚 | depth／文化密度／范围／误译风险 | P的限定 |",
        "|---|---|---|---|---|",
    ]
    for item in p_rows:
        values = "/".join((item["depth"], item["cultural_density"], item["recurrence_scope"], item["mistranslation_risk"]))
        table.append(f"| {item['item_id']} | {item['canonical_zh']} | {item['first_literal_anchor']} | {values} | {item['p_disposition']} |")
    specifics = [f"- **{x['candidate_local_key']}／{x['item_id']} {x['canonical_zh']}**：{x['local_meaning']}；{x['p_disposition']}" for x in p_rows]
    md = "\n".join([
        "# D9A4 中文 M2 PROJECT P 生产稿",
        "",
        f"- 当前真实生产 task_id：`{task_id}`（取本job首条 `thread.started`）。",
        f"- 预留P收据：`{TASK_RECEIPT_ID}`；仅预留，不在本候选中伪造正式收据行。",
        "- 本地输出与完整候选均只在当前 job；本稿为生产者判断，非正式接受。独立C和第三适格A尚未发生。",
        "- 当前PROJECT subject SHA-256：待指定标准只读核验计算后补入。",
        "",
        "## D9A4版本与输入边界",
        "",
        f"M1已正式安装且通过：critical `{EXPECTED_CRITICAL}`；安装记录 `{EXPECTED_INSTALL}`。保留旧屏查3765输入／2118组和原有独立链；新加根唯一映射的NOM-003359—003395共37项及37个独立输入组。落盘候选含完整items表、screen dispositions、研究表和本地收据副本。",
        f"安装记录列30处已裁源修、30个稳定段落／29个源单元；对旧屏查全部{old_anchor_total}个local-anchor锁与当前D9A4逐项比hash，差异{len(old_anchor_mismatches)}。旧本地SRC-LOCAL-CRITICAL声明、现有canonical context锚与30处变更段交集：claims={len(existing_local_claim_intersections)}、items={len(existing_context_intersections)}。此为精确锚和版本字段核对，不扩为重审M1文学链或全量复读旧claim。",
        "旧D82捕获不作为prior；本稿使用精确BFBA13B4…历史快照（status stale）作为prior witness。TP沿既有AF047→D758→B571有效链迁移端点到已安装D9A4；保留原P/C/A证据和范围，不重读427条。",
        "",
        "## 37项中文生产判断与字段",
        "",
        "逐项取用M3已锁中文A所裁最低义、声源及限度，并直接核对当前D9A4中的首个字面称名和随A锁定的实际语境。所有kind均为organization；四个既有schema字段按当前证据范围明列，range据锁定稳定锚跨段／卷位置计算。表内P意见不替代C/A。",
        "",
        *table,
        "",
        "### 需要保留的局部界限",
        "",
        *specifics,
        "",
        "## 中文后继与原链继承",
        "",
        "EM field-diff中26条既有items.notes、FORM-000553、三条NAME-001297—001299、八条ZHOR-020255—020262及既定dossier／support successor已按锁稿落入候选；生产脚本逐行比对锁定field-diff。ZHOR-020256的TSV evidence cell经JSON字符串解码与锁定多段evidence逐字相同、15个稳定段标记保留；旧ZHOR-004197候选值与正式原行相同。",
        "保留器物七项既有附记和两条support、乾风NAME后继与其N02来源限度；英语表、N0 coverage及sources表不添加正面外部结论，保留原输入字节。新37项增加37条SRC-LOCAL-CRITICAL的novel-sense书内用法证据，不增加外部source或外部正面claim；其supported只表示D9A4本地段落直接支持该局部用法，仍待本PROJECT C/A。",
        "FORM-000554把朱雀圣族的同声源局部表层朱雀一族登记为alias-surface；首锚SU-001391-P0047。规范表层仍为朱雀圣族，不能迁用NOM-002412／ZHOR-004303星象背景，不能并四圣宗、朱雀一脉或神鸟实体。R040不增NOM：SU-001392-P0043反事实、SU-001633-P0021战将自述、P0044虎灵心绪分别保留。",
        "NOM-000463乾风、NOM-003250小兰、NOM-003087第二分身三条中文结构分别由本P确认；姓／名、nickname、title的差别及披露限制见NAME-001299／1298／1297中文字段。三行status仍为proposed、review_receipt_id为空；本P不选英语名称或读写其英文列。",
        "",
        "## 屏查继承、版本状态与限制",
        "",
        "筛查保留旧M2 3765个input ID、2118组、全部去向、证据与有效的锁定继承链；新增37组后候选总数待标准census核实。旧负向排除只继承旧P/C/A实际范围并做当前锚完整性检查，不声称逐项重读、无上游来源或对每一排除重新审理。M2旧167项N1 metadata和TP/N0均未重开。",
        "根映射给NOM-003359—003395唯一对象号；本候选按已有max ZHOR-020262后顺次拟ZHOR-020263—020299，实际冲突检查与标准输入census见核验产物。没有改正式sources、registry、source或M0/M1表。旧RCP-20261007-4001—4003的completed/completed/accepted任务状态保留；本地仅更新notes说明该链只裁旧B571/D82 subject，无法绑定当前D9A4。原task IDs、输入/输出hash、路径、边、created_at及原始裁定仍不改。",
        f"P收据行未放入本地产物的完整registry：标准校验要求收据output dossier已存在于正式data/或docs/路径且精确哈希，而本job只能写build/job草稿。预留号和真实task_id已留证；由主任务正式归档时再按规范加入。",
        "",
        "## 当前完成状态",
        "",
        "candidate仍为P稿。完整中文标准检查正在执行；最终主题hash与确切预期C/A缺项写入同目录核验结果及锁文件。当前检查不运行formal m2-repair-assemble，不生成当前P以外的C/A或接受状态。",
        "",
    ])
    (JOB / "data/nomenclature/discovery").mkdir(parents=True, exist_ok=True)
    p_md_path = JOB / "data/nomenclature/discovery/m2-d9a4-chinese-successor-20261011.producer.md"
    p_md_path.write_text(md, encoding="utf-8", newline="\n")

    prep = {
        "task_id": task_id,
        "producer_receipt_id_reserved": TASK_RECEIPT_ID,
        "source_critical_sha256": EXPECTED_CRITICAL,
        "m1_installation_sha256": EXPECTED_INSTALL,
        "items_total": len(item_rows),
        "new_items": len(p_rows),
        "new_groups": len(groups),
        "predecessor_groups": len(old_screen["dispositions"]),
        "predecessor_local_anchor_locks_checked": old_anchor_total,
        "predecessor_local_anchor_hash_mismatches": len(old_anchor_mismatches),
        "changed_source_paragraphs": sorted(changed_ids),
        "existing_local_claim_intersections": existing_local_claim_intersections,
        "existing_item_context_intersections": existing_context_intersections,
        "new_local_anchor_locks": selected_anchor_total,
        "manifest_reference_rebinds": dict(manifest_rebind_counts),
        "form_added": "FORM-000554",
        "new_local_claim_ids": sorted(expected_claim_ids),
        "field_diff_verified_rows": len(diff_rows),
        "name_analysis_p_confirmed": ["NAME-001297", "NAME-001298", "NAME-001299"],
        "source_byte_checks": byte_checks,
        "zh_or_020256_reversible": True,
        "zh_or_004197_unchanged": True,
        "p_dossier_path": "data/nomenclature/discovery/m2-d9a4-chinese-successor-20261011.producer.json",
        "p_readable_path": "data/nomenclature/discovery/m2-d9a4-chinese-successor-20261011.producer.md",
        "status": "prepared P draft; no C/A and no formal acceptance",
    }
    write_json(JOB / "build/preparation-summary.json", prep)
    print(json.dumps({k: prep[k] for k in ("task_id", "items_total", "new_items", "predecessor_groups", "new_groups", "predecessor_local_anchor_locks_checked", "predecessor_local_anchor_hash_mismatches", "new_local_anchor_locks", "form_added", "field_diff_verified_rows", "status")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
