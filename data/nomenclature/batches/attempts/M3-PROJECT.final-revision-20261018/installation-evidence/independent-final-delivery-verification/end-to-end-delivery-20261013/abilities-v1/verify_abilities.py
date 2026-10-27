"""Exact ABILITIES delivery checks. Does not adjudicate literature or write candidates."""
import csv
import hashlib
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[5]
OUT = Path(__file__).resolve().parent
COMB = ROOT/'build/native-construction/m3-final-combination-astra-20261013'
PBASE = ROOT/'build/native-construction/m3-p-species-artifacts-20261013'
INSTALL = COMB/'standard-packages-species-repair-v4/installation-root'
FINAL = PBASE/'final-standard-abilities-20261013'
REL = 'data/nomenclature/batches/attempts/M3-N2N4-20261011-ABILITIES.final-20261013'
TASK = '/root/m3_final_delivery_verification_sol'
INPUTS = {}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def lock(path, expected=None):
    record = {'path':path.relative_to(ROOT).as_posix(),'sha256':sha(path),'bytes':path.stat().st_size}
    assert expected is None or record['sha256'] == expected,record
    INPUTS[record['path']] = record
    return record


def read(path, expected=None):
    lock(path,expected)
    return json.loads(path.read_text(encoding='utf-8-sig'))


def rows(path, expected=None):
    lock(path,expected)
    return [json.loads(line) for line in path.read_text(encoding='utf-8-sig').splitlines()]


def save(name, obj):
    data = (json.dumps(obj,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode('utf-8')
    path = OUT/name
    if (OUT/'output-locks.json').exists():
        assert path.read_bytes() == data,name
    else:
        path.write_bytes(data)


def main():
    candidate = read(INSTALL/(REL+'.producer.json'),'4960B220D1A15EF87C26B989A73280E7D0495929D817FAE4A60A8FC51D344824')
    actual = read(FINAL/'M3-N2N4-20261011-ABILITIES.final-20261013.producer.json','E3970E9CAB0DC5AE655DD35799744412AE0E53E72760122D9403EE966139E161')
    assert actual['producer_task_id'] == '/root/m3_p_species_artifacts'
    assert actual['item_records'] == candidate['item_records'] and actual['attachments'] == candidate['attachments']
    assert actual['subject_sha256'] == '09E361067E8B0516613337E9D01FAE9F156E0793DFC49618BDDA2D65B0480987'
    assert actual['input_manifest_sha256'] == '47340B7DBAD046878E307553BE7F60C01440D0C70C5210DC84A7EB6CB93EDC1A'
    package_lock = read(COMB/'standard-packages-species-repair-v4/M3-N2N4-20261011-ABILITIES.output-locks.json','CBE3190641B1DE9EAA7CE5E9F610AD76124C1BE78CCC0CD6963AED061E34E0B9')
    for entry in package_lock['files']:
        lock(ROOT/entry['path'],entry['sha256'])
    for ref in actual['attachments']:
        assert (ROOT/ref['candidate_local_path']).read_bytes() == (INSTALL/ref['formal_target_path']).read_bytes()
        lock(ROOT/ref['candidate_local_path'],ref['sha256'])
    index_ref = actual['complete_literary_evidence_archive']
    index = read(ROOT/index_ref['candidate_local_path'],index_ref['sha256'])
    by_original = {row['original_path']:row for row in index['files']}
    resolved = []
    def original(path, expected=None):
        entry = by_original.get(path)
        resolution = 'exact original path'
        if entry is None:
            # FS archived some data/attempts artifacts under its byte-identical
            # source-payload path. Resolve content identity, not a guessed owner.
            identity = expected or sha(ROOT/path)
            equivalents = [row for row in index['files'] if row['sha256']==identity]
            assert equivalents,('not archived in actual signed entrance',path,identity)
            entry = sorted(equivalents,key=lambda row:row['original_path'])[0]
            resolution = 'exact hash and byte-identical source-payload alias'
        archived = ROOT/entry['candidate_local_path']
        assert expected is None or entry['sha256'] == expected,(path,expected,entry)
        lock(archived,entry['sha256'])
        lock(ROOT/path,entry['sha256'])
        assert (ROOT/path).read_bytes() == archived.read_bytes()
        resolved.append({'original_path':path,'sha256':entry['sha256'],'candidate_local_path':entry['candidate_local_path'],'catalogue_original_path':entry['original_path'],'resolution':resolution})
        return archived
    # Resolve the actual inherited complete P/C/A chain, not just each selected head locator.
    inherited_dir = 'data/nomenclature/batches/attempts/M3-abilities-20261007-complete/'
    inherited = ['adjudication.md','producer-inherited.md','producer-continuation.md','counter-review.md','counter-item-review.md','counter-form-review.md','counter-use-review.md','counter-n2-evidence.md']
    for name in inherited:
        original(inherited_dir+name)
    local_A = original('data/nomenclature/batches/attempts/M3-abilities-20261007-local-final/adjudication.md','AEEAB83D4FCF0EDCB16D3381183BE2B7602DEC6E2118184F288D508EE68763C5')
    original('data/nomenclature/batches/attempts/M3-spirit-interfaces-20261011-final/adjudication.md','1DDB0EC4B60A58C8B3E47358CCA166E4CC6EC60A75F04C177ED6DC69AAC6A7A5')
    original('data/nomenclature/batches/attempts/M3-spirit-interfaces-20261011-final/use-adjudication.md','DCD5C522F56C744D842326B5CCC559B709BF918B6F4B1B29980A757F34950BFC')
    original('data/nomenclature/batches/attempts/M3-consciousness-spirit-two-spans-20261011-final/adjudication.md','BB799F11924CA61BEF0E8D8182DDD5E27943EA69FF4DC8AF88B8158695DFA3B2')
    original('data/nomenclature/batches/attempts/M3-consciousness-spirit-two-spans-20261011-final/use-adjudication.md','F97255714E0D6706C9E26DAB811664DFAFB4FB6145EB30661F5E4416187247D3')
    local_delta_path = 'build/cli-construction/m3-abilities-local-producer-20261007-bn/job-01/precise-delta.json'
    local_delta = read(original(local_delta_path,'00E6FE0EACA2373CEDFF43DA587689CC2AE12D6B0260356D13D696260DC24751'))
    current = rows(INSTALL/REL/'actual-use-current.jsonl')
    shared = rows(INSTALL/REL/'shared-package-bounded-records.jsonl')
    conditions = rows(INSTALL/REL/'conditional-forms-and-local-limits.jsonl')
    assert len(current) == 18 and len(shared) == 47 and len(conditions) == 5
    source = rows(original(current[0]['association']['source_tuple'][1],current[0]['association']['source_tuple'][2]))
    consumed_ops, consumed_uses = [],[]
    span_checks = []
    for line,record in enumerate(current,1):
        projection = record['current_projection']
        wrapper = projection['payload']
        assert wrapper == source[record['association']['source_tuple'][3]-1]
        original(wrapper['A_path'],wrapper['A_sha256'])
        if wrapper.get('A_use_adjudication_path'):
            original(wrapper['A_use_adjudication_path'],wrapper['A_use_adjudication_sha256'])
        payload = wrapper['payload']
        if wrapper['record_type'] == 'exact-local-A-change':
            expected = next(op for op in local_delta['operations'] if op['id'] == payload['id'])
            assert expected == payload
            path = original(payload['input_path'],payload['input_sha256'])
            text = path.read_text(encoding='utf-8')
            assert text.count(payload['old']) == 1
            assert payload['old'] in text.splitlines()[payload['line_at_locked_input']-1]
            consumed_ops.append(payload['id'])
        elif wrapper['record_type'] == 'actual-use-after':
            assert next(row for row in local_delta['uses'] if row['key']==payload['key']) == payload
            consumed_uses.append(payload['key'])
        elif wrapper['record_type'] == 'adopted-exact-after-operation':
            op = payload.get('exact_P_operation') or payload['producer_operation']
            path = original(op['source_path'],op['source_sha256'])
            data = path.read_bytes()
            start,end = op['span_start_utf8_byte_0based'],op['span_end_utf8_byte_0based']
            assert data[start:end].decode('utf-8') == op['old']
            line_text = path.read_text(encoding='utf-8').splitlines()[op['line_1based']-1]
            assert line_text == op['source_line_exact']
            assert hashlib.sha256(line_text.encode()).hexdigest().upper() == op['source_line_sha256_utf8_no_eol']
            expected = data[:start]+op['new'].encode()+data[end:]
            assert expected[start:start+len(op['new'].encode())].decode() == op['new']
            span_checks.append({'package_asset_line':line,'op_id':op['op_id'],'source_path':op['source_path'],'source_sha256':op['source_sha256'],'old':op['old'],'current_effective_span':op['new'],
                'history_context_is_not_current_instruction':True,'full_A_use_conditions_resolve':True})
    assert set(consumed_ops) == {op['id'] for op in local_delta['operations']}
    assert set(consumed_uses) == {row['key'] for row in local_delta['uses']}
    assert {row['op_id'] for row in span_checks} == {'F1','C1','C2'}
    # Every shared record remains byte-equivalent to its exact original source payload.
    shared_checked = []
    for record in shared:
        assoc = record['association']
        route,path,digest,number = assoc['source_tuple']
        source_rows = rows(original(path,digest))
        assert record['current_projection']['payload'] == source_rows[number-1]
        shared_checked.append(assoc['source_key_sha256'])
    legacy_lines = (ROOT/(inherited_dir+'counter-item-review.md')).read_text(encoding='utf-8').splitlines()
    interface = read(PBASE/'strategy-supplement-20261013/interface-decisions.json','2C20B83AC135341A25056EDC2DE849B9CFD3E3C236B269124BA0345BD68EBF7C')
    new_heads = {row['item_id']:row['after'] for row in interface['decisions']}
    new_heads.update({'NOM-002021':'Shift','NOM-002578':'fire of anger','NOM-003125':"the Green Demon's roar"})
    head_checks = []
    read(COMB/'all-scopes-v5/output-locks.json','D9AABF1E437243450C4B68C1AB142C715CB8C4D54BD42DF5B504BFDBB4325A95')
    latest = COMB/'all-scopes-v5/candidate-root'
    cache = {}
    def current_table(relative, key):
        if relative not in cache:
            path = latest/relative
            lock(path)
            with path.open(encoding='utf-8-sig',newline='') as file:
                cache[relative] = {row[key]:row for row in csv.DictReader(file,delimiter='\t')}
        return cache[relative]
    row_checks = 0
    for record in actual['item_records']:
        selection = record['exact_current_projection']['selection']
        legacy = legacy_lines[int(selection['selection_locator'].rsplit(':',1)[1])-1]
        assert record['item_id'] in legacy
        legacy_primary = legacy.split('|')[3].strip().split('；')[0]
        # Chinese use-label in old C is not part of the current English head.
        if record['item_id']=='NOM-002578':
            assert legacy_primary == 'fire of anger（力量）'
        expected = new_heads.get(record['item_id'],legacy_primary)
        assert selection['english_main'] == expected,(record['item_id'],selection['english_main'],expected)
        selected = next(row for row in record['exact_current_projection']['rendering_candidates'] if row['rendering_id']==record['selected_rendering_id'])
        assert selected['item_id'] == record['item_id'] and selected['english_form'] == expected
        inherited_head = record['effective_inherited_literary_chain']['selected_english_main']
        assert inherited_head in {expected,legacy_primary}
        assert record['n4_system_review']['canonical_owner_id'] == record['exact_current_projection']['item']['canonical_owner_id']
        projected = record['exact_current_projection']
        assert current_table('nomenclature/items.tsv','item_id')[record['item_id']] == projected['item']
        assert current_table('nomenclature/english-main-selections.tsv','item_id')[record['item_id']] == selection
        row_checks += 2
        for component,relative,key in [('rendering_candidates','nomenclature/rendering-candidates.tsv','rendering_id'),('name_analysis','nomenclature/name-analysis.tsv','name_analysis_id'),('english_precedents','nomenclature/english-precedents.tsv','precedent_id')]:
            for row in projected[component]:
                assert current_table(relative,key)[row[key]] == row,(record['item_id'],relative,row[key])
                row_checks += 1
        promotion = projected['promotion']
        owner_keys = {'terms':'term_id','entities':'entity_id','measurements':'measurement_id','allusions':'allusion_id'}
        for row in promotion['owner_rows']:
            key = owner_keys[promotion['owner_table']]
            assert current_table('termbase/'+promotion['owner_table']+'.tsv',key)[row[key]] == row
            row_checks += 1
        for row in projected['linked_sources']:
            assert current_table('research/sources.tsv','source_id')[row['source_id']] == row
            row_checks += 1
        assert not promotion['matching_alias_rows'] and not promotion['matching_variant_rows'] and not promotion['entity_relation_rows']
        if record['actual_uses']['conditional_carrier'] is not None:
            assert record['actual_uses']['conditional_carrier'] in conditions
        head_checks.append({'item_id':record['item_id'],'selected_rendering_id':record['selected_rendering_id'],'current_head':expected,
            'legacy_C_locator':selection['selection_locator'],'explicit_successor_or_current_P':record['item_id'] in new_heads,
            'inherited_snapshot_head':inherited_head,'inherited_snapshot_differs_from_current':inherited_head != expected})
    assert len(head_checks) == 171 and len({row['item_id'] for row in head_checks}) == 171
    owner_checks = []
    for recommendation in rows(PBASE/'final-candidate-check-20261013/owner-field-recommendations.jsonl'):
        if recommendation['item_id'] not in {row['item_id'] for row in head_checks}:
            continue
        row = current_table(recommendation['table'],recommendation['key_field'])[recommendation['key_value']]
        assert row[recommendation['field']] == recommendation['after']
        owner_checks.append(recommendation)
    assert len(owner_checks) == 32
    counter_dir = ROOT/'build/cli-construction/m3-final-abilities-counter-astra-20261013/job-01'
    lock(counter_dir/'review.md','27C797627BC380393BBD85F6E219612EAE240B1C3337FE91B4CA8BC14B9F78C1')
    lock(counter_dir/'counter-review.json','F2D2F199FDFB5D783ECEDC61B732E633526AD6C22EED56966F6DDE5DFBC41A13')
    cross_field_records = []
    for item in ('NOM-000036','NOM-000066'):
        record = next(row for row in actual['item_records'] if row['item_id']==item)
        owner = record['exact_current_projection']['promotion']['owner_rows'][0]
        cross_field_records.append({'item_id':item,'owner':owner,'current_head':record['exact_current_projection']['selection']['english_main'],
            'disposition_boundary':'Existing actual independent C flagged the unconditional en_forbidden conflict. This report confirms exact current fields and source support, not a new literary adjudication or approved replacement.'})
    save('mechanical-checks.json',{'canonical_task_id':TASK,'actual_final_P_sha256':sha(FINAL/'M3-N2N4-20261011-ABILITIES.final-20261013.producer.json'),
        'all_171_item_records_equal_actual_P_confirmed_candidate':True,'all_four_direct_attachments_equal':True,'package_locked_files':len(package_lock['files']),
        'current_aggregate_records':18,'shared_package_records':47,'conditional_carriers':5,'local_A_exact_operation_ids':consumed_ops,'local_A_complete_use_keys':consumed_uses,
        'actual_final_P_projected_rows_equal_latest_v5_complete_rows':row_checks,'exact_inherited_owner_field_updates':owner_checks,
        'three_later_span_operations':span_checks,'head_checks':head_checks,'shared_payloads_exact_source_keys':shared_checked,
        'actual_C_pending_cross_field_records':cross_field_records,
        'scope_limit':'This mechanical scope does not certify a fresh reading of all inherited P prose, or final P/C/A acceptance. Complete valid inherited chain remains separately attached; final independent C/A are not produced here.'})
    save('resolved-effective-chain-references.json',{'canonical_task_id':TASK,'references':sorted({r['original_path']:r for r in resolved}.values(),key=lambda r:r['original_path'])})
    save('input-locks.json',{'canonical_task_id':TASK,'files':[INPUTS[key] for key in sorted(INPUTS)]})
    if (OUT/'REPORT.md').exists():
        names=['REPORT.md','verify_abilities.py','mechanical-checks.json','resolved-effective-chain-references.json','input-locks.json']
        save('output-locks.json',{'canonical_task_id':TASK,'status':'bounded delivery verification, not literary acceptance','files':[{'path':(OUT/name).relative_to(ROOT).as_posix(),'sha256':sha(OUT/name),'bytes':(OUT/name).stat().st_size} for name in names]})
    print(json.dumps({'items':len(head_checks),'aggregate_records':len(current),'shared_records':len(shared),'conditions':len(conditions),'reference_paths':len({r['original_path'] for r in resolved})},ensure_ascii=False))


if __name__=='__main__':
    main()
