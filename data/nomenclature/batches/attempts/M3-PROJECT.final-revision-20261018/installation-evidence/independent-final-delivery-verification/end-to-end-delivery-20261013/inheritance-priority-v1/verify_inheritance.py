"""Bounded effective-successor/current transmission check, not a literary decision."""
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
OUT = Path(__file__).resolve().parent
COMB = ROOT/'build/native-construction/m3-final-combination-astra-20261013'
TASK = '/root/m3_final_delivery_verification_sol'
INPUTS = {}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def lock(path, expected=None):
    record={'path':path.relative_to(ROOT).as_posix(),'sha256':digest(path),'bytes':path.stat().st_size}
    assert expected is None or record['sha256']==expected,record
    INPUTS[record['path']]=record
    return record


def read(path, expected=None):
    lock(path,expected)
    return json.loads(path.read_text(encoding='utf-8-sig'))


def table(path,key):
    lock(path)
    with path.open(encoding='utf-8-sig',newline='') as file:
        return {row[key]:row for row in csv.DictReader(file,delimiter='\t')}


def save(name,value):
    data=(json.dumps(value,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode('utf-8')
    path=OUT/name
    if (OUT/'output-locks.json').exists():
        assert path.read_bytes()==data,name
    else:
        path.write_bytes(data)


def main():
    ao=ROOT/'build/cli-construction/m3-projected-producer-confirmation-20261007-ao/job-02'
    ax=ROOT/'build/cli-construction/m3-resume-review-rework-20261007-ax/job-04'
    lock(ao/'producer.md','82BC8DC70922DBFE9E9B7BAF9FBD2EC77310AC0143CF0E4F0487BFD5DC05A2A2')
    delta=read(ao/'precise-delta.json','59DA73D0628E842A4AD56FEEF444FC01BDAD40209AB532CAA1475784F5CDAC00')
    lock(ao/'handoff-locks.json','3018ACD2EEFE9DADB16E49586C0A57C91221052630D2C901BB8105580787DD11')
    lock(ax/'counter-review.md','07F060EAB439F9E6B1A6870D1B39FC00A82B4FF417CF1F6C6C20448FCC7D8D29')
    lock(ax/'handoff-locks.json','0508725CBF40776961DABB6D8C7DD2DED5136F425D71B6FDFF468959AECE9563')
    ao_A=ROOT/'data/nomenclature/batches/attempts/M3-N2N4-0080-20261007-representation/adjudication.md'
    lock(ao_A)
    assert '116复用REND' in ao_A.read_text(encoding='utf-8') and 'daoist-studies' in ao_A.read_text(encoding='utf-8')
    root4=COMB/'all-scopes-v4/candidate-root'
    root5=COMB/'all-scopes-v5/candidate-root'
    read(COMB/'all-scopes-v4/output-locks.json','A9B782508496AB0419136C4CE56C0CD56E8387369DBFD7146B8D59FABA64838C')
    read(COMB/'all-scopes-v5/output-locks.json','D9AABF1E437243450C4B68C1AB142C715CB8C4D54BD42DF5B504BFDBB4325A95')
    tables4={name:table(root4/'nomenclature'/f'{name}.tsv',key) for name,key in [('rendering-candidates','rendering_id'),('english-precedents','precedent_id')]}
    tables5={name:table(root5/'nomenclature'/f'{name}.tsv',key) for name,key in [('rendering-candidates','rendering_id'),('english-precedents','precedent_id')]}
    selections=table(root5/'nomenclature/english-main-selections.tsv','item_id')
    differences=[]
    counts=Counter()
    for index,update in enumerate(delta['row_field_updates']):
        current4=tables4[update['table']][update['id']]
        current5=tables5[update['table']][update['id']]
        assert current4==current5
        assert current5['item_id']==update['item_id']
        if update['table']=='rendering-candidates':
            assert selections[update['item_id']]['rendering_id']==update['id']
        fields={field:{'effective_AO_after':value,'current_v4_and_v5':current5[field]} for field,value in update['after_fields'].items() if value!=current5[field]}
        assert len(fields)==len(update['after_fields'])
        counts.update(fields.keys())
        differences.append({'item_id':update['item_id'],'table':update['table'],'id':update['id'],'effective_source_pointer':f'/row_field_updates/{index}/after_fields','fields':fields})
    assert len(differences)==118 and sum(len(row['fields']) for row in differences)==1048
    orgdir=ROOT/'data/nomenclature/batches/attempts/M3-organizations-20261007-complete'
    lock(orgdir/'adjudication.md','FF44D2670607A5582682B89FA6960F55014E079D913DE404E13E158386CEAC16')
    lock(orgdir/'item-opinions.tsv','91308E59E2C2DBB07FB2BE035ED378B487B4E11E7B717466242DE0F3DC30AAD6')
    old_C=(orgdir/'item-opinions.tsv').read_text(encoding='utf-8').splitlines()[78]
    assert 'NOM-001011' in old_C and '\ttargeted-rework\tR1\t' in old_C
    local_A=ROOT/'data/nomenclature/batches/attempts/M3-organizations-20261007-local-second/adjudication.md'
    lock(local_A,'EFB813C478148CC76152F7EAC4ABDC51C2652859324EC5DBB8905A12056051BA')
    bu=ROOT/'build/cli-construction/m3-organizations-local-producer-20261007-bu/job-01'
    local=read(bu/'exact-delta.json','E15766F4BFA91D10B567B91E1C577951B5FEC89D90A51C0D36030ABFA8619B7B')
    d01=next(row for row in local['changes'] if row['local_change']=='d01')
    d09=next(row for row in local['changes'] if row['local_change']=='d09')
    assert len(local['changes'])==17 and 'Devouring Moon Clan' in d01['new']
    # Scope-local successor for the one not-adopted use; do not treat the old
    # A's 39 adopted rows as unconditional adoption of all 40.
    elder_A=ROOT/'data/nomenclature/batches/attempts/M3-organizations-20261007-old-man-final/adjudication.md'
    lock(elder_A)
    bz=ROOT/'build/cli-construction/m3-local-final-and-long-resume-20261007-bz/job-01'
    cc=ROOT/'build/cli-construction/m3-six-ready-counters-20261007-cc/job-02'
    lock(bz/'producer.md','3D6BCE47F6FB420024A96FC5D3F999406DC7889AE8A2EFA898BB49279AAD6C23')
    lock(cc/'counter-review.md','AF385AF16A49C063FB292B84CA5532E73C6986F5AD3B8FFC50C4532B7A67403C')
    lock(bz/'use-coverage.tsv','08F2B16BC42FEF3130438CAFF806DBD37732855AC73BDD1EE41CE417A4B8A6A8')
    assert 'an elderly man of the Devouring Moon Clan' in elder_A.read_text(encoding='utf-8')
    selection=table(root5/'nomenclature/english-main-selections.tsv','item_id')['NOM-001011']
    owner=table(root5/'termbase/entities.tsv','entity_id')['ENT-0466']
    rend=tables5['rendering-candidates']['REND-002303']
    assert selection['english_main']==owner['en_preferred']==rend['english_form']=='Moon-Devouring Clan'
    assert selection['selection_locator'].endswith('/item-opinions.tsv:79')
    package=COMB/'standard-packages-unaffected-five-v6/installation-root/data/nomenclature/batches/attempts/M3-N2N4-20261011-ORGANIZATIONS.final-20261013/actual-use-current.jsonl'
    lock(package)
    record=json.loads(package.read_text(encoding='utf-8').splitlines()[1245])
    assert record['association']['source_key_sha256']=='3B7EFB5EBE33C6E59A85D1296A224BFA744C2857B9407F245EF566CF537B9B7D'
    current=record['current_projection']['payload']['payload_rows'][193]
    assert current['anchor_or_set']=='SU-001310-P0001:SU-001310-P0002'
    assert current['decision']+'\t'+current['construction']==d09['old']
    assert 'NOM-001011' in current['candidate_items'].split('|')
    org_finding={'item_id':'NOM-001011','rendering_id':'REND-002303','owner_id':'ENT-0466','current_selection':selection,'current_owner':owner,'current_selected_REND':rend,
        'old_targeted_rework_C_exact_line_79':old_C,'effective_d01':d01,
        'nested_use':{'package_asset_line_1_based':1246,'aggregate_source_line_1_based':record['association']['aggregate_line_1_based'],
            'source_key_sha256':record['association']['source_key_sha256'],'pointer':'/current_projection/payload/payload_rows/193','current':current,'effective_d09':d09},
        'old_39_of_40_scope_boundary':'Local-second A adopted 39 use rows, not the elder row. Actual BZ -> CC -> old-man-final A closes SU1195P3 with an elderly man; the short audit did not search or claim transmission of every other organization use.'}
    save('mechanical-checks.json',{'canonical_task_id':TASK,'AO_row_count':118,'AO_missing_field_count':1048,'all_116_REND_rows_are_actual_current_selections':True,'field_counts':dict(counts),'v4_to_v5_affected_rows_unchanged':True,
        'status':'concrete inherited-successor transmission defects remain in these frozen versions; no repairs made','organization_finding':org_finding})
    save('AO-exact-field-differences.json',{'effective_P':'01a114ba-c151-7ac2-8356-eb7efd2dc025','actual_C':'01a11549-734e-78f2-b6d3-c4c7f6e86746',
        'actual_A':'01a0b8cd-4168-7bb2-a7fd-afa33b150d85','differences':differences})
    save('input-locks.json',{'canonical_task_id':TASK,'files':[INPUTS[key] for key in sorted(INPUTS)]})
    if (OUT/'REPORT.md').exists():
        names=['REPORT.md','verify_inheritance.py','mechanical-checks.json','AO-exact-field-differences.json','input-locks.json']
        save('output-locks.json',{'canonical_task_id':TASK,'status':'concrete defect handoff, not acceptance','files':[{'path':(OUT/name).relative_to(ROOT).as_posix(),'sha256':digest(OUT/name),'bytes':(OUT/name).stat().st_size} for name in names]})
    print(json.dumps({'AO_rows':118,'AO_fields':1048,'organization_item':'NOM-001011','package_line':1246,'aggregate_line':record['association']['aggregate_line_1_based']},ensure_ascii=False))


if __name__=='__main__':
    main()
