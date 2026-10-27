from __future__ import annotations

import argparse
import copy
import csv
import hashlib
import json
import re
import shutil
import subprocess
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(r".")
JOB = ROOT / "build/cli-construction/m3-separated-chinese-english-materialization-20261011-ed/job-01"
DM_JOB = ROOT / "build/cli-construction/m3-adjudicated-delivery-20261011-dm/job-01"
DM_V2 = DM_JOB / "candidate-delivery-v2"
DO_JOB1 = ROOT / "build/cli-construction/m3-frozen-delivery-and-source-20261011-do/job-01"
DO_JOB2_CANDIDATE = ROOT / "build/cli-construction/m3-frozen-delivery-and-source-20261011-do/job-02/candidate"
ATTEMPTS = ROOT / "data/nomenclature/batches/attempts"
RUN_LABEL = "v7"
OUTPUT = JOB / f"candidate-delivery-{RUN_LABEL}"
V_BASE = JOB / "candidate-reproduction-v2" / f"v-base-{RUN_LABEL}"
PREPARE_LOCAL = JOB / "candidate-reproduction-v2/prepare_candidate.py"
ASSEMBLE_LOCAL = JOB / "candidate-reproduction-v2/assemble_v_projection.py"

DM_PREPARE_SHA = "CC8E56B080F0FCA3ED802CA6CE3E5114F83478FD75541084D546F6E28091F531"
DM_ASSEMBLER_SHA = "B23D9FA45ED3480DCA129C93824E726D6EF714F57E4E11C991FF8470337BB174"
DM_HANDOFF_SHA = "02824AAC73657CF1705BE735B8180A53A98962864AB376799FEE4A37E8B7D2E4"
DO_HANDOFF_SHA = "A40ECED57E3A00F0394A50B03F2D709FAACF0F7CF7BFF1508C8E03EFA2826C29"
DO_VERIFICATION_SHA = "CACABEF1EDFE46D0DADFBF39CB127B3C626831DAAA970CC4F73D4F86EB318807"
A0079_SHA = "66A59021EB6C4E111836AAA862177DC67C7C3CA134B1F9F61E593E7A1E698CBC"


# Current effective adjudications only. Each cited A document states its own
# P/C chain, accepted scope, local precedence, and nonclaims. No source is
# copied or rewritten here; the index carries exact paths and hashes.
ADJUDICATIONS: list[tuple[str, str, str, str]] = [
    ("M3-persons-20261007-complete", "package", "人物199：非争议主选、形式、用法；继承本目录后续及未决接口", "3415B2C2D81753D6548150B3CB2C43CF9FA16E29CE108C437821808AE61DE2C1"),
    ("M3-species-20261007-complete", "package", "族类106及25形式；按局部A与跨包限制消费", "0C09020A68CF94B37A2DEC0A3A88CA942721D7AD18521A7DC11C8790A0322163"),
    ("M3-organizations-20261007-complete", "package", "组织211及15形式；按R1—R4与局部后继覆盖", "FF44D2670607A5582682B89FA6960F55014E079D913DE404E13E158386CEAC16"),
    ("M3-artifacts-20261007-complete", "package", "器物316；仅按已闭合局部层及明确接口使用", "B97E6888523DBF6D60B1280D069FF2EB9371D8CF78C63A47F2FB42FD632A560B"),
    ("M3-other-20261007-complete", "package", "其余129：保留局部返修及苍龙待处理边界", "88BE5C33E5D969608D411F2DAE71A19CBFC3ECAA7BCBF1190AE13BF646FA4375"),
    ("M3-abilities-20261007-complete", "package", "力量171及未受R1影响的形式、实际用法", "EE41A1A0801614C8FC8BD24418438E0DDC6FF74037C39421050DAD884F79C9FD"),
    ("M3-cultural-20261011-complete", "package", "文化206与12形式；DH→DI四行后继优先", "0C955D9F32300971225CB56BFA9E8208F5C65E215AD555D58B334A9341FDA2C3"),
    ("M3-techniques-20261011-delegated-final", "package", "功法445整包独立终裁；承接本A明列局部A及待后继字段", "7C4313198B3431E229A969D097ACF803B271142E86B1464A3F6D2D323D5AE2D6"),
    ("M3-titles-20261011-delegated-final", "package", "称谓343及54差分；按本A接口处分和独立局部A", "7BA062F77A19B9AF1892FC9B58EF44114F8A07A366E022F76A6AFA286811DAA6"),
    ("M3-places-20261011-delegated-final", "package", "地名369整包及用法；承接CS、CR、东海与接口边界", "4FA65140CA996F25B771BA44551C5B224F95D1CCE9DD1A10AA73ABB421EB9A93"),
    ("M3-allusions-20261011-delegated-final", "package", "典故174、形式及实际用法；已裁局部沿原链继承", "3A75912A1AB36DCAE529406F4B02A1772487B5520D5C8DDDD3ABB82AFEF7D8E9"),
    ("M3-formations-20261007-complete", "package", "阵法完整包；保留局部返修、苍龙中文及未闭合挂接", "01CE8576A62D41E95F68BF9F03F5569953EA4D51F8DEA6555709AE644BAC0309"),
    ("M3-formations-20261007-local-final", "overlay", "阵法21差分与15实际用法的局部终裁", "F7D9D8F91FA57DCF67F55F603090CB9815E9CC31CB9EA394D654D563E82C051D"),
    ("M3-measures-20261007-complete", "package", "度量包保留rework-required原状态及后继责任", "EBDE8B591C8C3389D6E35003532A67C6E5880C37B0329E7B279A579CE4CEF885"),
    ("M3-measures-20261007-final-986", "overlay", "986单项条件语气终裁", "C79B4728557A13617AA856069C42EDCE87D8E01D4CA0CB18BBE3DB7BD9CD9977"),
    ("M3-measures-20261007-chinese-local", "chinese", "度量五处中文后继：四条修订、第五处保字有界未决", "5E882D8B252C84820AA92046CEE2F63B1279B71A4519E394FD8ECD269B667F28"),
    ("M3-wanglin-20261007-complete", "package", "王林15主选；完整稿rework-required部分由后继局部A接续", "FA962C7B1E9089833900F878AB8089A06D6DEAC5437233927FBCB28327068F5A"),
    ("M3-wanglin-20261007-local-rework", "overlay", "王林六组用法返修的局部A", "32AF0B8C6169BAA4FD8954BF7C752D882FD8843992EFDC541C69DAAC801C9518"),
    ("M3-wanglin-20261007-final-benefactor", "overlay", "恩公两处说明的局部最终裁定", "254E37F402F4445A39602DDE471C01555F9A347E9446B425DD95801131C0658E"),
    ("M3-materials-20261007-complete", "package", "材料包保留返修状态和化灵草接口", "C34B1FC0D4CC714286F568A23AE7EA290EC1DF1CBEB4CFA33C5971DA2000DACD"),
    ("M3-materials-20261007-final-will", "overlay", "材料R3-09受事句局部终裁", "62758CB26B76DAD88A1E9A708D284A91AC12B54E0A49A2698C3ABBF892C8B16F"),
    ("M3-hualing-20261007-chinese-local", "chinese", "化灵草中文最低义及局部分流后继", "1519072FAA334495A015F310898D42A339EA010DBEA9EE677162B904B49A6243"),
    ("M3-N2N4-0078-20261007-representation", "package", "0078现存18主项及完整用法表示；保四未决和范围", "272D209D7EB0E7A988254B266C8DBE71E141F87A5D2E0456018D7809C20D6501"),
    ("M3-N2N4-0078-20261007-reproduction-final", "mechanical", "0078现存内容复现裁定；旧源码缺存历史保留", "23A5082C304A63FC6466C2641E4E926EA3EBCF9085266D54FE1990DC092157AC"),
    ("M3-N2N4-0079-20261011-remaining", "package", "0079余部94项、14形式、三路由继承、来源映射和字段优先序", "66A59021EB6C4E111836AAA862177DC67C7C3CA134B1F9F61E593E7A1E698CBC"),
    ("M3-N2N4-0079-20261007-three-route-final", "overlay", "0079三路由局部A；按原有效选择器与边界继承", "BA944B7B0E1558DF5179521DE84FCBA3D33D0E429E363DEBE37F011C4C3F4EC7"),
    ("M3-N2N4-0080-20261007-representation", "package", "0080锁定基线加精确差分；保全用法与owner边界", "F011570CA49C31B70A3C48F67B9738D6704ACCA7A8C534A963A7D90312BF0211"),
    ("M3-N2N4-0080-20261007-local-final", "overlay", "0080 F01—F05：仅按旧D758来源及B571当前绑定标记待重绑", "DC0B6C04291D7D8ABC4117405247F8314FF0431D2C28A671AE0B4CAF13F17A41"),
    ("M3-persons-20261007-chinese-local-final", "chinese", "人物15处中文问题及两项结构后继", "225ED5EB75A36AB500DDCE0CAFF199893589EFC2E0B28E0BEE22C8ED51E227E1"),
    ("M3-species-20261007-local-final", "overlay", "族类11处英语/用法覆盖；841、343未决按A保留", "39A761F00AD77B82E449544431B4520BB09AC6323BD489CA5D709D688E1DDE7A"),
    ("M3-species-20261007-chinese-local", "chinese", "族类七点中文后继及有界未决", "0F83C5C2D854308F354E8B3A0E6C9C8096D4226127C1418FF1DE3E24DA37D337"),
    ("M3-ji-20261007-chinese-final", "chinese", "吉/吉穷及1114P18中文说明后继", "B62FF4CEF045D71B0FEBA2826347B77FBEABDEA603CB6D75E0F2F28D2FCBDF8D"),
    ("M3-qianfeng-20261007-english-final", "overlay", "乾风姓界与英语局部最终覆盖", "ED6614A4272B3038953024A05C1D59E9E3163E9F621DD406FA8F6B62A5471753"),
    ("M3-qianfeng-20261007-chinese-local", "chinese", "乾风14个中文字段增量；不含英语批准", "19F1E964F792F50C389615A58B0E4F62FFE4C2F45975376F0E947F33AD66E1F5"),
    ("M3-second-double-20261007-local-final", "overlay", "第二分身精确属格及全文用法覆盖", "A14F20D60E0F9D96147143EA1399671C48939DA281F5C8D5333D405A5B0BA5E3"),
    ("M3-changzun-20261007-local-final", "overlay", "长尊会与相关职衔的实际用法局部终裁", "D7F34034AB8CEBEAC653E0BB034F2320BF7BD5981C8700760210F8B923BDE1A5"),
    ("M3-upper-immortal-20261007-final", "overlay", "上仙33用法、重复去向及五字段后继", "8AC2EE318534684861C40C1E47693D0A3D83DB966FD8F4FEAC89194FECC5DDF9"),
    ("M3-organizations-20261007-local-second", "overlay", "组织17精确差分与39用法", "EFB813C478148CC76152F7EAC4ABDC51C2652859324EC5DBB8905A12056051BA"),
    ("M3-organizations-20261007-old-man-final", "overlay", "NOM-001195-P0003一处英语终裁", "06E093FB63F148C412A9BA0C637721394D6791383DAEF51ED74392F75382F8CD"),
    ("M3-organizations-20261007-chinese-final", "chinese", "组织四条窄校、保留2021P1及悼亡族中文挂接", "AA854C7646D36CAE2C49150CAE77E9A26748D2F8B10B1A086A2D62B345183CE4"),
    ("M3-organizations-additions-20261011-seven-final", "chinese", "七项组织新增候选的12字段局部返修A", "C5D174117369B7CB958AC37AA9E7CBE105937430077322FD5E4588D4B001A427"),
    ("M3-organizations-additions-20261011-chinese-final", "chinese", "37项组织中文新增与七项有界接口；未批准英语或ID", "9401730D18118DF5B6C1B0DFC54B86E11D112503F75D2D3E491A59A6E0D733E3"),
    ("M3-artifacts-20261007-local-final", "overlay", "雷杀镜R1、朱雀铠甲R2局部A", "2BBB1153F4F90F1C04DF3EB8B3B84398D6D74D6361275B64B81ADE3E1B080F99"),
    ("M3-artifacts-20261011-chinese-partial", "chinese", "四条器物notes与两个受限后继提案", "93B1D46861EF05BC4B73F15FC273D6DF1E35915427F6CBE2C762CD998FE1038E"),
    ("M3-artifacts-20261011-chinese-remaining", "chinese", "六notes、七挂接；两句明确尚待后继", "705289C51FEC55C860CED8FB7BC6F5308157FD4598877F9757DFCA499ED01FC3"),
    ("M3-brush-20261011-chinese-final", "chinese", "点仙笔NOM-001663.notes最终中文后继", "D9CF2D3493E97E6FE654ED00CBA374A5BCCDB082C46CA3E9DD0F93499148926E"),
    ("M3-670-container-20261011-chinese-final", "chinese", "670段容器用字及指称局部中文裁定", "3DC2AE646515F33057147F260014C0461D4DFA1073605E8AA185104DF0EE39EB"),
    ("M3-1518-camp-20261011-chinese-final", "chinese", "1518段共同称名的单字内证后继", "D3A60A752E89DA5CCE8AD640848AB003A6DB0446E210A52FBB4FBFBAF43067EF"),
    ("M3-cultural-20261011-local-final", "overlay", "文化四行DH→DI精确差分", "F9EEE54B005A2979A503BBD2A11283FC8965E9FD69BB06C8F93C7DEC70090E81"),
    ("M3-other-20261011-local-final", "overlay", "其余CL62差分及50完整组合、CY单条范围", "7CDD4CB9E9B85475E0CAC84068ED56C320A02723E9147861150F400B33E3EFFB"),
    ("M3-abilities-20261007-local-final", "overlay", "移形及灵识说明的局部终裁", "AEEAB83D4FCF0EDCB16D3381183BE2B7602DEC6E2118184F288D508EE68763C5"),
    ("M3-techniques-20261011-local-final", "overlay", "功法CR33、九条实际成句及CV限度", "D92BD8FACA09E617CD233AF852B270F0441B3071633CDE70DAFEEFE14612B9C5"),
    ("M3-ghost-illusion-20261007-chinese-final", "chinese", "鬼魂幻人之术中文解释后继", "25C6F641632856C33D2A084B52CB5F6770016AB5B08959F9617344E018507E5F"),
    ("M3-east-sea-20261011-local-final", "overlay", "东海NOM-000544.notes末次范围终裁", "83D69002BF42A05ED7021C99ED95F298D197A9DC2203738C5C19E9DC9833BB3B"),
    ("M3-places-20261007-chinese-partial", "chinese", "CS七个采用字段，东海第五项不采用", "F790DEC8B10FB0231F4B544FE1921DB9465C021D921EA221B7CCFD752850A62B"),
    ("M3-allusions-20261007-local-final", "overlay", "CN36差分及功法2项有限接口", "6A747C58988BAA74469972564D5E97E122503C0B1BF7CDE91611AC25C99C9CF7"),
    ("M3-allusions-two-chinese-20261007-partial", "chinese", "魂飞破散采用；670段动作疑字保留有界处分", "8897EEEE8C2D7B24AC3E6E86860CC0272FB5F103B2613681AC2A0D36753A8216"),
    ("M3-titles-20261007-explanation-final", "chinese", "称谓五项中文说明E01—E05", "D6E5EFE85A0ED2CE08705B48C3C0D057CE14CBD27D6BD462CE034DD9ACA439F1"),
    ("M3-counterwalker-20261011-local-final", "overlay", "逆行珠/逆行术六差分、23用法及七组界限", "CB757758A1F588D1187B50B2E7487F248F5BE858CEC6CD760F604016495E16B2"),
    ("M3-canglong-three-20261007-chinese-final", "chinese", "苍龙1265/1406窄修，1253保字有界未决", "DA770211533C9C7A6973FA28679B0AB5B20861BEA4BBFAC37DB98D69A0C5C14A"),
]

CORE_EXPECTED_A = {
    "M3-techniques-20261011-delegated-final": "7C4313198B3431E229A969D097ACF803B271142E86B1464A3F6D2D323D5AE2D6",
    "M3-titles-20261011-delegated-final": "7BA062F77A19B9AF1892FC9B58EF44114F8A07A366E022F76A6AFA286811DAA6",
    "M3-places-20261011-delegated-final": "4FA65140CA996F25B771BA44551C5B224F95D1CCE9DD1A10AA73ABB421EB9A93",
    "M3-allusions-20261011-delegated-final": "3A75912A1AB36DCAE529406F4B02A1772487B5520D5C8DDDD3ABB82AFEF7D8E9",
    "M3-cultural-20261011-complete": "0C955D9F32300971225CB56BFA9E8208F5C65E215AD555D58B334A9341FDA2C3",
    "M3-N2N4-0079-20261011-remaining": A0079_SHA,
    "M3-organizations-additions-20261011-chinese-final": "9401730D18118DF5B6C1B0DFC54B86E11D112503F75D2D3E491A59A6E0D733E3",
    "M3-artifacts-20261011-chinese-remaining": "705289C51FEC55C860CED8FB7BC6F5308157FD4598877F9757DFCA499ED01FC3",
}

PROTECTED_HOST_FILES = ("prompt.txt", "request.json", "stdout.jsonl", "stderr.log", "result.md")


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha_file(path: Path) -> str:
    return sha_bytes(path.read_bytes())


def rel_root(path: Path) -> str:
    return path.resolve().relative_to(ROOT.resolve()).as_posix()


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n" for row in rows), encoding="utf-8", newline="\n")


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]


def read_tsv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, delimiter="\t")
        return list(reader.fieldnames or []), list(reader)


def task_identity() -> dict[str, Any]:
    path = JOB / "stdout.jsonl"
    for line_number, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        if not line.strip():
            continue
        event = json.loads(line)
        if event.get("type") == "thread.started" or event.get("event") == "thread.started":
            thread_id = event.get("thread_id") or event.get("thread", {}).get("id") or event.get("id")
            if thread_id:
                return {"task_id": thread_id, "identity_source": "stdout.jsonl thread.started", "path": rel_root(path), "line": line_number}
    return {
        "task_id": None,
        "identity_source": "no thread.started available to this mechanical replay; unsigned",
        "path": rel_root(path),
        "line": None,
    }


def lock_input(registry: dict[str, dict[str, Any]], path: Path, role: str, expected_sha: str | None = None) -> dict[str, Any]:
    if not path.is_file():
        raise FileNotFoundError(path)
    digest = sha_file(path)
    if expected_sha and digest != expected_sha.upper():
        raise RuntimeError(f"Input hash mismatch for {path}: {digest} != {expected_sha.upper()}")
    key = rel_root(path)
    record = {"path": key, "sha256": digest, "bytes": path.stat().st_size, "role": role}
    registry[key] = record
    return record


def manifest_expected_files(manifest_path: Path) -> dict[str, str]:
    obj = read_json(manifest_path)
    rows = obj.get("output_locks") or obj.get("outputs") or []
    result: dict[str, str] = {}
    for row in rows:
        p = row.get("path")
        h = row.get("sha256")
        if p and h:
            result[str(p).replace("\\", "/")] = str(h).upper()
    return result


def exact_copy(source: Path, target: Path, source_sha: str | None = None) -> dict[str, Any]:
    digest = sha_file(source)
    if source_sha and digest != source_sha.upper():
        raise RuntimeError(f"Copy source hash mismatch for {source}: {digest} != {source_sha.upper()}")
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)
    if sha_file(target) != digest:
        raise RuntimeError(f"Copied bytes differ: {source} -> {target}")
    return {"source": rel_root(source), "path": target.relative_to(OUTPUT).as_posix(), "sha256": digest, "bytes": target.stat().st_size}


def get_by_path(obj: dict[str, Any], dotted: str) -> tuple[dict[str, Any], str]:
    parts = dotted.split(".")
    parent: dict[str, Any] = obj
    for part in parts[:-1]:
        child = parent.get(part)
        if not isinstance(child, dict):
            child = {}
            parent[part] = child
        parent = child
    return parent, parts[-1]


def apply_source_mapping(item_id: str, ids: list[str], operations: list[dict[str, Any]]) -> list[str]:
    mapped: list[str] = []
    for old_id in ids:
        operation = next((op for op in operations if op.get("old") == old_id), None)
        if operation is None:
            mapped.append(old_id)
        elif operation.get("operation") == "exclude-from-current-evidence":
            if item_id not in {"NOM-000355", "NOM-000419"}:
                raise RuntimeError(f"Durrant exclusion escaped its A scope: {item_id}")
        else:
            new_id = operation.get("new")
            if not new_id:
                raise RuntimeError(f"Source mapping has no new id for {old_id}")
            mapped.append(new_id)
    # Keep original order and avoid duplicating an already-present target row.
    return list(dict.fromkeys(mapped))


PENDING_0079_FIELDS: dict[str, dict[str, str]] = {
    "NOM-000952": {
        "producer_choice": "R1 shared Loss root is withheld by 0079 A; exact value stays in locked BA/A history only",
        "use_policy": "R1's complete nesting explanation is pending root wording; do not install the old conflict sentence",
        "current_forms[FORM-000522]": "R1 shared Loss root applies to this form's English field",
        "current_forms[FORM-000523]": "R1 shared Loss root applies to this form's English field",
    },
    "NOM-001283": {"use_policy": "R1 shared Loss root wording is pending; keep the accepted semantic judgment via its locked A chain"},
    "NOM-001982": {"use_policy": "R1 shared Loss root wording is pending; keep the accepted reward/correction/rumor limits via its locked A chain"},
    "NOM-003276": {
        "use_policy": "R1 shared Loss root wording is pending; preserve the accepted bone-ordeal scope via its locked A chain",
        "current_forms[FORM-000531]": "R1 nesting description is pending; keep the existing Chinese form and local attachment only",
    },
    "NOM-003320": {
        "use_policy": "R1 shared Loss root wording is pending; preserve the accepted flesh-ordeal scope via its locked A chain",
        "current_forms[FORM-000530]": "R1 nesting description is pending; keep the existing Chinese form and local attachment only",
    },
    "NOM-000095": {
        "n3_local_function": "R2 shared Yuanshen root wording is pending; retain exact local sequence and speaker from A",
        "use_policy": "R2 shared Yuanshen root wording is pending at the named B571 spans",
    },
    "NOM-000374": {
        "n3_local_function": "R2 shared Yuanshen root wording is pending; retain exact local sequence and speaker from A",
        "use_policy": "R2 shared Yuanshen root wording is pending at the named B571 spans",
    },
    "NOM-000435": {
        "n3_local_function": "R2 shared Yuanshen root wording is pending; retain exact local sequence and speaker from A",
        "use_policy": "R2 shared Yuanshen root wording is pending at the named B571 spans",
    },
    "NOM-000438": {
        "n3_local_function": "R2 shared Yuanshen root wording is pending; retain exact local sequence and speaker from A",
        "use_policy": "R2 shared Yuanshen root wording is pending at the named B571 spans",
    },
}


def redact_pending_0079_fields(item_id: str, record: dict[str, Any]) -> list[dict[str, Any]]:
    masks: list[dict[str, Any]] = []
    for field, rationale in PENDING_0079_FIELDS.get(item_id, {}).items():
        if field.startswith("current_forms["):
            form_id = field[len("current_forms["):-1]
            forms = record.get("current_forms", [])
            found = next((form for form in forms if form.get("form_id") == form_id), None)
            if found is None:
                raise RuntimeError(f"A-directed pending form missing from {item_id}: {form_id}")
            held = {key: found.pop(key) for key in ("producer_choice", "meaningful_alternative", "decision") if key in found}
            masks.append({"field": field, "held_value_sha256": sha_bytes(json.dumps(held, ensure_ascii=False, sort_keys=True).encode("utf-8")), "status": "尚待后继", "reason": rationale})
        else:
            if field not in record:
                raise RuntimeError(f"A-directed pending field missing from {item_id}: {field}")
            held = record.pop(field)
            masks.append({"field": field, "held_value_sha256": sha_bytes(json.dumps(held, ensure_ascii=False, sort_keys=True).encode("utf-8")), "status": "尚待后继", "reason": rationale})
    return masks


def register_adjudications(inputs: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for name, layer, scope_label, expected in ADJUDICATIONS:
        path = ATTEMPTS / name / "adjudication.md"
        lock = lock_input(inputs, path, f"locked A source: {layer}", expected)
        handoff_path = path.parent / "handoff-locks.json"
        handoff_lock = lock_input(inputs, handoff_path, f"locked A handoff and declared P/C chain: {layer}") if handoff_path.is_file() else None
        text = path.read_text(encoding="utf-8-sig")
        intro = text.split("\n## ", 1)[0]
        intro = intro[:8000]
        uuid_refs = list(dict.fromkeys(re.findall(r"(?i)\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b", intro)))
        sha_refs = list(dict.fromkeys(re.findall(r"(?i)\b[0-9a-f]{64}\b", intro)))
        path_refs = list(dict.fromkeys(re.findall(r"(?:build|data)/[^\s`|)]+", intro)))
        rows.append({
            "adjudication_id": name,
            "layer_kind": layer,
            "scope_label_for_navigation_only": scope_label,
            "effective_A_source": {"path": lock["path"], "sha256": lock["sha256"], "bytes": lock["bytes"]},
            "A_handoff_lock": ({"path": handoff_lock["path"], "sha256": handoff_lock["sha256"], "bytes": handoff_lock["bytes"]} if handoff_lock else None),
            "declared_task_ids_in_A_intro": uuid_refs,
            "declared_hashes_in_A_intro": sha_refs,
            "declared_paths_in_A_intro": path_refs,
            "A_intro_excerpt": intro,
            "A_intro_excerpt_sha256": sha_bytes(intro.encode("utf-8")),
            "source_usage": "Read the locked adjudication at this path for the complete effective P/C chain, exact adopted spans, limits, dissent and nonclaims. The excerpt is navigation; the full A bytes control.",
        })
    return rows


def append_source_rows(candidate_sources: Path, rows: list[dict[str, Any]]) -> int:
    header, existing = read_tsv(candidate_sources)
    if not header or "source_id" not in header:
        raise RuntimeError("Candidate sources.tsv header is not the expected project schema")
    existing_ids = {row["source_id"] for row in existing}
    new_ids = [row["source_id"] for row in rows]
    if len(set(new_ids)) != len(new_ids) or existing_ids.intersection(new_ids):
        raise RuntimeError("0079 source rows collide with an existing or duplicate source_id")
    with candidate_sources.open("ab") as stream:
        for row in rows:
            if set(row) != set(header):
                raise RuntimeError(f"0079 source row schema mismatch: {row.get('source_id')}")
            line = "\t".join(str(row.get(column, "")) for column in header) + "\n"
            stream.write(line.encode("utf-8"))
    return len(rows)


def project_0079(inputs: dict[str, dict[str, Any]], copy_records: list[dict[str, Any]]) -> dict[str, Any]:
    src_dir = ATTEMPTS / "M3-N2N4-0079-20261011-remaining"
    n_dir = ROOT / "build/cli-construction/m3-reviewed-representation-20261007-n/job-02"
    ap_dir = ROOT / "build/cli-construction/m3-0079-existing-fields-projection-20261007-ap/job-01/packages/0079"
    ba_job = ROOT / "build/cli-construction/m3-0079-literary-fields-producer-20261007-ba/job-01"
    a_sha = A0079_SHA

    a_path = src_dir / "adjudication.md"
    lock_input(inputs, a_path, "0079余部A", a_sha)
    a_doc = a_path.read_text(encoding="utf-8-sig")
    effective_ref = ROOT / "build/cli-construction/m3-0079-literary-fields-producer-20261007-ba/job-01/effective-representation.json"
    effective_hash = "1C21798770C8064B4AB0DE3CDBB589BD5E498400386954F6849EDB8D7DDAF3CD"
    lock_input(inputs, effective_ref, "BA完整有效表示锁", effective_hash)

    expected_inputs = {
        n_dir / "item-choices.jsonl": "71385459C112CF883708F83C6C5E6683AED6961B753DCEB72BE1A851C96A4563",
        n_dir / "derived-use-routing.jsonl": "2E037E112B5D7C761F751A795809E5DAA3213CFF703CC73169072462750004D9",
        n_dir / "representation.md": "C575A247F93F4AC18CEC3C2D3754C6F690F14FA87C384AF390CC9BA4C8DB29C8",
        ap_dir / "producer-candidate.json": "47CC46AE82AD29B7751D2F649CCD99B31386E9689B066407FF4B467B2D060C59",
        ba_job / "rendering-decisions.tsv": "EE8EE21EC5AC83164516DAF031DAC1D09B460D6EF60E9310F3C2835A3DE8AA25",
        ba_job / "literary-delta.json": "B865D9E5D2BFCB96E29C01BB6BC8156D112A551F10A8AD1519174F6B2F843006",
        ba_job / "source-mapping.json": "B6993652625377475228F4673105945B035980BE6D226A81BC7C0039B7DF65F0",
        ba_job / "owner-promotions.tsv": "43DAF3B00CB903CC19D27CD585B7C9FCF187053E40A8AB95BD1C95F4DC698F23",
        ba_job / "owner-notes.md": "08E099C79E8B1A0C0AB9D08F4F47F6FFE3E79E025A861CF6A98C807D99683B03",
        ba_job / "use-confirmation.md": "72B9D15B8DC2EA008C909B22574F864EFE947691EC25123A6B999809885EB71E",
        ba_job / "field-rationale.md": "C0421F08282FC0E120DEFBE5853E522BC6B1E45260C3E17132DD4BDB7A593E24",
        ba_job / "handoff-locks.json": "789A8E27F4CB35097B1369C9E7995AEEE18DC46A97198B04A70B6E1066140DEA",
        src_dir / "P-BA-source-mapping.json": "B6993652625377475228F4673105945B035980BE6D226A81BC7C0039B7DF65F0",
        src_dir / "P-BA-literary-delta.json": "B865D9E5D2BFCB96E29C01BB6BC8156D112A551F10A8AD1519174F6B2F843006",
        src_dir / "P-BA-rendering-decisions.tsv": "EE8EE21EC5AC83164516DAF031DAC1D09B460D6EF60E9310F3C2835A3DE8AA25",
        src_dir / "P-BA-owner-promotions.tsv": "43DAF3B00CB903CC19D27CD585B7C9FCF187053E40A8AB95BD1C95F4DC698F23",
        src_dir / "P-BA-use-confirmation.md": "72B9D15B8DC2EA008C909B22574F864EFE947691EC25123A6B999809885EB71E",
    }
    # Source attempts mirror BA job artifacts. Validate against the directly
    # readable attempts bytes where the attempt copy is the declared witness.
    for p, expected in expected_inputs.items():
        if p.exists():
            lock_input(inputs, p, "0079 locked input", expected)
    for item in (n_dir / "item-choices.jsonl", n_dir / "derived-use-routing.jsonl", ap_dir / "producer-candidate.json"):
        lock_input(inputs, item, "0079 base representation", expected_inputs[item])

    n_rows = read_jsonl(n_dir / "item-choices.jsonl")
    route_path = n_dir / "derived-use-routing.jsonl"
    route_rows = read_jsonl(route_path)
    ap_doc = read_json(ap_dir / "producer-candidate.json")
    ap_rows = ap_doc["item_records"]
    if len(n_rows) != 94 or len(ap_rows) != 94 or len(route_rows) != 1638:
        raise RuntimeError(f"0079 base counts changed: choices={len(n_rows)}, ap={len(ap_rows)}, routes={len(route_rows)}")
    if {x["item_id"] for x in n_rows} != {x["item_id"] for x in ap_rows}:
        raise RuntimeError("n choices and ap item_records item sets differ")

    # Carry the exact inherited N4 map referenced by every selected 0079 item.
    # Its rows are source-use anchors, not translation candidates or new prose.
    use_map_path = ROOT / "build/cli-construction/m3-first-production-20261006-a/job-05/n4-usage-map.jsonl"
    use_map_sha = "B4B8E6A4AD00C5BDE767A294FD97D5D24D791954373B1E0A249EFAEA093F415B"
    lock_input(inputs, use_map_path, "0079 exact inherited actual-use map", use_map_sha)
    use_map_rows = read_jsonl(use_map_path)
    selected_item_ids = {row["item_id"] for row in n_rows}
    use_counts: Counter[str] = Counter()
    if len(use_map_rows) != 9666:
        raise RuntimeError(f"0079 inherited exact-use map count changed: {len(use_map_rows)}")
    for use_row in use_map_rows:
        candidate_ids = use_row.get("candidate_item_ids", [])
        if len(candidate_ids) != 1 or candidate_ids[0] not in selected_item_ids:
            raise RuntimeError("0079 actual-use map contains an ambiguous or out-of-package item selector")
        use_counts[candidate_ids[0]] += 1
    for item in n_rows:
        item_id = item["item_id"]
        expected_uses = item.get("exact_use_binding", {}).get("exact_assignment_count")
        if use_counts[item_id] != expected_uses:
            raise RuntimeError(f"0079 actual-use map count differs for {item_id}: {use_counts[item_id]} != {expected_uses}")

    delta_path = src_dir / "P-BA-literary-delta.json"
    source_mapping_path = src_dir / "P-BA-source-mapping.json"
    delta = read_json(delta_path)
    mapping = read_json(source_mapping_path)
    if delta.get("base_choice_sha256") != expected_inputs[n_dir / "item-choices.jsonl"] or delta.get("base_route_sha256") != expected_inputs[route_path]:
        raise RuntimeError("0079 BA delta base hashes do not match the locked n inputs")
    decisions_path = src_dir / "P-BA-rendering-decisions.tsv"
    headers, decision_rows = read_tsv(decisions_path)
    expected_header = ["item_id", "english_form", "strategy", "reason_group", "existing_exact_row", "row_action"]
    if headers != expected_header or len(decision_rows) != 94:
        raise RuntimeError("0079 rendering decisions do not match their locked schema/count")
    actions = Counter(row["row_action"] for row in decision_rows)
    if actions != Counter({"new-proposal": 84, "new-proposal-preserve-old": 9, "revise-ap-proposal": 1}):
        raise RuntimeError(f"Unexpected 0079 row_action counts: {dict(actions)}")

    overrides = {row["item_id"]: row for row in delta["item_field_overrides"]}
    if len(overrides) != 17:
        raise RuntimeError(f"Expected 17 BA item overrides, got {len(overrides)}")
    ops = mapping["package_reference_operations"]
    owners_header, owner_rows = read_tsv(src_dir / "P-BA-owner-promotions.tsv")
    if len(owner_rows) != 28 or "proposed_owner_id" not in owners_header:
        raise RuntimeError("0079 owner proposals are incomplete or malformed")

    decisions_by_id = {row["item_id"]: row for row in decision_rows}
    owners_by_id = {row["item_id"]: row for row in owner_rows}
    ap_by_id = {row["item_id"]: row for row in ap_rows}
    effective_records: list[dict[str, Any]] = []
    ap_projection_rows: list[dict[str, Any]] = []
    shared_root_masks: list[dict[str, Any]] = []
    for original in n_rows:
        item_id = original["item_id"]
        current = copy.deepcopy(original)
        historical = {}
        for field in ("adopted_m2_scope", "counter_review_recommendation", "counter_review_issue_refs", "producer_rework_task_id", "p_rework_disposition", "status"):
            if field in current:
                historical[field] = current.pop(field)
        override = overrides.get(item_id)
        if override:
            for field_path, value in override.get("set", {}).items():
                parent, key = get_by_path(current, field_path)
                parent[key] = copy.deepcopy(value)
            for field_path in override.get("remove_from_current", []):
                parent, key = get_by_path(current, field_path)
                parent.pop(key, None)
        n2 = current.get("n2")
        if isinstance(n2, dict) and isinstance(n2.get("english_source_ids"), list):
            n2["english_source_ids"] = apply_source_mapping(item_id, n2["english_source_ids"], ops)
        pending_fields = redact_pending_0079_fields(item_id, current)
        shared_root_masks.extend({"item_id": item_id, **mask} for mask in pending_fields)
        decision = decisions_by_id[item_id]
        current_decision = {k: decision[k] for k in expected_header}
        if item_id == "NOM-000952":
            current_decision["english_form"] = None
            current_decision["held_BA_english_form_sha256"] = sha_bytes(decision["english_form"].encode("utf-8"))
            current_decision["status"] = "BA choice is in the locked chain; the exact shared Loss root is held pending DQ"
        effective_records.append({
            "item_id": item_id,
            "current_literary_record": current,
            "historical_fields_not_used_for_current_rendering": historical,
            "current_rendering_decision_ref": "rendering-decisions.jsonl",
            "current_rendering_decision": current_decision,
            "pending_field_masks": pending_fields,
            "scope": "A-directed projection of the exact locked n choice plus BA 17-item field delta; candidate only, no official subject or REND assignment",
        })

        ap_record = copy.deepcopy(ap_by_id[item_id])
        ap_locked = copy.deepcopy(current)
        ap_source = copy.deepcopy(n2) if isinstance(n2, dict) else {}
        ap_render = {
            "selected_english": None if item_id == "NOM-000952" else decision["english_form"],
            "strategy": decision["strategy"],
            "row_action": decision["row_action"],
            "existing_exact_row": decision["existing_exact_row"] or None,
            "official_rendering_id_assigned": False,
            "local_candidate_key": None,
        }
        if item_id == "NOM-000952":
            ap_render["held_BA_english_form_sha256"] = sha_bytes(decision["english_form"].encode("utf-8"))
            ap_render["status"] = "尚待后继: R1 shared Loss root; current baseline rendering is not installable"
        ap_projection_rows.append({
            "item_id": item_id,
            "selected_english": None if item_id == "NOM-000952" else decision["english_form"],
            "current_literary_record": ap_locked,
            "n2_source_projection_after_A_mapping": ap_source,
            "ap_baseline_projection_reference": {
                "selected_english": ap_record.get("selected_english"),
                "m2_item_subject_sha256": ap_record.get("m2_item_subject_sha256"),
                "item_subject_sha256": ap_record.get("item_subject_sha256"),
                "historical_projection_gap": ap_record.get("n3_rendering_design", {}).get("projection_gap"),
            },
            "A_rendering_decision": ap_render,
            "proposed_owner_mapping": owners_by_id.get(item_id),
            "formal_receipt": None,
            "formal_acceptance": None,
        })

    if len(effective_records) != 94 or len(ap_projection_rows) != 94:
        raise RuntimeError("0079 effective projection lost item coverage")

    render_rows: list[dict[str, Any]] = []
    proposed_rows: list[dict[str, Any]] = []
    new_index = 0
    for row in decision_rows:
        local_key = None
        if row["row_action"] == "new-proposal":
            new_index += 1
            local_key = f"DV79-LOCAL-{new_index:03d}"
            proposed = {
                "local_candidate_key": local_key,
                "item_id": row["item_id"],
                "english_form": row["english_form"],
                "strategy": row["strategy"],
                "reason_group": row["reason_group"],
                "proposed_only": True,
                "formal_RENDER_id": None,
                "source_A_decision": "P-BA-rendering-decisions.tsv as adopted under 0079 remaining A",
                "installable": True,
            }
            if row["item_id"] == "NOM-000952":
                proposed["held_BA_english_form_sha256"] = sha_bytes(row["english_form"].encode("utf-8"))
                proposed["english_form"] = None
                proposed["installable"] = False
                proposed["status"] = "尚待后继: R1 shared Loss root"
            proposed_rows.append(proposed)
        effective = dict(row)
        if row["item_id"] == "NOM-000952":
            effective["held_BA_english_form_sha256"] = sha_bytes(row["english_form"].encode("utf-8"))
            effective["english_form"] = None
            effective["status"] = "尚待后继: R1 shared Loss root; do not install old unified root"
        effective["local_candidate_key"] = local_key
        effective["official_RENDER_id_assigned"] = False
        effective["installable"] = row["item_id"] != "NOM-000952"
        effective["scope"] = "locked BA row, adopted within 0079 A subject to its explicit shared-root masks; existing exact rows are referenced, no future bytes are pre-signed"
        render_rows.append(effective)
    if new_index != 84:
        raise RuntimeError(f"Expected 84 local candidate keys, got {new_index}")

    # Retain the complete inherited use routing exactly; the three B571
    # source-bindings are a separate literal A-directed layer.
    package_dir = OUTPUT / "candidate/packages/0079"
    package_dir.mkdir(parents=True, exist_ok=True)
    use_map_copy = exact_copy(use_map_path, package_dir / "actual-n4-use-map.jsonl", use_map_sha)
    copy_records.append(use_map_copy)
    write_json(package_dir / "actual-use-map-index.json", {
        "status": "byte-identical inherited actual-use map; use anchors only, no new translation or literary decision",
        "source_path": rel_root(use_map_path),
        "source_sha256": use_map_sha,
        "candidate_copy_path": use_map_copy["path"],
        "candidate_copy_sha256": use_map_copy["sha256"],
        "row_count": len(use_map_rows),
        "selected_0079_item_count": len(selected_item_ids),
        "exact_assignment_total": sum(use_counts.values()),
        "one_exact_candidate_item_per_row": True,
        "per_item_exact_assignment_counts": dict(sorted(use_counts.items())),
        "all_counts_match_locked_item_choice_bindings": True,
    })

    r2_route_anchors = {
        "R06-ORD-140": "SU-001908-P0049",
        "R06-ORD-141": "SU-001908-P0050",
        "R06-ORD-142": "SU-001908-P0052",
        "R06-ORD-143": "SU-001908-P0052",
    }
    route_projection: list[dict[str, Any]] = []
    r2_route_masks: list[dict[str, Any]] = []
    for route in route_rows:
        effective_route = copy.deepcopy(route)
        route_id = route.get("overlay_id")
        if route_id in r2_route_anchors:
            if route.get("source_anchor") != r2_route_anchors[route_id]:
                raise RuntimeError(f"R2 selector anchor changed for {route_id}")
            old_unit = effective_route.get("english_unit")
            if not isinstance(old_unit, str) or "primordial spirit" not in old_unit.lower():
                raise RuntimeError(f"R2 old root not found in the A-directed route field {route_id}")
            effective_route["held_english_unit_sha256"] = sha_bytes(old_unit.encode("utf-8"))
            effective_route["english_unit"] = None
            effective_route["english_unit_status"] = "尚待后继: 0079 A R2; exact old root is not installable"
            r2_route_masks.append({
                "item_id": "NOM-001981",
                "route_id": route_id,
                "source_anchor": route["source_anchor"],
                "field": "english_unit",
                "held_value_sha256": effective_route["held_english_unit_sha256"],
                "status": "尚待后继",
                "reason": "0079 A names R06-ORD-140—143 as the precise Yuanshen-root conflict; preserve count, level, plurality and anchor while withholding the old English root pending DQ/DU.",
            })
        route_projection.append(effective_route)
    if len(r2_route_masks) != 4 or len(route_projection) != 1638:
        raise RuntimeError("0079 R2 exact route mask coverage changed")
    write_jsonl(package_dir / "inherited-use-routing.jsonl", route_projection)
    write_jsonl(package_dir / "effective-items.jsonl", effective_records)
    write_jsonl(package_dir / "effective-ap-projections.jsonl", ap_projection_rows)
    write_jsonl(package_dir / "rendering-decisions.jsonl", render_rows)
    write_jsonl(package_dir / "proposed-rendering-rows.jsonl", proposed_rows)
    shared_root_masks.extend([
        {"item_id": "NOM-000952", "field": "producer_choice and forms FORM-000522/FORM-000523 English fields", "status": "尚待后继", "anchors_from_A": ["NOM-000952", "FORM-000522", "FORM-000523"], "reason": "R1: A withholds the First Loss shared root as the final unified name; use only a later independent DQ chain"},
        {"item_id": "NOM-001283/NOM-001982/NOM-003276/NOM-003320", "field": "current English nesting/use explanations", "status": "尚待后继", "anchors_from_A": ["NOM-001283", "NOM-001982", "NOM-003276/FORM-000531", "NOM-003320/FORM-000530"], "reason": "R1: preserve accepted nested meaning, early/later correction, and separate bone/flesh events; do not install old first/third-loss wording"},
        {"item_id": "NOM-001981", "field": "R06-ORD-140—143 current English root in use/explanation fields", "status": "尚待后继", "anchors_from_A": ["SU-001908-P0049", "SU-001908-P0050", "SU-001908-P0052"], "reason": "R2: retain possessive, plural, level, negation, and chronology; no old primordial-spirit string as the final shared root"},
        {"item_id": "NOM-000095/NOM-000374/NOM-000435/NOM-000438", "field": "current description and use fields naming Yuanshen", "status": "尚待后继", "anchors_from_A": ["SU-000098-P0001", "SU-000406-P0011–P0016"], "reason": "R2: keep the local speaker and body-before-consolidation sequence; do not turn it into a universal ontology"},
        {"item_id": "0079 derived-use routing", "field": "the exact local body/immortal-guard processes named by R2", "status": "尚待后继", "anchors_from_A": ["NOM-000095", "NOM-000374", "NOM-000435", "NOM-000438", "R06-ORD-140—143"], "reason": "A-scoped pending root only; all 1,638 inherited route rows remain present and unchanged in the source layer"},
    ])
    shared_root_masks.extend(r2_route_masks)
    write_jsonl(package_dir / "shared-root-pending.jsonl", shared_root_masks)
    current_bindings = [
        {"selector": row["selector"], "replacement": row["replacement"], "adopted_by_A": True,
         "formal_patch_installation": False, "source": "P-BA-literary-delta.json current_route_replacements"}
        for row in delta["current_route_replacements"]
    ]
    write_jsonl(package_dir / "current-source-bindings.jsonl", current_bindings)
    write_tsv_exact(package_dir / "proposed-owner-mappings.tsv", src_dir / "P-BA-owner-promotions.tsv")
    copy_records.append(exact_copy(src_dir / "P-BA-use-confirmation.md", package_dir / "use-confirmation.md"))
    source_rows = mapping["proposed_source_rows"]
    table_path = OUTPUT / "candidate/research/sources.tsv"
    appended = append_source_rows(table_path, source_rows)
    write_json(package_dir / "source-mapping-projection.json", {
        "status": "A-adopted bounded source mapping projected into this candidate only",
        "operations": ops,
        "proposed_source_rows": source_rows,
        "source_rows_appended_to_candidate_sources_tsv": appended,
        "DURRANT-WILLIAMS_current_evidence": "excluded; not read; no positive support registered",
        "new_positive_ENPR_rows": 0,
        "global_source_registry_modified": False,
        "access_date_policy": mapping["access_policy"],
    })
    write_json(package_dir / "adjudicated-layer-order.json", {
        "status": "candidate projection only",
        "order": [
            {"layer": "M3-N2N4-0079-20261011-remaining/adjudication.md", "sha256": a_sha, "effect": "adopt BA's 17 item overrides, 94 rendering decisions, five source mappings, owner proposals, current B571 bindings, and precise nonclaims"},
            {"layer": "M3-N2N4-0079-20261007-three-route-final/adjudication.md", "sha256": "BA944B7B0E1558DF5179521DE84FCBA3D33D0E429E363DEBE37F011C4C3F4EC7", "effect": "inherit its three route decisions only in their exact existing spans"},
            {"layer": "M3-titles-20261011-delegated-final/adjudication.md", "sha256": CORE_EXPECTED_A["M3-titles-20261011-delegated-final"], "effect": "DL title and FORM-000175 interface, within its delegated scope"},
            {"layer": "M3-places-20261011-delegated-final/adjudication.md", "sha256": CORE_EXPECTED_A["M3-places-20261011-delegated-final"], "effect": "DL place/setting interface for 0079 only as specified in both A records"},
            {"layer": "N representation item-choices.jsonl + derived-use-routing.jsonl", "sha256": "71385459C112CF883708F83C6C5E6683AED6961B753DCEB72BE1A851C96A4563", "effect": "inherit unchanged remainder and all 1638 use routes after literal BA deltas"},
        ],
        "historical_ap_projection_gaps": "baseline history only; current rendering-decisions sidecar resolves selected projection for all 94 without reserving formal REND IDs",
        "not_adopted": ["historical alternatives and pending values not selected by current A", "unread Durrant-Williams claims", "any DQ in-flight draft"],
    })

    # The exact five BA source rows belong to this package candidate only.
    _, candidate_source_rows = read_tsv(table_path)
    if len([r for r in candidate_source_rows if r["source_id"].startswith("SRC-M3-0079-")]) != 5:
        raise RuntimeError("0079 five source rows are not uniquely projected into candidate sources.tsv")
    item_sources = {r["item_id"]: r["current_literary_record"].get("n2", {}).get("english_source_ids", []) for r in effective_records}
    if any("N2E-DURRANT-WILLIAMS" in item_sources[i] for i in ("NOM-000355", "NOM-000419")):
        raise RuntimeError("Unread Durrant-Williams source alias remains in a current 0079 item")
    if not all("SRC-M3-0079-LEGGE-ZUO-XUAN3" in item_sources[i] for i in ("NOM-000355", "NOM-000419")):
        raise RuntimeError("Adopted Legge source mapping missing from 000355/000419 current item refs")

    return {
        "items": len(effective_records), "ap_items": len(ap_projection_rows), "inherited_routes": len(route_rows),
        "exact_usage_items": len(selected_item_ids), "exact_usage_map_rows": len(use_map_rows),
        "exact_usage_assignments": sum(use_counts.values()), "r2_exact_route_fields_withheld": len(r2_route_masks),
        "item_field_overrides": len(overrides), "current_source_bindings": len(current_bindings),
        "rendering_decisions": len(render_rows), "new_local_rendering_keys": new_index,
        "preserve_existing_exact_rows": actions["new-proposal-preserve-old"], "revised_existing_proposal": actions["revise-ap-proposal"],
        "proposed_source_rows": appended, "owner_proposals": len(owner_rows),
        "positive_ENPR_rows_added": 0,
    }


def write_tsv_exact(target: Path, source: Path) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)


def project_chinese_successors(inputs: dict[str, dict[str, Any]], copy_records: list[dict[str, Any]]) -> dict[str, Any]:
    out = OUTPUT / "candidate/chinese-successors"
    org_dir = ATTEMPTS / "M3-organizations-additions-20261011-chinese-final"
    org_payload_path = org_dir / "P-CX-payload-proposals.jsonl"
    org_addenda_path = org_dir / "P-CX-use-addenda.tsv"
    org_handoff_path = org_dir / "P-CX-handoff-locks.json"
    art_dir = ATTEMPTS / "M3-artifacts-20261011-chinese-remaining"
    art_payload_path = art_dir / "P-proposed-local-repair.json"
    art_c_path = art_dir / "C-delta-dispositions.json"

    org_a = ATTEMPTS / org_dir.name / "adjudication.md"
    art_a = ATTEMPTS / art_dir.name / "adjudication.md"
    org_a_sha = CORE_EXPECTED_A[org_dir.name]
    art_a_sha = CORE_EXPECTED_A[art_dir.name]
    lock_input(inputs, org_a, "组织37项中文A", org_a_sha)
    lock_input(inputs, art_a, "器物六notes/七挂接A", art_a_sha)
    lock_input(inputs, org_payload_path, "CX 37-row Chinese payload")
    lock_input(inputs, org_handoff_path, "CX原始P锁")
    lock_input(inputs, org_addenda_path, "R040两条实际用法附件")
    lock_input(inputs, art_payload_path, "CJ原始完整中文载荷")
    lock_input(inputs, art_c_path, "CV逐差分独立C处分")

    org_rows = read_jsonl(org_payload_path)
    if len(org_rows) != 37:
        raise RuntimeError(f"Organization Chinese adopted payload expected 37 records; got {len(org_rows)}")
    adopted_org_keys = [f"R{i:03d}" for i in list(range(1, 4)) + list(range(5, 21)) + list(range(22, 36)) + list(range(38, 42))]
    if [row["提案键"] for row in org_rows] != adopted_org_keys:
        raise RuntimeError("Organization payload rows differ from A's 37-key adopted set/order")
    org_a_path = rel_root(org_a)
    org_wrapped = [{
        "candidate_local_key": row["提案键"],
        "chinese_adjudication": "adopted within the bounded Chinese scope by A; no English approval",
        "formal_NOM_id": None,
        "formal_FORM_id": None,
        "formal_owner_id": None,
        "payload_source": {"path": rel_root(org_payload_path), "sha256": sha_file(org_payload_path)},
        "A_source": {"path": org_a_path, "sha256": org_a_sha},
        "payload": row,
    } for row in org_rows]
    write_jsonl(out / "organizations-additions-37.jsonl", org_wrapped)
    copy_records.append(exact_copy(org_addenda_path, out / "organizations-additions-R040-use-addenda.tsv"))
    copy_records.append(exact_copy(org_dir / "P-CX-candidate-dispositions.tsv", out / "organizations-additions-source-dispositions.tsv"))
    write_json(out / "organizations-additions-layer.json", {
        "status": "adopted Chinese layer candidate only; no English or official identifier",
        "adjudication": {"path": org_a_path, "sha256": org_a_sha},
        "adopted_count": 37,
        "adopted_local_keys": adopted_org_keys,
        "bounded_seven": ["R004", "R021", "R036", "R037", "R042", "R043", "R044"],
        "bounded_seven_disposition": "retain the exact local forms and questions with no new independent object; see the 2026-10-11 Chinese A and seven-row A; not a proof of a unique global name or spelling cause",
        "white_tiger_layer": "preserve the two accepted bounded local uses and unresolved identity links exactly as A states; do not flatten into the parent race item",
        "additional_use_addenda": {"path": rel_root(org_addenda_path), "sha256": sha_file(org_addenda_path), "rows": 2},
        "formal_ids_allocated": False,
        "english_candidates_adopted": False,
    })

    art_obj = read_json(art_payload_path)
    adopted_note_ids = {"NOM-000060", "NOM-000068", "NOM-000328", "NOM-000477", "NOM-001929", "NOM-000762"}
    withheld_note_ids = {"NOM-001793", "NOM-002290"}
    notes = art_obj["item_note_changes"]
    by_note_id = {row["item_id"]: row for row in notes}
    if not adopted_note_ids.issubset(by_note_id) or not withheld_note_ids.issubset(by_note_id):
        raise RuntimeError("CJ adopted/withheld note IDs not present in the locked payload")
    if len(art_obj["m3_local_use_attachments"]) != 7:
        raise RuntimeError("CJ attachment count changed")
    notes_out = []
    for item_id in ("NOM-000060", "NOM-000068", "NOM-000328", "NOM-000477", "NOM-001929", "NOM-000762"):
        note = by_note_id[item_id]
        notes_out.append({
            "candidate_local_key": f"CJ-{item_id}-NOTES",
            "item_id": item_id,
            "field": "notes",
            "status": "adopted Chinese minimum-meaning layer; candidate only",
            "formal_item_table_written": False,
            "payload": {key: note[key] for key in ("old_value", "new_value", "basis", "rationale") if key in note},
            "P_payload_source": {"path": rel_root(art_payload_path), "sha256": sha_file(art_payload_path)},
            "A_source": {"path": rel_root(art_a), "sha256": art_a_sha},
        })
    write_jsonl(out / "artifacts-six-adopted-notes.jsonl", notes_out)

    attachment_rows = []
    for index, attachment in enumerate(art_obj["m3_local_use_attachments"], 1):
        # Keep the producer's local label as evidence text. It is not installed
        # into the formal FORM enum or assigned an official form id.
        attachment_rows.append({
            "candidate_local_key": f"CJ-ATTACH-{index:02d}",
            "status": "adopted bounded local-use attachment; candidate only",
            "target_item_id": attachment["target_item_id"],
            "surface": attachment["surface"],
            "anchor": attachment["anchor"],
            "local_scope_text": attachment["scope"],
            "source_proposed_relation_label": attachment.get("proposed_relation_type"),
            "formal_FORM_id": None,
            "formal_enum_write": False,
            "payload_source": {"path": rel_root(art_payload_path), "sha256": sha_file(art_payload_path)},
            "A_source": {"path": rel_root(art_a), "sha256": art_a_sha},
        })
    write_jsonl(out / "artifacts-seven-local-use-attachments.jsonl", attachment_rows)

    supplements = [x for x in art_obj["m2_claim_support_supplements"] if x["claim_id"] in {"ZHOR-005863", "ZHOR-006700"}]
    if {x["claim_id"] for x in supplements} != {"ZHOR-005863", "ZHOR-006700"}:
        raise RuntimeError("Expected only the two CJ claim support supplements explicitly adopted in its A")
    write_jsonl(out / "artifacts-two-local-claim-support-supplements.jsonl", [
        {"status": "local support supplement adopted; original M2 claim/receipt/date retained", "payload": row,
         "P_payload_source": {"path": rel_root(art_payload_path), "sha256": sha_file(art_payload_path)},
         "A_source": {"path": rel_root(art_a), "sha256": art_a_sha}}
        for row in supplements
    ])

    pending_notes = []
    for item_id in ("NOM-001793", "NOM-002290"):
        note = by_note_id[item_id]
        pending_notes.append({
            "item_id": item_id, "field": "notes", "status": "尚待后继",
            "candidate_base_field_not_eligible_for_installation": True,
            "current_old_value_is_not_reaffirmed": True,
            "A_reason_and_scope": "the 2026-10-11 artifacts Chinese A adopts bounded content but withholds this whole new_value pending precise successor wording",
            "withheld_P_new_value_sha256": sha_bytes(note["new_value"].encode("utf-8")),
            "do_not_load_in_flight_DS_or_DU_material": True,
        })
    write_jsonl(out / "pending-artifact-note-fields.jsonl", pending_notes)

    # Explicitly capture other Chinese successor A records as frozen refs. The
    # A documents carry the precise local payload paths and attached evidence.
    chinese_a_names = [name for name, layer, _, _ in ADJUDICATIONS if layer == "chinese"]
    chinese_refs = []
    for name in chinese_a_names:
        record = next(row for row in ADJUDICATIONS if row[0] == name)
        a_path = ATTEMPTS / name / "adjudication.md"
        expected = record[3]
        lock = lock_input(inputs, a_path, "Chinese successor A reference", expected)
        hpath = a_path.parent / "handoff-locks.json"
        hlock = lock_input(inputs, hpath, "Chinese successor A handoff and declared P/C payload chain") if hpath.is_file() else None
        txt = a_path.read_text(encoding="utf-8-sig")
        intro = txt.split("\n## ", 1)[0][:5000]
        chinese_refs.append({
            "adjudication_id": name,
            "status": "Chinese scope only as bounded by this A; no unlisted English inference",
            "adjudication_path": lock["path"], "adjudication_sha256": lock["sha256"],
            "A_handoff_lock": ({"path": hlock["path"], "sha256": hlock["sha256"]} if hlock else None),
            "declared_chain_intro": intro,
            "declared_chain_intro_sha256": sha_bytes(intro.encode("utf-8")),
        })
    write_jsonl(out / "other-accepted-chinese-successor-A-refs.jsonl", chinese_refs)
    write_json(out / "chinese-successor-layer.json", {
        "status": "separate, bounded candidate layer; no M1/M2 subject acceptance or installation",
        "current_formal_base": {"critical_text_sha256": "B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0", "m2_snapshot_sha256": "D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA", "chinese_projection_sha256": "F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C"},
        "organization_addition_count": 37,
        "artifact_minimum_notes_adopted": 6,
        "artifact_use_attachments_adopted": 7,
        "artifact_notes_withheld": 2,
        "other_chinese_A_refs": len(chinese_refs),
        "source_patch_successor": "see ../source-version-successor/; candidate D9A4 is pending DR and root chain and is not installed",
        "old_2026_08_28_access_dates_and_receipts": "remain in original locked records; new local successor records are separate",
        "no_formal_ids_assigned": True,
    })
    return {"organization_payloads": 37, "organization_use_addenda": 2, "artifact_adopted_notes": 6, "artifact_use_attachments": 7, "artifact_withheld_notes": 2, "other_chinese_A_refs": len(chinese_refs)}


def copy_do_source_successor(inputs: dict[str, dict[str, Any]], copy_records: list[dict[str, Any]]) -> dict[str, Any]:
    do_handoff_path = DO_JOB1 / "handoff-locks.json"
    do_verify_path = DO_JOB1 / "verification.md"
    lock_input(inputs, do_handoff_path, "DO independent delivery handoff", DO_HANDOFF_SHA)
    lock_input(inputs, do_verify_path, "DO independent verification report", DO_VERIFICATION_SHA)
    dm_handoff = DM_V2 / "handoff-locks.json"
    lock_input(inputs, dm_handoff, "DM candidate-delivery-v2 handoff", DM_HANDOFF_SHA)

    do_cand_handoff = DO_JOB2_CANDIDATE / "handoff-locks.json"
    lock_input(inputs, do_cand_handoff, "DO source candidate handoff")
    do_candidate_lock = read_json(do_cand_handoff)
    expected_files = manifest_expected_files(do_cand_handoff)
    source_names = [
        "source-version-impact.json",
        "candidate-patch-additions.json",
        "candidate-patches.json",
        "source-patch-lineage.json",
        "non-source-dispositions.json",
        "baseline-patches.json",
        "candidate-project.json",
    ]
    target_dir = OUTPUT / "candidate/source-version-successor"
    copied = []
    for name in source_names:
        src = DO_JOB2_CANDIDATE / name
        if not src.exists():
            continue
        expected = expected_files.get(name)
        if expected is None:
            # Some DO manifest versions key root files with a relative path.
            expected = expected_files.get(f"{name}")
        copied.append(exact_copy(src, target_dir / name, expected))
    if not (target_dir / "source-version-impact.json").exists() or not (target_dir / "candidate-patch-additions.json").exists():
        raise RuntimeError("DO source successor does not expose the required frozen impact and additions payload")
    impact = read_json(target_dir / "source-version-impact.json")
    add = read_json(target_dir / "candidate-patch-additions.json")
    patch_rows = add.get("patches", add.get("additions", []))
    if len(patch_rows) != 30 or do_candidate_lock.get("source_patch_count") != 30:
        raise RuntimeError("Unexpected DO source patch additions count")
    write_json(target_dir / "successor-status.json", {
        "status": "source-version candidate; pending independent DR verification and root-controlled M1/M2 chain",
        "expected_candidate_critical_prefix": "D9A4",
        "candidate_critical_sha256": do_candidate_lock.get("candidate_critical_sha256"),
        "candidate_patch_ledger_sha256": do_candidate_lock.get("candidate_patch_ledger_sha256"),
        "current_candidate_base_remains": "B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0",
        "installed": False,
        "M1_or_M2_subject_acceptance_claimed": False,
        "source_version_impact_ref": "source-version-impact.json",
        "patch_additions_ref": "candidate-patch-additions.json",
        "impact_sha256": sha_file(target_dir / "source-version-impact.json"),
        "patch_additions_sha256": sha_file(target_dir / "candidate-patch-additions.json"),
        "relevant_notice": "DO/job-02 candidate D9A4 remains under DR verification; this delivery does not read or consume any DR output and does not install the candidate.",
    })
    # Capture the frozen generated text hash as provenance only; do not copy or install it.
    generated = DO_JOB2_CANDIDATE / "candidate-build/zh-critical.txt"
    if generated.exists():
        lock_input(inputs, generated, "DO candidate generated critical text, pending DR", do_candidate_lock.get("candidate_critical_sha256"))
    return {"copied_DO_source_artifacts": len(copied), "patch_addition_rows": len(patch_rows), "source_base_installed": False, "candidate_critical_sha256": do_candidate_lock.get("candidate_critical_sha256")}


def write_pending_layers() -> int:
    rows = [
        {"scope": "DN / English design for 37 Chinese-adopted organization candidates", "local_keys": ["R001–R003", "R005–R020", "R022–R035", "R038–R041"], "handoff": "DT/job-01 C", "status": "尚待后继", "candidate_action": "no English, FORM, official NOM, or owner assignment; retain the 37 adopted Chinese payloads, R040 two bounded uses, White Tiger layering, and seven bounded interfaces"},
        {"scope": "DP / title-side 14-item interface fields", "item_ids": ["NOM-000332", "NOM-001716", "NOM-001718", "NOM-001719", "NOM-002583", "NOM-003305", "NOM-002471", "NOM-003165", "NOM-003069", "NOM-003178", "NOM-000705", "NOM-002369", "NOM-002383", "NOM-000649"], "forms": ["FORM-000006", "six in-flight exact-sentence FORM fields under DP (IDs not read here)"], "handoff": "DT", "status": "尚待后继", "candidate_action": "keep the current A's bounded interfaces; do not install an old full institutional sentence as a final name or consume the in-flight P/C"},
        {"scope": "DP / techniques Chinese notes and shared root", "fields": ["NOM-001224.notes", "NOM-001388.notes", "techniques shared-root interface"], "handoff": "DT", "status": "尚待后继", "candidate_action": "do not pre-sign or read the new Chinese notes/shared-root wording; retain already adopted technique choices outside these fields"},
        {"scope": "DQ / 0079 Loss root", "fields": ["NOM-000952.producer_choice", "NOM-000952.current_forms[FORM-000522/FORM-000523]", "NOM-001283.use_policy", "NOM-001982.use_policy", "NOM-003276.use_policy/current_forms[FORM-000531]", "NOM-003320.use_policy/current_forms[FORM-000530]"], "handoff": "DU", "status": "尚待后继", "candidate_action": "these current conflicting values are redacted from the effective candidate; semantic decisions and local boundaries remain linked to 0079 A"},
        {"scope": "DQ / 0079 Yuanshen root", "fields": ["R06-ORD-140—143 english_unit at SU-001908-P0049/P0050/P0052", "NOM-000095.n3_local_function/use_policy", "NOM-000374.n3_local_function/use_policy", "NOM-000435.n3_local_function/use_policy", "NOM-000438.n3_local_function/use_policy", "corresponding exact d2 body/guard uses identified by A"], "handoff": "DU", "status": "尚待后继", "candidate_action": "old primordial-spirit wording is redacted from the exact four R06 english_unit fields and scoped current item fields; the complete Chinese-only 9,666-row use map is retained without global string replacement"},
        {"scope": "DS / artifact remaining Chinese wording", "fields": ["NOM-001793.notes", "NOM-002290.notes"], "handoff": "DS", "status": "尚待后继", "candidate_action": "the A-approved six-note layer excludes these two full new_value strings; the old conflict field is not marked installable; no DS/DU bytes consumed"},
        {"scope": "DU / three cross-package Yuanshen interfaces", "fields": ["three interface fields from the designated DU output; no in-flight IDs or text loaded"], "handoff": "DU", "status": "尚待后继", "candidate_action": "keep those three interfaces pending and consume only after the actual P/C/A chain is locked"},
        {"scope": "current source version D9A4 from DO/job-02", "handoff": "DR independent verification, then root-controlled chain", "status": "尚待后继", "candidate_action": "candidate is referenced in source-version-successor only; current source stays B571 / 7A44 / D82B / F0CA"},
    ]
    write_jsonl(OUTPUT / "candidate/pending-successors.jsonl", rows)
    return len(rows)


def check_candidate(base_handoff: dict[str, Any], projection: dict[str, Any], chinese: dict[str, Any], source: dict[str, Any]) -> dict[str, Any]:
    candidate = OUTPUT / "candidate"
    item_ids = [row["item_id"] for row in read_jsonl(candidate / "packages/0079/effective-items.jsonl")]
    ap_ids = [row["item_id"] for row in read_jsonl(candidate / "packages/0079/effective-ap-projections.jsonl")]
    render = read_jsonl(candidate / "packages/0079/rendering-decisions.jsonl")
    local_render = read_jsonl(candidate / "packages/0079/proposed-rendering-rows.jsonl")
    shared_root_masks = read_jsonl(candidate / "packages/0079/shared-root-pending.jsonl")
    routes = read_jsonl(candidate / "packages/0079/inherited-use-routing.jsonl")
    use_map = read_jsonl(candidate / "packages/0079/actual-n4-use-map.jsonl")
    use_map_index = read_json(candidate / "packages/0079/actual-use-map-index.json")
    org = read_jsonl(candidate / "chinese-successors/organizations-additions-37.jsonl")
    notes = read_jsonl(candidate / "chinese-successors/artifacts-six-adopted-notes.jsonl")
    attaches = read_jsonl(candidate / "chinese-successors/artifacts-seven-local-use-attachments.jsonl")
    pending_artifacts = read_jsonl(candidate / "chinese-successors/pending-artifact-note-fields.jsonl")
    pending = read_jsonl(candidate / "pending-successors.jsonl")
    retired_objects = read_jsonl(OUTPUT / "retired-application.jsonl")
    table_count = len(base_handoff.get("candidate_tables", {}))
    original = read_json(DM_V2 / "handoff-locks.json")
    checks = {
        "base_DM_candidate_table_count_12": table_count == 12,
        "DM_independent_verification_1309_field_operations": original.get("candidate_row_change_count") == 1309,
        "DM_independent_verification_171_owner_records": original.get("owner_rows", {}).get("adjudicated") == 171,
        "DM_base_owner_split_161_plus_10": original.get("owner_rows", {}).get("new_0080") == 161 and original.get("owner_rows", {}).get("0078_asserted_existing") == 10,
        "DM_retired_objects_20_scope": len({(r["table"], r["id"]) for r in retired_objects if r["table"] in {"terms", "english-precedents"}}) == 20
            and sum(1 for t, _ in {(r["table"], r["id"]) for r in retired_objects} if t == "terms") == 14
            and sum(1 for t, _ in {(r["table"], r["id"]) for r in retired_objects} if t == "english-precedents") == 6,
        "DM_retired_entity_history_records_5": len({r["id"] for r in retired_objects if r["table"] == "entities"}) == 5,
        "DM_retired_field_changes_30": original.get("retired_field_change_count") == 30,
        "0079_94_unique_item_choices": len(item_ids) == 94 and len(set(item_ids)) == 94,
        "0079_n_and_ap_item_sets_match": len(ap_ids) == 94 and set(ap_ids) == set(item_ids),
        "0079_1638_inherited_use_routes": len(routes) == 1638,
        "0079_exact_actual_use_map_9666_rows": len(use_map) == 9666 and use_map_index.get("row_count") == 9666,
        "0079_all_94_exact_use_counts_match": use_map_index.get("selected_0079_item_count") == 94 and use_map_index.get("all_counts_match_locked_item_choice_bindings") is True and use_map_index.get("exact_assignment_total", projection.get("exact_usage_assignments")) == 9666,
        "0079_17_item_overrides": projection["item_field_overrides"] == 17,
        "0079_current_source_bindings_3": projection["current_source_bindings"] == 3,
        "0079_94_rendering_decisions": len(render) == 94,
        "0079_84_job_local_render_keys": len(local_render) == 84 and len({x["local_candidate_key"] for x in local_render}) == 84,
        "0079_no_official_new_RENDER_ids": all(x.get("formal_RENDER_id") is None for x in local_render),
        "0079_shared_root_fields_explicitly_pending": len(shared_root_masks) >= 20,
        "0079_R2_exact_four_route_units_withheld": all(next((r for r in routes if r.get("overlay_id") == rid), {}).get("english_unit") is None for rid in ("R06-ORD-140", "R06-ORD-141", "R06-ORD-142", "R06-ORD-143")) and sum(1 for r in routes if r.get("english_unit_status", "").startswith("尚待后继")) == 4,
        "0079_first_loss_rendering_withheld": next(x for x in render if x["item_id"] == "NOM-000952").get("english_form") is None and next(x for x in render if x["item_id"] == "NOM-000952").get("installable") is False,
        "0079_five_source_rows": projection["proposed_source_rows"] == 5,
        "0079_no_positive_ENPR": projection["positive_ENPR_rows_added"] == 0,
        "Chinese_organizations_37": len(org) == 37 and chinese["organization_payloads"] == 37,
        "Chinese_artifact_notes_6": len(notes) == 6,
        "Chinese_artifact_attachments_7": len(attaches) == 7,
        "Chinese_artifact_pending_notes_2": len(pending_artifacts) == 2,
        "pending_successor_rows_8": len(pending) == 8,
        "source_successor_not_installed": source["source_base_installed"] is False,
        "candidate_output_status_not_accepted": True,
    }
    failed = [name for name, value in checks.items() if not value]
    if failed:
        raise RuntimeError(f"Finite candidate checks failed: {failed}")
    return {"checks": checks, "passed": len(checks), "failed": 0, "limits": [
        "This is preparation-side mechanical verification only; no new literary judgment, source-version acceptance, independent verifier receipt, or M3 acceptance.",
        "Locked A/P/C documents remain the authority for accepted literary scope and actual-use limits.",
    ]}


def build_delivery() -> None:
    if OUTPUT.exists() or V_BASE.exists():
        raise RuntimeError("Refusing to overwrite an existing job-local candidate or V projection")
    if not JOB.is_dir():
        raise RuntimeError(f"Current job directory not found: {JOB}")
    inputs: dict[str, dict[str, Any]] = {}
    copy_records: list[dict[str, Any]] = []
    identity = task_identity()
    if identity["identity_source"] == "stdout.jsonl thread.started" and not identity["task_id"]:
        raise RuntimeError("The current thread.started record has no task ID")

    source_prepare = DM_V2 / "reproduction/prepare_candidate.py"
    source_assembler = DM_JOB / "assemble_v_projection.py"
    lock_input(inputs, JOB / "reproduce_candidate.py", "this exact job-local candidate reproduction script")
    lock_input(inputs, source_prepare, "locked DM prepare script", DM_PREPARE_SHA)
    lock_input(inputs, source_assembler, "locked V projection assembler", DM_ASSEMBLER_SHA)
    lock_input(inputs, DM_V2 / "handoff-locks.json", "DM v2 delivery lock", DM_HANDOFF_SHA)
    lock_input(inputs, DO_JOB1 / "handoff-locks.json", "DO independent delivery handoff", DO_HANDOFF_SHA)
    lock_input(inputs, DO_JOB1 / "verification.md", "DO independent verification report", DO_VERIFICATION_SHA)

    PREPARE_LOCAL.parent.mkdir(parents=True, exist_ok=True)
    ASSEMBLE_LOCAL.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source_assembler, ASSEMBLE_LOCAL)
    source_text = source_prepare.read_text(encoding="utf-8-sig")
    old_job_line = r'JOB = Path(r".\build\cli-construction\m3-adjudicated-delivery-20261011-dm\job-01")'
    new_job_line = f'JOB = Path(r"{JOB}")'
    if source_text.count(old_job_line) != 1:
        raise RuntimeError("DM prepare script's hardcoded JOB line changed; no implicit retargeting allowed")
    adapted_text = source_text.replace(old_job_line, new_job_line)
    old_vbase_line = '    vbase = JOB / "v-base"'
    new_vbase_line = '    vbase = V_BASE_OVERRIDE if V_BASE_OVERRIDE is not None else JOB / "v-base"'
    if adapted_text.count(old_vbase_line) != 1:
        raise RuntimeError("DM prepare script's second v-base dependency changed; explicit adapter cannot be applied")
    adapted_text = adapted_text.replace(old_vbase_line, new_vbase_line)
    PREPARE_LOCAL.write_text(adapted_text, encoding="utf-8", newline="\n")
    if sha_file(ASSEMBLE_LOCAL) != DM_ASSEMBLER_SHA:
        raise RuntimeError("Local V assembler copy is not byte-identical to DM source")
    if new_job_line not in PREPARE_LOCAL.read_text(encoding="utf-8"):
        raise RuntimeError("Local prepare adapter did not bind JOB to this exact task directory")
    lock_input(inputs, PREPARE_LOCAL, "local adapter: exact JOB and explicit v-base-root argument")
    lock_input(inputs, ASSEMBLE_LOCAL, "byte-identical local V projection assembler", DM_ASSEMBLER_SHA)

    run = subprocess.run([sys.executable, "-B", str(ASSEMBLE_LOCAL), "--output-root", str(V_BASE)], cwd=JOB, check=False, capture_output=True, text=True)
    (JOB / f"reproduction-v-{RUN_LABEL}.stdout.txt").write_text(run.stdout, encoding="utf-8", newline="\n")
    (JOB / f"reproduction-v-{RUN_LABEL}.stderr.txt").write_text(run.stderr, encoding="utf-8", newline="\n")
    if run.returncode:
        raise RuntimeError(f"V projection reproduction failed with exit {run.returncode}; see job-local stderr")
    v_diff = V_BASE / "packages/0080/row-diff.jsonl"
    if sha_file(v_diff) != "B9A6AFC6F97BCD97FD433FB4A1863385B80400AA2B99A2C4AF7104F8704EDCB6":
        raise RuntimeError("Reproduced V 0080 row diff differs from the locked accepted payload")

    run = subprocess.run([sys.executable, "-B", str(PREPARE_LOCAL), "--v-base-root", str(V_BASE), "--output-root", str(OUTPUT)], cwd=JOB, check=False, capture_output=True, text=True)
    (JOB / f"reproduction-candidate-{RUN_LABEL}.stdout.txt").write_text(run.stdout, encoding="utf-8", newline="\n")
    (JOB / f"reproduction-candidate-{RUN_LABEL}.stderr.txt").write_text(run.stderr, encoding="utf-8", newline="\n")
    if run.returncode:
        raise RuntimeError(f"DM candidate reproduction failed with exit {run.returncode}; see job-local stderr")

    base_handoff_path = OUTPUT / "handoff-locks.json"
    base_handoff = read_json(base_handoff_path)
    shutil.copyfile(base_handoff_path, OUTPUT / "delivery-base-handoff-locks.json")
    base_delivery_path = OUTPUT / "delivery.md"
    shutil.copyfile(base_delivery_path, OUTPUT / "delivery-base.md")
    base_output_locks = base_handoff.get("output_locks", [])
    if len(base_output_locks) != 100 or base_handoff.get("candidate_row_change_count") != 1309:
        raise RuntimeError("DM reproduced base differs from DO-verified delivery scope")

    adjudication_rows = register_adjudications(inputs)
    write_jsonl(OUTPUT / "candidate/literary-layer-index.jsonl", adjudication_rows)
    projection = project_0079(inputs, copy_records)
    chinese = project_chinese_successors(inputs, copy_records)
    source = copy_do_source_successor(inputs, copy_records)
    pending_count = write_pending_layers()

    # Keep DM's original closed overlays in place and point to the supplementary
    # package/layer references without flattening them into formal table rows.
    write_json(OUTPUT / "candidate/layer-precedence.json", {
        "status": "single job-local candidate; root retains sole formal merge authority",
        "base_candidate": "the exact reproducible 0078/0080/owner/retired/table output in this directory",
        "current_source": "B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0; patches 7A44; M2 D82B; Chinese projection F0CA",
        "effective_layers": [
            "locked full-package A records and actual-use limits: candidate/literary-layer-index.jsonl",
            "each exact local English/use A is applied only within its scope; DM's approved-local overlays remain their locked sidecars",
            "0079 current choice and source projection: candidate/packages/0079/; BA A overrides exact n/ap current fields while historical comparison fields remain provenance only",
            "0079 shared Loss/Yuanshen masks: candidate/packages/0079/shared-root-pending.jsonl; specified English fields remain 尚待后继 until DQ/DU, with no old conflict root promoted to installable output",
            "Chinese/M2 successor evidence: candidate/chinese-successors/; it is separate from current formal M2 snapshot and has no official identifier allocation",
            "source-version successor: candidate/source-version-successor/; pending DR and root chain, not installed",
            "candidate/pending-successors.jsonl masks the exact still-open field scopes; do not install a stale conflict value from base table rows",
        ],
        "no_cross_package_phrase_propagation": "cross-package new roots remain field-scoped; in-flight DP/DQ/DS/DU are not consumed",
    })

    # Lock every present project input that controls this prepared candidate.
    for path, role, expected in [
        (ROOT / "build/zh-critical.txt", "current generated source B571", "B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0"),
        (ROOT / "data/editorial/patches.json", "current installed patch set 7A44", None),
        (ROOT / "data/editorial/m2-chinese-nomenclature-snapshot.json", "current M2 snapshot D82B", "D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA"),
    ]:
        lock_input(inputs, path, role, expected)

    # Capture all copied DO files and the newly reproduced V handoff as inputs.
    for record in copy_records:
        src = ROOT / record["source"]
        lock_input(inputs, src, "copied exact locked payload")
    lock_input(inputs, V_BASE / "handoff-locks.json", "reproduced V projection output lock")
    lock_input(inputs, OUTPUT / "delivery-base-handoff-locks.json", "reproduced DM base candidate lock")

    input_manifest = {
        "schema_version": 1,
        "status": "preparation input lock; not a formal receipt or acceptance",
        "preparation_task": identity,
        "DM_v2_handoff_sha256": DM_HANDOFF_SHA,
        "DO_handoff_sha256": DO_HANDOFF_SHA,
        "DO_verification_sha256": DO_VERIFICATION_SHA,
        "inputs": sorted(inputs.values(), key=lambda row: row["path"]),
        "DM_precheck_summary": {"locked_source_inputs": 200, "locked_candidate_outputs": 100, "field_operations": 1309, "tables": 12},
        "0079_projection_summary": projection,
        "Chinese_successor_summary": chinese,
        "pending_successor_count": pending_count,
    }
    write_json(OUTPUT / "input-locks.json", input_manifest)

    # The Chinese additions payload uses a candidate-local wrapper, not a new
    # official table schema. Source/official/receipt files remain read-only.
    v_handoff = read_json(V_BASE / "handoff-locks.json")
    verification = check_candidate(base_handoff, projection, chinese, source)
    verification.update({
        "task_id": identity,
        "DM_base_handoff_sha256": sha_file(OUTPUT / "delivery-base-handoff-locks.json"),
        "DO_verification_sha256": DO_VERIFICATION_SHA,
        "V_0080_diff_sha256": sha_file(v_diff),
        "V_output_count": len(v_handoff.get("outputs", [])),
        "candidate_scope": "preparation-side finite mechanical checks only",
        "not_independent_verification": True,
    })
    write_json(OUTPUT / "mechanical-checks.json", verification)

    # Keep the original exact scope and handoff boundaries together in one note.
    delivery = f"""# M3 combined candidate delivery (job-local)

Status: frozen preparation candidate only. This artifact is not a literary P/C/A, formal receipt, official-table merge, source-version acceptance, M3 acceptance, M4, TP5, pilot translation, or translation output.

Preparation task: `{identity['task_id']}` from this job's `stdout.jsonl` `thread.started` record.

## Contents

- `candidate/nomenclature/`, `candidate/termbase/`, `candidate/research/`: reproduced from the locked DM v2 preparation script and accepted 0078/0080/owner/retired deliveries. The base component preserves 200 locked source inputs, 100 output locks, 1,309 field operations across 12 tables, 161 new 0080 owners plus 10 0078 identity assertions, and all 20 retired objects (30 field changes). DO/job-01's independent check and the original DM handoff are linked in `input-locks.json`.
- `candidate/literary-layer-index.jsonl`: direct A-document references and hashes for each package and effective local successor. Each entry includes the exact A introductory chain citation; the linked A document carries the full P/C/A record, adopted span, limits, and nonclaims. This index does not reinterpret or expand any package decision.
- `candidate/packages/0079/`: exact 94-item BA-to-n/ap projection, the byte-identical 9,666-row actual-use map (every locked per-item assignment count verified), all 1,638 inherited route rows, three current B571 bindings, 94 adjudicated rendering decisions, 84 job-local rendering keys, nine preserved exact rendering rows, one revised existing proposal, five A-mapped source rows appended only to this candidate's `sources.tsv`, and 28 proposed owner mappings. The four A-named R06 Yuanshen English units are precisely masked as pending while their source anchors and scope remain. No official REND or TERM id is reserved. The unread Durrant-Williams reference is excluded from current evidence; no positive ENPR is created.
- `candidate/chinese-successors/`: separate Chinese layer, including 37 adopted organization payloads with seven bounded dispositions, six adopted artifact minimum notes, seven bounded use attachments, linked evidence/support, and exact masks for the two artifact note fields still awaiting successor wording. Source/date/receipt history remains on its original locked record.
- `candidate/source-version-successor/`: exact DO/job-02 D9A4 source-candidate impacts and patches, marked pending DR and root-controlled M1/M2 successor chain. Current candidate tables remain on B571 / installed patch set 7A44 / D82B / F0CA. The candidate critical text is not installed or revalidated here.
- `candidate/pending-successors.jsonl`: field-scoped DN/DP/DQ/DS/DU work, plus the D9A4 source-version dependency. No in-flight P/C files were consumed.
- `candidate/use-overlays/`: preserves the exact DM v2 local overlays, including approved counterwalker, cultural, other, techniques, East Sea, and three-route package sidecars. No overlay is widened to a whole row or neighboring use without its A scope.

## Precedence and limits

Use the exact locked A chain for each layer. Apply a local successor only to the fields, uses, conditions, speakers, referents, boundaries, and anchors it names. Do not replay historical alternatives or old `pending` values as current selections. For a field listed in `candidate/pending-successors.jsonl`, the base table value is a snapshot/provenance value and is not an installable resolution of that conflict.

The candidate's current source binding is B571 (`B57118A8…`), patches `7A44`, M2 `D82B…`, Chinese projection `F0CA…`. The D9A4 source successor and 0080 F01—F05 D758-era judgements remain separate pending version bindings; neither is silently installed or pre-signed.

## Finite preparation checks

`mechanical-checks.json` records finite identity, lock, row-count, uniqueness, source-map, 0079 scope, 37/6/7 Chinese-layer counts, and non-installation checks. It is preparation-side verification under this task ID. The candidate remains for the separately assigned mechanical verifier and root's sole controlled formal merge.

In a clean copy of this job, reproduce with `python -B .\\reproduce_candidate.py`. Here the default label is already occupied; use a new local label such as `python -B .\\reproduce_candidate.py --label rerun01`. The program refuses to overwrite an existing candidate or V projection. It writes only to this job's `{V_BASE.relative_to(JOB).as_posix()}/`, `{OUTPUT.relative_to(JOB).as_posix()}/`, `candidate-reproduction-v2/`, and label-specific local logs. It reuses the two locked DM/V scripts; the adapters bind the DM `JOB` constant to this exact job directory, pass the V root explicitly, and keep the V projection beneath its adapter directory. No `m3-assemble`, formal receipt write, source patch install, or official-table merge is run.
"""
    (OUTPUT / "delivery.md").write_text(delivery, encoding="utf-8", newline="\n")

    # Output locks cover every candidate artifact other than the lock itself.
    output_files = sorted(path for path in OUTPUT.rglob("*") if path.is_file() and path.name != "handoff-locks.json")
    output_locks = [{"path": path.relative_to(OUTPUT).as_posix(), "sha256": sha_file(path), "bytes": path.stat().st_size} for path in output_files]
    handoff = {
        "schema_version": 1,
        "artifact": "M3 consolidated adjudicated candidate delivery",
        "status": "frozen job-local candidate; not accepted, not installed; no formal receipt",
        "role": "delivery preparation and finite mechanical checks only; not literary P/C/A",
        "preparation_task": identity,
        "frozen_at_utc": datetime.now(timezone.utc).isoformat(),
        "input_lock_path": "input-locks.json",
        "input_count": len(inputs),
        "base_DM_handoff_sha256": sha_file(OUTPUT / "delivery-base-handoff-locks.json"),
        "base_DO_handoff_sha256": DO_HANDOFF_SHA,
        "base_DO_verification_sha256": DO_VERIFICATION_SHA,
        "base_DM_table_count": 12,
        "base_DM_operations": 1309,
        "base_DM_output_count": len(base_output_locks),
        "base_DM_source_inputs": 200,
        "0079_projection": projection,
        "Chinese_successors": chinese,
        "source_candidate": source,
        "output_count": len(output_locks),
        "outputs": output_locks,
        "nonclaims": [
            "No literary P/C/A performed by this delivery task.",
            "No M3 acceptance or receipt; no M3 full assembly or full 3318-object and actual-use QA.",
            "No source-patch installation or M1/M2 successor acceptance.",
            "No M4/TP5, pilot translation, full translation, publication, upload, push, or remote write.",
        ],
        "self_hash_policy": "handoff-locks.json intentionally does not hash itself",
    }
    write_json(OUTPUT / "handoff-locks.json", handoff)
    print(json.dumps({"output": str(OUTPUT), "output_count": len(output_locks), "input_count": len(inputs), "0079": projection, "chinese": chinese, "source": source, "checks_passed": verification["passed"]}, ensure_ascii=False, indent=2))


def main() -> None:
    global OUTPUT, V_BASE, RUN_LABEL
    parser = argparse.ArgumentParser(description="Reproduce the job-local consolidated M3 candidate without overwriting prior outputs.")
    parser.add_argument("--label", default="v7", help="unique safe suffix for candidate and V projection directories")
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,23}", args.label):
        raise SystemExit("--label must be 1–24 ASCII letters, digits, underscores, or hyphens, beginning with a letter or digit")
    RUN_LABEL = args.label
    OUTPUT = JOB / f"candidate-delivery-{RUN_LABEL}"
    V_BASE = JOB / "candidate-reproduction-v2" / f"v-base-{RUN_LABEL}"
    build_delivery()


if __name__ == "__main__":
    main()
