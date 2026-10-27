"""Bounded mechanical verification of this handoff, not an independent C/A."""
import collections
import csv
import hashlib
import json
from pathlib import Path

H=Path(__file__).resolve().parent
R=Path('.')
P=R/'build/native-construction/m3-p-places-materials-20261013'
F=R/'build/cli-construction/m3-final-candidate-and-independent-channel-20261013-fs/job-01/build/candidate-combination'
B=R/'build/native-construction/m3-final-single-combination-20261013/common-base/standard-candidate-root'
def sha(b): return hashlib.sha256(b).hexdigest().upper()
def rows(p): return [json.loads(x) for x in p.read_text(encoding='utf-8-sig').splitlines() if x]
def obj(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def tab(p,key): return {x[key]:x for x in csv.DictReader(p.open(encoding='utf-8-sig',newline=''),delimiter='\t')}

def main():
    checks={}
    hand=rows(H/'item-handoffs.jsonl'); ids={x['item_id'] for x in hand}; byitem={x['item_id']:x for x in hand}
    assigned=rows(P/'member-inheritance.jsonl'); assert ids=={x['item_id'] for x in assigned} and len(hand)==644
    checks['644_exact_members_no_added_scope']=True
    fields=rows(H/'field-deltas.jsonl'); unique={(x['table'],json.dumps(x['row_key'],sort_keys=True),x['field']) for x in fields}
    assert len(unique)==len(fields)
    keys={'nomenclature/english-main-selections.tsv':'item_id','nomenclature/rendering-candidates.tsv':'rendering_id',
          'nomenclature/name-analysis.tsv':'name_analysis_id','termbase/entities.tsv':'entity_id','termbase/terms.tsv':'term_id',
          'termbase/aliases.tsv':'alias_id'}
    base={t:tab(B/t,k) for t,k in keys.items()}
    for x in fields:
        key=x['row_key'][keys[x['table']]]; b=base[x['table']].get(key,{}).get(x['field'])
        assert b==x['before']; assert x['idempotent']==(b==x['after']); assert x['item_id'] in ids
        assert x['evidence_chain'][-1]['stage_after']==x['after']
        assert x['row_present_in_common_base']==(key in base[x['table']])
    checks['unique_net_fields_against_exact_common_base']=True
    checks['idempotent_fields']=sum(x['idempotent'] for x in fields)
    assert len([x for x in fields if x['table']=='nomenclature/name-analysis.tsv'])==8
    assert all(x['field']=='recommended_strategy' for x in fields if x['table']=='nomenclature/name-analysis.tsv')
    superseded=obj(P/'strategy-supplement-20261013/coverage-check.json')['untouched_superseded_NAME_ids']
    assert not any(x['row_key'].get('name_analysis_id') in superseded for x in fields)
    assert not any(x['field'] in ('zh_canonical','zh_term','zh_alias','pinyin','category') for x in fields)
    assert not any(x['row_key'].get('entity_id')=='ENT-0001' for x in fields)
    assert base['termbase/entities.tsv']['ENT-0001']['en_preferred']=='Wang Lin'
    checks['NAME_Chinese_notes_superseded_rows_Wang_Lin_protected']=True
    allocation=tab(R/'build/native-construction/m3-final-single-combination-20261013/id-allocation-candidate.tsv','standard_id')
    reserved={'NOM-000175':'REND-006971','NOM-001327':'REND-006973','NOM-003296':'REND-006975','NOM-003297':'REND-006976'}
    for item,rid in reserved.items():
        assert byitem[item]['proposed_main']['rendering_id']==rid
        assert allocation[rid]['item_id']==item
        assert byitem[item]['selected_rendering_fields']['english_form']==allocation[rid]['candidate_english_form']
    checks['four_sole_outlet_reservations_only']=True
    expected={'NOM-000175':'sea of blood','NOM-001327':'Flamevein Peak','NOM-003296':'the state of Wu','NOM-003297':'the state of Sun',
              'NOM-001395':'Shanling Province','NOM-001396':'Hailuo Province','NOM-001516':'Nuoyun Province','NOM-001518':'Nine Demons Province',
              'NOM-001520':'Spirit Dragon Province','NOM-001417':'White-Haired Ascendant Heavenly Venerable',
              'NOM-001522':'White-Haired Heavenly Venerable','NOM-001418':'the Li Residence',
              'NOM-000603':'Five-Element Planet','NOM-001842':'the Five-Element Domains','NOM-001294':'Five-Element Formation',
              'NOM-002773':'Five-Element Fire Formation','NOM-002779':'Five-Element Water Formation'}
    for item,val in expected.items(): assert byitem[item]['proposed_main']['english_main']==val
    for x in hand:
        assert x['strategy'] and x['proposed_main']['english_main']==x['selected_rendering_fields']['english_form']
    checks['explicit_heads_strategies_selected_REND_exact']=True
    for x in rows(P/'localized-after-delta.jsonl'):
        h=byitem[x['item_id']]
        assert any(z.get('conditional_forms')==x['after']['conditional_forms'] and z.get('conditional_limit')==x['after']['conditional_limit'] for z in h['condition_successors'])
    for x in rows(P/'strategy-supplement-20261013/english-main-delta.jsonl'):
        assert any(z.get('conditional_forms')==x['conditional_forms'] for z in byitem[x['item_id']]['condition_successors'])
    checks['P_complete_condition_arrays_not_truncated']=True
    carriers=rows(H/'package-condition-carriers.jsonl')
    fslocks={x['path']:x for x in obj(F/'output-locks.json')['files']}
    for c in carriers:
        p=R/c['source']['path']; b=p.read_bytes()
        assert sha(b)==c['source']['sha256']==fslocks[p.relative_to(F).as_posix()]['sha256']
        assert c['content_utf8_exact']==b.decode('utf-8-sig')
    assert {x['package'] for x in carriers}=={x['package'] for x in hand}
    checks['full_package_carrier_text_byte_source_matched']=len(carriers)
    maps=rows(H/'actual-use-mappings.jsonl'); map_bykey={x['source_record_key']:x for x in maps}
    assert len(map_bykey)==len(maps)
    raw=rows(F/'materialization/actual-use-payloads.jsonl'); assert len(raw)==43723
    routing=rows(F/'materialization/actual-use-routing-index.jsonl')
    rt_byline={x['unrouted_file_line_1_based']:x for x in routing}; assert len(rt_byline)==6459
    rt_bykey={x['source_record_key']:x for x in routing}
    for x in maps:
        line=x['aggregate_source']['line_1_based']; orig=raw[line-1]
        assert x['raw_record']==orig
        assert x['source_record_key']==f"{orig['route']}:{orig['record_number']}:line-{line}"
        explicit=set(orig.get('associated_item_ids') or [])|{orig.get('item_id')}; explicit.discard(None)
        rt=rt_byline.get(line)
        linked=set(rt.get('linked_item_ids') or [])|set(rt.get('cross_package_item_ids') or []) if rt else set()
        assert x['scope_item_ids']==sorted((explicit|linked)&ids)
        if rt: assert x['routing_record']['record']==rt
        if x['destination_kind']=='cross-scope-exact-object': assert linked and not linked&ids
    direct=0
    for line,x in enumerate(raw,1):
        explicit=set(x.get('associated_item_ids') or [])|{x.get('item_id')}
        if explicit&ids:
            key=f"{x['route']}:{x['record_number']}:line-{line}"
            assert key in map_bykey; direct+=1
    assert direct==6388
    for x in routing:
        linked=set(x.get('linked_item_ids') or [])|set(x.get('cross_package_item_ids') or [])
        if linked&ids or x['package'] in {h['package'] for h in hand}: assert x['source_record_key'] in map_bykey
    checks['all_direct_outer_links_and_assigned_routing_kept']=True
    checks['raw_records_not_deduplicated']=len(maps)
    checks['direct_outer_key_records']=direct
    checks['cross_scope_NIE1389_records']=sum(x['destination_kind']=='cross-scope-exact-object' for x in maps)
    # Every inherited aggregate record and association survives, without assigning
    # formerly package-only records to all package members.
    member_files={}
    for x in assigned:
        p=x['member_source']['path']
        if p not in member_files: member_files[p]=rows(R/p)
        orig=member_files[p][x['member_source']['line_1_based']-1]
        h=byitem[x['item_id']]
        for rec in orig['aggregate_actual_use_records']:
            assert rec['source_record_key'] in h['actual_use_destination']['source_record_keys']
        assert h['complete_member_payload_except_separately_mapped_raw_aggregate']=={k:v for k,v in orig.items() if k!='aggregate_actual_use_records'}
    checks['all_FN_member_payloads_and_record_associations_kept']=True
    for h in hand:
        derived={x['source_record_key'] for x in maps if h['item_id'] in x['scope_item_ids']}
        assert derived==set(h['actual_use_destination']['source_record_keys'])
    checks['member_to_raw_map_complete_and_bidirectional']=True
    changes=rows(H/'current-use-deltas.jsonl'); pointer=[x for x in changes if x.get('json_pointer')]
    assert len(pointer)==40
    for x in pointer:
        m=map_bykey[x['source_record_key']]; assert m['raw_record']['payload']['english']==x['before']
        assert x['after']==x['P_record']['after']; assert x['json_pointer']=='/payload/english'
    assert len(rows(H/'inherited-title-operations.jsonl'))==11
    checks['40_precise_use_pointers_and_11_title_successors']=True
    assert obj(H/'conflicts.json')==[]
    checks['unresolved_mechanical_conflicts']=0
    outcome={'assembly_task_id':'01a133b0-8bc5-7ea1-a04f-4c770c5573fb',
             'status':'mechanical handoff checks passed; no independent literary acceptance',
             'checks':checks,'field_deltas':len(fields),'current_use_records':len(changes)}
    out=H/'validation-report.json'
    content=(json.dumps(outcome,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
    if (H/'output-locks.json').exists(): assert out.read_bytes()==content
    else: out.write_bytes(content)
    print(json.dumps(outcome,ensure_ascii=False))

if __name__=='__main__': main()
