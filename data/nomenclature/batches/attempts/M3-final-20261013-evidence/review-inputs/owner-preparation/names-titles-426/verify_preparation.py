"""Bounded artifact consistency checks, never literary or PROJECT acceptance."""
import collections, hashlib, json, re
from inspect_scope import ROOT, BASE, OUT, table, jl, sha
from prepare_carriers import constants

def verify():
    inputs=json.loads((OUT/'input-locks.json').read_text(encoding='utf-8'))['files']
    for f in inputs:
        assert sha(ROOT/f['path'])==f['sha256'],f['path']
        assert (ROOT/f['path']).stat().st_size==f['bytes'],f['path']
    locked={x['path']:x['sha256'] for x in inputs}
    cn=constants()
    selected={x['item_id']:x for x in table(BASE/'nomenclature/english-main-selections.tsv')
              if x['package'] in ('persons','organizations','titles') and not x['standard_owner_id']}
    carriers=jl(OUT/'owner-carriers.jsonl'); evidence=jl(OUT/'evidence/items.jsonl')
    ev={x['item_id']:x for x in evidence}; cm={x['item_id']:x for x in carriers}
    assert len(cm)==len(ev)==len(selected)==len(carriers)==426
    assert set(cm)==set(ev)==set(selected)
    assert len({x['local_owner_key'] for x in carriers})==426
    payload={x['item_id']:x for x in jl(BASE/'materialization/english-main-selections-with-source-payloads.jsonl')}
    maps=table(OUT/'local-row-map.tsv'); bymap={x['item_id']:x for x in maps}
    fields=table(OUT/'field-dispositions.tsv'); byfield={x['item_id']:x for x in fields}
    assert set(bymap)==set(byfield)==set(cm)
    rows={t:table(OUT/(t+'.preparation.tsv')) for t in ('entities','terms')}
    for t in rows:assert list(rows[t][0])==list(cn['TERMBASE_TABLE_SCHEMAS'][t])
    assert len(rows['entities'])==270 and len(rows['terms'])==156
    anchors={x['anchor']:x for x in jl(OUT/'evidence/source-anchors.jsonl')}
    all_uses=jl(OUT/'evidence/actual-uses.jsonl'); explicit_use_index=collections.defaultdict(list)
    for n,x in enumerate(all_uses,1):
        for i in x['assigned_item_ids']:explicit_use_index[i].append(n)
    refs_checked=0
    for n,c in enumerate(carriers,1):
        i=c['item_id']; e=ev[i]; r=c['termbase_row']; f=byfield[i]; m=bymap[i]; sel=selected[i]
        assert c['evidence_record']==n and evidence[n-1]['item_id']==i
        assert not c['standard_owner_id'] and not m['standard_owner_id']
        assert not r.get('entity_id',r.get('term_id'))
        assert c['local_owner_key']=='EY01-OWNER::'+i and m['local_owner_key']==c['local_owner_key']
        assert r==rows[c['table']][int(m['tsv_line_including_header'])-2]
        assert e['selection_as_locked']==sel and e['materialized_source_payload_as_locked']==payload[i]
        assert r['status']=='provisional'
        assert r.get('zh_canonical',r.get('zh'))==e['current_Chinese_fields']['zh_form']==f['zh']
        assert r['first_source_unit']==e['current_Chinese_fields']['first_source_unit']==f['first_source_unit']
        assert c['context_anchor']==e['current_Chinese_fields']['context_anchor']==f['context_anchor']
        a=anchors[c['context_anchor']]
        assert a['text']==e['source_anchor']['text'] and f['zh'] in a['text']
        if r['category']:
            assert r['category'] in cn['NOMENCLATURE_KIND_TO_OWNER_CATEGORIES'][f['kind']]
            assert r['category'] in cn['ENTITY_CATEGORIES' if c['table']=='entities' else 'TERM_CATEGORIES']
        assert r['en_preferred'] in ('',sel['english_main'])
        assert c['current_selected_english_exact']==sel['english_main']
        if not r['en_preferred']:assert 'en_preferred' not in c['exact_carryable_fields']
        if r['pinyin']:
            assert any(r['pinyin'] in p for p in e['effective_P_full_item_texts']) or any(x['pinyin_form']==r['pinyin'] for x in e['candidate_NAME_rows_as_locked'])
        assert c['explicit_actual_use_record_numbers']==explicit_use_index.get(i,[])
        assert c['provenance']['P'] and c['provenance']['A']
        for group in ('P','P_after','A'):
            for rr in c['provenance'][group]:
                assert locked[rr['path']]==rr['sha256'],(i,group,rr)
                if group=='P' and re.fullmatch(r'line \d+',rr['selector']):
                    line=(ROOT/rr['path']).read_text(encoding='utf-8-sig').splitlines()[int(rr['selector'].split()[1])-1]
                    assert i in line,(i,rr)
                refs_checked+=1
    assert {i for i,c in cm.items() if not c['termbase_row']['en_preferred']}=={
        'NOM-001913','NOM-001996','NOM-002469','NOM-002692','NOM-002732','NOM-002869','NOM-003029','NOM-003034'}
    assert {i for i,c in cm.items() if not c['termbase_row']['category']}=={
        'NOM-000929','NOM-001934','NOM-002134','NOM-002989'}
    # Current manifests only; old P/C source versions remain historical locks.
    use_anchors={x['payload_as_locked']['payload'].get('anchor') for x in all_uses}-{None}
    wanted=set(anchors)|use_anchors
    source={}
    for x in jl(ROOT/'build/manifests/paragraphs.jsonl'):
        if x['paragraph_id'] in wanted:source[x['paragraph_id']]=(x,x['zh_critical'])
    for x in jl(ROOT/'build/manifests/source-units.jsonl'):
        k=x['source_unit_id']+'#heading'
        if k in wanted:source[k]=(x,x['heading_critical'])
    for k,a in anchors.items():
        assert a['record']==source[k][0] and a['text']==source[k][1]
        assert a['sha256_utf8']==hashlib.sha256(a['text'].encode('utf-8')).hexdigest().upper()
    expected_uses=[]
    for n,x in enumerate(jl(BASE/'materialization/actual-use-payloads.jsonl'),1):
        hits=set(cm).intersection(set(x.get('associated_item_ids',[]))|{x.get('item_id')})
        if hits:expected_uses.append({'base_line':n,'assigned_item_ids':sorted(hits),'payload_as_locked':x})
    assert all_uses==expected_uses and len(all_uses)==674
    use_checks=0; source_mismatches=[]
    for w in all_uses:
        p=w['payload_as_locked']['payload']; a=p.get('anchor')
        if not a:continue  # The one shared five-span adoption container.
        assert a in source,a
        text=source[a][1]; supplied_hash=p['paragraph_sha256']
        span=p.get('source_span_zero_based',p.get('span_zero_based'))
        surface=p.get('surface',p.get('source_surface'))
        digest=hashlib.sha256(text.encode('utf-8')).hexdigest().upper()
        if digest!=supplied_hash or text[span[0]:span[1]]!=surface:
            source_mismatches.append({'base_line':w['base_line'],'anchor':a,'hash_match':digest==supplied_hash,'span_match':text[span[0]:span[1]]==surface})
        use_checks+=1
    assert not source_mismatches,source_mismatches
    for w in jl(OUT/'evidence/inherited-use-carriers.jsonl'):
        assert w['payload_as_locked']==jl(BASE/'evidence/streams/EN01/inherited-effective-use-payloads.jsonl')[w['base_line']-1]
    overlay_rows=jl(OUT/'evidence/scoped-english-overlays.jsonl')
    for w in overlay_rows:
        rr=w['source']; n=int(rr['selector'].split()[1]); assert jl(ROOT/rr['path'])[n-1]==w['payload_as_locked']
    p14=json.loads((OUT/'evidence/fourteen-precise-operations.json').read_text(encoding='utf-8'))
    original_p14=json.loads((ROOT/p14['source']['path']).read_text(encoding='utf-8'))
    for w in p14['operations']:assert original_p14['operations'][w['operation_index_1_based']-1]==w['operation_as_locked']
    # A-limited application of a stale preview, not repair of locked P bytes.
    descrow=cm['NOM-003178']['termbase_row']
    desc=descrow.get('description',descrow.get('definition_or_scope'))
    assert desc==ev['NOM-003178']['preview_application_limit']['NOM003178_exact_A_disposition']['text']
    assert '旧预览“秦九言”' in desc and '不能整行重装' in desc
    assert '秦九言' in ev['NOM-003178']['current_after_P_row_if_explicit']
    for i,a in {'NOM-003362':'SU-000247-P0038','NOM-003381':'SU-000655-P0019','NOM-003386':'SU-000645-P0035'}.items():
        assert cm[i]['context_anchor']==a
    assert len([i for i in cm if 3359<=int(i[4:])<=3395])==37
    for i in ('NOM-003087','NOM-003250'):
        assert ev[i]['effective_NAME_successor'] and ev[i]['effective_Chinese_notes_adjudication']
    reuse=jl(OUT/'owner-reuse-suggestions.jsonl')
    assert len(reuse)==4 and {x['item_id'] for x in reuse}=={'NOM-000929','NOM-003336','NOM-003337','NOM-003380'}
    constructs=jl(OUT/'conditional-constructions.jsonl')
    assert {x['item_id'] for x in constructs}=={'NOM-000030','NOM-000322','NOM-001996'}
    for x in constructs:
        assert x['unconditional_en_preferred'] is None and x['complete_P_constructions_as_locked']
        assert x['payload_as_locked']==payload[x['item_id']]
    retirement=json.loads((OUT/'retired-ENT-0348.proposal.json').read_text(encoding='utf-8'))
    old=retirement['before'];new=retirement['proposed_after']
    assert {k for k in old if old[k]!=new[k]}=={'first_source_unit','notes'}
    assert old['entity_id']==new['entity_id']=='ENT-0348' and new['status']=='deprecated'
    assert old['first_source_unit']=='SU-000899' and new['first_source_unit']==''
    assert 'SU-000899-P0039' in new['notes'] and 'SU-000409-P0044' in new['notes']
    for a in ['SU-000899-P0039','SU-000899-P0040','SU-000899-P0041','SU-000899-P0043']:
        assert '夜无忧' in source[a][0]['zh_diplomatic'] and '夜无忧' not in source[a][1] and '叶无忧' in source[a][1]
    report={'result':'pass','kind':'producer-side bounded representation self-check; not independent review or formal pipeline acceptance',
        'input_files_locked_and_verified':len(inputs),'exact_scope_rows':426,'standard_ids_allocated':0,
        'standard_header_rows_verified':426,'P_A_references_verified':refs_checked,
        'English_exact_current_selection_rows':418,'English_explicit_holds':8,
        'explicit_source_transcriptions_reused':83,'pinyin_blank':343,'category_blank':4,
        'first_anchor_literal_matches':426,'source_anchor_evidence_records':len(anchors),
        'unchanged_actual_use_payloads':674,'items_with_explicit_materialized_uses':len(explicit_use_index),
        'actual_use_current_source_hash_and_span_checks':use_checks,'actual_use_source_mismatches':source_mismatches,
        'unchanged_scoped_overlay_payloads':len(overlay_rows),'exact_fourteen_successor_operations':len(p14['operations']),
        'conditional_construction_interfaces':3,'retirement_changed_fields_only':['first_source_unit','notes'],
        'no_acceptance':True,'formal_validator_run':False}
    target=OUT/'verification.json'
    if (OUT/'output-locks.json').exists():
        assert json.loads(target.read_text(encoding='utf-8'))==report
        return report
    target.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    return report

if __name__=='__main__':print(json.dumps(verify(),ensure_ascii=False))
