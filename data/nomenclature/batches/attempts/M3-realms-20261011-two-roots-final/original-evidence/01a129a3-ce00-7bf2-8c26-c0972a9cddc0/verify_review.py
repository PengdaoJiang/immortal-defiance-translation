"""Read-only bounded checks and exact serialization of C-authored dispositions.
Default verifies local emitted artifacts; --emit prints them as JSON.
No file writes, installation, new naming decisions, or automatic literary acceptance.
"""
import copy
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[3]
P_REL = "build/cli-construction/m3-realms-two-shared-roots-20261011-dq/job-01"
P = ROOT / P_REL
N = "build/cli-construction/m3-reviewed-representation-20261007-n/job-02/"
BA = "build/cli-construction/m3-0079-literary-fields-producer-20261007-ba/job-01/"
AP = "build/cli-construction/m3-0079-existing-fields-projection-20261007-ap/job-01/packages/0079/producer-candidate.json"
BF = "build/cli-construction/m3-ready-independent-counters-20261007-bf/job-03/"
CUL = "data/nomenclature/batches/attempts/M3-cultural-20261011-complete/"
LOC = "data/nomenclature/batches/attempts/M3-cultural-20261011-local-final/"
A79 = "data/nomenclature/batches/attempts/M3-N2N4-0079-20261011-remaining/adjudication.md"
USE = "build/cli-construction/m3-first-production-20261006-a/job-05/n4-usage-map.jsonl"
C_ID = "01a129a3-ce00-7bf2-8c26-c0972a9cddc0"
P_ID = "01a12993-b706-7d20-8f3f-8878d4392c80"

def sha(data):
    return hashlib.sha256(data).hexdigest().upper()

def readj(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))

def readrows(path):
    return [json.loads(s) for s in path.read_text(encoding="utf-8-sig").splitlines()]

def jdump(obj):
    return json.dumps(obj, ensure_ascii=False, indent=2) + "\n"

def ptr(obj, field):
    for key in field.split("/")[1:]:
        obj = obj[int(key)] if isinstance(obj, list) else obj[key]
    return obj

def put(obj, field, val):
    keys = field.split("/")[1:]
    parent = obj
    for key in keys[:-1]:
        parent = parent[int(key)] if isinstance(parent, list) else parent[key]
    parent[int(keys[-1]) if isinstance(parent, list) else keys[-1]] = val

def main():
    assert ROOT.as_posix() == "."
    decisions = readj(JOB / "decisions.json")
    event_bytes = (JOB / "stdout.jsonl").open("rb").readline()
    producer_event_bytes = (P / "stdout.jsonl").open("rb").readline()
    event, pevent = json.loads(event_bytes), json.loads(producer_event_bytes)
    assert event["type"] == pevent["type"] == "thread.started"
    assert event["thread_id"] == C_ID == decisions["counter_reviewer_task_id"]
    assert pevent["thread_id"] == P_ID == decisions["producer_task_id"]
    assert C_ID != P_ID
    assert re.fullmatch(r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}", C_ID)
    assert sha((P / "handoff-locks.json").read_bytes()) == decisions["input_handoff_sha256"]
    assert sha((P / "producer.md").read_bytes()) == decisions["input_producer_sha256"]
    assert sha((P / "precise-operations.json").read_bytes()) == decisions["input_operations_sha256"]

    p_handoff = readj(P / "handoff-locks.json")
    p_inputs = readj(P / "input-locks.json")
    scope_overrides = {
        "AGENTS.md": "全文读取。现行执行入口仅按宿主摘入，无历史页复读。",
        "data/governance/schema.md": "全文读取，未写正式收据。",
        A79: "全文读取并继承其已裁未变范围；只审R1/R2本次后继。",
        CUL+"adjudication.md": "全文读取；母根及原责任继承，不复裁206。",
        LOC+"adjudication.md": "全文读取；本案继承Q1定位及Second，非新裁融道。",
        LOC+"C-review.md": "全文读取；只将Q1及相关计数意见作本案依赖。",
        LOC+"payload/Q1-BL-producer293.new.txt": "全文读取确切有效行。",
        BA+"effective-representation.json": "全文读取，组合优先级依remaining A。",
        BA+"producer.md": "全文读取；本案直接旧P依赖，其他文学采用继承原A。",
        BA+"literary-delta.json": "全文读取；有效覆盖在前，不重放已覆盖字段。",
        BA+"use-confirmation.md": "全文读取，含14形式长形；原全量阅读责任不改。",
        BA+"rendering-decisions.tsv": "952指定行及镜像字段核验；其他行仅锁。",
        BF+"counter-review.md": "全文读取；本案条目、形式及R06/d2限度作直接C依赖；不重裁整包。",
        N+"item-choices.jsonl": "十项完整条目：095/096/374/435/438/952/1283/1982/3276/3320；非94全项新审。",
        N+"derived-use-routing.jsonl": "四个R06及八个d2完整记录、八个manifest理由；其余仅继承及核锁。",
        N+"representation.md": "522/523镜像行核读；其余仅继承及核锁。",
        AP: "1982完整locked_literary_record及全部指定镜像字段核读；其他字段不声称全读。",
        USE: "69分配逐条定位/跨度核验；其中6669/6670全文读含form关系。其余未将元数据扫描算新文学阅读。",
        "build/cli-construction/m3-0079-literary-resume-20261007-d/job-01/decisions.md": "前60行读取，采用相关R02及R06-140—143旧决定作直接依赖；不重裁其余。",
        CUL+"P-BZ-producer.md": "第33—48行魂神七项完整组读取，original spirit根及边界继承。",
        CUL+"P-CU-producer.md": "元神/三损确切行及相邻显示行；409旧错锚由Q1有效行覆盖。",
        CUL+"C-DD-use-review.md": "U4/U12完整相关组读取；其他段只继承。",
        "build/manifests/paragraphs.jsonl": "本轮189段完整阅读P源证后，与当前zh_critical逐字/段hash核对。非全文件文学阅读。",
        "build/manifests/source-units.jsonl": "两标题完整阅读后逐字核对；非全书目录阅读。",
        "build/zh-critical.txt": "整本hash验证；本案源文通过生成段表读取。",
        "data/editorial/m2-chinese-nomenclature-snapshot.json": "快照hash核验，接受状态继承。",
    }
    input_report = []
    assert len(p_inputs["inputs"]) == 46
    for rec in p_inputs["inputs"]:
        b = (ROOT / rec["path"]).read_bytes()
        h = sha(b)
        assert h == rec["sha256"] and len(b) == rec["bytes"], rec["path"]
        input_report.append({
            "path": rec["path"], "sha256": h, "bytes": len(b),
            "C_reading_scope": scope_overrides.get(rec["path"], "原证据/责任及版本继承；本C只核字节，未声称全文新读。")
        })
    assert len(p_handoff["outputs"]) == 11
    for rec in p_handoff["outputs"]:
        b = (P / rec["path"]).read_bytes()
        assert sha(b) == rec["sha256"] and len(b) == rec["bytes"], rec["path"]
        scope = {
            "producer.md": "全文读取。",
            "successor-spec.json": "全文读取明示措辞及13用途。",
            "precise-operations.json": "全文读取32主操作、25镜像。",
            "composition-preview.md": "全文读取完整组合预览。",
            "affected-uses.jsonl": "81条完整读取并逐条C处分。",
            "source-read-scope.json": "189完整段及两标题均读；当前生成源逐字核对。",
            "input-locks.json": "46条版本清单读取；P所记阅读范围不转成本C。",
            "verify_delivery.py": "全文读取确认只读，已单独复跑一次pass。",
            "qa.md": "全文读取；pass非文学判断。",
            "qa.json": "读取机器报告。",
            "identity.json": "首事件身份机械核验；未锁不断增长的整日志。",
        }[rec["path"]]
        input_report.append({"path": P_REL+"/"+rec["path"], "sha256": rec["sha256"], "bytes": len(b), "C_reading_scope": scope})
    hb = (P/"handoff-locks.json").read_bytes()
    input_report.append({"path": P_REL+"/handoff-locks.json", "sha256": sha(hb), "bytes": len(hb), "C_reading_scope": "全文读取；派单三项hash独立核验。"})
    assert len(input_report) == 58

    payload = readj(P / "precise-operations.json")
    base_items_list = readrows(ROOT / (N+"item-choices.jsonl"))
    base_items = {x["item_id"]: x for x in base_items_list}
    effective_items = copy.deepcopy(base_items)
    for over in readj(ROOT / (BA+"literary-delta.json"))["item_field_overrides"]:
        item = effective_items[over["item_id"]]
        for field, val in over["set"].items():
            put(item, "/"+field.replace(".", "/"), val)
        for field in over.get("remove_from_current", []):
            item.pop(field, None)
    route_rows = readrows(ROOT / (N+"derived-use-routing.jsonl"))
    effective_routes = copy.deepcopy(route_rows)
    assert len(payload["operations"]) == len(decisions["operation_decisions"]) == 32
    for op, cd in zip(payload["operations"], decisions["operation_decisions"]):
        assert cd["operation"] == op["operation"]
        assert cd["selector"] == op["selector"] and cd["field"] == op["field"]
        assert cd["reviewed_new"] == op["new"] and cd["reason"]
        assert cd["old_utf8_sha256"] == op["old_utf8_sha256"] == sha(op["old"].encode())
        assert cd["new_utf8_sha256"] == op["new_utf8_sha256"] == sha(op["new"].encode())
        assert sha((ROOT/op["path"]).read_bytes()) == op["file_sha256"]
        if "item_id" in op["selector"]:
            item_id = op["selector"]["item_id"]
            assert base_items_list[op["line_number"]-1]["item_id"] == item_id
            obj = effective_items[item_id]
        else:
            obj = effective_routes[op["line_number"]-1]
            if "overlay_id" in op["selector"]:
                assert obj["overlay_id"] == op["selector"]["overlay_id"]
            else:
                assert obj["record"] == op["selector"]["record"]
                idx = int(op["field"].split("/")[2])
                assert obj["local_exceptions"][idx]["filter_ordinal"] == op["selector"]["filter_ordinal"]
        assert ptr(obj, op["field"]) == op["old"]
        put(obj, op["field"], op["new"])
    assert not any("NOM-001982" in json.dumps(x["selector"]) for x in payload["operations"])
    assert not re.search(r"\bloss(?:es)?\b", json.dumps(base_items["NOM-001982"]), re.I)

    ap = readj(ROOT/AP)
    ap_1982 = next(x for x in ap["item_records"] if x["item_id"] == "NOM-001982")
    assert ap_1982["locked_literary_record"] == base_items["NOM-001982"]
    assert len(payload["projection_addresses"]) == len(decisions["projection_decisions"]) == 25
    for idx, (mir, cd) in enumerate(zip(payload["projection_addresses"], decisions["projection_decisions"]), 1):
        assert cd["projection_address"] == idx and cd["of_operation"] == mir["of_operation"]
        assert cd["path"] == mir["path"] and cd["field"] == mir.get("field")
        assert cd["line_number"] == mir.get("line_number")
        assert cd["reviewed_new"] == mir.get("new", mir.get("new_line"))
        assert sha((ROOT/mir["path"]).read_bytes()) == mir["file_sha256"]
        op = payload["operations"][mir["of_operation"]-1]
        if "field" in mir:
            assert ptr(ap, mir["field"]) == mir["old"]
            assert mir["old"] == op["old"] and mir["new"] == op["new"]
        else:
            old_line = (ROOT/mir["path"]).read_text(encoding="utf-8-sig").splitlines()[mir["line_number"]-1]
            assert old_line == mir["old_line"]
            assert old_line.count(op["old"]) == 1
            assert mir["new_line"] == old_line.replace(op["old"], op["new"])
            assert sha(old_line.encode()) == mir["old_line_utf8_sha256"]
            assert sha(mir["new_line"].encode()) == mir["new_line_utf8_sha256"]

    ps = readj(P/"source-read-scope.json")
    source_map = {}
    wanted = {x["anchor"] for x in ps["paragraphs"]}
    for row in readrows(ROOT/"build/manifests/paragraphs.jsonl"):
        if row["paragraph_id"] in wanted:
            source_map[row["paragraph_id"]] = row
    assert len(source_map) == len(ps["paragraphs"]) == 189
    read_scope = []
    for rec in ps["paragraphs"]:
        current = source_map[rec["anchor"]]
        assert rec["text"] == current["zh_critical"]
        assert rec["text_sha256"] == current["critical_sha256"] == sha(rec["text"].encode())
        read_scope.append({"anchor": rec["anchor"], "text_sha256": rec["text_sha256"]})
    units = {x["source_unit_id"]: x for x in readrows(ROOT/"build/manifests/source-units.jsonl")}
    assert len(ps["headings"]) == 2
    text_map = {x["anchor"]: x["text"] for x in ps["paragraphs"]}
    for rec in ps["headings"]:
        text = units[rec["anchor"].split("#")[0]]["heading_critical"]
        assert text == rec["text"] and sha(text.encode()) == rec["text_sha256"]
        text_map[rec["anchor"]] = text

    uses = readrows(P/"affected-uses.jsonl")
    raw_use_lines = (P/"affected-uses.jsonl").read_text(encoding="utf-8").splitlines()
    base_use_rows = readrows(ROOT/USE)
    r1items = {"NOM-000952","NOM-001283","NOM-001982","NOM-003276","NOM-003320"}
    selected_base_lines = {i+1 for i,x in enumerate(base_use_rows) if r1items.intersection(x["candidate_item_ids"])}
    assert selected_base_lines == {x["base_assignment"]["line_number"] for x in uses[:69]}
    assert len(selected_base_lines) == 69
    assert len(uses) == len(decisions["use_decisions"]) == 81
    route_lookup = {x.get("overlay_id"): x for x in effective_routes if x.get("overlay_id")}
    form_diffs = []
    use_bindings = []
    for idx, (u, cd) in enumerate(zip(uses, decisions["use_decisions"]), 1):
        anchor = u.get("anchor") or u.get("source_anchor") or u["base_route"]["a"]
        assert cd["affected_record"] == idx and cd["anchor"] == anchor and cd["reason"]
        assert cd["reviewed_english"] == u.get("english_unit", u.get("reason"))
        text = text_map[anchor]
        assert sha(text.encode()) == (u.get("source_text_sha256") or u["source_paragraph_sha256"])
        if "base_assignment" in u:
            b = u["base_assignment"]
            origin = base_use_rows[b["line_number"]-1]
            assert origin["source_anchor"] == anchor
            assert u["item_id"] in origin["candidate_item_ids"]
            assert b["span"] == [origin["span_start"],origin["span_end"]]
            assert text[slice(*b["span"])] == b["surface"] == origin["surface"]
            assert text[slice(*u["new_consumption_span"])] == u["expanded_source_unit"]
            assert u["new_selected_name"] == effective_items[u["item_id"]]["producer_choice"]
            assert u["new_consumption_span"] == b["span"] or (u["item_id"]=="NOM-000952" and anchor in {"SU-001126-P0051","SU-001143-P0006"})
            for relation in origin.get("registered_relation",[]):
                fid = relation.get("form_id")
                if u["item_id"] != "NOM-000952" and fid:
                    form = next(f for f in effective_items[u["item_id"]]["current_forms"] if f["form_id"] == fid)
                    if u["english_unit"] != form["producer_choice"]:
                        form_diffs.append({"affected_record":idx,"form_id":fid,"observed":u["english_unit"],"inherited":form["producer_choice"]})
        elif "overlay_id" in u:
            orig = route_lookup[u["overlay_id"]]
            assert all(u[k] == v for k,v in orig.items())
            assert text[slice(*u["source_span"])] == u["source_surface"]
            assert text.count(u["expanded_source_unit"]) == 1
        else:
            br = u["base_route"]
            assert br in effective_routes and br["r"] == "X"
            assert text[slice(*br["x"])] == br["s"]
            reason = next(e["reason"] for e in effective_routes[0]["local_exceptions"] if e["filter_ordinal"]==br["e"])
            assert reason == u["reason"]
        use_bindings.append({"affected_record":idx,"anchor":anchor,"record_utf8_sha256":sha(raw_use_lines[idx-1].encode())})
    assert [x["affected_record"] for x in form_diffs] == [2,3]
    assert [x["inherited"] for x in form_diffs] == ["Ordeal of the Flesh","Ordeal of the Bones"]
    assert [x["affected_record"] for x in decisions["use_decisions"] if x["recommendation"]=="do-not-consume-literal-field-C1"] == [2,3]

    def cell(s):
        return str(s).replace("|", r"\|").replace("\n", " ")
    ops_md = ["# 32主操作与25镜像的逐项C意见", "", "读作C建议；镜像重复同一结论，不另成文学项目。详尽输入锁及完整new字节见decisions.json与P精确操作。", "", "| 主操作 | 选择器／字段 | C处分与理由 |", "|---|---|---|"]
    for x in decisions["operation_decisions"]:
        ops_md.append("| "+str(x["operation"])+" | "+cell(json.dumps(x["selector"],ensure_ascii=False)+" "+x["field"])+" | "+cell(x["reason"])+" |")
    ops_md += ["", "| 镜像序号 | 主操作 | 确切地址 | C处分 |", "|---|---|---|---|"]
    for x in decisions["projection_decisions"]:
        address = x["path"] + (x["field"] or (":"+str(x["line_number"])))
        ops_md.append("| "+str(x["projection_address"])+" | "+str(x["of_operation"])+" | "+cell(address)+" | "+cell(x["reason"])+" |")
    uses_md = ["# 81条实际用途的逐条C处分", "", "记录号为P affected-uses.jsonl物理行号。english列逐字显示受审值，含C1两处不支持的值；不是修订后的安装表。源全文实际阅读见reading-scope.json；文学论证见counter-review.md。", "", "| 记录 | 对象／选择器／锚 | 受审英语或理由 | C处分与局部限制 |", "|---|---|---|---|"]
    for x in decisions["use_decisions"]:
        ref = (x["item_id"] or x["selector"])+" / "+x["anchor"]+" / "+x["selector"]
        uses_md.append("| "+str(x["affected_record"])+" | "+cell(ref)+" | "+cell(x["reviewed_english"])+" | "+cell(x["recommendation"]+"： "+x["reason"])+" |")
    reading = {
        "counter_reviewer_task_id":C_ID,
        "source_evidence_file":P_REL+"/source-read-scope.json",
        "source_evidence_sha256":sha((P/"source-read-scope.json").read_bytes()),
        "source_critical_sha256":ps["source_critical_sha256"],
        "paragraphs_sha256":ps["paragraphs_sha256"],
        "actual_reading":"本C全文读了下列189段及两标题。P所列文本与当前生成源已逐字核对。记录数不代文学理解或全书阅读。",
        "paragraphs":read_scope,
        "headings":[{"anchor":x["anchor"],"text_sha256":x["text_sha256"]} for x in ps["headings"]],
        "inherited_not_newly_read":"765处婴变主名分配、0079全94/14/9666、文化206、三路由/DL全包及未变外源研究。P输入清单中的P阅读范围未转成本C。",
        "use_record_bindings":use_bindings
    }
    qa = {
        "counter_reviewer_task_id":C_ID,
        "status":"bounded mechanical checks pass; literary C1 remains for A",
        "decisions_sha256":sha((JOB/"decisions.json").read_bytes()),
        "producer_handoff":decisions["input_handoff_sha256"],
        "producer_outputs_checked":11,"producer_inputs_checked":46,"locked_dependency_files":58,
        "identity":"both first thread.started events checked; P and C distinct; no owner/environment signing",
        "operations_checked":32,"mirrors_checked":25,"affected_records_checked":81,
        "r1_counts":dict(Counter(x["item_id"] for x in uses[:69])),
        "r2_complete_units":4,"r2_d2_reasons":8,
        "current_source_paragraphs_verified":189,"current_headings_verified":2,
        "use_disposition_counts":dict(Counter(x["recommendation"] for x in decisions["use_decisions"])),
        "literal_form_value_differences":form_diffs,
        "C1_note":"These exact string differences corroborate the independently authored C1; code does not decide literary acceptability.",
        "predecessor_checker":"P verify_delivery.py separately executed once in this C run: pass, seven files reproduced. This script performs independent bounded checks without rerunning it.",
        "inherited_chinese_projection_sha256":p_inputs["inherited_chinese_projection_sha256"],
        "not_run":["formal installation","formal receipt creation","whole M3 stage QA/acceptance","whole-novel rediscovery","new external research"],
        "write_actions":"none; --emit prints serializations only"
    }
    identity = {
        "counter_reviewer_task_id":C_ID,"role":"counter-reviewer","stage":"M3",
        "source":"this job stdout.jsonl first thread.started only",
        "event":event,"event_bytes_hex":event_bytes.hex(),"event_bytes_sha256":sha(event_bytes),
        "producer_task_id":P_ID,"producer_event":pevent,
        "producer_event_bytes_sha256":sha(producer_event_bytes),
        "no_owner_or_environment_identity":True
    }
    files = {
        "identity.json":jdump(identity),
        "input-verification.json":jdump({"counter_reviewer_task_id":C_ID,"scope_note":"每条C范围是本C实际阅读/继承，不复制P范围为本人。","inputs":input_report}),
        "reading-scope.json":jdump(reading),
        "operation-review.md":"\n".join(ops_md)+"\n",
        "use-review.md":"\n".join(uses_md)+"\n",
        "qa.json":jdump(qa),
    }
    if "--emit" in sys.argv:
        print(json.dumps({"files":files,"summary":qa},ensure_ascii=False))
    else:
        for name, content in files.items():
            assert (JOB/name).read_bytes() == content.encode("utf-8"), name
        if (JOB/"handoff-locks.json").exists():
            handoff = readj(JOB/"handoff-locks.json")
            for row in handoff["outputs"]:
                b = (JOB/row["path"]).read_bytes()
                assert sha(b) == row["sha256"] and len(b) == row["bytes"], row["path"]
        print(json.dumps({"status":"pass","generated_artifacts_matched":len(files),"literary_finding":"C1 not resolved by machine pass"},ensure_ascii=False))

if __name__ == "__main__":
    main()

