"""Independent finite generated-source increment; no earlier full suite replay."""
from pathlib import Path
import ast
import difflib
import hashlib
import json
import sys
from unittest import mock

sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
ROOT=next(parent for parent in HERE.parents if (parent/"project.json").is_file())
AUTHOR=ROOT/"build/native-construction/m3-install-compatibility-independent-sol-20261018/m5-eight-source-m2-generated-evidence-20261023"
sys.path.insert(0,str(AUTHOR))
READS={}
def read(path):
    raw=path.read_bytes(); key=path.relative_to(ROOT).as_posix()
    item=dict(path=key,sha256=hashlib.sha256(raw).hexdigest().upper(),bytes=len(raw))
    assert key not in READS or READS[key]==item,"input drift: "+key
    READS[key]=item
    return raw
def doc(path): return json.loads(read(path))
def save(name,value): (HERE/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+"\n",encoding="utf-8",newline="\n")
def main():
    for name,expected in {
        "REPORT.md":"8B8FD430F7E6286D2A03471295769411B8D374D109924F42397AB6DB8A1DFFBC",
        "input-locks.json":"FCA83166AEAC45CC9FB476BE41F2B4965DC40917767908383466482792695A45",
        "output-locks.json":"506F4E62E2E211AF35A5D7611A534AAA1A71DE958A314074DD863300C91E1919",
        "candidate.patch":"7124F4E0454F9599039D1A74BE1C6FC7317D605BF3F4D61548DF68005DE4A291",
    }.items(): assert hashlib.sha256(read(AUTHOR/name)).hexdigest().upper()==expected
    locks=doc(AUTHOR/"output-locks.json")
    for entry in locks["files"]:
        raw=read(ROOT/entry["path"])
        assert hashlib.sha256(raw).hexdigest().upper()==entry["sha256"] and len(raw)==entry["bytes"]
    formal=read(ROOT/"scripts/novel_pipeline.py")
    import candidate_loader as loader
    before,candidate=loader.candidate_source()
    assert hashlib.sha256(candidate.encode()).hexdigest().upper()=="90BEB32F724C37F24DB3287D775D25FAC19ED4B797B8A8DC72873E6370993614"
    expected="".join(difflib.unified_diff(before.splitlines(True),candidate.splitlines(True),fromfile="a/scripts/novel_pipeline.py",tofile="b/scripts/novel_pipeline.py"))
    assert expected.encode()==read(AUTHOR/"candidate.patch")
    # Finite hash enumeration, unchanged methods, only its HERE assignment is
    # redirected to the independent output directory before executing main.
    tree=ast.parse(read(AUTHOR/"enumerate_inputs.py").decode("utf-8-sig"))
    tree.body=[node for node in tree.body if not (isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="HERE" for t in node.targets))]
    enumeration_env=dict(__name__="independent_generated_enumeration",__file__=str(AUTHOR/"enumerate_inputs.py"),HERE=HERE)
    exec(compile(tree,str(AUTHOR/"enumerate_inputs.py"),"exec"),enumeration_env,enumeration_env)
    enumeration_env["main"]()
    enumeration=json.loads((HERE/"enumeration.json").read_bytes())
    assert enumeration["groups"]==2156 and enumeration["unique_group_migration_references"]==276
    assert len(enumeration["direct_drift"])==3
    assert {r["path"]:r["uses"] for r in enumeration["direct_drift"]}=={
        "build/zh-critical.txt":443,"build/manifests/paragraphs.jsonl":480,"build/manifests/source-units.jsonl":328}
    # Exact frozen complete test source. Redirect output HERE only; no tests,
    # validators, chain decisions or reference byte contents are substituted.
    tree=ast.parse(read(AUTHOR/"checks-complete.py").decode("utf-8-sig"))
    for node in tree.body:
        if isinstance(node,ast.ImportFrom) and node.module=="candidate_loader": node.names=[a for a in node.names if a.name!="HERE"]
    env=dict(__name__="independent_generated_interfaces",__file__=str(AUTHOR/"checks-complete.py"),HERE=HERE)
    exec(compile(tree,str(AUTHOR/"checks-complete.py"),"exec"),env,env)
    p=env["P"]
    real_proof=p._m2_source_old_read_bindings
    observed=[]
    def observed_proof(*args,**kwargs):
        # Existing receipt reuse is bounded to this single synchronous proof.
        # It ends before any historical/post-registry read view is entered.
        with p._pipeline_governance.receipt_validation_context():
            result=real_proof(*args,**kwargs)
        observed.append(dict(domain=len(result[0]),old_critical=result[2]))
        return result
    original_open=Path.open
    with mock.patch.object(p,"_m2_source_old_read_bindings",side_effect=observed_proof): env["main"]()
    complete=json.loads((HERE/"results-complete.json").read_bytes())
    assert complete["all_negatives_rejected"] and complete["actual_old7404_context"]["accepted_M2_A"]=="RCP-20261018-7406"
    assert complete["post_registry_check"]["proof_calls"]==1
    assert len(observed)==3 and all(r["domain"]==10 for r in observed)
    assert Path.open is original_open
    assert read(ROOT/"scripts/novel_pipeline.py")==formal
    for source_reads in (enumeration_env["READS"],env["READS"]):
        for key,entry in source_reads.items():
            if key.startswith(HERE.relative_to(ROOT).as_posix()+"/"): continue
            assert key not in READS or READS[key]==entry
            READS[key]=entry
    for key,entry in READS.items(): assert hashlib.sha256((ROOT/key).read_bytes()).hexdigest().upper()==entry["sha256"],key
    result=dict(reviewer_task_id="/root/m3_final_delivery_verification_sol",candidate_LF_sha256=hashlib.sha256(candidate.encode()).hexdigest().upper(),
        author_outputs_verified=len(locks["files"]),exact_patch_reconstructed=True,
        enumeration=dict(groups=2156,unique_refs=276,drifting_classes=3,other_refs_hash_equal=273,generated_uses=dict(complete["exact_generated_evidence_reads"])),
        source_proof_calls_by_interface=observed,real_current_and_old_projection_checks=True,
        negative_cases=len(complete["negatives"]),all_negatives_rejected=True,
        actual_old_context=complete["actual_old7404_context"],post_registry=complete["post_registry_check"],
        source_guards_and_other_validators_unchanged=True,previous_critical_21_groups_eight_negatives_and_29_suite_not_replayed=True,
        real_M2_transaction_success_not_claimed=True,formal_QA_guard_assembly_Git_or_writes=False)
    save("review-results.json",result);save("test-inputs.json",dict(files=list(READS.values())))
    print(json.dumps(result,ensure_ascii=False,indent=2),flush=True)

if __name__=="__main__":main()
