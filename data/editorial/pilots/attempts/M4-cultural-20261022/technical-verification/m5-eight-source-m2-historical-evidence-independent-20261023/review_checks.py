"""Independent historical-evidence reader check, including a read-only post view."""
from pathlib import Path
import ast
import copy
import csv
import difflib
import hashlib
import io
import json
import sys
from contextlib import contextmanager
from unittest import mock

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = next(parent for parent in HERE.parents if (parent / "project.json").is_file())
AUTHOR = ROOT / "build/native-construction/m3-install-compatibility-independent-sol-20261018/m5-eight-source-m2-historical-evidence-20261023"
sys.path.insert(0, str(AUTHOR))
REAL_OPEN, REAL_READ = Path.open, Path.read_bytes
READS = {}
def read(path):
    raw = REAL_READ(path)
    key = path.relative_to(ROOT).as_posix()
    item = dict(path=key, sha256=hashlib.sha256(raw).hexdigest().upper(), bytes=len(raw))
    assert key not in READS or READS[key] == item, "input changed: " + key
    READS[key] = item
    return raw
def doc(path): return json.loads(read(path))
def rows(raw): return list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig")), delimiter="\t"))
def raw_json(value): return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode()
def save(name,value): (HERE/name).write_bytes(raw_json(value))
@contextmanager
def read_view(mapping):
    view={path.resolve():raw for path,raw in mapping.items()}
    def opened(path,mode="r",buffering=-1,encoding=None,errors=None,newline=None):
        raw=view.get(path.resolve())
        if raw is None: return REAL_OPEN(path,mode,buffering=buffering,encoding=encoding,errors=errors,newline=newline)
        if mode not in {"r","rt","rb"}: raise AssertionError("post-view inputs are read-only")
        return io.BytesIO(raw) if "b" in mode else io.StringIO(raw.decode(encoding or "utf-8",errors=errors or "strict"),newline=newline)
    with mock.patch.object(Path,"open",opened): yield

def main():
    for name,expected in {
        "REPORT.md":"562F3D0A7C5B56E0EE12975E128B047825F3A46286C0B7E60CDB061FA4DA33D7",
        "candidate.patch":"2896A77560A5C3487538A65F9A80E37580BED3E8B086E1A90439F7E56D4B0464",
    }.items(): assert hashlib.sha256(read(AUTHOR/name)).hexdigest().upper()==expected
    locks=doc(AUTHOR/"output-locks.json")
    for item in locks["files"]:
        raw=read(ROOT/item["path"])
        assert hashlib.sha256(raw).hexdigest().upper()==item["sha256"] and len(raw)==item["bytes"]
    formal_code=read(ROOT/"scripts/novel_pipeline.py")
    import candidate_loader as loader
    before,candidate=loader.candidate_source()
    assert hashlib.sha256(candidate.encode()).hexdigest().upper()=="D39FC18368DA0449B9113A4461F8FC8AEAC78BD3BF8F96964D5D792877F7728E"
    patch="".join(difflib.unified_diff(before.splitlines(True),candidate.splitlines(True),fromfile="a/scripts/novel_pipeline.py",tofile="b/scripts/novel_pipeline.py"))
    assert patch.encode()==read(AUTHOR/"candidate.patch")
    def nodes(source): return {n.name:ast.dump(n,include_attributes=False) for n in ast.parse(source).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
    old,new=nodes(before),nodes(candidate)
    assert sorted(k for k in old if old[k]!=new.get(k))==["validate_m2_external_screening","validate_nomenclature"]
    assert sorted(set(new)-set(old))==["_m2_screening_evidence_reader"]
    # Redirect only author's output HERE; do not edit the locked test source.
    tree=ast.parse(read(AUTHOR/"checks.py").decode("utf-8-sig"))
    for node in tree.body:
        if isinstance(node,ast.ImportFrom) and node.module=="candidate_loader": node.names=[a for a in node.names if a.name!="HERE"]
    env=dict(__name__="independent_historical_reader",__file__=str(AUTHOR/"checks.py"),HERE=HERE)
    exec(compile(tree,str(AUTHOR/"checks.py"),"exec"),env,env)
    p=env["P"]
    if "--post-only" not in sys.argv:
        with p._pipeline_governance.receipt_validation_context(): env["main"]()
    else:
        # Resume after a private checker assertion, not a reusable proof cache.
        # The post-view receives a fresh reader, receipts and full real proof.
        for item in doc(HERE/"read-inputs.json")["files"]:
            assert hashlib.sha256(read(ROOT/item["path"])).hexdigest().upper()==item["sha256"]
    pre=doc(HERE/"results.json")
    READS.pop((HERE/"results.json").relative_to(ROOT).as_posix(),None)
    assert len(pre["proof_calls"])==1 and pre["historical_evidence_count"]==443
    assert len(pre["actual_21_inherited_groups"])==21 and len(pre["negatives"])==8
    for item in env["READS"].values():
        assert item["path"] not in READS or READS[item["path"]]==item
        READS[item["path"]]=item

    candidate_root=env["CANDIDATE"]
    manifest=doc(candidate_root/"nomenclature/manifest.json")
    screening=doc(ROOT/manifest["screening_evidence"]["path"])
    registry_raw=read(candidate_root/"task-receipts.tsv")
    registry_before=read(p.TASK_RECEIPTS_PATH)
    receipts=p.validate_task_receipts(candidate_root/"task-receipts.tsv")
    assert receipts["valid"],receipts["errors"]
    _,_,_,_,corpus,critical=p._current_corpus_for_assembly()
    owners={row["item_id"]:row for row in rows(read(candidate_root/"nomenclature/items.tsv"))}
    count=len(p.m2_external_input_census(owners))
    chain=p.resolve_accepted_receipt_scope(receipts,stage="M2",scope_id="PROJECT")
    aid=chain["adjudication_receipt_id"];cid=receipts["by_id"][aid]["review_of_receipt_id"];pid=receipts["by_id"][cid]["review_of_receipt_id"]
    producer=doc(ROOT/receipts["by_id"][pid]["output_path"])
    provisional=p.m2_nomenclature_snapshot_document({"acceptance_profile":p.M2_EXTERNAL_PROFILE,
        "external_screening":{"input_total":count,"screening_sha256":manifest["screening_evidence"]["sha256"],"prior_snapshot":screening["prior_snapshot"]},
        "chinese_projection_sha256":producer["chinese_projection_sha256"],"item_count":len(owners)},critical,
        producer_receipt_id=pid,review_receipt_id=cid,adjudication_receipt_id=aid,dossier_path=receipts["by_id"][pid]["output_path"])
    # Pure existing payload projections only. No validation or assembly result
    # is replaced. These bytes are a private hypothetical post-write read view.
    originals,candidates=p._m2_signed_successor_inputs(receipts["by_id"][pid],provisional,candidate_root)
    signed_input=doc(ROOT/producer["input_manifest"]["path"])
    signed_candidates=signed_input["candidate_files"]
    # The signed declaration has 11 files: the existing resolver returns 10
    # install-table inputs; input-dispositions is separately locked screening.
    assert len(originals)==24 and len(candidates)==10 and len(signed_candidates)==11
    declared={row["path"]:row["sha256"] for row in signed_candidates}
    assert set(declared)=={path.relative_to(ROOT).as_posix() for path in candidates}|{manifest["screening_evidence"]["path"]}
    assert declared[manifest["screening_evidence"]["path"]]==manifest["screening_evidence"]["sha256"]
    mapping={p.NOMENCLATURE_DIR/f"{name}.tsv":read(candidate_root/f"nomenclature/{name}.tsv") for name in p.NOMENCLATURE_TABLE_SCHEMAS}
    mapping.update({p.NOMENCLATURE_MANIFEST_PATH:read(candidate_root/"nomenclature/manifest.json"),p.RESEARCH_SOURCES_PATH:read(candidate_root/"research/sources.tsv"),
        p.TASK_RECEIPTS_PATH:registry_raw,p.M2_NOMENCLATURE_SNAPSHOT_PATH:raw_json(provisional)})
    stale=p._m3_successor_control_payloads(originals)
    gate=json.loads(stale[p.GATE_PATH])
    gate["artifact_locks"]["chinese_nomenclature_research_completed"]=[dict(path=p.M2_NOMENCLATURE_SNAPSHOT_PATH.relative_to(ROOT).as_posix(),sha256=p.sha256_bytes(mapping[p.M2_NOMENCLATURE_SNAPSHOT_PATH])),screening["prior_snapshot"]]
    stale[p.GATE_PATH]=raw_json(gate)
    mapping.update(stale)
    # Exactly the existing stage-owned NAME splice used by the transaction.
    before_names=rows(read(p.NOMENCLATURE_DIR/"name-analysis.tsv"))
    after_names=rows(read(candidate_root/"nomenclature/name-analysis.tsv"))
    name_witness=p._m2_external_name_witness(snapshot_path=p.M2_NOMENCLATURE_SNAPSHOT_PATH,receipts=p.validate_task_receipts())
    splice=p._m2_successor_name_splice(before_names,name_witness,after_names)
    mapping[p.NOMENCLATURE_DIR/"name-analysis.tsv"]=p._tsv_rows_text(p.NOMENCLATURE_TABLE_SCHEMAS["name-analysis"],splice).encode()
    physical_before={path:read(path) if path.is_file() else None for path in mapping}
    changed_current=[path.relative_to(ROOT).as_posix() for path,raw in mapping.items() if physical_before[path]!=raw]
    historical=[ref for g in screening["dispositions"] for ref in g["evidence"] if ref["path"]=="build/zh-critical.txt"]
    proof_calls=[]
    real_proof=p._m2_source_old_read_bindings
    def counted(*args,**kwargs):
        value=real_proof(*args,**kwargs)
        proof_calls.append(dict(old_critical=value[2],domain=len(value[0])))
        return value
    print("Independent post-write read view: real new chain and unchanged full proof",flush=True)
    original_open=Path.open
    with read_view(mapping),p._pipeline_governance.receipt_validation_context():
        current_receipts=p.validate_task_receipts()
        assert current_receipts["valid"],current_receipts["errors"]
        read_evidence,verify=p._m2_screening_evidence_reader(corpus,critical,manifest,screening,current_receipts,input_count=count,item_count=len(owners))
        with mock.patch.object(p,"_m2_source_old_read_bindings",side_effect=counted):
            paths=[read_evidence(ref) for ref in historical]
            verify()
        assert len(proof_calls)==1 and len(set(paths))==1
        assert p.sha256_bytes(paths[0].read_bytes())==historical[0]["sha256"]
        assert read_evidence(dict(path="build/zh-critical.txt",sha256=critical))==(ROOT/"build/zh-critical.txt").resolve()
    assert Path.open is original_open
    for path,raw in physical_before.items(): assert (REAL_READ(path) if path.is_file() else None)==raw
    assert read(p.TASK_RECEIPTS_PATH)==registry_before
    assert read(ROOT/"scripts/novel_pipeline.py")==formal_code
    # A fresh closure must not inherit the prior closure's proof permission.
    fresh,_=p._m2_screening_evidence_reader(None,critical,manifest,screening,receipts,input_count=count,item_count=len(owners))
    try: fresh(historical[0])
    except p.PipelineError: pass
    else: raise AssertionError("proof leaked into a different invocation")
    summary=dict(candidate_LF_sha256=p.sha256_bytes(candidate.encode()),author_outputs_verified=len(locks["files"]),
        pre_state=dict(historical_refs=443,proof_calls=1,inherited_groups=21,negative_cases=8),
        post_view=dict(test_only=True,real_new_PROJECT_ids=[pid,cid,aid],signed_predecessors=len(originals),signed_candidate_files=len(signed_candidates),resolved_install_files=len(candidates),
            changed_formal_read_paths=changed_current,source_old_proof_calls=proof_calls,historical_refs=len(paths),
            current_B180_still_direct=True,locked_originals_not_live_prestate=True),
        invocation_cache_is_not_shared=True,path_open_restored=True,all_physical_files_unchanged=True,
        full_QA_guard_build_or_assembly=False,new_M2_transaction_success_not_claimed=True)
    save("review-results.json",summary)
    save("test-inputs.json",dict(files=list(READS.values())))
    print(json.dumps(summary,ensure_ascii=False,indent=2),flush=True)

if __name__=="__main__": main()
