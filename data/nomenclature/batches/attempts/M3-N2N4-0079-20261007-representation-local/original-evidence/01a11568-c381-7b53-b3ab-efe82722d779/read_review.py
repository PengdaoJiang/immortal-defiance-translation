"""Read-only presentation and bounded checks for this independent review.
Does not assemble a candidate or write to any input location.
"""
import csv, hashlib, json, sys
from pathlib import Path
from collections import Counter, defaultdict
ROOT=Path('.')
JOB=Path(__file__).resolve().parent
BASE=ROOT/'build/cli-construction'
P=BASE/'m3-0079-literary-fields-producer-20261007-ba/job-01'
N=BASE/'m3-reviewed-representation-20261007-n/job-02'
AP=BASE/'m3-0079-existing-fields-projection-20261007-ap/job-01'
def js(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def jl(p): return [json.loads(s) for s in p.read_text(encoding='utf-8-sig').splitlines()]
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def out(d): print(json.dumps(d,ensure_ascii=False,separators=(',',':')))
choices=jl(N/'item-choices.jsonl')
routes=jl(N/'derived-use-routing.jsonl')
delta=js(P/'literary-delta.json')
sm=js(P/'source-mapping.json')
strategies={x['item_id']:x for x in csv.DictReader((P/'rendering-decisions.tsv').open(encoding='utf-8-sig'),delimiter='\t')}
def effective(d):
    d=json.loads(json.dumps(d))
    for mod in delta['item_field_overrides']:
        if mod['item_id']==d['item_id']:
            for field,value in mod['set'].items():
                keys=field.split('.'); node=d
                for key in keys[:-1]: node=node[key]
                node[keys[-1]]=value
            for field in mod.get('remove_from_current',[]): d.pop(field,None)
    refs=d['n2']['english_source_ids']
    for op in sm['package_reference_operations']:
        refs=[op['new'] if x==op['old'] else x for x in refs if not (x==op['old'] and op['new'] is None)]
    d['n2']['english_source_ids']=refs
    if d['item_id'] in sm['correspondence_overrides']: d['n2']['correspondence']=sm['correspondence_overrides'][d['item_id']]
    return d
mode=sys.argv[1]
if mode=='inventory':
    out({'candidate_keys':list(js(AP/'packages/0079/producer-candidate.json')),'choice_keys':dict(Counter(k for x in choices for k in x)),'route_keys':dict(Counter(k for x in routes for k in x)),'route_types':dict(Counter(x.get('src',x.get('record')) for x in routes))})
    for k in ['d1','d2','literary_use_overlay','conditional_source_binding','unresolved_source_unit']:
        x=next((x for x in routes if x.get('src',x.get('record'))==k),None)
        out({k:x})
elif mode in ('choices','compact'):
    skip={'status','producer_rework_task_id','p_rework_disposition','counter_review_recommendation','counter_review_issue_refs'}
    for i,d in enumerate(choices[int(sys.argv[2]):int(sys.argv[3])],int(sys.argv[2])+1):
        d=effective(d)
        if mode=='compact':
            d['exact_use_binding']={'exact_assignment_count':d['exact_use_binding']['exact_assignment_count'],'reviewed_derivation_count':d['exact_use_binding']['reviewed_derivation_count']}
            if d.get('p_rework_reason')==d['producer_reason']: d['p_rework_reason']='[identical to producer_reason]'
            if d['producer_reason'].startswith('The selected form survives the applicable six literary tests'): d['producer_reason']='[shared six-test inheritance previously read]'
            if d['use_policy'].startswith('Use this item’s selected English for every exact assigned registered use.'): d['use_policy']='[shared exact-use policy previously read: grammar/modifiers; no imported stage system]'
        out({'row':i,'strategy_row':strategies[d['item_id']],**{k:v for k,v in d.items() if k not in skip}})
elif mode=='routes':
    start,stop=map(int,sys.argv[2:4])
    for i,d in enumerate(routes[start:stop],start+1):
        for rep in delta['current_route_replacements']:
            if all(d.get(k)==v for k,v in rep['selector'].items()): d=rep['replacement']
        out({'row':i,**d})
elif mode=='route-groups':
    kind=sys.argv[2]
    groups=defaultdict(list)
    for i,d in enumerate(routes):
        if d.get('src')!=kind: continue
        # Only identical judgment payloads share a group; retain every locator.
        loc={k:d[k] for k in ('n','a','x','s') if k in d}
        payload={k:v for k,v in d.items() if k not in ('n','a','x','s')}
        groups[json.dumps(payload,ensure_ascii=False,sort_keys=True)].append(loc)
    for i,(g,locs) in enumerate(groups.items(),1):
        out({'group':i,'judgment':json.loads(g),'count':len(locs),'locators':locs})
elif mode=='route-judgments':
    kind=sys.argv[2]; groups=defaultdict(list)
    for i,d in enumerate(routes):
        if d.get('src')!=kind: continue
        payload={k:v for k,v in d.items() if k not in ('n','a','x')}
        groups[json.dumps(payload,ensure_ascii=False,sort_keys=True)].append(d['n'])
    start,stop=(int(sys.argv[3]),int(sys.argv[4])) if len(sys.argv)>3 else (0,len(groups))
    out({'total_records':sum(map(len,groups.values())),'unique_judgment_payloads':len(groups),'shown':[start+1,min(stop,len(groups))],'grouping':'Only a/n/x locators elided; every substantive field, source surface and differing English preserved. Not a claim to reread source paragraphs.'})
    for i,(g,ns) in enumerate(list(groups.items())[start:stop],start+1):
        ranges=[]; lo=hi=ns[0]
        for n in ns[1:]:
            if n==hi+1: hi=n
            else: ranges.append(str(lo) if lo==hi else f'{lo}-{hi}');lo=hi=n
        ranges.append(str(lo) if lo==hi else f'{lo}-{hi}')
        out({'group':i,'judgment':json.loads(g),'count':len(ns),'n_ranges':','.join(ranges)})
elif mode=='overlay-view':
    start,stop=map(int,sys.argv[2:4])
    skip={'reader_task_id','source_paragraph_sha256','source_input_lock','location'}
    for i,d in enumerate(routes[start:stop],start+1):
        for rep in delta['current_route_replacements']:
            if all(d.get(k)==v for k,v in rep['selector'].items()): d=rep['replacement']
        out({'row':i,**{k:v for k,v in d.items() if k not in skip}})
elif mode=='checks':
    checks=[]
    def check(path,expected,base=ROOT):
        actual=digest(base/path);checks.append({'path':str((base/path).relative_to(ROOT)).replace('\\','/'),'expected':expected,'actual':actual,'equal':actual==expected})
    check('handoff-locks.json','789A8E27F4CB35097B1369C9E7995AEEE18DC46A97198B04A70B6E1066140DEA',P)
    for ref in js(P/'input-locks.json')['inputs']: check(ref['path'],ref['sha256'])
    for key in ('baseline','current_decision_artifacts'):
        for ref in js(P/'effective-representation.json')[key]: check(ref['path'],ref['sha256'])
    for ref in js(P/'handoff-locks.json')['outputs']: check(ref['path'],ref['sha256'],P)
    unique={x['path']:x for x in checks}
    r={'reviewer_task_id':json.loads((JOB/'stdout.jsonl').open(encoding='utf-8-sig').readline())['thread_id'],'checked_references':len(checks),'unique_files':len(unique),'mismatches':[x for x in checks if not x['equal']],'files':list(unique.values()),'limit':'Byte agreement only; no literary acceptance.'}
    (JOB/'input-verification.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    out({k:v for k,v in r.items() if k!='files'})
elif mode=='paragraphs':
    wanted=set(sys.argv[2:]); rows=jl(ROOT/'build/manifests/paragraphs.jsonl')
    for d in rows:
        if any(a in d.values() for a in wanted): out(d)
elif mode=='candidate':
    d=js(AP/'packages/0079/producer-candidate.json')
    key=sys.argv[2]
    if key=='item_records':
        for row in d[key][int(sys.argv[3]):int(sys.argv[4])]: out(row)
    else: out(d[key])
elif mode=='ap-check':
    candidate=js(AP/'packages/0079/producer-candidate.json')
    byid={x['item_id']:x for x in choices}
    items={x['item_id']:x for x in csv.DictReader((ROOT/'data/nomenclature/items.tsv').open(encoding='utf-8-sig'),delimiter='\t')}
    owners=list(csv.DictReader((P/'owner-promotions.tsv').open(encoding='utf-8-sig'),delimiter='\t'))
    rows=candidate['item_records']
    out({'ap_record_count':len(rows),'all_locked_literary_records_equal_n':all(x['locked_literary_record']==byid[x['item_id']] for x in rows),'all_selected_english_equal_n':all(x['selected_english']==byid[x['item_id']]['producer_choice'] for x in rows),'all_n2_projection_equal_n':all(x['n2_source_projection']==byid[x['item_id']]['n2'] for x in rows),'all_old_owner_pointers_match_current':all(x['owner_projection']['canonical_owner_id']==items[x['item_id']]['canonical_owner_id'] for x in rows),'existing_pointers':sum(bool(x['owner_projection']['canonical_owner_id']) for x in rows),'new_owner_rows':len(owners),'promoted_items_exact_empty_set':{x['item_id'] for x in owners}=={x['item_id'] for x in rows if not x['owner_projection']['canonical_owner_id']},'new_owner_identity_anchor_equal_current':all(x['zh']==items[x['item_id']]['zh_form'] and x['first_source_unit']==items[x['item_id']]['first_source_unit'] and x['context_anchor']==items[x['item_id']]['context_anchor'] for x in owners)})
    for x in rows:
        selected=x['n3_rendering_design'].get('selected_rendering_id')
        if selected: out({'item':x['item_id'],'old_or_ap_selected':x['n3_rendering_design'],'current_decision':strategies[x['item_id']]})
    for key in ['current_m2_binding','whole_book_use_summary','formal_receipt','formal_acceptance']:
        out({key:candidate[key]})
elif mode=='bounded-check':
    sys.dont_write_bytecode=True
    sys.path.insert(0,str(ROOT))
    from scripts import novel_pipeline as pipeline
    def tab(p):
        with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f,delimiter='\t'))
    rows=js(AP/'packages/0079/producer-candidate.json')['item_records']
    pars={x['paragraph_id']:x for x in jl(ROOT/'build/manifests/paragraphs.jsonl')}
    items={x['item_id']:x for x in tab(ROOT/'data/nomenclature/items.tsv')}
    owners=tab(P/'owner-promotions.tsv')
    V=BASE/'m3-reviewed-formal-projection-20261007-v/job-01/candidate'
    checks={
      'ap_94_literary_records_equal_n':all(x['locked_literary_record']==next(c for c in choices if c['item_id']==x['item_id']) for x in rows),
      '94_distinct_choices_and_strategies':len(choices)==len(strategies)==len({x['item_id'] for x in choices})==94,
      '14_forms':sum(len(x['current_forms']) for x in choices)==14,
      'all_strategies_legal':all(x['strategy'] in pipeline.NOMENCLATURE_RENDERING_STRATEGIES for x in strategies.values()),
      'exact_28_empty_owners':{x['item_id'] for x in owners}=={x['item_id'] for x in rows if not x['owner_projection']['canonical_owner_id']},
      '66_existing_owner_pointers_equal_current':all(x['owner_projection']['canonical_owner_id']==items[x['item_id']]['canonical_owner_id'] for x in rows if x['owner_projection']['canonical_owner_id']),
      '28_empty_owners_null_equals_empty_string':all(not items[x['item_id']]['canonical_owner_id'] for x in rows if not x['owner_projection']['canonical_owner_id']),
      '28_owner_identity_anchor_equal_current':all(x['zh']==items[x['item_id']]['zh_form'] and x['first_source_unit']==items[x['item_id']]['first_source_unit'] and x['context_anchor']==items[x['item_id']]['context_anchor'] for x in owners),
      '28_owner_categories_compatible':all(x['category'] in pipeline.TERM_CATEGORIES and items[x['item_id']]['kind'] in pipeline.CANDIDATE_CATEGORY_TO_NOMENCLATURE_KINDS[x['category']] for x in owners),
      'owner_id_unique':len({x['proposed_owner_id'] for x in owners})==28,
      'B571_critical':digest(ROOT/'build/zh-critical.txt')=='B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0',
      'D82B_snapshot':digest(ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json')=='D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA'
    }
    occupied=set(x['term_id'] for base in [ROOT/'data',V] for x in tab(base/'termbase/terms.tsv'))
    checks['28_proposed_ids_clear_root_and_v']=not occupied&{x['proposed_owner_id'] for x in owners}
    binding=[]
    for rep in delta['current_route_replacements']:
        x=rep['replacement'];p=pars[x['source_anchor']];a,b=x['source_span']
        val={'selector_unique':sum(all(r.get(k)==v for k,v in rep['selector'].items()) for r in routes)==1,'span_exact':p['zh_critical'][a:b]==x['source_surface'],'paragraph_hash_exact':p['critical_sha256']==x['source_paragraph_sha256']==pipeline.sha256_text(p['zh_critical']),'patch_ids_exact':p['patch_ids']==x['patch_ids']}
        binding.append({'id':x['overlay_id'],'source_anchor':x['source_anchor'],**val})
    checks['all_3_current_bindings']=all(all(v for k,v in x.items() if k not in ('id','source_anchor')) for x in binding)
    oldids={x['existing_exact_row'] for x in strategies.values() if x['row_action']=='new-proposal-preserve-old'}
    oldrows=[x for x in tab(V/'nomenclature/rendering-candidates.tsv') if x['rendering_id'] in oldids]
    checks['nine_old_rows_exist_and_same_english']=len(oldrows)==9 and all(x['english_form']==strategies[x['item_id']]['english_form'] for x in oldrows)
    r={'checks':checks,'failed':[k for k,v in checks.items() if not v],'binding_checks':binding,'strategy_counts':dict(Counter(x['strategy'] for x in strategies.values())),'note':'No QA gate/subject/receipt, no literary verdict by code. A prior raw pointer comparison reported false because 28 ap nulls differ from formal empty strings; nonempty pointers are compared separately here.'}
    (JOB/'bounded-verification.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    out(r)
    for x in oldrows: out({'old_rendering_row':x})
    out({'R06_001_current':[x for x in routes if x.get('overlay_id')=='R06-ORD-001'],'all_routes_at_1354P33':[x for x in routes if x.get('source_anchor',x.get('a'))=='SU-001354-P0033']})
