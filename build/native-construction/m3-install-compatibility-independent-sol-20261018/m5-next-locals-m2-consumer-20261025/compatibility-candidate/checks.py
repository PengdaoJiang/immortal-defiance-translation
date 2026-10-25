"""Exact real local helpers and isolated existing consumer branches, no stage QA."""
import ast
import copy
import json
import sys
import types
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
from edits import ROOT, CODE, build, diff, sha
import probe

RESULTS = []


def record(name, passed, detail=None):
    value = {"name":name, "passed":bool(passed), "detail":detail}
    RESULTS.append(value)
    if not passed:
        filename="failed-checks.json" if not (HERE/"failed-checks.json").exists() else "failed-checks-"+datetime.now(timezone.utc).strftime("%H%M%S%f")+".json"
        (HERE / filename).write_text(json.dumps(RESULTS,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        raise AssertionError(name)


def main():
    started = datetime.now(timezone.utc).isoformat()
    before, after = build()
    module = types.ModuleType("next_locals_consumer_candidate")
    module.__file__ = str(CODE)
    sys.modules[module.__name__] = module
    exec(compile(after, str(CODE), "exec"), module.__dict__)
    p = module
    groups, tables, items, sources, receipts = probe.load()
    by_group = {g["item_ids"][0]:g for g in groups}
    real_p = probe.doc(ROOT / "data/nomenclature/discovery/attempts/m2-next-locals-successor-20261025/producer.json")
    additions = set(real_p["changed_scope"]["new_item_ids"])
    failure = probe.doc(ROOT / "build/native-construction/root-cultural-transfer-correction-20261018/m5-next-locals-m2-standard-install-20261025.json")
    protected = {path:sha((ROOT/path).read_bytes()) for path in failure["before"]}
    protected["scripts/novel_pipeline.py"] = sha(CODE.read_bytes())
    root_after = HERE.parent
    parent_locks = probe.doc(root_after / "output-locks.json")
    frozen_parent = {row["path"]:sha((ROOT/row["path"]).read_bytes()) for row in parent_locks["files"]}
    record("patch_exact_and_syntax", (HERE/"candidate.patch").read_text(encoding="utf-8")==diff())
    old_tree,new_tree=ast.parse(before),ast.parse(after)
    record("all_non_target_module_AST_unchanged", all(ast.dump(a)==ast.dump(b)
        for a,b in zip(old_tree.body,new_tree.body,strict=True)
        if not (isinstance(a,ast.FunctionDef) and a.name=="_validate_m2_external_inherited_chain")))
    selected_calls=[]
    select_real=p._pipeline_governance.validate_selected_task_receipts
    def observe_selection(ids, **kw):
        result=select_real(ids,**kw)
        selected_calls.append({"ids":list(ids),"registry":kw.get("receipt_path").relative_to(ROOT).as_posix(),
            "valid":result["valid"],"output_scope":result.get("output_scope"),
            "validated_output_receipt_ids":result.get("validated_output_receipt_ids"),"errors":result["errors"]})
        return result
    def call(group, table_values=None, source_values=None):
        return p._validate_m2_external_inherited_chain(group,item_owners=items,tables=table_values or tables,
            source_metadata=source_values or sources,
            evidence_refs={(r["path"],r["sha256"]) for r in group["evidence"]},
            group_anchors={r["anchor"]:r["sha256"] for r in group["local_anchors"]},
            receipts=receipts,actual_addition_ids=additions)
    def reproject(group, table_values=None):
        for member in group["inherited_chain"]["members"]:
            member["projection_sha256"] = p.canonical_payload_sha256(p._m2_external_inherited_member_projection(
                group,member,tables=table_values or tables,source_metadata=sources))
    def rejected(name, group, table_values=None, expected=None):
        members,errors=call(group,table_values)
        record(name,not members and bool(errors) and (expected is None or any(expected in error for error in errors)),errors)
    with mock.patch.object(p._pipeline_governance,"validate_selected_task_receipts",side_effect=observe_selection):
        for group in groups:
            if not group.get("inherited_chain"):
                continue
            members,errors=call(group)
            record("actual_"+group["group_id"],not errors and set(members)==set(group["item_ids"]),errors)
        ap=by_group["NOM-003412"]
        # Keep the A's direct lock, but remove the declared P/C route to the
        # output manifest: A-only evidence must not become reviewed scope.
        bad=copy.deepcopy(ap)
        bad["inherited_chain"]["attachments"][0]["locked_by"]=copy.deepcopy(bad["inherited_chain"]["adjudication"]["artifact"])
        rejected("AP_A_only_output_manifest_scope_reject",bad,expected="outside the original reviewed chain")
        bad=copy.deepcopy(ap)
        bad["inherited_chain"]["members"][0]["reviewed_scope"]["sha256"]="0"*64
        rejected("AP_exact_scope_hash_drift_reject",bad,expected="scope text hash")
        bad=copy.deepcopy(ap)
        bad["inherited_chain"]["producer"]["task_id"]="/root/not_the_original_author"
        rejected("AP_wrong_original_author_reject",bad,expected="producer task")
        bad=copy.deepcopy(ap)
        bad["inherited_chain"]["attachments"][3]["artifact"]["sha256"]="0"*64
        rejected("AP_declared_attachment_drift_reject",bad,expected="attachment")

        # The actual fallback statement, isolated with actual declared lock
        # data, tests exact path/hash/identity/uniqueness without counterfeit P/C/A.
        func=next(n for n in new_tree.body if isinstance(n,ast.FunctionDef) and n.name=="_validate_m2_external_inherited_chain")
        branch=next(n for n in ast.walk(func) if isinstance(n,ast.If) and ast.unparse(n.test)=="parent_key in scope_refs")
        block=compile(ast.fix_missing_locations(ast.Module(body=copy.deepcopy(branch.orelse),type_ignores=[])),str(CODE),"exec")
        chain=ap["inherited_chain"]
        lock_ref=chain["attachments"][0]["artifact"]
        target=chain["members"][0]["reviewed_scope"]["artifact"]
        lock_doc=probe.doc(ROOT/lock_ref["path"])
        scope_key=(lock_ref["path"],lock_ref["sha256"])
        def reachable(value, initial=True):
            scope_refs={scope_key} if initial else set()
            env={"scope_refs":scope_refs,"locked_texts":{scope_key:json.dumps(value,ensure_ascii=False)},
                "producer_task":chain["producer"]["task_id"],"ref":target,"key":(target["path"],target["sha256"]),"json":json}
            exec(block,env)
            return env["key"] in scope_refs
        record("AP_exact_P_C_output_entry_positive",reachable(lock_doc))
        for label,mutator in (
            ("wrong_identity",lambda d:d.update(producer_task_id="/root/not_the_producer")),
            ("wrong_path",lambda d:d["outputs"][1].update(path="build/not-the-declared-path.jsonl")),
            ("wrong_hash",lambda d:d["outputs"][1].update(sha256="0"*64)),
            ("duplicate_path",lambda d:d["outputs"].append(copy.deepcopy(d["outputs"][1]))),
        ):
            mutated=copy.deepcopy(lock_doc);mutator(mutated)
            record("AP_output_entry_"+label+"_reject",not reachable(mutated))
        record("AP_unreachable_manifest_reject",not reachable(lock_doc,False))

        jimie=by_group["NOM-003417"]
        for label,change in (
            ("absent_exact_literal",lambda m:m["reviewed_scope"].update(original_member_token="寂灭境")),
            ("wrong_scope_hash",lambda m:m["reviewed_scope"].update(sha256="0"*64)),
            ("wrong_line",lambda m:m["reviewed_scope"].update(start_line=98,end_line=98)),
            ("out_of_scope",lambda m:m["reviewed_scope"]["artifact"].update(path=chain["producer"]["artifact"]["path"],sha256=chain["producer"]["artifact"]["sha256"])),
        ):
            mutated=copy.deepcopy(jimie);change(mutated["inherited_chain"]["members"][0]);reproject(mutated)
            rejected("CJK_"+label+"_reject",mutated)
        # Exactly the unchanged outer PROJECT record guard. Literal navigation
        # alone can match a shorter Chinese sequence but never reuses this A.
        outer=next(n for n in new_tree.body if isinstance(n,ast.FunctionDef) and n.name=="validate_m2_external_project_artifacts")
        record_if=next(n for n in ast.walk(outer) if isinstance(n,ast.If) and 'judgment[\'record_sha256\']' in ast.unparse(n.test))
        outer_block=compile(ast.fix_missing_locations(ast.Module(body=[copy.deepcopy(record_if)],type_ignores=[])),str(CODE),"exec")
        current_c=probe.doc(ROOT/receipts["by_id"]["RCP-20261025-7732"]["output_path"])
        current_a=probe.doc(ROOT/receipts["by_id"]["RCP-20261025-7733"]["output_path"])
        short=copy.deepcopy(jimie);short["inherited_chain"]["members"][0]["reviewed_scope"]["original_member_token"]="寂灭";reproject(short)
        _,errors=call(short)
        record("CJK_short_literal_is_navigation_not_segmentation",not errors,errors)
        for current,field,disposition in ((current_c,"group_reviews","pass"),(current_a,"group_adjudications","accepted")):
            judgment=next(r for r in current[field] if r["group_id"]==jimie["group_id"])
            for changed_group,label in ((jimie,"unchanged"),(short,"changed_literal_prefix")):
                env={"gid":jimie["group_id"],"groups":{jimie["group_id"]:p.canonical_payload_sha256(changed_group)},
                    "seen":set(),"judgment":judgment,"disposition":disposition,"PipelineError":p.PipelineError}
                try:
                    exec(outer_block,env)
                    passed=True
                except p.PipelineError:
                    passed=False
                record("actual_"+field+"_"+label+"_record_guard",passed==(label=="unchanged"))
        token_if=next(n for n in ast.walk(func) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="cjk_literal" for t in n.targets))
        # Non-CJK tokens continue through the exact original regex; its AST is
        # still visible in the candidate source and checked here in context.
        token_loop=next(n for n in ast.walk(func) if isinstance(n,ast.For) and ast.unparse(n.target)=="token")
        token_block=compile(ast.fix_missing_locations(ast.Module(body=[copy.deepcopy(token_loop)],type_ignores=[])),str(CODE),"exec")
        for token,text,accepted in (("E27","E27",True),("E27","E270",False),("寂灭界","寂灭界本体",True),("寂滅界","寂灭界本体",False)):
            env={"tokens":[token],"scope":{"original_member_token":token},"selected":text,"boundary":r"[\w-]","re":p.re,"PipelineError":p.PipelineError}
            try:exec(token_block,env);passed=True
            except p.PipelineError:passed=False
            record("literal_"+token+"_in_"+text,passed==accepted)

        honger=by_group["NOM-000199"]
        for field,value in (("notes","changed Chinese note"),("item_id","NOM-003418"),
            ("review_receipt_id","RCP-20261025-7732"),("status","superseded")):
            altered=copy.deepcopy(tables)
            row=next(r for r in altered["name-analysis"] if r["name_analysis_id"]=="NAME-000996")
            row[field]=value
            mutated=copy.deepcopy(honger);reproject(mutated,altered)
            rejected("NAME_"+field+"_drift_reject",mutated,altered)
        mutated=copy.deepcopy(honger)
        mutated["inherited_chain"]["members"][0]["name_analysis_ids"]*=2
        reproject(mutated)
        rejected("NAME_duplicate_member_reject",mutated)
        mutated=copy.deepcopy(by_group["NOM-003418"])
        mutated["inherited_chain"]["members"][0]["name_analysis_ids"]=["NAME-001308"]
        reproject(mutated)
        rejected("new_proposed_NAME_without_old_signed_witness_reject",mutated,expected="accepted M2 witness")
        with mock.patch.object(p,"_m2_external_name_witness",side_effect=p.PipelineError("test: no valid accepted witness")):
            rejected("NAME_witness_failure_closed",honger,expected="no valid accepted witness")

    record("all_actual_NAME_selections_real_official_selected_three",bool(selected_calls) and all(
        r["valid"] and r["registry"]=="data/governance/task-receipts.tsv" and len(r["ids"])==3
        and set(r["ids"])==set(r["validated_output_receipt_ids"]) for r in selected_calls),selected_calls)
    record("formal_24_plus_code_unchanged",protected=={path:sha((ROOT/path).read_bytes()) for path in protected})
    record("original_diagnostic_frozen_seven_outputs_unchanged",frozen_parent=={path:sha((ROOT/path).read_bytes()) for path in frozen_parent})
    result={"started_at":started,"finished_at":datetime.now(timezone.utc).isoformat(),"base_raw":sha(CODE.read_bytes()),
        "candidate_LF":sha(after.encode()),"scope":"eight real local helper positives, real current NAME witness and finite isolated strict branches; no full validator/guard/transaction or new acceptance",
        "passed":sum(r["passed"] for r in RESULTS),"failed":sum(not r["passed"] for r in RESULTS),"checks":RESULTS}
    (HERE/"results.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({k:v for k,v in result.items() if k!="checks"},ensure_ascii=False))


if __name__=="__main__":main()
