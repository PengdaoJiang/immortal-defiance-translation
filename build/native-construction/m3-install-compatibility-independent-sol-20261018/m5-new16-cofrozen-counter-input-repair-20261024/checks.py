"""Private single-reader compatibility candidate and proposed-state consumers."""
from pathlib import Path
import ast
import copy
import csv
import difflib
import hashlib
import io
import json
import sys
import types
from unittest import mock

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[4]
HERE = Path(__file__).resolve().parent
BASE = "8C3ADC8CC4E3CFA53156A652F93C1064C046410BB6EB50967A4F1EA2A18E2F4B"
READS = {}

def read(path):
    raw = path.read_bytes()
    READS[path.relative_to(ROOT).as_posix()] = dict(path=path.relative_to(ROOT).as_posix(), sha256=hashlib.sha256(raw).hexdigest().upper(), bytes=len(raw))
    return raw

def doc(path): return json.loads(read(path))
def rows(path): return list(csv.DictReader(io.StringIO(read(path).decode("utf-8-sig")), delimiter="\t"))
def save(name, value): (HERE/name).write_text(json.dumps(value, ensure_ascii=False, indent=2)+"\n", encoding="utf-8", newline="\n")

def candidate_source():
    raw = read(ROOT/"scripts/novel_pipeline.py")
    assert hashlib.sha256(raw).hexdigest().upper() == BASE
    before = raw.decode("utf-8").replace("\r\n", "\n")
    old = '''    if producer_hash and not re.search(r"(?<![A-F0-9])" + producer_hash + r"(?![A-F0-9])", review_text.upper()):
        errors.append(f"{gid}: counter-review output does not cite the producer output hash")'''
    new = '''    if producer_hash and not re.search(r"(?<![A-F0-9])" + producer_hash + r"(?![A-F0-9])", review_text.upper()):
        try:
            # This older readable C abbreviates hashes. Its fixed sibling
            # co-frozen manifest must be locked directly by the actual A;
            # an arbitrary evidence file containing a P hash is not a C.
            c_ref = role_values["counter_review"]["artifact"]
            output_ref_path = Path(c_ref["path"]).with_name("output-locks.json").as_posix()
            output_path = (ROOT / output_ref_path).resolve()
            output_path.relative_to(ROOT.resolve())
            output_hash = sha256_bytes(output_path.read_bytes())
            if not re.search(r"(?<![A-F0-9])" + output_hash + r"(?![A-F0-9])", adjudication_text.upper()):
                raise PipelineError("C co-frozen output manifest is not locked by this A")
            output_manifest = load_json(_m2_locked_reference({"path": output_ref_path, "sha256": output_hash}))
            input_ref_path = Path(c_ref["path"]).with_name("input-locks.json").as_posix()
            outputs = output_manifest.get("outputs")
            if (output_manifest.get("schema_version") != 1
                    or output_manifest.get("task_id") != review_task
                    or not isinstance(outputs, list)):
                raise PipelineError("C co-frozen output manifest identity/shape differs")
            c_rows = [row for row in outputs if isinstance(row, dict) and row.get("path") == c_ref["path"]]
            input_rows = [row for row in outputs if isinstance(row, dict) and row.get("path") == input_ref_path]
            if len(c_rows) != 1 or c_rows[0].get("sha256") != review_hash or len(input_rows) != 1:
                raise PipelineError("C co-frozen report/input relationship is not unique and exact")
            input_ref = {key: input_rows[0].get(key) for key in ("path", "sha256")}
            if (input_ref["path"], input_ref["sha256"]) not in evidence_refs:
                raise PipelineError("C co-frozen input manifest is outside this group's evidence")
            input_manifest = load_json(_m2_locked_reference(input_ref))
            policy = output_manifest.get("context_policy")
            inputs = input_manifest.get("inputs")
            if (input_manifest.get("schema_version") != 1
                    or input_manifest.get("task_id") != review_task
                    or policy not in {"full-context", "isolated-context", "blind-review"}
                    or input_manifest.get("context_policy") != policy
                    or not re.search(r"(?<![A-Za-z0-9_-])" + re.escape(policy) + r"(?![A-Za-z0-9_-])", review_text)
                    or not isinstance(inputs, list)):
                raise PipelineError("C co-frozen input identity/context differs from its report")
            p_ref = role_values["producer"]["artifact"]
            p_rows = [row for row in inputs if isinstance(row, dict) and row.get("path") == p_ref["path"]]
            if len(p_rows) != 1 or p_rows[0].get("sha256") != producer_hash:
                raise PipelineError("C co-frozen input does not lock the one exact P path/hash")
        except (PipelineError, OSError, UnicodeError, ValueError, KeyError, TypeError, AttributeError):
            errors.append(f"{gid}: counter-review output does not cite the producer output hash")'''
    assert before.count(old) == 1
    candidate = before.replace(old, new)
    return before, candidate

def main():
    before, candidate = candidate_source()
    def functions(source): return {node.name: ast.dump(node, include_attributes=False) for node in ast.parse(source).body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}
    f0, f1 = functions(before), functions(candidate)
    assert f0.keys() == f1.keys()
    changed = [key for key in f0 if f0[key] != f1[key]]
    assert changed == ["_validate_m2_external_inherited_chain"]
    (HERE/"candidate.patch").write_text("".join(difflib.unified_diff(before.splitlines(keepends=True), candidate.splitlines(keepends=True), fromfile="a/scripts/novel_pipeline.py", tofile="b/scripts/novel_pipeline.py")), encoding="utf-8", newline="\n")
    sys.path.insert(0, str(ROOT))
    p = types.ModuleType("private_new16_cofrozen_counter")
    p.__file__ = str(ROOT/"scripts/novel_pipeline.py"); p.__package__ = "scripts"
    sys.modules[p.__name__] = p
    exec(compile(candidate, p.__file__, "exec"), p.__dict__)
    old_node = next(n for n in ast.parse(before).body if isinstance(n, ast.FunctionDef) and n.name == changed[0])
    original_ns = dict(p.__dict__)
    exec(compile(ast.Module(body=[old_node], type_ignores=[]), "<original-reader>", "exec"), original_ns)
    original = original_ns[changed[0]]

    base = ROOT/"build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction"
    draft = base/"m5-new16-m2-screening-evidence-successor-20261024"
    material = base/"m5-new16-standard-materialization-20261023"
    draft_path = draft/"screening-dispositions.candidate.json"
    groups = doc(draft_path)["dispositions"]
    assert READS[draft_path.relative_to(ROOT).as_posix()]["sha256"] == "602C9B316B61C2FF903E99CE425D6DAE8E4D50F5BC763478DA5DF449486A9C52"
    for name in ("handoff.md", "input-locks.json", "output-locks.json"): read(draft/name)
    assert READS[(draft/"output-locks.json").relative_to(ROOT).as_posix()]["sha256"] == "A362C92B319A3107A292BBBDACE4A556E9F8FCA70E4442C20D1DC9E80F2998FD"
    items = {row["item_id"]:row for row in rows(material/"m2-items.append.tsv")}
    tables = {name:rows(material/f"m2-{name}.append.tsv") for name in ("forms", "name-analysis", "chinese-origins")}
    sources = {row["source_id"]:row for row in rows(base/"final-combination-20261022/install-ready/data/research/sources.tsv")}
    sources.update({row["source_id"]:row for row in rows(material/"m2-sources.append.tsv")})
    assert all(row["status"] == "proposed" and not row["evidence_receipt_id"] for row in tables["chinese-origins"])
    assert all(row["status"] == "proposed" and not row["review_receipt_id"] for row in tables["name-analysis"])
    # The exact readable new16 outputs have no issued M2 receipts. Preserve
    # the real registry observation instead of making future accepted rows.
    receipt_rows = {row["receipt_id"]:row for row in rows(ROOT/"data/governance/task-receipts.tsv")}
    selected_paths = {group["inherited_chain"][role]["artifact"]["path"] for group in groups if "inherited_chain" in group for role in ("producer", "counter_review", "adjudication")}
    assert not any(row["output_path"] in selected_paths for row in receipt_rows.values())
    seen = set()
    for group in groups:
        for ref in group["evidence"]:
            if ref["path"] not in seen:
                assert hashlib.sha256(read(ROOT/ref["path"])).hexdigest().upper() == ref["sha256"]
                seen.add(ref["path"])
    first = next(g for g in groups if "inherited_chain" in g)
    c_ref = first["inherited_chain"]["counter_review"]["artifact"]
    cout_path = ROOT/Path(c_ref["path"]).with_name("output-locks.json")
    cin_path = ROOT/Path(c_ref["path"]).with_name("input-locks.json")
    cout, cin = doc(cout_path), doc(cin_path)
    read(ROOT/"build/native-construction/m4-final-adjudicator-20261018/m5-new16-standard-representation-20261023/input-locks.json")
    read(ROOT/"build/native-construction/m4-final-adjudicator-20261018/m5-new16-standard-representation-20261023/output-locks.json")
    def call(reader, group):
        return reader(group, item_owners=items, tables=tables, source_metadata=sources,
            evidence_refs={(ref["path"],ref["sha256"]) for ref in group["evidence"]},
            group_anchors={row["anchor"]:row["sha256"] for row in group["local_anchors"]},
            receipts={"by_id":receipt_rows}, actual_addition_ids=set(items))
    actual, negatives = [], []
    forbidden = lambda *a, **k: (_ for _ in ()).throw(AssertionError("large precheck/QA/assembly forbidden"))
    with mock.patch.object(p, "_m2_source_old_read_bindings", side_effect=forbidden), mock.patch.object(p, "require_m2_external_acceptance_for_m3", side_effect=forbidden), mock.patch.object(p, "validate_nomenclature", side_effect=forbidden):
        for group in groups:
            if "inherited_chain" not in group: continue
            _, old_errors = call(original, group)
            _, new_errors = call(p._validate_m2_external_inherited_chain, group)
            missing = f"{group['group_id']}: counter-review output does not cite the producer output hash"
            expected = [f"{group['group_id']}/{key}: inherited claim is not currently supported" for key in group["required_claim_ids"]]
            assert old_errors == [missing, *expected], old_errors
            assert new_errors == expected, new_errors
            actual.append(dict(group=group["group_id"], original_errors=old_errors, candidate_errors=new_errors, accepted=False, statuses_unchanged=True))
        assert len(actual) == 9 and sum(len(row["candidate_errors"]) for row in actual) == 12
        load_json = p.load_json
        def negative_json(name, target, edit):
            value = copy.deepcopy(cout if target == cout_path else cin)
            edit(value)
            def invalid(path): return value if path.resolve() == target.resolve() else load_json(path)
            with mock.patch.object(p, "load_json", side_effect=invalid):
                _, errors = call(p._validate_m2_external_inherited_chain, first)
            assert any("counter-review output does not cite the producer output hash" in error for error in errors), name
            negatives.append(dict(name=name, rejected=True, test_kind="negative-only parsed companion mutation; no accepted fixture or persisted byte replacement"))
        c_path, i_path = c_ref["path"], cin_path.relative_to(ROOT).as_posix()
        p_ref = first["inherited_chain"]["producer"]["artifact"]
        def one(value, collection, path): return next(row for row in value[collection] if row.get("path") == path)
        for name, target, edit in [
            ("wrong-C-output-task", cout_path, lambda v:v.update(task_id="/root/wrong_C")),
            ("wrong-C-input-task", cin_path, lambda v:v.update(task_id="/root/wrong_C")),
            ("wrong-input-context", cin_path, lambda v:v.update(context_policy="full-context")),
            ("wrong-report-context", cout_path, lambda v:v.update(context_policy="full-context")),
            ("duplicate-C-report", cout_path, lambda v:v["outputs"].append(copy.deepcopy(one(v,"outputs",c_path)))),
            ("missing-C-report", cout_path, lambda v:v.update(outputs=[row for row in v["outputs"] if row.get("path") != c_path])),
            ("wrong-C-report-hash", cout_path, lambda v:one(v,"outputs",c_path).update(sha256="0"*64)),
            ("duplicate-C-input", cout_path, lambda v:v["outputs"].append(copy.deepcopy(one(v,"outputs",i_path)))),
            ("wrong-C-input-path", cout_path, lambda v:one(v,"outputs",i_path).update(path="build/not_this_input-locks.json")),
            ("drifted-C-input-hash", cout_path, lambda v:one(v,"outputs",i_path).update(sha256="0"*64)),
            ("duplicate-P-input", cin_path, lambda v:v["inputs"].append(copy.deepcopy(one(v,"inputs",p_ref["path"])))),
            ("missing-P-input", cin_path, lambda v:v.update(inputs=[row for row in v["inputs"] if row.get("path") != p_ref["path"]])),
            ("wrong-P-path-same-hash", cin_path, lambda v:one(v,"inputs",p_ref["path"]).update(path="build/different-producer.md")),
            ("wrong-P-hash", cin_path, lambda v:one(v,"inputs",p_ref["path"]).update(sha256="0"*64)),
        ]: negative_json(name,target,edit)
        outside = copy.deepcopy(first)
        outside["evidence"] = [ref for ref in outside["evidence"] if ref["path"] != i_path]
        _, errors = call(p._validate_m2_external_inherited_chain, outside)
        assert any("counter-review output does not cite the producer output hash" in e for e in errors)
        negatives.append(dict(name="input-lock-outside-group-evidence", rejected=True))
        path_read = Path.read_bytes
        def drifted(path):
            value = path_read(path)
            return value+b" " if path.resolve() == cout_path.resolve() else value
        with mock.patch.object(Path,"read_bytes",drifted):
            _, errors = call(p._validate_m2_external_inherited_chain,first)
        assert any("counter-review output does not cite the producer output hash" in e for e in errors)
        negatives.append(dict(name="cofrozen-output-byte-drift-breaks-A-parent", rejected=True))
        path_text = Path.read_text
        a_path = ROOT/first["inherited_chain"]["adjudication"]["artifact"]["path"]
        co_hash = hashlib.sha256(path_read(cout_path)).hexdigest().upper()
        def no_parent(path,*args,**kwargs):
            value = path_text(path,*args,**kwargs)
            return value.replace(co_hash,"0"*64) if path.resolve() == a_path.resolve() else value
        with mock.patch.object(Path,"read_text",no_parent):
            _, errors = call(p._validate_m2_external_inherited_chain,first)
        assert any("counter-review output does not cite the producer output hash" in e for e in errors)
        negatives.append(dict(name="no-current-A-direct-cofrozen-parent-citation", rejected=True, test_kind="negative-only readable A citation removal, not a replacement accepted artifact"))
        # Existing direct-full-hash path is first and does not need companions.
        # Use the actual previously frozen SU26 P/C/A, not a fabricated chain;
        # this draft's unrelated later scope/status errors are retained.
        legacy = copy.deepcopy(next(g for g in groups if g["item_ids"] == ["NOM-003402"]))
        old_refs = [r for r in legacy["evidence"] if "/m5-su26-local-interfaces-20261022/" in r["path"] and Path(r["path"]).name in {"producer-zh.md","counter-review.md","adjudication.md"}]
        assert len(old_refs)==3
        old_by_name={Path(r["path"]).name:r for r in old_refs}
        legacy["inherited_chain"]["producer"]["artifact"] = old_by_name["producer-zh.md"]
        legacy["inherited_chain"]["counter_review"].update(artifact=old_by_name["counter-review.md"],locks_producer_sha256=old_by_name["producer-zh.md"]["sha256"])
        legacy["inherited_chain"]["adjudication"].update(artifact=old_by_name["adjudication.md"],locks_counter_review_sha256=old_by_name["counter-review.md"]["sha256"])
        companion_reads=[]
        def no_companion(path):
            if Path(path).name=="output-locks.json": companion_reads.append(str(path)); raise AssertionError("direct-full-hash route read a companion")
            return load_json(path)
        with mock.patch.object(p,"load_json",side_effect=no_companion):
            _, legacy_errors=call(p._validate_m2_external_inherited_chain,legacy)
        assert not companion_reads and not any("counter-review output does not cite the producer output hash" in e for e in legacy_errors)

    assert hashlib.sha256(read(ROOT/"scripts/novel_pipeline.py")).hexdigest().upper()==BASE
    for name in ("scripts/pipeline_governance.py","AGENTS.md","data/governance/schema.md","docs/editorial/codex-governance.md"): read(ROOT/name)
    for logical, ref in READS.items():
        if logical == "data/governance/task-receipts.tsv": continue  # observed unregistered-new16 read domain, not a future registry lock
        assert hashlib.sha256((ROOT/logical).read_bytes()).hexdigest().upper()==ref["sha256"],logical
    result=dict(base_raw_sha256=BASE,candidate_LF_sha256=hashlib.sha256(candidate.encode()).hexdigest().upper(),modified_functions=changed,actual_proposed_consumers=actual,negatives=negatives,legacy_actual_full_hash_priority=dict(companion_reads=companion_reads,unrelated_errors_retained=legacy_errors),source_prechecks=0,guards=0,full_QA=0,assemblies=0,formal_writes=0,all_claims_and_NAME_proposed=True,no_accepted_fixture=True)
    save("results.json",result)
    save("input-locks.json",dict(schema_version=1,scope="direct frozen new16 evidence and single-reader code; live registry is a timestamped observation of no new16 registration, not a promised future state",files=sorted(READS.values(),key=lambda r:r["path"])))
    report=f'''# new16：真实共冻C输入锁的单reader兼容候选

执行者 `/root/m3_install_compatibility_independent_sol`；GPT-6.1 Sol／xhigh／ordinary。仅私有技术候选，无文学重判／换签、正式代码／数据／Git写入。

基底raw `{BASE}`，候选LF `{result['candidate_LF_sha256']}`。AST仅 `_validate_m2_external_inherited_chain` 一函数变化；正文full-P-hash路径优先，原其它字段、真实三身份、scope/projection/source/receipt生命周期及supported资格检查保留。URL regex未改；唯一出口602C…9C52的原sources-zh附件已由现成结构消费。

窄回退只读取已锁C正文同目录固定`output-locks.json`，不扫描／搜索证据树。其完整hash必须在当前有效A正文直接出现；manifest同C task/context，唯一精确C正文path/hash及同目录input-locks；该输入锁必须已在本组evidence，原件hash准确、同C身份/context，并唯一列出实际P path/full-hash。C正文始终是C.artifact，不将JSON当文学反审报告。固定输出锁C718…0837、组内输入锁D754…40795、当前正文3E57…125F、实际P EEB214…32FE及A2826…E143关系均保原字节。无任意“到处出现同一hash即可”或public skip。

真实9组原态消费者由21错（9包装＋12 proposed）变为**仅12条原proposed未supported错误**。九组都仍不具资格，不称完整M2通过／安装。8 NAME及28 claim原状态/空责任号不变，5 uncertain与20327 folk未改，无accepted fixture。实际原SU26完整hash路线不读任何共冻文件（后续不适用的draft scope／状态错误仍留）；不是借旧链接受新候选。

{len(negatives)}个针对反例均保C读取拒绝：同伴task/context、正文/input唯一性与path/hash、精确P前件、组外input、输出原件字节漂移与当前A父引用缺失。解析值突变属于negative-only单元输入，未写入或冒作已接受工件；实际path/hash与父边仍由真实原件复现。实际消费者及错误原文见results。

没有源/M1大前检、guard、全QA、assemble或新安装。现registry只读观察未登记这批真实P/C/A，不绑定未来PROJECT/registry；未变文学与源的有效链由原件继承。候选需不同真实技术身份独立窄核，正式接入仅根可在其PROJECT/M4安全窗口另做。
'''
    (HERE/"REPORT.md").write_text(report,encoding="utf-8",newline="\n")
    outputs=[]
    for path in sorted(HERE.iterdir()):
        if path.is_file() and path.name!="output-locks.json":
            value=path.read_bytes();outputs.append(dict(path=path.relative_to(ROOT).as_posix(),sha256=hashlib.sha256(value).hexdigest().upper(),bytes=len(value)))
    save("output-locks.json",dict(schema_version=1,scope="private one-reader proposed-state compatibility candidate only; no stage acceptance or installation",files=outputs))
    for name in ("REPORT.md","candidate.patch","results.json","input-locks.json","output-locks.json"):
        value=(HERE/name).read_bytes();print(json.dumps(dict(name=name,sha256=hashlib.sha256(value).hexdigest().upper())))
    print(json.dumps(dict(real_proposed_groups=len(actual),remaining_state_errors=sum(len(r["candidate_errors"]) for r in actual),negatives=len(negatives),inputs=len(READS),outputs=len(outputs))))

if __name__=="__main__":main()
