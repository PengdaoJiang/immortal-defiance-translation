"""Read-only bounded byte/address/coverage verification for this local A.
Prints JSON; no file writes, source generation, installation, literary inference or stage acceptance.
"""
import copy
import hashlib
import json
from collections import Counter
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = Path('.')
P = ROOT/'build/cli-construction/m3-realms-two-shared-roots-20261011-dq/job-01'
C = ROOT/'build/cli-construction/m3-realm-counter-spirit-interfaces-20261011-du/job-01'
N = ROOT/'build/cli-construction/m3-reviewed-representation-20261007-n/job-02'
BA = ROOT/'build/cli-construction/m3-0079-literary-fields-producer-20261007-ba/job-01'
A_ID = '01a129b9-006a-7592-adb3-e39f0a3c7a42'


def sha(b):
    return hashlib.sha256(b).hexdigest().upper()


def readj(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))


def rows(p):
    return [json.loads(l) for l in p.read_text(encoding='utf-8-sig').splitlines()]


def ptr(o, path):
    for k in path.split('/')[1:]:
        o = o[int(k)] if isinstance(o, list) else o[k]
    return o


def put(o, path, value):
    ks=path.split('/')[1:]
    for k in ks[:-1]:
        o=o[int(k)] if isinstance(o,list) else o[k]
    o[int(ks[-1]) if isinstance(o,list) else ks[-1]]=value


def main():
    inputs=readj(JOB/'input-locks.json')
    reading=readj(JOB/'reading-scope.json')
    identity=readj(JOB/'identity.json')
    idx=readj(JOB/'disposition-index.json')
    assert all(x['adjudicator_task_id']==A_ID for x in [inputs,reading,identity,idx])
    assert len({x['task_id'] for x in identity['events']})==3
    for x in identity['events']:
        with (ROOT/x['source']).open('rb') as f:
            raw=f.readline()
        assert sha(raw)==x['event_bytes_sha256']
        assert raw.decode()==x['exact_event_utf8']
        assert json.loads(raw)==x['event'] and x['event']['thread_id']==x['task_id']
    assert idx['producer_task_id']=='01a12993-b706-7d20-8f3f-8878d4392c80'
    assert idx['counter_reviewer_task_id']=='01a129a3-ce00-7bf2-8c26-c0972a9cddc0'
    assert len(inputs['files'])==69
    changed=[]
    for x in inputs['files']:
        raw=(ROOT/x['path']).read_bytes()
        assert sha(raw)==x['sha256'] and len(raw)==x['bytes'], x['path']
        exact=sha(raw)==x['expected_upstream_sha256'] and len(raw)==x['expected_upstream_bytes']
        assert exact==x['matches_upstream']
        if not exact: changed.append(x['path'])
    assert changed==['AGENTS.md']
    ev=inputs['rule_change_evidence']
    assert sha(ev['old_file_text_recovered'].encode())==ev['old_file_sha256']=='B4B7989FB8779EFD3008A0B6DFD43093FEB78C8E7F6A5B01F3CF648EC6D4DB8E'
    assert sha((ROOT/'AGENTS.md').read_bytes())==ev['current_file_sha256']=='BEEA3016B68396553EC7D3CEB39D5FDA505FA161B55B8870304EDF337D9D2D80'
    events=[l for l in (P/'stdout.jsonl').open('rb') if sha(l)==ev['event_line_sha256']]
    assert len(events)==1
    original=json.loads(events[0])['item']['aggregated_output'].rstrip()+'\n'
    assert original==ev['old_file_text_recovered']
    for base in [P,C]:
        for x in readj(base/'handoff-locks.json')['outputs']:
            raw=(base/x['path']).read_bytes()
            assert sha(raw)==x['sha256'] and len(raw)==x['bytes']
    for x in idx['payload_locks'].values():
        assert sha((ROOT/x['path']).read_bytes())==x['sha256']

    ops=readj(P/'precise-operations.json')
    reviews=readj(C/'decisions.json')
    puses=rows(P/'affected-uses.jsonl')
    baseitems=rows(N/'item-choices.jsonl')
    itemmap={x['item_id']:copy.deepcopy(x) for x in baseitems}
    for delta in readj(BA/'literary-delta.json')['item_field_overrides']:
        obj=itemmap[delta['item_id']]
        for k,v in delta['set'].items():put(obj,'/'+k.replace('.','/'),v)
        for k in delta.get('remove_from_current',[]):obj.pop(k,None)
    routes=rows(N/'derived-use-routing.jsonl')
    effective_routes=copy.deepcopy(routes)
    assert len(ops['operations'])==len(reviews['operation_decisions'])==len(idx['operations'])==32
    opdoc=(C/'operation-review.md').read_text(encoding='utf-8')
    usedoc=(C/'use-review.md').read_text(encoding='utf-8')
    for n,(op,review,decision) in enumerate(zip(ops['operations'],reviews['operation_decisions'],idx['operations']),1):
        assert n==op['operation']==review['operation']==decision['operation']
        assert sha((ROOT/op['path']).read_bytes())==op['file_sha256']
        assert review['selector']==decision['selector']==op['selector']
        assert review['field']==decision['field']==op['field']
        assert review['reviewed_new']==op['new']
        assert review['reason'] in opdoc
        assert review['recommendation']=='support-current-locked-operation'
        assert decision['disposition']=='adopt-exact-locked-P-operation'
        if 'item_id' in op['selector']:
            obj=itemmap[op['selector']['item_id']]
            assert baseitems[op['line_number']-1]['item_id']==op['selector']['item_id']
        else:
            obj=effective_routes[op['line_number']-1]
            if 'overlay_id' in op['selector']:assert obj['overlay_id']==op['selector']['overlay_id']
            else:
                assert obj['record']=='routing_manifest'
                assert ptr(obj,op['field'].rsplit('/',1)[0])['filter_ordinal']==op['selector']['filter_ordinal']
        assert ptr(obj,op['field'])==op['old'], (n,op['field'])
        assert sha(op['old'].encode())==op['old_utf8_sha256']==review['old_utf8_sha256']
        assert sha(op['new'].encode())==op['new_utf8_sha256']==review['new_utf8_sha256']==decision['new_utf8_sha256']
        put(obj,op['field'],op['new'])

    assert len(ops['projection_addresses'])==len(reviews['projection_decisions'])==len(idx['projection_addresses'])==25
    for n,(x,v,a) in enumerate(zip(ops['projection_addresses'],reviews['projection_decisions'],idx['projection_addresses']),1):
        assert n==v['projection_address']==a['projection_address']
        assert x['of_operation']==v['of_operation']==a['of_operation']
        assert x['path']==v['path']==a['destination_path']
        assert x.get('field')==v['field']==a['field']
        assert x.get('line_number')==v['line_number']==a['line_number']
        assert sha((ROOT/x['path']).read_bytes())==x['file_sha256']
        if 'field' in x:
            assert ptr(readj(ROOT/x['path']),x['field'])==x['old']
            assert x['new']==ops['operations'][x['of_operation']-1]['new']==v['reviewed_new']
        else:
            assert (ROOT/x['path']).read_text(encoding='utf-8').splitlines()[x['line_number']-1]==x['old_line']
            assert sha(x['old_line'].encode())==x['old_line_utf8_sha256']
            assert sha(x['new_line'].encode())==x['new_line_utf8_sha256']
            assert x['new_line']==v['reviewed_new']
        assert v['reason'] in opdoc and v['recommendation']=='support-as-mirror-only'
        assert a['disposition']=='adopt-as-same-operation-view'

    src=readj(P/'source-read-scope.json')
    wanted={x['anchor']:x for x in src['paragraphs']}
    actual={}
    for line in (ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8'):
        p=json.loads(line)
        if p['paragraph_id'] in wanted:
            x=wanted[p['paragraph_id']]
            assert p['zh_critical']==x['text']
            assert p['critical_sha256']==x['text_sha256']==sha(x['text'].encode())
            actual[x['anchor']]=p['zh_critical']
    assert len(actual)==189 and set(actual)==set(wanted)
    headings={x['anchor']:x for x in src['headings']}
    matched=0
    for line in (ROOT/'build/manifests/source-units.jsonl').open(encoding='utf-8'):
        u=json.loads(line);a=u['source_unit_id']+'#heading'
        if a in headings:
            x=headings[a]
            assert x['text']==u['heading_critical'] and sha(x['text'].encode())==x['text_sha256']
            actual[a]=x['text'];matched+=1
    assert matched==2
    assert reading['paragraphs']==[{'anchor':x['anchor'],'text_sha256':x['text_sha256'],'read':'full paragraph'} for x in src['paragraphs']]
    assert reading['headings']==[{'anchor':x['anchor'],'text_sha256':x['text_sha256'],'read':'full heading'} for x in src['headings']]
    assert sha((ROOT/'build/zh-critical.txt').read_bytes())==src['source_critical_sha256']=='B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0'
    assert sha((ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json').read_bytes())=='D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA'

    baseline_use=ROOT/'build/cli-construction/m3-first-production-20261006-a/job-05/n4-usage-map.jsonl'
    r1items={'NOM-000952','NOM-001283','NOM-001982','NOM-003276','NOM-003320'}
    original_uses={n:json.loads(l) for n,l in enumerate(baseline_use.open(encoding='utf-8'),1) if any(i in l for i in r1items)}
    assert len(original_uses)==69
    assert set(original_uses)=={u['base_assignment']['line_number'] for u in puses[:69]}
    assert Counter(u['item_id'] for u in puses[:69])=={'NOM-000952':13,'NOM-001283':21,'NOM-001982':13,'NOM-003276':15,'NOM-003320':7}
    assert len(puses)==len(reviews['use_decisions'])==len(idx['uses'])==81
    new_units={1,5,6,7,21,25,27,28,29,30,33,34,70,71,72,73}
    rawlines=(P/'affected-uses.jsonl').read_text(encoding='utf-8').splitlines()
    for n,(u,v,a) in enumerate(zip(puses,reviews['use_decisions'],idx['uses']),1):
        assert n==a['affected_record']==a['P_jsonl_line']==v['affected_record']
        assert a['selector']==v['selector'] and a['anchor']==v['anchor']
        assert sha(rawlines[n-1].encode())==a['P_record_utf8_sha256']
        english=u.get('english_unit',u.get('reason'))
        assert english==v['reviewed_english'] and english in usedoc and v['reason'] in usedoc
        if n<=69:
            b=u['base_assignment']; old=original_uses[b['line_number']]
            assert old['source_anchor']==u['anchor']
            assert [old['span_start'],old['span_end']]==b['span'] and old['surface']==b['surface']
            assert u['item_id'] in old['candidate_item_ids']
            text=actual[u['anchor']]
            assert sha(text.encode())==u['source_text_sha256']
            start,end=u['new_consumption_span']
            assert text[start:end]==u['expanded_source_unit']
            assert (u['new_consumption_span']!=b['span'])==(n in {1,6})
        elif n<=73:
            row=next(x for x in effective_routes if x.get('overlay_id')==u['overlay_id'])
            assert row['english_unit']==english
            for key in ['source_anchor','source_span','source_surface','expanded_source_unit','target_item_ids','preserve','reader_task_id']:
                assert row[key]==u[key]
            text=actual[u['source_anchor']];start,end=u['source_span']
            assert text[start:end]==u['source_surface'] and text[start:start+len(u['expanded_source_unit'])]==u['expanded_source_unit']
            assert sha(text.encode())==u['source_paragraph_sha256']
        else:
            route=u['base_route'];old=next(x for x in routes if x.get('src')=='d2' and x.get('n')==route['n'])
            assert route==old and route['r']=='X'
            assert actual[route['a']][slice(*route['x'])]==route['s']
            e=next(x for x in effective_routes[0]['local_exceptions'] if x['filter_ordinal']==route['n'])
            assert e['reason']==u['reason']
        expected=('adopt-exact-locked-P-unit' if n in new_units else 'adopt-reason-only-inherit-route' if n>=74 else
                  'exclude-parent-english-override-inherit-form' if n in {2,3} else 'inherit-current-name-or-title-and-limits')
        assert a['disposition']==expected
        if n in {2,3}:
            keep=a['retain'];base=baseitems[keep['source_line']-1]
            assert base['item_id']==keep['selector']['item_id']
            assert ptr(base,keep['field'])==keep['value']
            assert base['current_forms'][0]['form_id']==keep['form_id']
            assert any(x['form_id']==keep['form_id'] for x in original_uses[keep['base_assignment_line']]['registered_relation'])
            assert a['exclude']['value']==english and keep['value']!=english
            assert v['recommendation']=='do-not-consume-literal-field-C1'

    assert 'Loss' not in json.dumps(itemmap['NOM-001982'],ensure_ascii=False)
    assert not any(x['selector'].get('item_id')=='NOM-001982' for x in ops['operations'])
    inherited_ids=['NOM-000095','NOM-000096','NOM-000374','NOM-000435','NOM-000438']
    assert sum(itemmap[i]['exact_use_binding']['exact_assignment_count'] for i in inherited_ids)==765
    for x in baseitems:
        if x['item_id'] in inherited_ids:assert itemmap[x['item_id']]['producer_choice']==x['producer_choice']
    for x in idx['explicit_inheritance']:
        assert sha((ROOT/x['path']).read_bytes())==x['sha256']
    assert idx['C1']['remaining_local_successor_required'] is False
    assert idx['C1']['new_English_from_C_or_A'] is False
    # If handed off, verification additionally locks all authored files without changing them.
    frozen=(JOB/'handoff-locks.json').exists()
    if frozen:
        for x in readj(JOB/'handoff-locks.json')['outputs']:
            raw=(JOB/x['path']).read_bytes()
            assert sha(raw)==x['sha256'] and len(raw)==x['bytes'],x['path']
    return {'adjudicator_task_id':A_ID,'result':'pass','scope':'bounded identity/hash/address/source-anchor/coverage verification only',
            'input_files':69,'exact_upstream_matches':68,'authorized_AGENTS_change':1,
            'P_outputs':11,'C_outputs':10,'canonical_operations':32,'projection_addresses':25,
            'source_paragraphs':189,'source_headings':2,'use_records':81,
            'use_disposition_counts':dict(Counter(x['disposition'] for x in idx['uses'])),
            'C1':'two literal /english_unit overrides excluded; retained preexisting form pointers verified; literary disposition in adjudication.md',
            'unchanged_main_name_assignments_inherited_only':765,
            'current_source_sha256':src['source_critical_sha256'],
            'm2_snapshot_sha256':'D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA',
            'chinese_projection':'inherited only, not recomputed','frozen_outputs_verified':frozen,
            'write_actions':'none','formal_QA_or_receipt_or_subject':'not run/not created; no future bytes certified'}


if __name__=='__main__':
    print(json.dumps(main(),ensure_ascii=False,indent=2))
