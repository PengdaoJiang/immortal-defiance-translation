"""Actual locked 47/273 interface shapes, not their literary acceptance."""
import csv
import hashlib
import json
import sys
import tempfile
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[5]
OUT=Path(__file__).resolve().parent
CODE=OUT/'reproduction/candidate'
sys.path.insert(0,str(CODE))
from scripts import novel_pipeline as p


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def main():
    assert sha(CODE/'scripts/novel_pipeline.py')=='FBE3535141AE557552AADF17C9D4E7BC17F78C99222E544ABED2C1D36053B59C'
    inputs={}
    def locked(path,expected=None):
        path=path.resolve()
        record={'path':path.relative_to(ROOT).as_posix(),'sha256':sha(path),'bytes':path.stat().st_size}
        assert expected is None or record['sha256']==expected,record
        inputs[record['path']]=record
        return path.read_bytes()
    def obj(path): return json.loads(locked(path))
    def rows(path): return [json.loads(line) for line in locked(path).decode('utf-8-sig').splitlines()]
    def tsv(path):
        locked(path)
        with path.open(encoding='utf-8-sig',newline='') as file: return list(csv.DictReader(file,delimiter='\t'))
    astra=ROOT/'build/native-construction/m3-final-combination-astra-20261013'
    culture=ROOT/'build/native-construction/m3-p-culture-techniques-20261013/final-standard-check-20261013'
    species=ROOT/'build/native-construction/m3-p-species-artifacts-20261013'
    names=ROOT/'build/native-construction/m3-p-names-titles-20261013/carrier-source-confirmation-20261013'
    proposals=rows(culture/'promotion-representation-deltas.jsonl')+rows(species/'final-standard-bounded-followup-20261013/promotion-representation-delta.jsonl')
    carrier=rows(species/'nom138-representation-20261013/conditional-carrier-addition.jsonl')[0]
    assert len(proposals)==47
    v5=astra/'all-scopes-v5/candidate-root'
    tables={name:tsv(v5/'nomenclature'/f'{name}.tsv') for name in ('items','rendering-candidates','forms','english-precedents')}
    termbase={name:tsv(v5/'termbase'/f'{name}.tsv') for name in p.TERMBASE_TABLE_SCHEMAS}
    metadata={row['source_id']:row for row in tsv(v5/'research/sources.tsv')}
    items={row['item_id']:row for row in tables['items']}
    packages={}
    interface_checks=[]
    with tempfile.TemporaryDirectory(prefix='exact-interface-',dir=OUT) as directory:
        isolated=Path(directory)
        for proposal in proposals:
            declaration=proposal['after']
            batch=proposal.get('batch_id') or 'M3-N2N4-20261011-'+proposal['package'].upper()
            if batch not in packages:
                packages[batch]=obj(astra/'standard-packages-representations-v7/installation-root/data/nomenclature/batches/attempts'/(batch+'.final-20261013.producer.json'))
            producer=packages[batch]
            record=next(row for row in producer['item_records'] if row['item_id']==proposal['item_id'])
            assert record['n4_system_review']['promotion_representation']==declaration
            for ref in declaration['evidence']:
                data=locked(ROOT/ref['path'],ref['sha256'])
                target=isolated/ref['path']; target.parent.mkdir(parents=True,exist_ok=True); target.write_bytes(data)
            if declaration.get('conditional_carrier_key'):
                assert record['actual_uses']['conditional_carrier']==carrier
                for ref in producer['attachments']:
                    if Path(ref['formal_target_path']).name=='conditional-forms-and-local-limits.jsonl':
                        data=locked(ROOT/ref['candidate_local_path'],ref['sha256'])
                        target=isolated/ref['formal_target_path']; target.parent.mkdir(parents=True,exist_ok=True); target.write_bytes(data)
            with mock.patch.object(p,'ROOT',isolated):
                errors=p._validate_m3_promotion_representation(declaration,item=items[proposal['item_id']],
                    approved_renderings=[row for row in tables['rendering-candidates'] if row['item_id']==proposal['item_id'] and row['status']=='approved'],
                    termbase_tables=termbase,producer_task_id=declaration['producer_task_id'],label=proposal['item_id'],nomenclature_tables=tables,
                    item_record=record,producer_attachments=producer['attachments'])
            assert not errors,(proposal['item_id'],errors)
            interface_checks.append({'item_id':proposal['item_id'],'batch_id':batch,'declaration_unchanged':True,
                'binding_helper_errors':errors,'authorization_boundary':'Private helper is only a binding check; no actual project P/C/A was manufactured or approved.'})
    precedents={row['precedent_id']:row for row in tables['english-precedents']}
    applications=rows(names/'N2-pinyin-source-disposition.jsonl')
    assert len(applications)==273
    application_checks=[]
    for application in applications:
        row=precedents[application['precedent_id']]; source=metadata[application['source_id']]
        assert all(application[field]==row[field] for field in ('item_id','english_form','source_id'))
        assert all(application[left]==source[right] for left,right in [('source_language','language'),('source_kind','source_kind'),('accessed_at','accessed_at')])
        assert row['status']=='verified' and row['evidence_type']=='analytical-equivalent'
        assert p._is_chinese_orthographic_reference(source)
        application_checks.append({'item_id':application['item_id'],'precedent_id':application['precedent_id'],'source_id':application['source_id'],
            'exact_values_match':True,'no_professional_or_attested_count_conferred_by_metadata_check':True})
    result={'canonical_task_id':'/root/m3_final_delivery_verification_sol','N4_exact_original_format_checks':interface_checks,
        'N2_exact_source_application_checks':application_checks,'scope':'Frozen v5/v7 interface samples only, not latest packages, original literary reasoning, or actual accepted project chains.'}
    (OUT/'actual-interface-checks.json').write_text(json.dumps(result,ensure_ascii=False,sort_keys=True,indent=2)+'\n',encoding='utf-8')
    (OUT/'actual-interface-input-locks.json').write_text(json.dumps({'files':[inputs[key] for key in sorted(inputs)]},ensure_ascii=False,sort_keys=True,indent=2)+'\n',encoding='utf-8')
    print('PASS exact47 N4 original formats and273 source bindings; no literary acceptance',flush=True)


if __name__=='__main__': main()
