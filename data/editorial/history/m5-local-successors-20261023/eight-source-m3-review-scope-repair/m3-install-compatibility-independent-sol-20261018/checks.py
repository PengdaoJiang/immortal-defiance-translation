"""One existing helper; actual eight interfaces, no source precheck or QA."""
from pathlib import Path
import ast
import copy
import difflib
import hashlib
import json
import sys
import types
from unittest import mock

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[4]
HERE = Path(__file__).resolve().parent
BASE = "AC65BABAFEB887272BF76C2CCABEBBF26F466DF30BC050A3DF56DC69F6C4B5CF"
READS = {}

def read(path):
    raw = path.read_bytes()
    READS[path.relative_to(ROOT).as_posix()] = dict(path=path.relative_to(ROOT).as_posix(), sha256=hashlib.sha256(raw).hexdigest().upper(), bytes=len(raw))
    return raw

def locked(ref):
    raw = read(ROOT / ref["path"])
    assert hashlib.sha256(raw).hexdigest().upper() == ref["sha256"]
    return raw

def save(name, value):
    (HERE / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

def main():
    raw = read(ROOT / "scripts/novel_pipeline.py")
    assert hashlib.sha256(raw).hexdigest().upper() == BASE
    before = raw.decode("utf-8").replace("\r\n", "\n")
    old = '''    changed = scope.get("current_literary_successor_items")
    if (not isinstance(changed, list) or any(not isinstance(key, str) for key in changed)
            or len(changed) != len(set(changed)) or set(changed) != context["changed_item_ids"]
            or scope.get("current_route_only_items") != []'''
    new = '''    changed = scope.get("current_literary_successor_items")
    route_only = scope.get("current_route_only_items")
    if "current_route_only_items" not in scope:
        # Source-only successors omit this older cultural-route slot. Only
        # their exact already-validated changed-item set permits that layout.
        source_scope = producer.get("current_source_successor_scope")
        source_ids = source_scope.get("item_ids") if isinstance(source_scope, dict) else None
        if (not isinstance(source_ids, list) or not source_ids
                or any(not isinstance(key, str) or not key for key in source_ids)
                or len(source_ids) != len(set(source_ids))
                or set(source_ids) != context["changed_item_ids"]):
            return None
        route_only = []
    if (not isinstance(changed, list) or any(not isinstance(key, str) for key in changed)
            or len(changed) != len(set(changed)) or set(changed) != context["changed_item_ids"]
            or route_only != []'''
    assert before.count(old) == 1
    candidate = before.replace(old, new)
    def functions(source):
        return {node.name: ast.dump(node, include_attributes=False) for node in ast.parse(source).body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}
    f0, f1 = functions(before), functions(candidate)
    assert f0.keys() == f1.keys()
    modified = [name for name in f0 if f0[name] != f1[name]]
    assert modified == ["_m3_package_inherited_review_reason"]
    patch = "".join(difflib.unified_diff(before.splitlines(keepends=True), candidate.splitlines(keepends=True), fromfile="a/scripts/novel_pipeline.py", tofile="b/scripts/novel_pipeline.py"))
    (HERE / "candidate.patch").write_text(patch, encoding="utf-8", newline="\n")
    sys.path.insert(0, str(ROOT))
    P = types.ModuleType("private_m3_review_scope_candidate")
    P.__file__ = str(ROOT / "scripts/novel_pipeline.py")
    P.__package__ = "scripts"
    sys.modules[P.__name__] = P
    exec(compile(candidate, P.__file__, "exec"), P.__dict__)
    original_node = next(node for node in ast.parse(before).body if isinstance(node, ast.FunctionDef) and node.name == "_m3_package_inherited_review_reason")
    original_namespace = dict(P.__dict__)
    exec(compile(ast.Module(body=[original_node], type_ignores=[]), "<original-helper>", "exec"), original_namespace)
    original_helper = original_namespace[original_node.name]

    failure_path = ROOT / "build/native-construction/root-cultural-transfer-correction-20261018/m5-eight-source-m3-standard-install-20261023-attempt2.json"
    failure = json.loads(read(failure_path))
    assert READS[failure_path.relative_to(ROOT).as_posix()]["sha256"] == "719C611F33DF365EF57CA980EDDCB99ED0E0F73BFF5EBD6B4D628E4EB215F3DE"
    assert failure["formal_before"] == failure["formal_after"]
    for path, digest in failure["formal_after"].items():
        assert hashlib.sha256(read(ROOT / path)).hexdigest().upper() == digest
    combo = ROOT / "build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/m5-eight-source-successor-combination-20261023/m3-install-ready"
    registry = combo / "successor-registry.tsv"
    read(registry)
    read(combo / "candidate-bindings.json")
    selected = [f"RCP-20261023-{number}" for number in range(7641, 7647)] + [f"RCP-20261022-{number}" for number in (7540, 7541, 7542, 7584, 7585, 7586)]
    receipts = P._pipeline_governance.validate_selected_task_receipts(selected, registry, workspace_root=ROOT)
    assert receipts["valid"], receipts["errors"][:3]
    for rid in selected:
        row = receipts["by_id"][rid]
        locked({"path": row["output_path"], "sha256": row["output_sha256"]})
    positives, negatives, packages = [], [], []
    forbid = lambda *a, **k: (_ for _ in ()).throw(AssertionError("large precheck/QA/assembly forbidden"))
    with mock.patch.object(P, "_m2_source_old_read_bindings", side_effect=forbid), mock.patch.object(P, "require_m2_external_acceptance_for_m3", side_effect=forbid), mock.patch.object(P, "validate_nomenclature", side_effect=forbid):
        for pnum, ids in ((7641, ("NOM-000016", "NOM-000019", "NOM-000051", "NOM-000074", "NOM-000574", "NOM-001194", "NOM-001280")), (7644, ("NOM-000138",))):
            pr, cr, ar = [receipts["by_id"][f"RCP-20261023-{n}"] for n in (pnum, pnum+1, pnum+2)]
            producer, review, adjudication = [json.loads(locked({"path": row["output_path"], "sha256": row["output_sha256"]})) for row in (pr, cr, ar)]
            for doc, fields in ((review, ("readable_review", "actual_reading_scope", "prior_counter_review", "prior_adjudication")), (adjudication, ("readable_adjudication", "actual_reading_scope", "prior_counter_review", "prior_adjudication"))):
                for field in fields:
                    locked(doc[field])
            context = P._m3_locked_inherited_item_context(producer, pr, receipts, registry)
            packages.append((producer, review, adjudication, context, pr))
            for item_id in ids:
                record = next(row for row in review["item_reviews"] if row["item_id"] == item_id)
                a_record = next(row for row in adjudication["item_adjudications"] if row["item_id"] == item_id)
                assert original_helper(producer, review, record, item_id, context) is None
                value = P._m3_package_inherited_review_reason(producer, review, record, item_id, context)
                assert value == review["review_scope"]["inherited_review"] and value.strip()
                index = int(record["producer_item_pointer"].rsplit("/", 1)[1])
                prior_c = json.loads(locked(review["prior_counter_review"]))["item_reviews"]
                prior_a = json.loads(locked(review["prior_adjudication"]))["item_adjudications"]
                assert record["inherited_counter_pointer"] == f"/item_reviews/{index}" and prior_c[index]["item_id"] == item_id
                assert record["inherited_adjudication_pointer"] == f"/item_adjudications/{index}" and prior_a[index]["item_id"] == item_id
                assert a_record["disposition"] == "accepted" and a_record["reason"].strip()
                assert a_record["item_subject_sha256"] == record["item_subject_sha256"] == context["records"][item_id]["item_subject_sha256"]
                positives.append(dict(item_id=item_id, batch=producer["batch_id"], original_none=True, exact_locked_inherited_review=True, exact_prior_C_A_pointers=True, current_A_explicit=True))

        producer, review, adjudication, context, pr = packages[0]
        item_id = positives[0]["item_id"]
        record = next(row for row in review["item_reviews"] if row["item_id"] == item_id)
        def reject(name, edit):
            p, c, r, ctx = copy.deepcopy((producer, review, record, context))
            edit(p, c, r, ctx)
            assert P._m3_package_inherited_review_reason(p, c, r, item_id, ctx) is None, name
            negatives.append(dict(name=name, rejected=True))
        cases = [
            ("missing-source-scope", lambda p,c,r,x: p.pop("current_source_successor_scope")),
            ("wrong-source-change-set", lambda p,c,r,x: p["current_source_successor_scope"].update(item_ids=[item_id])),
            ("duplicate-source-items", lambda p,c,r,x: p["current_source_successor_scope"]["item_ids"].append(p["current_source_successor_scope"]["item_ids"][0])),
            ("empty-source-items", lambda p,c,r,x: p["current_source_successor_scope"].update(item_ids=[])),
            ("bad-source-item-shape", lambda p,c,r,x: p["current_source_successor_scope"].update(item_ids=[None])),
            ("null-route-slot", lambda p,c,r,x: c["review_scope"].update(current_route_only_items=None)),
            ("bad-route-slot", lambda p,c,r,x: c["review_scope"].update(current_route_only_items={})),
            ("nonempty-route-slot", lambda p,c,r,x: c["review_scope"].update(current_route_only_items=[item_id])),
            ("wrong-C-change-set", lambda p,c,r,x: c["review_scope"].update(current_literary_successor_items=[item_id])),
            ("duplicate-C-change-items", lambda p,c,r,x: c["review_scope"]["current_literary_successor_items"].append(c["review_scope"]["current_literary_successor_items"][0])),
            ("bad-full-count", lambda p,c,r,x: c["review_scope"].update(complete_package_item_count=0)),
            ("bad-inherited-count", lambda p,c,r,x: c["review_scope"].update(unchanged_item_count=0)),
            ("missing-reason", lambda p,c,r,x: c["review_scope"].pop("inherited_review")),
            ("blank-reason", lambda p,c,r,x: c["review_scope"].update(inherited_review=" ")),
            ("C-not-accepted", lambda p,c,r,x: r.update(recommendation="rework")),
            ("wrong-C-basis", lambda p,c,r,x: r.update(review_basis="current-successor-consumption-reviewed")),
            ("bad-P-item-pointer", lambda p,c,r,x: r.update(producer_item_pointer="/item_records/7")),
            ("changed-complete-item", lambda p,c,r,x: p["item_records"][0].update(selected_rendering_id="REND-000000")),
        ]
        for name, edit in cases: reject(name, edit)
        for producer, review, _, context, _ in packages:
            changed_id = next(iter(context["changed_item_ids"]))
            current = copy.deepcopy(next(row for row in review["item_reviews"] if row["item_id"] == changed_id))
            current["review_basis"] = "unchanged-complete-effective-P-C-A-inherited-not-newly-reread"
            assert P._m3_package_inherited_review_reason(producer, review, current, changed_id, context) is None
            negatives.append(dict(name=f"actual-changed-item-cannot-borrow-inheritance:{changed_id}", rejected=True))
        producer, review, _, context, pr = packages[0]
        for name, edit in (("bad-locked-prior-P-hash", lambda p,rs: p["final_binding_and_inheritance"]["actual_package_predecessor"].update(sha256="0"*64)), ("wrong-actual-historical-receipt", lambda p,rs: rs["by_id"]["RCP-20261022-7540"].update(task_id="/root/wrong_actual_author"))):
            p, rs = copy.deepcopy((producer, receipts)); edit(p, rs)
            try: P._m3_locked_inherited_item_context(p, pr, rs, registry)
            except P.PipelineError as exc: negatives.append(dict(name=name, rejected=True, error=str(exc)))
            else: raise AssertionError(name)
        # The old explicit-route-slot behavior remains unchanged. This is a
        # layout unit positive, not a newly signed literary artifact.
        explicit = copy.deepcopy(review); explicit["review_scope"]["current_route_only_items"] = []
        record = next(row for row in review["item_reviews"] if row["item_id"] == positives[0]["item_id"])
        assert original_helper(producer, explicit, record, record["item_id"], context) == P._m3_package_inherited_review_reason(producer, explicit, record, record["item_id"], context)

    for path, digest in failure["formal_after"].items():
        assert hashlib.sha256(read(ROOT / path)).hexdigest().upper() == digest
    assert hashlib.sha256(read(ROOT / "scripts/novel_pipeline.py")).hexdigest().upper() == BASE
    for logical in ("scripts/pipeline_governance.py", "scripts/m3_m2_validation_reuse.py", "AGENTS.md", "data/governance/schema.md", "docs/editorial/codex-governance.md"):
        read(ROOT / logical)
    result = dict(base_raw_sha256=BASE, candidate_LF_sha256=hashlib.sha256(candidate.encode()).hexdigest().upper(), modified_functions=modified, original_failure=dict(errors=len(failure["exception_report"]["errors"]), warnings=len(failure["exception_report"]["warnings"]), formal_21_unchanged=True), selected_real_receipt_outputs=selected, positives=positives, negatives=negatives, explicit_empty_legacy_slot_preserved=True, source_prechecks=0, guards=0, full_QA=0, assemblies=0, formal_writes=0)
    save("results.json", result)
    save("input-locks.json", dict(schema_version=1, scope="direct exact failure, selected P/C/A and bounded review interface inputs only", files=sorted(READS.values(), key=lambda row:row["path"])))
    report = f'''# 八源M3当前C继承理由：最小布局修复

执行者 `/root/m3_install_compatibility_independent_sol`；GPT-6.1 Sol／xhigh／ordinary。正式写入者仍只有根。本目录不是文学接受或安装证明。

## 实际首因与真实处分

第二次标准M3在正式写前失败：771 errors／2591 warnings；准确失败原件719C611F…F3DE不复制。8条当前C理由接口失败，761条REND scope和2个总错为两新包接口未导出后的级联；16/18其它包已过，本次不重复其验证。21正式文件前／后／现同hash。

两新C确有独立逐项accepted推荐、完整未变P/C/A继承basis、准确当前P及旧C/A同号指针；scope的inherited_review明确保全部原判断／用途／声音／限制／作者／未决且不冒新读。当前真实A逐条accepted并有明确reason。本人完整读当前相关C/A可读报告与读域，定点读8继承项和2真变化项及当前相关P绑定，不重做761项文学审理。

现成 `_m3_package_inherited_review_reason` 的唯一直接阻点是两C未包含旧cultural格式的`current_route_only_items`。该布局只声明`current_source_successor_scope`，并非C无理由。基底原helper对实际8条全部None；候选均返回C已锁原文，不生成理由。

## 最小代码

基底raw `{BASE}`；候选LF `{result['candidate_LF_sha256']}`。只改该已有helper：仅“缺键”、P source scope为非空无重复string列表且与已验context.changed_item_ids精确同集时，将遗漏route-only槽读为无route-only。显式null／坏shape／非空仍拒。原C变化集合、整包/继承计数、item不在变化集、accepted推荐、精确basis、完整P条目相等及逐项P指针全部不变。旧显式空槽行为不变；不改outer validator、assembler、source/M2/proof/author reader或接受状态。

## 实测与边界

准确当前6份P/C/A及6份真实直接前代输出经过现成selected receipt reader；实际2包继承context由原有严格函数重建。8条正向全部回到准确包级原理由，当前A及旧C/A精确指针逐一核合。{len(negatives)}个反例全部拒，包括缺source scope／错集／重复／空／坏shape，显式null／坏／非空route，错C集／计数／无理由／错推荐basis／坏P指针／真P内容变更，103及2029不能借继承，坏原件hash／错实际历史receipt。保原前次manifest/history/author/proof通过范围，不冒本次重复验证。

没有大源/M1前检、guard、完整包QA、nomenclature、assemble、正式写或Git。直接helper正向不是完整标准安装成功；需不同真实技术者窄核后由根决定接入及唯一标准重试。没有新字段、锁稿改写、表复制或文学判断回填。
'''
    (HERE / "REPORT.md").write_text(report, encoding="utf-8", newline="\n")
    outputs = []
    for path in sorted(HERE.iterdir()):
        if path.is_file() and path.name != "output-locks.json":
            raw = path.read_bytes(); outputs.append(dict(path=path.relative_to(ROOT).as_posix(), sha256=hashlib.sha256(raw).hexdigest().upper(), bytes=len(raw)))
    save("output-locks.json", dict(schema_version=1, scope="private one-helper patch and bounded actual eight-interface technical tests; no literary or installation acceptance", files=outputs))
    for name in ("REPORT.md", "candidate.patch", "results.json", "input-locks.json", "output-locks.json"):
        path=HERE/name; print(json.dumps(dict(path=path.relative_to(ROOT).as_posix(),sha256=hashlib.sha256(path.read_bytes()).hexdigest().upper())))
    print(json.dumps(dict(positive_count=len(positives), negative_count=len(negatives), input_count=len(READS), output_count=len(outputs))))

if __name__ == "__main__": main()
