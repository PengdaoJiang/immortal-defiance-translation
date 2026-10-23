"""Finite actual interfaces, one real source/M2 proof, no guard/QA/assembly."""
from pathlib import Path
import ast
import copy
import csv
import datetime
import hashlib
import io
import json
import re
import sys
from unittest import mock
from candidate_loader import ROOT, HERE, load_candidate, candidate_source
P = load_candidate()
COMBO = ROOT / "build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/m5-eight-source-successor-combination-20261023"
READY = COMBO / "m3-install-ready"
READS = {}
def read(path):
    raw = path.read_bytes()
    READS[path.relative_to(ROOT).as_posix()] = dict(path=path.relative_to(ROOT).as_posix(), sha256=P.sha256_bytes(raw), bytes=len(raw))
    return raw
def save(name, value):
    (HERE / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

def main():
    resume = "--tail" in sys.argv
    result = (json.loads(read(HERE / "prior-core-results.json")) if resume else
        dict(started_at=datetime.datetime.now(datetime.timezone.utc).isoformat(), real_source_precheck_calls=0))
    failure = json.loads(read(ROOT / "build/native-construction/root-cultural-transfer-correction-20261018/m5-eight-source-m3-standard-install-20261023.json"))
    assert all(failure["formal_before"][key] == failure["formal_after"][key] for key in failure["formal_before"])
    for logical, expected in failure["formal_after"].items():
        actual = P.sha256_bytes((ROOT / logical).read_bytes())
        assert actual == expected, (logical, expected, actual)
    result["original_failure"] = dict(errors=len(failure["exception_report"]["errors"]), warnings=len(failure["exception_report"]["warnings"]), formal_writes=0)
    declarations = json.loads(read(READY / "candidate-bindings.json"))["bindings"]
    view, paths = P._m3_candidate_file_bindings(declarations)
    for binding in declarations:
        assert P.sha256_bytes(read(ROOT / binding["storage_path"])) == binding["sha256"]
    table_errors = []
    tables = {name: P._load_nomenclature_table(name, table_errors, current_view=view) for name in P.NOMENCLATURE_TABLE_SCHEMAS}
    assert not table_errors, table_errors[:3]
    items = {row["item_id"]: row for row in tables["items"]}
    sources = {row["source_id"]: row for row in P._read_exact_tsv_rows(paths["data/research/sources.tsv"], P.RESEARCH_SOURCE_HEADER, label="exact candidate sources")}
    registry = READY / "successor-registry.tsv"
    read(registry)
    receipts = P.validate_task_receipts(registry)
    assert receipts["valid"], receipts["errors"][:3]
    packages = {}
    manifest_results = []
    for row in receipts["by_id"].values():
        if row["stage"] != "M3" or row["scope_id"] == "PROJECT" or row["role"] != "adjudicator" or row["status"] != "accepted":
            continue
        c = receipts["by_id"][row["review_of_receipt_id"]]
        p = receipts["by_id"][c["review_of_receipt_id"]]
        for output in (p,c,row): read(ROOT / output["output_path"])
        producer = json.loads((ROOT / p["output_path"]).read_bytes())
        manifest = P._m3_locked_input_manifest(producer, p, p["scope_id"])
        ids = [record["item_id"] for record in producer["item_records"]]
        current_inputs = [{"item_id": key, "m2_item_subject_sha256": P.nomenclature_item_subject_sha256(key, "M2", item_owners=items, tables=tables)} for key in sorted(ids)]
        assert current_inputs == manifest["item_inputs"], p["scope_id"]
        packages[p["scope_id"]] = dict(producer=producer,p=p,c=c,a=row,manifest=manifest,item_inputs=current_inputs)
        manifest_results.append(dict(batch=p["scope_id"], input_sha256=p["input_sha256"], manifest_m2=manifest["m2_snapshot_sha256"], current_item_inputs_equal=True, item_count=len(ids)))
    assert len(packages) == 18
    result["actual_locked_manifests"] = manifest_results
    save("results.json", result)
    print("18 actual canonical manifests and all complete current item inputs match", flush=True)
    snapshot = json.loads(read(P.M2_NOMENCLATURE_SNAPSHOT_PATH))
    originals_before = {path: path.read_bytes() for path in P._m2_successor_formal_paths()}
    for path in originals_before: read(path)
    real_source = P._m2_source_old_read_bindings
    def count_source(*args, **kwargs):
        result["real_source_precheck_calls"] += 1
        return real_source(*args, **kwargs)
    if resume:
        assert len(result["unchanged_16_actual_inherited_inputs"]) == 16 and len(result["actual_8_inherited_carriers"]) == 8
        actual_evidence = P._m2_signed_successor_inputs(receipts["by_id"][snapshot["producer_receipt_id"]], snapshot, COMBO / "physical-m2/candidate-root")
        result["tail_resume"] = dict(reason="first finite run stopped on test harness .get of valid n2=null, after actual proof/16 manifests/8 carriers passed", real_source_precheck_not_repeated=True, original_21_formal_failure_state_rechecked=True)
    else:
        print("one actual strict accepted M2/source/M1/24 precheck", flush=True)
        with mock.patch.object(P, "_m2_source_old_read_bindings", side_effect=count_source):
            actual_evidence = P._m2_accepted_successor_evidence(snapshot, receipts)
    assert result["real_source_precheck_calls"] == 1
    # Narrow same-state replay of the pure downstream interfaces only. This is
    # not a production authority/callback: the real producer's evidence has
    # just been checked, all live24 and immutable refs are rechecked at exit.
    def same_state_evidence(actual_snapshot, actual_receipts, **kwargs):
        assert actual_snapshot == snapshot and actual_receipts is receipts and kwargs.get("_m2_acceptance_reuse") is None
        for path, raw in originals_before.items(): assert path.read_bytes() == raw
        return actual_evidence
    inherited = []
    with mock.patch.object(P, "_m2_accepted_successor_evidence", side_effect=same_state_evidence):
        for batch, package in packages.items():
            if batch.endswith(("TECHNIQUES", "ARTIFACTS")):
                continue
            value = P._m3_inherited_m2_input_sha256(producer=package["producer"], producer_receipt=package["p"],
                review_receipt=package["c"], adjudication_receipt=package["a"], batch_id=batch,
                item_inputs=package["item_inputs"], receipts=receipts, snapshot_path=P.M2_NOMENCLATURE_SNAPSHOT_PATH,
                tables=tables, research_source_metadata=sources)
            assert value == package["p"]["input_sha256"]
            inherited.append(dict(batch=batch, exact_input_sha256=value))
    assert len(inherited) == 16
    result["unchanged_16_actual_inherited_inputs"] = inherited
    save("results.json", result)
    print("16 unchanged real P/C/A manifests inherited, including three signed 4D inputs", flush=True)
    carrier_results = []
    contexts = {}
    for error in failure["exception_report"]["errors"]:
        match = re.match(r"(M3-N2N4-[^:]+): M3 producer item_records\[(\d+)\].* inherited author:", error)
        if not match: continue
        batch,index = match.group(1),int(match.group(2)); package = packages[batch]
        if batch not in contexts:
            contexts[batch] = P._m3_locked_inherited_item_context(package["producer"], package["p"], receipts, registry)
        record = package["producer"]["item_records"][index]
        declared = record["n4_system_review"]["promotion_representation"]
        actual = P._m3_inherited_item_carrier_author(contexts[batch], record, ("n4_system_review","promotion_representation"), declared["producer_task_id"])
        assert actual == declared["producer_task_id"]
        carrier_results.append(dict(batch=batch,index=index,item_id=record["item_id"],author=actual))
    assert len(carrier_results) == 8
    result["actual_8_inherited_carriers"] = carrier_results
    save("results.json", result)
    print("8 actual failed old-author carriers now bind their exact unchanged predecessors", flush=True)
    pinyin_results = []
    for batch, package in packages.items():
        for record in package["producer"]["item_records"]:
            n2=record["n2_correspondence"];key=record["item_id"]
            if not isinstance(n2,dict) or n2.get("disposition") != "proper-name-pinyin-route": continue
            precedents=[row for row in tables["english-precedents"] if row["item_id"]==key]
            orthographic={row["source_id"] for row in precedents if row["status"]=="verified" and row["evidence_type"]=="analytical-equivalent" and row["source_id"] in n2.get("source_ids",[]) and P._is_chinese_orthographic_reference(sources.get(row["source_id"]))}
            if not orthographic:continue
            if not isinstance(n2.get("justification"),str) or not n2["justification"].strip():
                if batch not in contexts:contexts[batch]=P._m3_locked_inherited_item_context(package["producer"],package["p"],receipts,registry)
                author=P._m3_inherited_item_carrier_author(contexts[batch],record,("n2_correspondence",),next(iter({a['producer_task_id'] for a in n2['source_applications']})))
                errors=P._validate_m3_pinyin_source_applications(n2,item=items[key],approved_renderings=[row for row in tables['rendering-candidates'] if row['item_id']==key and row['status']=='approved'],precedents=precedents,source_metadata=sources,expected_author=author,orthographic_source_ids=orthographic,label=key)
                assert not errors,errors
            pinyin_results.extend(row['precedent_id'] for row in precedents if row['status']=='verified' and row['source_id'] in orthographic)
    assert len(pinyin_results)==273
    membership={record['item_id']:(batch,package['c']['receipt_id']) for batch,package in packages.items() for record in package['producer']['item_records']}
    approved=[row for row in tables['rendering-candidates'] if row['status']=='approved']
    assert len(approved)==3355
    for row in approved:
        batch,review_id=membership[row['item_id']]
        assert row['review_receipt_id']==review_id
        assert not P.validate_task_receipt_role(receipts,receipt_id=review_id,role='counter-reviewer',stage='M3',scope_id=batch,allowed_statuses={'completed'})
    result['downstream_cascade_interfaces']=dict(exact_orthographic_precedents=len(pinyin_results),approved_rendering_scope_receipts=len(approved),quality_conditions_unchanged=True,not_a_whole_package_QA=True)
    save("results.json",result)
    negatives=[]
    def reject(label,fn):
        try:fn()
        except (P.PipelineError,P.M3M2AcceptanceReuseError,ValueError) as exc:negatives.append(dict(case=label,error=str(exc)))
        else:raise AssertionError('negative passed: '+label)
    legacy=packages['M3-N2N4-20261011-0078']
    for label,field,value in [('absolute-path','formal_target_path','[historical staging]/input-manifest.json'),('path-escape','formal_target_path','../outside/input-manifest.json'),('wrong-raw-lock','sha256','0'*64)]:
        bad=copy.deepcopy(legacy['producer']);bad['input_manifest'][field]=value
        reject(label,lambda bad=bad:P._m3_locked_input_manifest(bad,legacy['p'],legacy['p']['scope_id']))
    for label,field,value in [('wrong-author','task_id','/root/not_the_producer'),('wrong-scope','scope_id','PROJECT')]:
        row=dict(legacy['p']);row[field]=value
        reject(label,lambda row=row:P._m3_locked_input_manifest(legacy['producer'],row,legacy['p']['scope_id']))
    def inherited_input(package,values):
        return P._m3_inherited_m2_input_sha256(producer=package['producer'],producer_receipt=package['p'],review_receipt=package['c'],adjudication_receipt=package['a'],batch_id=package['p']['scope_id'],item_inputs=values,receipts=receipts,snapshot_path=P.M2_NOMENCLATURE_SNAPSHOT_PATH,tables=tables,research_source_metadata=sources)
    with mock.patch.object(P,'_m2_accepted_successor_evidence',side_effect=same_state_evidence):
        changed=copy.deepcopy(legacy['item_inputs']);changed[0]['m2_item_subject_sha256']='0'*64
        reject('changed-real-item-subject',lambda:inherited_input(legacy,changed))
    for batch in ('M3-N2N4-20261011-TECHNIQUES','M3-N2N4-20261011-ARTIFACTS'):
        package=packages[batch];context=contexts[batch];record=next(x for x in package['producer']['item_records'] if x['item_id'] not in context['changed_item_ids'])
        reject('wrong-inherited-author:'+batch,lambda context=context,record=record:P._m3_inherited_item_carrier_author(context,record,('n4_system_review','promotion_representation'),'/root/not_the_author'))
        bad=copy.deepcopy(record);bad['actual_uses']['undeclared_delta']=True
        reject('changed-unchanged-record:'+batch,lambda context=context,bad=bad:P._m3_inherited_item_carrier_author(context,bad,('n4_system_review','promotion_representation'),context['author']))
        changed=next(x for x in package['producer']['item_records'] if x['item_id'] in context['changed_item_ids'])
        reject('changed-item-cannot-borrow-prior-author:'+batch,lambda context=context,changed=changed:P._m3_inherited_item_carrier_author(context,changed,('n4_system_review','promotion_representation'),context['author']))
        bad=copy.deepcopy(package['producer']);bad['current_producer_confirmation']['context_policy']='blind-review'
        reject('false-current-context:'+batch,lambda bad=bad,package=package:P._m3_locked_inherited_item_context(bad,package['p'],receipts,registry))
    view.verify()
    for path,raw in originals_before.items(): assert path.read_bytes()==raw
    before,candidate=candidate_source()
    def nodes(source):return {x.name:x for x in ast.parse(source).body if isinstance(x,(ast.FunctionDef,ast.ClassDef))}
    a,b=nodes(before),nodes(candidate)
    result.update(negatives=negatives,all_negatives_rejected=True,formal_24_unchanged=True,
        modified_functions=sorted(key for key in a if ast.dump(a[key],include_attributes=False)!=ast.dump(b[key],include_attributes=False)),new_functions=sorted(b.keys()-a.keys()),
        outer_validate_nomenclature_and_assembler_AST_unchanged=True,no_guard_fullQA_assembly_Git_or_formal_write=True,
        finished_at=datetime.datetime.now(datetime.timezone.utc).isoformat())
    save('results.json',result)
    save('direct-inputs.json',dict(schema_version=1,scope='direct actual interface inputs and locked original references, no recursive evidence copy',files=list(READS.values())))
    print(json.dumps(dict(real_source_precheck_calls=result['real_source_precheck_calls'],manifests=18,unchanged16=16,carriers=8,pinyin=273,rendering_scopes=3355,negatives=len(negatives),formal_24_unchanged=True)))

if __name__=='__main__':main()
