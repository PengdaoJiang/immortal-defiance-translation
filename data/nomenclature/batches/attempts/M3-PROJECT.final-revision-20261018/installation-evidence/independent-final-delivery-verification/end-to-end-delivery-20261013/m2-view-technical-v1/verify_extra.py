"""Independent checks beyond the proposed test scripts; only local fixture writes."""
import ast
import copy
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[5]
OUT = Path(__file__).resolve().parent
REPRO = OUT/'reproduction'
SOURCE = ROOT/'build/cli-construction/m3-m2-view-boundary-technical-20261013/job-01'
TASK = '/root/m3_final_delivery_verification_sol'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def save(name,obj):
    path=OUT/name
    data=(json.dumps(obj,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode('utf-8')
    if (OUT/'output-locks.json').exists():
        assert path.read_bytes()==data,name
    else:
        path.write_bytes(data)


def main():
    assert sha(SOURCE/'output-locks.json')=='0067B002138A548698A7BEE253B748B9054F2F91EB05228E42F640578C2FAA8C'
    output=json.loads((SOURCE/'output-locks.json').read_text(encoding='utf-8'))
    inputs=json.loads((SOURCE/'input-locks.json').read_text(encoding='utf-8'))
    for row in output['files']:
        assert sha(SOURCE/row['path'])==row['sha256'],row['path']
    for row in inputs['files']:
        assert sha(ROOT/row['path'])==row['sha256'],row['path']
    original=ROOT/'scripts/novel_pipeline.py'
    candidate=REPRO/'candidate/scripts/novel_pipeline.py'
    assert sha(original)=='C1C084B790F4A75990EFA5B9AAC39B3918BD85D989605A63E6317FBB35F87750'
    assert sha(candidate)=='0789F677A4C935DD8348A74A686FD80443F6DF7841F4391DF40FD96480684E18'
    def definitions(path):
        return {node.name:ast.dump(node) for node in ast.parse(path.read_text(encoding='utf-8')).body if isinstance(node,(ast.FunctionDef,ast.ClassDef))}
    old,new=definitions(original),definitions(candidate)
    assert new.keys()-old.keys()=={'_m2_external_accepted_name_view'}
    assert not old.keys()-new.keys()
    assert {key for key in old.keys()&new.keys() if old[key]!=new[key]}=={'validate_nomenclature'}
    spec=importlib.util.spec_from_file_location('independent_boundary_fixture',REPRO/'verify_boundary.py')
    test_module=importlib.util.module_from_spec(spec)
    sys.modules[spec.name]=test_module
    spec.loader.exec_module(test_module)
    p=test_module.load_candidate('independent-extra-path-routing.json')
    receipts=p.validate_task_receipts()
    assert receipts['valid']
    tables=test_module.load_tables(p,test_module.CANDIDATE/'nomenclature')
    view=p._m2_external_accepted_name_view(tables['name-analysis'],snapshot_path=p.M2_NOMENCLATURE_SNAPSHOT_PATH,receipts=receipts)
    changed=copy.deepcopy(tables['name-analysis'])
    index=next(i for i,row in enumerate(changed) if row['name_analysis_id']=='NAME-000886')
    changed[index]['review_receipt_id']='not-a-real-receipt'
    wrong_link_view=p._m2_external_accepted_name_view(changed,snapshot_path=p.M2_NOMENCLATURE_SNAPSHOT_PATH,receipts=receipts)
    assert wrong_link_view[index]['review_receipt_id']=='not-a-real-receipt'
    assert view[index]['review_receipt_id']!=wrong_link_view[index]['review_receipt_id']
    assert wrong_link_view[index]['status']=='reviewed'
    wrong_link_errors=p.validate_task_receipt_role(receipts,receipt_id=wrong_link_view[index]['review_receipt_id'],
        role='counter-reviewer',stage='M2',scope_id='PROJECT',allowed_statuses={'completed'})
    assert wrong_link_errors
    # The helper must not replace the current Chinese review link with history.
    # The real guard negative is run after the proposal's installed fixture exists.
    assert not any(node.name.startswith('validate_') and node.name!='validate_nomenclature' for node in ast.parse(candidate.read_text(encoding='utf-8')).body if isinstance(node,ast.FunctionDef) and node.name in new and node.name not in old)
    accepted_snapshot=p.load_json(p.M2_NOMENCLATURE_SNAPSHOT_PATH)
    producer_row=receipts['by_id'][accepted_snapshot['producer_receipt_id']]
    producer=p.load_json(ROOT/producer_row['output_path'])
    historical=ROOT/producer['candidate_root']['path']/'nomenclature/name-analysis.tsv'
    assert sha(historical)=='45F174E8E84420EDCCA25273E6832E5B4EE2E6256E98C7219C59D3CD1B72A472'
    historical_rows=p._read_exact_tsv_rows(historical,p.NOMENCLATURE_TABLE_SCHEMAS['name-analysis'],label='independent exact historical NAME')
    historical_by_id={row['name_analysis_id']:row for row in historical_rows}
    formal=test_module.load_tables(p,p.NOMENCLATURE_DIR)['name-analysis']
    differences=[]
    for row in formal:
        oldrow=historical_by_id[row['name_analysis_id']]
        fields=[field for field in oldrow if oldrow[field]!=row[field]]
        if fields:
            assert fields==['review_receipt_id'],(row['name_analysis_id'],fields)
            differences.append(row['name_analysis_id'])
    assert len(differences)==106
    save('independent-extra-checks.json',{'canonical_task_id':TASK,'source_locked_input_files':len(inputs['files']),'source_locked_output_files':len(output['files']),
        'all_input_output_hashes_equal':True,'only_added_definition':'_m2_external_accepted_name_view','only_changed_existing_definition':'validate_nomenclature',
        'accepted_historical_NAME_sha256':sha(historical),'historical_to_formal_106_review_link_differences_only':differences,
        'helper_keeps_current_Chinese_review_receipt_not_history':True,
        'unchanged_M2_review_link_role_validation_rejects_invalid_preserved_link':wrong_link_errors,
        'not_a_guard_claim':'This preserves the current review link for existing strict validation; it does not itself certify that link. Actual public guard and negative cases are separately recorded.'})
    print('Independent code/read-set/history/link-preservation checks passed; not acceptance.',flush=True)


if __name__=='__main__':
    main()
