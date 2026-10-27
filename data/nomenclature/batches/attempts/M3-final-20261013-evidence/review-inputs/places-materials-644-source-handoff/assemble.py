"""Reproduce the assigned 644-item mechanical handoff; never writes source tables.

Python standard library only. Drafts may be regenerated until --freeze. After
output-locks.json exists, a run verifies inputs/outputs and performs zero writes.
This script does not perform novel_pipeline installation or literary acceptance.
"""
import argparse
import collections
import copy
import csv
import hashlib
import io
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = Path('.')
P = ROOT/'build/native-construction/m3-p-places-materials-20261013'
COMB = ROOT/'build/native-construction/m3-final-single-combination-20261013'
BASE = COMB/'common-base/standard-candidate-root'
FS = ROOT/'build/cli-construction/m3-final-candidate-and-independent-channel-20261013-fs/job-01/build/candidate-combination'
REPORT = ROOT/'build/native-construction/m3-final-independent-channel-20261013/fs01-transfer-verification-20261013/REPORT.md'
PACKAGES = {'0078':18,'formations':78,'materials':146,'measures':18,'places':369,'wanglin':15}
TASK = '01a133b0-8bc5-7ea1-a04f-4c770c5573fb'
LOCKS = {
    P/'output-locks.json':'42C2DE0A0C4020F0A5E89E4A2169D00BCD8C9E0BAF567943560A4249B9F35767',
    P/'supplement-rendering-fields-20261013/output-locks.json':'8D8862A52A6EF97057FBE8E97AB6121518C39CD58A136D955D295929213B5DDE',
    P/'strategy-supplement-20261013/output-locks.json':'EE83719FD37D42395F257D0D04056FE67C15C3DF0BEF0E094D3F40EB23CE2DB8',
    P/'local-five-carrier-repairs-20261013/output-locks.json':'8FD40832134CD5616852545FA3E7341D4EA5EB1F31972EA54CE8C84E44BF36F6',
    COMB/'common-base/common-base-lock.json':'F93F4CE6A6B72E59DA27BDB28CE00B68FDA251D55BB0CFF7BBE8713B83194F55',
    COMB/'id-allocation-candidate.tsv':'53EC1D9607360641BE31D72C2995A9C76A7F1234C8C193B9FE47A306BC9E4868',
    FS/'materialization/actual-use-payloads.jsonl':'8983FFBD486381D039395C8778A690D4276BB86494D91D46A7830C0556AB3C27',
    REPORT:'96D8ADDADE24560C862C043CC2E959825761A6D5CF62BB4C72E0F56186F5F531',
    FS/'output-locks.json':'A51D3C849C3670B37E3AB725FCA1532E5BE13B086E76AB5B9D0E74FCB2182911',
}
INPUTS={}
CACHE={}
LINES={}
CONFLICTS=[]

def digest(b): return hashlib.sha256(b).hexdigest().upper()
def rel(p): return Path(p).relative_to(ROOT).as_posix()
def canon(x): return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def read(p, expected=None):
    p=Path(p)
    if p not in CACHE:
        b=p.read_bytes(); CACHE[p]=b
        INPUTS[rel(p)]={'path':rel(p),'sha256':digest(b),'bytes':len(b)}
    if expected is not None:
        assert digest(CACHE[p])==expected.upper(), ('input-hash',rel(p),expected,digest(CACHE[p]))
    return CACHE[p]
def js(p): return json.loads(read(p).decode('utf-8-sig'))
def lines(p):
    p=Path(p)
    if p not in LINES: LINES[p]=read(p).decode('utf-8-sig').splitlines()
    return LINES[p]
def jl(p):
    return [(n,json.loads(s),s) for n,s in enumerate(lines(p),1) if s]
def source(p,n=None,pointer=None):
    read(p)
    v={'path':rel(p),'sha256':INPUTS[rel(p)]['sha256']}
    if n is not None:
        line=lines(p)[n-1]
        v.update(line_1_based=n,line_sha256=digest(line.encode('utf-8')))
    if pointer is not None: v['json_pointer']=pointer
    return v
def table(p,key):
    rows=list(csv.DictReader(io.StringIO(read(p).decode('utf-8-sig')),delimiter='\t'))
    d={x[key]:x for x in rows}; assert len(d)==len(rows),('duplicate-row-key',p)
    return d
def write(name,values,jsonl=False):
    dest=HERE/name
    assert dest.parent.resolve()==HERE.resolve(), ('output-scope',name)
    if jsonl: text=''.join(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n' for x in values)
    else: text=json.dumps(values,ensure_ascii=False,indent=2)+'\n'
    dest.write_text(text,encoding='utf-8',newline='\n')
def path_input(s):
    p=Path(s)
    if p.is_absolute(): return p
    return ROOT/p

def verify_given():
    for p,h in LOCKS.items(): read(p,h)
    read(ROOT/'AGENTS.md')
    verification=[]; historical=[]
    for lock in list(LOCKS)[:4]:
        l=js(lock)
        for obj in l['files']:
            p=lock.parent/obj['path']; read(p,obj['sha256'])
            if 'bytes' in obj: assert len(read(p))==obj['bytes']
        verification.append({'lock':source(lock),'output_files_verified':len(l['files'])})
        il=js(lock.parent/'input-locks.json')
        for obj in il['files']:
            p=path_input(obj['path']); b=read(p); h=digest(b)
            if h!=obj['sha256'].upper():
                allowed=rel(p)=='docs/workflow/continuation-20260919.md'
                historical.append({'input_lock':rel(lock.parent/'input-locks.json'),'path':rel(p),
                    'locked_sha256':obj['sha256'],'current_sha256':h,
                    'disposition':'progress-entry drift acknowledged in assigned entry; old literary locks retained' if allowed else 'unexpected drift'})
                assert allowed, historical[-1]
    cb=js(COMB/'common-base/common-base-lock.json')
    for p,h in cb['output_files_sha256'].items(): read(BASE/p,h)
    fl=js(FS/'output-locks.json')
    entries=fl.get('files',[])
    fmap={x['path']:x for x in entries}
    # Payload, routing and selected-source projections must be actual frozen FS01 files.
    for name in ['materialization/actual-use-payloads.jsonl','materialization/actual-use-routing-index.jsonl','materialization/english-main-selections-with-source-payloads.jsonl']:
        assert name in fmap, ('FS01-lock-path',name,list(fmap)[:3])
        read(FS/name,fmap[name]['sha256'])
    return {'supplied_locks':len(LOCKS),'P_output_bundles':verification,
            'common_base_files_verified':len(cb['output_files_sha256']),
            'historical_progress_entry_drift':historical,
            'reused_independent_scope':source(REPORT)}

def build():
    v=verify_given()
    main_table='nomenclature/english-main-selections.tsv'
    rend_table='nomenclature/rendering-candidates.tsv'
    name_table='nomenclature/name-analysis.tsv'
    key_fields={main_table:'item_id',rend_table:'rendering_id',name_table:'name_analysis_id',
                'termbase/entities.tsv':'entity_id','termbase/terms.tsv':'term_id','termbase/aliases.tsv':'alias_id'}
    tables={t:table(BASE/t,k) for t,k in key_fields.items()}
    current=copy.deepcopy(tables)
    inherited=jl(P/'member-inheritance.jsonl')
    members={x['item_id']:(n,x) for n,x,_ in inherited}
    scope=set(members)
    assert len(scope)==644
    assert dict(collections.Counter(x['package'] for _,x,_ in inherited))==PACKAGES
    allocation=table(COMB/'id-allocation-candidate.tsv','standard_id')
    new_alloc={x['item_id']:x for x in allocation.values() if x['id_type']=='REND' and x['item_id'] in scope}
    assert {k:x['standard_id'] for k,x in new_alloc.items()}=={
        'NOM-000175':'REND-006971','NOM-001327':'REND-006973','NOM-003296':'REND-006975','NOM-003297':'REND-006976'}
    events=collections.defaultdict(list)
    proposals=collections.defaultdict(list)
    conditions=collections.defaultdict(list)
    supplements=collections.defaultdict(list)
    def put(t,key,f,b,a,item,src,kind,allow_preapplied=False,allow_rebase=False):
        assert item in scope, ('out-of-scope',item)
        if t==name_table: assert f=='recommended_strategy'
        if t.startswith('termbase/'):
            assert f in ('en_preferred','en_alias','notes'), ('protected-owner-field',t,f)
        assert t in current
        row=current[t].setdefault(key,{})
        now=row.get(f)
        if now!=b and now!=a and not allow_rebase:
            CONFLICTS.append({'type':'unresolved-field-before','table':t,'row_key':{key_fields[t]:key},
                              'field':f,'item_id':item,'supplied_before':b,'actual_stage_before':now,'after':a,'source':src})
            return
        ev={'item_id':item,'source':src,'nature':kind,'source_before':b,'source_after':a,
            'stage_before':now,'stage_after':a,'source_before_relation':
            'exact-stage-before' if now==b else ('already-after' if now==a else 'common-base/layer rebase; retained source before')}
        if now!=b and now==a and not allow_preapplied:
            ev['idempotent']=True
        events[(t,key,f)].append(ev)
        row[f]=a
        if 'new' in kind or 'proposal' in kind: proposals[item].append(src)

    # Stage 1: original P owner confirmations, then localized P representations.
    op=P/'owner-confirmations.jsonl'
    for n,x,_ in jl(op):
        t='termbase/'+x['carrier_table']+'.tsv'; key=x['fb_standard_owner_id_unchanged']
        for f,a in x['after'].items():
            if a!=x['before'].get(f): put(t,key,f,x['before'].get(f),a,x['item_id'],source(op,n),'P-confirmed owner representation')
    loc=P/'localized-after-delta.jsonl'
    localized={}
    for n,x,_ in jl(loc):
        item=x['item_id']; localized[item]=x
        src=source(loc,n); kind=x['decision_kind']
        for f in ['english_main','raw_selected_expression','conditional_limit','selection_state']:
            stage=current[main_table][item].get(f)
            original=x['before'].get(f)
            # FS01 has already consumed FN02's hold/after projection. Prove that
            # intermediate exact value before rebasing the later real-P decision.
            rebase=stage not in (original,x['after'][f])
            if rebase:
                assert f in x['fn02_input']['record']['after'],(item,f,'missing FN02 intermediate')
                assert stage==x['fn02_input']['record']['after'][f],(item,f,'unknown intermediate')
            put(main_table,item,f,x['before'].get(f),x['after'][f],item,src,kind,allow_preapplied=True,
                allow_rebase=rebase)
            if rebase:
                ev=events[(main_table,item,f)][-1]
                ev['verified_intermediate']={'value':stage,'source_record':x['fn02_input'],
                                            'basis':'common base equals exact FN02 after, before later real-P successor'}
        cf=x['after']['conditional_forms']
        # Display serialization only; the complete structured conditions remain alongside it.
        value='; '.join(z.get('form',z.get('english')) for z in cf)
        stage_cf=current[main_table][item]['conditional_constructions']
        fn02_cf='; '.join(z['form'] for z in x['fn02_input']['record']['after']['conditional_forms'])
        assert stage_cf in (x['before']['conditional_constructions'],fn02_cf,value),(item,'unknown conditional intermediate')
        put(main_table,item,'conditional_constructions',x['before']['conditional_constructions'],value,item,src,kind,
            allow_preapplied=True,allow_rebase=True)
        events[(main_table,item,'conditional_constructions')][-1]['verified_intermediate']={
            'value':stage_cf,'source_record':x['fn02_input'],
            'basis':'complete FN02 structured forms retained; semicolon serialization is a display projection only'}
        conditions[item].append({'source':src,'conditional_forms':copy.deepcopy(cf),'conditional_limit':x['after']['conditional_limit']})
        oc=x['owner_carrier']; t='termbase/'+('entities' if oc['key'].startswith('ENT-') else 'terms')+'.tsv'
        put(t,oc['key'],oc['field'],oc['before'],oc['after'],item,src,kind)
        rid=x['fb_carrier']['key']['rendering_id']
        if rid:
            put(rend_table,rid,'english_form',x['before']['english_main'],x['after']['english_main'],item,src,kind,allow_preapplied=True)

    # Stage 2: four heads use only the already-reserved standard IDs.
    rp=P/'supplement-rendering-fields-20261013/rendering-fields.jsonl'
    for n,x,_ in jl(rp):
        item=x['item_id']; a=new_alloc[item]; key=a['standard_id']; src=source(rp,n)
        assert a['candidate_english_form']==x['english_form_guard']==localized[item]['after']['english_main']
        assert a['candidate_strategy']==x['after']['strategy']
        allocation_src=source(COMB/'id-allocation-candidate.tsv')
        supplements[item].append({'source':src,'record':x,'reserved_mapping':a,'mapping_source':allocation_src})
        put(main_table,item,'rendering_id','',key,item,allocation_src,'inherited sole-outlet ID reservation')
        for f,val in [('item_id',item),('english_form',x['english_form_guard']),('strategy',x['after']['strategy'])]:
            put(rend_table,key,f,None,val,item,src,'new P headword and strategy with reserved ID')

    # Stage 3: selected strategy and NAME fields; English proposals are separate.
    sp=P/'strategy-supplement-20261013/strategy-delta.jsonl'
    for n,x,_ in jl(sp):
        item=x['item_id']; supplements[item].append({'source':source(sp,n),'record':x})
        if item in new_alloc:
            assert current[rend_table][new_alloc[item]['standard_id']]['strategy']==x['after']['strategy']; continue
        key=x['target']['selector']['rendering_id']
        put(rend_table,key,'strategy',x['before']['strategy'],x['after']['strategy'],item,source(sp,n),'new P strategy proposal')
    np=P/'strategy-supplement-20261013/name-strategy-delta.jsonl'
    for n,x,_ in jl(np):
        key=x['target']['selector']['name_analysis_id']
        assert tables[name_table][key]['status']!='superseded'
        put(name_table,key,'recommended_strategy',x['before']['recommended_strategy'],x['after']['recommended_strategy'],
            x['item_id'],source(np,n),'new P English strategy; Chinese and notes unchanged')
        supplements[x['item_id']].append({'source':source(np,n),'record':x})
    ep=P/'strategy-supplement-20261013/english-main-delta.jsonl'
    for n,x,_ in jl(ep):
        item=x['item_id']; kind=x['disposition']; src=source(ep,n)
        for target in x['targets']:
            t=target['table']; key=target['selector'][key_fields[t]]
            for f,a in target['after'].items():
                put(t,key,f,target['before'].get(f),a,item,src,kind)
        conditions[item].append({'source':src,'conditional_forms':x['conditional_forms'],'basis':x['basis']})
        supplements[item].append({'source':src,'record':x})

    # Stage 4: precise carrier successor, including title provenance and ALIAS.
    fp=P/'local-five-carrier-repairs-20261013/field-delta.jsonl'
    for n,x,_ in jl(fp):
        t=x['table']; key=x['selector'][key_fields[t]]; item=x['item_id']; src=source(fp,n)
        assert digest(read(BASE/t))==x['baseline_sha256']
        for f,a in x['after'].items():
            put(t,key,f,x['before'][f],a,item,src,'exact inherited adjudicated carrier successor')
        supplements[item].append({'source':src,'record':x})
    rules=[{'source':source(P/'local-five-carrier-repairs-20261013/title-use-rules.jsonl',n),'record':x}
           for n,x,_ in jl(P/'local-five-carrier-repairs-20261013/title-use-rules.jsonl')]
    # Seven title rules include package-wide force/rank, black-haired and heading limits.
    for item in ['NOM-001417','NOM-001522']:
        conditions[item].append({'source':source(P/'local-five-carrier-repairs-20261013/title-use-rules.jsonl'),
                                'full_shared_title_rules':rules})

    # Net effects are always based on the assigned common base, never source before snapshots.
    deltas=[]
    for (t,key,f),es in sorted(events.items()):
        b=tables[t].get(key,{}).get(f); a=current[t][key][f]
        deltas.append({'table':t,'row_key':{key_fields[t]:key},'field':f,'before':b,'after':a,
            'item_id':es[-1]['item_id'],'idempotent':b==a,'row_present_in_common_base':key in tables[t],
            'operation':'assert-idempotent' if b==a else ('set-field' if key in tables[t] else 'reserved-row-field'),
            'baseline':source(BASE/t),'nature':es[-1]['nature'],'evidence_chain':es})

    # All raw direct object associations PLUS previously verified route bindings.
    routing=jl(FS/'materialization/actual-use-routing-index.jsonl')
    by_line={x['unrouted_file_line_1_based']:(n,x) for n,x,_ in routing}
    assert len(by_line)==6459
    rawfile=FS/'materialization/actual-use-payloads.jsonl'
    payloads=jl(rawfile); assert len(payloads)==43723
    raw_by_line={n:(x,s) for n,x,s in payloads}
    usemaps=[]; per_item=collections.defaultdict(list); package_routes=[]; cross_scope_routes=[]
    routing_by_key={x['source_record_key']:x for _,x,_ in routing}
    for n,x,s in payloads:
        direct=set(x.get('associated_item_ids') or [])
        if x.get('item_id'): direct.add(x['item_id'])
        rt=by_line.get(n)
        route_items=set(rt[1].get('linked_item_ids',[])) | set(rt[1].get('cross_package_item_ids',[])) if rt else set()
        ids=(direct|route_items)&scope
        pkg=rt[1]['package'] if rt else None
        if not ids and pkg not in PACKAGES: continue
        key=f"{x['route']}:{x['record_number']}:line-{n}"
        if rt: assert key==rt[1]['source_record_key']
        m={'source_record_key':key,'aggregate_source':source(rawfile,n),'origin':{
            'path':x['source_path'],'sha256':x['source_sha256'],'record_number':x['record_number']},
            'direct_item_id':x.get('item_id'),'associated_item_ids':x.get('associated_item_ids',[]),
            'all_explicit_item_ids':sorted(direct),'scope_item_ids':sorted(ids),'routing_record':
            {'source':source(FS/'materialization/actual-use-routing-index.jsonl',rt[0]),'record':rt[1]} if rt else None,
            'association_basis':'outer item_id/associated_item_ids and locked routing only; no English match',
            'raw_record_sha256_canonical_json':digest(canon(x).encode('utf-8')),
            'destination':'scoped object associations with complete inherited application' if ids else rt[1]['disposition_class'],
            'destination_kind':'scoped-object' if ids else ('cross-scope-exact-object' if route_items else 'package-shared-or-bounded-disposition'),
            'raw_record':x}
        usemaps.append(m)
        for item in ids: per_item[item].append(key)
        if rt and pkg in PACKAGES and not ids:
            if route_items: cross_scope_routes.append(key)
            else: package_routes.append(key)
    direct_count=sum(bool(set(m['all_explicit_item_ids'])&scope) for m in usemaps)
    routing_linked=sum(bool(m['routing_record'] and m['scope_item_ids']) for m in usemaps)

    # Source-key / pointer current-use changes are kept apart from raw history.
    use_deltas=[]
    up=P/'strategy-supplement-20261013/actual-use-fragment-delta.jsonl'
    for n,x,_ in jl(up):
        d={'item_id':x['item_id'],'source':source(up,n),'nature':
           'exact adopted carrier recovery' if x['item_id']=='NOM-001418' else 'new local P Five-Element proposal',
           'P_record':x,'raw_historical_source_unchanged':True}
        if 'source_record_key' in x:
            line=x['source_line_1_based']; raw,rawline=raw_by_line[line]
            key=f"{raw['route']}:{raw['record_number']}:line-{line}"
            assert key==x['source_record_key']
            orig=json.loads(lines(path_input(x['source_path']))[line-1])
            assert digest(json.dumps(orig,ensure_ascii=False,separators=(',',':')).encode('utf-8'))==x['source_record_sha256']
            # Inherited FS transport can change outer fields. The exact lexical pointer must agree.
            assert x['field']=='source_record.payload.english'
            assert orig['payload']['english']==raw['payload']['english']==x['before']
            assert x['item_id'] in (set(raw.get('associated_item_ids') or [])|{raw.get('item_id')})
            d.update(source_record_key=key,aggregate_source=source(rawfile,line),
                     json_pointer='/payload/english',before=x['before'],after=x['after'],
                     preserved_application=x['preserved_application'],P_source_before=source(path_input(x['source_path']),line))
        else:
            d.update(target='exact item/form construction; do not infer record pointers',
                     before=x['before'],after=x['after'],form_id=x.get('form_id'))
        use_deltas.append(d)
    # Five exact geographical and 58 title anchors are new bindings, not duplicate sentences.
    for name in ['actual-place-uses.jsonl','actual-title-bindings.jsonl']:
        pp=P/'local-five-carrier-repairs-20261013'/name
        for n,x,_ in jl(pp):
            use_deltas.append({'item_id':x['item_id'],'source':source(pp,n),
                'nature':'exact adopted local anchor binding','target':'current naming fragment at the locked source span/layer',
                'binding':x,'raw_historical_source_unchanged':True})
    tp=P/'local-five-carrier-repairs-20261013/inherited-title-operations.jsonl'
    title_operations=[]
    for n,x,_ in jl(tp):
        origsrc=x['source']; read(path_input(origsrc['path']),origsrc['file_sha256'])
        line=lines(path_input(origsrc['path']))[origsrc['line_1_based']-1]
        assert line==origsrc['text']; assert json.loads(line)==x['record']
        title_operations.append({'source':source(tp,n),'record':x})
    assert len(title_operations)==11

    # Full inherited package carriers matter even where a raw aggregate has no
    # item key (materials/place clauses, observer/benefactor policies, exceptions).
    # Keep file-level scopes and byte-exact text; no prose-to-item guessing.
    fslock={x['path']:x for x in js(FS/'output-locks.json')['files']}
    condition_carriers=[]; package_carrier_refs=collections.defaultdict(list)
    prefix='evidence/streams/EN04/candidate/effective-use-after/'
    extra_suffixes=('__local-exceptions.md','__representation.md')
    for path,obj in sorted(fslock.items()):
        if path.startswith(prefix):
            pkg=path[len(prefix):].split('/')[0]
            relevant=pkg in PACKAGES
        elif path.startswith('evidence/streams/EN04/evidence/wanglin/') and path.endswith(extra_suffixes):
            pkg='wanglin'; relevant=True
        else: relevant=False
        if not relevant: continue
        pp=FS/path; b=read(pp,obj['sha256'])
        rec={'package':pkg,'source':source(pp),'content_utf8_exact':b.decode('utf-8-sig'),
             'disposition':'inherit locked package carrier with its own effective priority; later explicit P successors govern only their exact scopes',
             'no_record_association_inferred':True}
        condition_carriers.append(rec)
        package_carrier_refs[pkg].append(source(pp))
    assert all(package_carrier_refs[p] for p in PACKAGES)

    # Per-member effective source and complete condition carriers are retained unchanged.
    selection_payloads={x['item_id']:(n,x) for n,x,_ in jl(FS/'materialization/english-main-selections-with-source-payloads.jsonl')}
    p_full_lines={}
    handoffs=[]
    for item,(n,m) in sorted(members.items()):
        mr=m['member_source']; mp=path_input(mr['path'])
        text=lines(mp)[mr['line_1_based']-1]
        assert digest(text.encode('utf-8'))==mr['line_sha256']
        member=json.loads(text); assert member['item_id']==item
        psrc=m['p_source_reference']; pp=path_input(psrc['resolved_file_path'])
        read(pp,psrc['sha256'])
        locator=psrc['locator']; tail=locator.rsplit(':',1)[1]
        if tail.isdigit():
            ln=int(tail); ptext=lines(pp)[ln-1]
            prow={'source':source(pp,ln),'full_text':ptext}
        elif tail.startswith('/'):
            obj=js(pp)
            for token in tail.strip('/').split('/'):
                token=token.replace('~1','/').replace('~0','~')
                obj=obj[int(token)] if isinstance(obj,list) else obj[token]
            prow={'source':source(pp,pointer=tail),'full_record':obj}
        else:
            assert ':inherited-selection:'+item in locator,locator
            prow={'source':source(pp),'inherited_selector':locator,
                  'full_reference_text':read(pp).decode('utf-8-sig'),
                  'locator_type':'locked inherited-selection label, not a line number'}
        p_full_lines[item]=prow
        for a in m['effective_a_references']: read(path_input(a['path']),a['sha256'])
        main=current[main_table][item]; rid=main['rendering_id']; oid=main['standard_owner_id']
        ot='termbase/entities.tsv' if oid.startswith('ENT-') else 'termbase/terms.tsv'
        owner=current[ot].get(oid); assert owner is not None, (item,oid)
        rend=current[rend_table].get(rid); assert rend is not None, ('missing-rendering',item,rid)
        aliases=[x for x in current['termbase/aliases.tsv'].values() if x.get('entity_id')==oid]
        seln,sel=selection_payloads[item]
        # FN retains full inherited P/A projection; aggregate records have one authoritative
        # raw copy in actual-use-mappings rather than repeating a shared raw record per item.
        member_payload={k:x for k,x in member.items() if k!='aggregate_actual_use_records'}
        handoffs.append({'item_id':item,'package':m['package'],'assembly_task_id':TASK,
            'status':'mechanical handoff only; original P must confirm sole-outlet final bytes',
            'proposed_main':main,'selected_rendering_fields':rend,'strategy':rend.get('strategy'),
            'standard_owner':{'table':ot,'row_key':{key_fields[ot]:oid},'fields':owner},
            'owner_main_relation':{'owner_english':owner['en_preferred'],'main_english':main['english_main'],
                'same_bytes':owner['en_preferred']==main['english_main'],
                'action':'preserve separate owner/title/alias roles; only explicit P field operations apply'},
            'aliases':aliases,'condition_successors':conditions[item],
            'complete_inherited_package_carriers':package_carrier_refs[m['package']],
            'full_inherited_P_line':prow,'original_preparation_member':m,
            'complete_member_payload_except_separately_mapped_raw_aggregate':member_payload,
            'frozen_FS_selection_payload':{'source':source(FS/'materialization/english-main-selections-with-source-payloads.jsonl',seln),
                                          'record':sel},
            'supplement_sources_and_exact_records':supplements[item],
            'field_delta_keys':[{'table':d['table'],'row_key':d['row_key'],'field':d['field']} for d in deltas if d['item_id']==item],
            'actual_use_destination':{'source_record_keys':per_item[item],
                'count_not_unique_uses':len(per_item[item]),'package_shared_routes':[
                    key for key in package_routes if routing_by_key[key]['package']==m['package']],
                'package_cross_scope_exact_routes':[key for key in cross_scope_routes if routing_by_key[key]['package']==m['package']],
                'source_reference':source(mp,mr['line_1_based']),
                'inherited_member_count_not_unique_uses':m['actual_payload_record_count_not_unique_uses']},
            'proposal_nature':'contains new P proposals; not prior-A acceptance' if proposals[item] else 'inheritance/representation only; final P confirmation still required'})

    # Retained controls and restrictions are deliverable data, not rediscovered choices.
    protections={'ENT-0001.en_preferred':'Wang Lin','aliases_only_for_titles':{'NOM-001417':'ALIAS-0012','NOM-001522':'ALIAS-0014'},
        'superseded_NAME_untouched':js(P/'strategy-supplement-20261013/coverage-check.json')['untouched_superseded_NAME_ids'],
        'carrier_controls':js(P/'local-five-carrier-repairs-20261013/retained-controls.json'),
        'full_title_rules':rules,'inherited_title_operations':title_operations,
        'original_0078_generator_limit':'Original generator two-reference mismatch and missing generation-time source archive remain historical limitations; this assembly cannot restore that generator.',
        'M2_NAME_notes_and_all_Chinese':'untouched; 8 recommended_strategy fields only',
        'typed_optional_reviews':'no forced values; narrative source conditions remain complete',
        'no_accepted_status':'All inherited status words describe source rows; this handoff confers no acceptance.'}
    assert current['termbase/entities.tsv']['ENT-0001']['en_preferred']=='Wang Lin'
    for key in protections['superseded_NAME_untouched']: assert current[name_table][key]==tables[name_table][key]
    assert sum(d['table']==name_table for d in deltas)==8
    # Ensure all six packages keep the exact condition lines, including ASCII semicolons,
    # parentheses and nested source clauses. No tokenization/normalization is performed.
    summary={'assembly_task_id':TASK,'status':'complete mechanical assembly; freeze recorded only in output-locks.json; not literary production/review/adjudication',
        'scope_members':len(handoffs),'package_counts':PACKAGES,'input_verification':v,
        'field_delta_count':len(deltas),'changed_fields':sum(not x['idempotent'] for x in deltas),
        'idempotent_fields':sum(x['idempotent'] for x in deltas),
        'field_counts_by_table':dict(collections.Counter(x['table'] for x in deltas)),
        'actual_source_records_total':len(payloads),'scope_raw_records':len(usemaps),
        'direct_outer_key_records':direct_count,'routing_linked_records':routing_linked,
        'package_shared_records':len(package_routes),'cross_scope_exact_object_records':len(cross_scope_routes),
        'records_are_not_unique_uses':True,
        'current_use_records':len(use_deltas),'precise_source_pointer_deltas':40,
        'inherited_title_operations':len(title_operations),'reserved_IDs_referenced':new_alloc,
        'full_package_condition_carriers':len(condition_carriers),
        'IDs_allocated':[],'formal_or_historical_files_written':[],
        'conflicts':CONFLICTS,'identity_event':{'type':'thread.started','thread_id':TASK,
            'source':'host-maintained stdout.jsonl, first event; owner_task_id not used'},
        'scope_of_mechanical_review':'supplied byte locks; exact field/source keys and handoff linkage only; no literary C/A'}
    write('field-deltas.jsonl',deltas,True)
    write('item-handoffs.jsonl',handoffs,True)
    write('actual-use-mappings.jsonl',usemaps,True)
    write('current-use-deltas.jsonl',use_deltas,True)
    write('inherited-title-operations.jsonl',title_operations,True)
    write('package-condition-carriers.jsonl',condition_carriers,True)
    write('retained-conditions-and-controls.json',protections)
    write('conflicts.json',CONFLICTS)
    write('assembly-checks.json',summary)
    write('input-locks.json',{'assembly_task_id':TASK,'status':'exact mechanical inputs, not future M3 manifest',
                           'identity_event':summary['identity_event'],'files':sorted(INPUTS.values(),key=lambda x:x['path'])})
    view=['# 原P确认用稿：644成员机械对应','',
          '整理身份 `'+TASK+'`；文学P仍为 `/root/m3_p_places_materials`。',
          '本视图反映冻结P成果在共同基底上的字段净效应，供原P核对唯一Astra出口生成的最终准确字节。它不是最终候选根、P签认、C/A或accepted收据。',
          '', '四个新增词头只引用既留REND-006971/006973/006975/006976。新REND在此只交明确的item_id、english_form、strategy及保留编号；未代填status或可选五类审查说明。',
          '条件全文见item-handoffs的原P整行、structured condition_successors及package-condition-carriers；表内主头不能独立消费。旧before、历史引文、声源、方位冲突、冠词、标题/rank及未决限度均随稿保留。',
          '', '| 包 | 成员 | 有本组raw精确键的成员 | 包级完整条件文件 |',
          '|---|---:|---:|---:|']
    for pkg,count in PACKAGES.items():
        group=[x for x in handoffs if x['package']==pkg]
        view.append(f'| {pkg} | {count} | {sum(bool(x["actual_use_destination"]["source_record_keys"]) for x in group)} | {len(package_carrier_refs[pkg])} |')
    view += ['', 'raw键计数不是唯一用法计数；没有raw对象键的成员仍继承各自完整P行、包级实际用法/例外载体及有效A。NIE的98条NOM-001389保跨范围精确处分，77条NOM-001390属本组。另8条routing关联来自跨包源；55条共享/包级记录按原处分保留。',
             '', '所有行的owner/main区别按明确源保留，不能将本表主头覆盖到owner。ENT-0001保持Wang Lin；白发两称只同步ALIAS-0012/0014。',
             '', '| item | 包 | 拟主头 | strategy | REND | owner | raw键数 |',
             '|---|---|---|---|---|---|---:|']
    def md(s): return str(s).replace('|','\\|').replace('\n','<br>')
    for x in handoffs:
        m=x['proposed_main']
        view.append('| '+' | '.join(md(y) for y in [x['item_id'],x['package'],m['english_main'],x['strategy'],m['rendering_id'],m['standard_owner_id'],x['actual_use_destination']['count_not_unique_uses']])+' |')
    view += ['', '本轮真正新提案保持原P性质：505缺项策略、NOM-001294额外非空策略修订与603/1842/1294/2773/2779的Five-Element局部选词；8当前NAME英文策略同步。四代表头及其策略按已冻结P补稿继承，不能称为旧A逐字接受。1418、三州、白发两称是有范围的有效旧链接续。',
             '五处carrier后继已完成，不沿用isolated-carrier-notices的旧pending；仍等待真实最终组合的原P确认及独立C/A。', '']
    (HERE/'producer-confirmation-view.md').write_text('\n'.join(view),encoding='utf-8',newline='\n')
    print(json.dumps({k:summary[k] for k in ['scope_members','field_delta_count','changed_fields','idempotent_fields',
                                          'scope_raw_records','direct_outer_key_records','routing_linked_records',
                                          'package_shared_records','current_use_records','conflicts']},ensure_ascii=False))
    return summary

def verify_frozen():
    ol=json.loads((HERE/'output-locks.json').read_text(encoding='utf-8'))
    for x in ol['files']: assert digest((HERE/x['path']).read_bytes())==x['sha256'],x['path']
    il=json.loads((HERE/'input-locks.json').read_text(encoding='utf-8'))
    progress_drift=[]
    for x in il['files']:
        h=digest(path_input(x['path']).read_bytes())
        if x['path']=='docs/workflow/continuation-20260919.md' and h!=x['sha256']:
            progress_drift.append({'path':x['path'],'observed_at_assembly':x['sha256'],'current':h,
                'scope':'mutable dispatch page, not a literary authority of this handoff; frozen user assignment and P locks remain governing'})
            continue
        assert h==x['sha256'],x['path']
    print(json.dumps({'status':'frozen handoff verified; zero writes','outputs':len(ol['files']),'inputs':len(il['files']),
                      'assembly_task_id':TASK,'literary_acceptance':False,'mutable_progress_observations':progress_drift},ensure_ascii=False))

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--freeze',action='store_true'); args=parser.parse_args()
    if (HERE/'output-locks.json').exists(): verify_frozen()
    else:
        result=build()
        if args.freeze:
            assert not CONFLICTS, 'Cannot freeze unhandled mechanical conflicts'
            names=['assemble.py','field-deltas.jsonl','item-handoffs.jsonl','actual-use-mappings.jsonl','current-use-deltas.jsonl',
                   'inherited-title-operations.jsonl','package-condition-carriers.jsonl','retained-conditions-and-controls.json','conflicts.json',
                   'assembly-checks.json','input-locks.json','handoff.md','producer-confirmation-view.md','verify_handoff.py','validation-report.json']
            write('output-locks.json',{'assembly_task_id':TASK,'status':'frozen mechanical handoff; not accepted and not final P',
                'files':[{'path':name,'sha256':digest((HERE/name).read_bytes()),'bytes':(HERE/name).stat().st_size} for name in names]})
            verify_frozen()
