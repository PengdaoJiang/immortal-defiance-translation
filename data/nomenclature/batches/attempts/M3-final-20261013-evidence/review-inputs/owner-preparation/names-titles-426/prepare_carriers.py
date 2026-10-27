"""Reproduce a bounded, noncanonical M3 representation preparation.

No standard ID allocation, table installation, new English choice, or receipt.
After output-locks.json exists this program only verifies frozen outputs.
"""
from pathlib import Path
import ast, csv, hashlib, io, json, re, collections
from inspect_scope import ROOT, BASE, OUT, table, jl, sha

EU_MD='data/nomenclature/discovery/m2-d9a4-chinese-successor-20261011.adjudication.md'
EU_JSON=EU_MD.replace('.md','.json')
INPUTS={}
def lock(p, role, expected=None):
    p=Path(p).resolve(); digest=sha(p)
    if expected: assert digest==expected.upper(), (str(p),expected,digest)
    rel=p.relative_to(ROOT).as_posix()
    if rel not in INPUTS: INPUTS[rel]={'path':rel,'sha256':digest,'bytes':p.stat().st_size,'uses':[]}
    if role not in INPUTS[rel]['uses']: INPUTS[rel]['uses'].append(role)
    return {'path':rel,'sha256':digest}
def ref(p,selector='',role='scoped evidence',expected=None):
    return {**lock(p,role,expected),'selector':selector}
def save_json(name,x):
    p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def save_jl(name,rows):
    p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(''.join(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n' for x in rows),encoding='utf-8')
def save_tsv(name,header,rows):
    buf=io.StringIO(newline='');w=csv.DictWriter(buf,fieldnames=header,delimiter='\t',lineterminator='\n');w.writeheader()
    for x in rows:
        assert all('\t' not in str(v) and '\n' not in str(v) and '\r' not in str(v) for v in x.values()),name
        w.writerow(x)
    (OUT/name).write_text(buf.getvalue(),encoding='utf-8')
def itemids(x):return set(re.findall(r'NOM-\d{6}',json.dumps(x,ensure_ascii=False)))
def source_excerpt(path,line):
    p=ROOT/path;ls=p.read_text(encoding='utf-8-sig').splitlines()
    return {'source':ref(p,f'line {line}','exact P/C line'),'text':ls[line-1]}
def constants():
    p=ROOT/'scripts/novel_pipeline.py';lock(p,'unchanged standard table headers and controlled values')
    needed={'TERMBASE_TABLE_SCHEMAS','ENTITY_CATEGORIES','TERM_CATEGORIES','TERMBASE_STATUSES','NOMENCLATURE_KIND_TO_OWNER_CATEGORIES'}
    got={}
    for n in ast.parse(p.read_text(encoding='utf-8-sig')).body:
        if isinstance(n,ast.Assign):
            for t in n.targets:
                if isinstance(t,ast.Name) and t.id in needed:got[t.id]=ast.literal_eval(n.value)
    assert set(got)==needed
    return got

# Explicit representation proposals, derived from the scoped P's distinction
# between a personal appellation and a freestanding office/class. These are
# final-P confirmations, not newly adjudicated category values.
TITLE_PERSON={1634,1657,1660,1688,1816,1839,1846,1862,1876,1932,1948,1963,1969,
1995,2048,2049,2056,2058,2059,2065,2066,2126,2127,2128,2137,2150,2262,2406,
2503,2516,2522,2581,2625,2633,2692,2704,2705,2706,2712,2732,2759,2778,2799,
2857,2869,2895,2897,2902,2903,2904,2940,2985,3009,3014,3015,3044,3073,3160,
3161,3164,3166,3202,3221,3259,3291,3336}
PERSON_CATEGORY_HOLDS={1934,2134,2989}
PINYIN_HOLDS={1598,1913,2050}  # actual alternative readings retained
PINYIN_COMPARISONS={1803:'Huangshulang',1934:'Xiaozi',2116:'Xiaotaohong',2134:'Jinzi',
                    2515:'Candao',2957:'Guizhenren',2989:'Xiaohei',3048:'Dafu',
                    3250:'Xiaolan',3256:'Mouhu'}
TITLE_PINYIN={1846:'Yunfei',1876:'Meiji',1932:'Meiji',3160:'Yunfengzi',3161:'Nanyunzi',
              3164:'Dongdizi',3221:'Zhanxianzi'}
ENGLISH_CONFLICTS={
1913:('Cagu','当前主选为“暂拟Cagu”，含中文拟定标记；同项有效C及AY后继明确Cagu并保Zhagu/Zagu异读。保两端原字，不把中文标记移进英文词头。'),
2469:('the Counterwalkers','当前主选仍the Regressors；同项C及人物A明确Counterwalkers覆盖。派单指定当前表优先，本稿不自行改表，交回本项采用优先级。'),
2692:('Heavenly Venerable Jiang','当前主选Celestial Venerable Jiang与同基底BX operation 24的已裁after不一致；只交回本项字段，不重裁Heavenly词族。'),
3034:('Grand Diviner','当前主选Grand Intendant与同基底BX operation 48及称谓A D03的已裁after不一致；只交回本项采用路径。'),
3029:('Devouring Moon Clan','当前主选Moon-Devouring Clan与组织完整A所继承R1后继的Devouring Moon Clan不一致；不自行恢复旧义或覆盖当前表。'),
}

def main():
    if (OUT/'output-locks.json').exists():
        frozen=json.loads((OUT/'output-locks.json').read_text(encoding='utf-8'))
        for f in frozen['files']: assert sha(OUT/f['path'])==f['sha256'], f['path']
        inp=json.loads((OUT/'input-locks.json').read_text(encoding='utf-8'))
        for f in inp['files']:assert sha(ROOT/f['path'])==f['sha256'],f['path']
        print(json.dumps({'frozen_output_files_verified':len(frozen['files']),'input_files_verified':len(inp['files']),'writes':0}));return
    lock(BASE/'output-locks.json','dispatched exact candidate lock','201FED683EF047D4A5908EB34A1F0E27E338C4D4F2E737820FB010A66CA22182')
    lock(BASE.parent/'output-locks.json','dispatched outer lock','DD9F0C1EB74E51E043206B75B06BA76255783F7B6DB48C70ADC5570B8BAED773')
    for f in ['handoff.md','reconciliation-report.md']:lock(BASE.parent/f,'dispatched handoff and priority')
    lock(ROOT/'AGENTS.md','current workspace rules');lock(ROOT/'data/nomenclature/schema.md','existing nomenclature contract')
    cn=constants()
    candidate_locks={x['path']:x['sha256'] for x in json.loads((BASE/'output-locks.json').read_text(encoding='utf-8'))['files']}
    def base_ref(name,selector='',role='effective candidate input'):
        return ref(BASE/name,selector,role,candidate_locks[name])
    files=['nomenclature/english-main-selections.tsv','nomenclature/items.tsv','nomenclature/name-analysis.tsv',
           'termbase/entities.tsv','termbase/terms.tsv','materialization/english-main-selections-with-source-payloads.jsonl',
           'materialization/actual-use-payloads.jsonl','materialization/single-field-holds-for-P.jsonl',
           'evidence/streams/EN01/handoff-locks.json','evidence/streams/EN01/inherited-effective-use-payloads.jsonl',
           'evidence/streams/EN01/title-inherited-delta-use-after.jsonl','evidence/streams/EN01/organizations-five-span-adoption.jsonl']
    for f in files:base_ref(f)
    inherited_locks=json.loads((BASE/'evidence/streams/EN01/handoff-locks.json').read_text(encoding='utf-8'))
    hash_map={}
    def map_hashes(v):
        if isinstance(v,dict):
            if 'path' in v and 'sha256' in v:hash_map[v['path']]=v['sha256']
            for w in v.values():map_hashes(w)
        elif isinstance(v,list):
            for w in v:map_hashes(w)
    map_hashes(inherited_locks)
    selections=table(BASE/files[0]);scope=[x for x in selections if x['package'] in ('persons','organizations','titles') and not x['standard_owner_id']]
    scope.sort(key=lambda x:x['item_id']);ids={x['item_id'] for x in scope}
    assert len(scope)==426 and collections.Counter(x['package'] for x in scope)=={'persons':97,'organizations':109,'titles':220}
    item_rows={x['item_id']:x for x in table(BASE/'nomenclature/items.tsv')}
    payloads={x['item_id']:x for x in jl(BASE/'materialization/english-main-selections-with-source-payloads.jsonl')}
    names=collections.defaultdict(list)
    for n in table(BASE/'nomenclature/name-analysis.tsv'):names[n['item_id']].append(n)
    owners=table(BASE/'termbase/entities.tsv')+table(BASE/'termbase/terms.tsv')
    eu=json.loads((ROOT/EU_JSON).read_text(encoding='utf-8'));ref(ROOT/EU_MD,'C02,C03,C07; 37 organization rows; NAME and retirement limits','effective bounded Chinese A')
    ref(ROOT/EU_JSON,'new_input_adjudications; two assigned changed notes/NAME; retirement group','exact Chinese fields; not whole PROJECT acceptance')
    eu_new={x['item_id']:x for x in eu['new_input_adjudications']}
    changed={x['item_id']:x for x in eu['changed_notes_adjudications'] if x['item_id'] in ids}
    newnames={x['item_id']:x for x in eu['name_structure_adjudications'] if x['item_id'] in ids}
    reserve_path=ROOT/'data/nomenclature/discovery/m3-organizations-37-id-reservation-20261011.json'
    ref(reserve_path,'items','inherited reserved NOM IDs; no allocation')
    reserved=json.loads(reserve_path.read_text(encoding='utf-8'))['items'];local_map={x['local_key']:x['item_id'] for x in reserved}
    for d in ['M3-organizations-additions-20261011-chinese-final','M3-organizations-additions-20261011-seven-final']:
        ref(ROOT/'data/nomenclature/batches/attempts'/d/'adjudication.md','assigned organization scope','original complete/seven-field Chinese A')
    # All actual source payloads stay byte-identical. The wrapper only gives a
    # job-local locator and the subset of assigned items sharing a source record.
    actual=[];use_lines=collections.defaultdict(list)
    for n,l in enumerate((BASE/'materialization/actual-use-payloads.jsonl').open(encoding='utf-8'),1):
        x=json.loads(l);hit=ids.intersection(set(x.get('associated_item_ids',[]))|{x.get('item_id')})
        if not hit:continue
        actual.append({'base_line':n,'assigned_item_ids':sorted(hit),'payload_as_locked':x})
        for i in hit:use_lines[i].append(len(actual))
    save_jl('evidence/actual-uses.jsonl',actual)
    inherited_use=[]
    for n,x in enumerate(jl(BASE/'evidence/streams/EN01/inherited-effective-use-payloads.jsonl'),1):
        if x['package'] in ('persons','organizations'):
            inherited_use.append({'base_line':n,'scope':'Shared frozen container; only dispatched IDs are prepared; no new whole-package review.','payload_as_locked':x})
            lock(ROOT/x['source']['path'],'inherited actual-use witness',x['source']['sha256'])
    save_jl('evidence/inherited-use-carriers.jsonl',inherited_use)
    overlays=[]
    for n,x in enumerate(jl(BASE/'evidence/streams/EN01/title-inherited-delta-use-after.jsonl'),1):
        hit=ids&itemids(x)
        if hit:overlays.append({'source':base_ref('evidence/streams/EN01/title-inherited-delta-use-after.jsonl',f'line {n}'),'assigned_item_ids':sorted(hit),'payload_as_locked':x})
    five=jl(BASE/'evidence/streams/EN01/organizations-five-span-adoption.jsonl')[0]
    overlays.append({'source':base_ref('evidence/streams/EN01/organizations-five-span-adoption.jsonl','line 1'),'assigned_item_ids':['NOM-003366','NOM-003373','NOM-003385'],'payload_as_locked':five})
    save_jl('evidence/scoped-english-overlays.jsonl',overlays)
    bx_rows={}
    for x in overlays:
        line=x['payload_as_locked'].get('P_after_field_as_locked')
        if isinstance(line,str) and line.startswith('|NOM-'):
            i=line.split('|')[1].split()[0]
            if i in ids:bx_rows[i]={'line':line,'source':x['source']}
    org_choices_path=ROOT/'build/cli-construction/m3-organizations-additions-english-20261011-dn/job-01/choices.tsv'
    org_choices=table(org_choices_path)
    org_choice_refs={local_map[x['local_key']]:ref(org_choices_path,f'line {n}; local_key={x["local_key"]}','exact locked English P choice')
                     for n,x in enumerate(org_choices,2) if x['local_key'] in local_map}
    extra_english_As={}
    for key,d in [('fourteen','M3-titles-20261011-fourteen-interfaces-final'),('five-spans','M3-organizations-five-spans-20261011-final')]:
        p='data/nomenclature/batches/attempts/'+d+'/adjudication.md'
        extra_english_As[key]=ref(ROOT/p,'exact assigned item/use rows only','effective scoped English successor A',hash_map.get(p))
    fourteen_index=ROOT/'data/nomenclature/batches/attempts/M3-titles-20261011-fourteen-interfaces-final/adoption-index.json'
    ref(fourteen_index,'P.payload; A application limits','precise successor P locator')
    p14_index=json.loads(fourteen_index.read_text(encoding='utf-8'))['P']['payload']
    p14_ref=ref(ROOT/p14_index['path'],'operations and previews for assigned IDs only','locked precise successor P',p14_index['sha256'])
    p14=json.loads((ROOT/p14_index['path']).read_text(encoding='utf-8'))
    scoped_ops=[{'operation_index_1_based':n,'operation_as_locked':x} for n,x in enumerate(p14['operations'],1) if x['item_id'] in ids]
    save_json('evidence/fourteen-precise-operations.json',{'source':p14_ref,'application_rule_as_locked':p14['application_rule'],'operations':scoped_ops})
    if06=source_excerpt(extra_english_As['fourteen']['path'],31)
    assert 'IF06' in if06['text'] and '不能整行重装' in if06['text']
    # Freeze exact P/A inputs pointed to by the 426 current selections.
    for s in scope:
        p=s['selection_locator'].rsplit(':',1)[0]
        lock(ROOT/p,'current item selection authority',s['selection_source_sha256'])
        lock(ROOT/s['effective_A_path'],'effective package A',s['effective_A_sha256'])
        for sr in payloads[s['item_id']]['source_records']:
            for e in sr['record'].get('review_evidence',[]):
                if e.get('path') and e.get('sha256'):lock(ROOT/e['path'],'scoped locked P/C/A evidence',e['sha256'])
    # Two wrong primary P locators were incidental cross-references, not the
    # producer's own row; preserve the inherited locator and supply exact rows.
    corrected_p={
      'NOM-002626':source_excerpt('data/nomenclature/batches/attempts/M3-organizations-20261007-complete/producer-inherited.md',249),
      'NOM-003029':source_excerpt('data/nomenclature/batches/attempts/M3-organizations-20261007-complete/producer-inherited.md',366)}
    # Required local A for the actual adopted moon-name field.
    moonA=ROOT/'data/nomenclature/batches/attempts/M3-organizations-20261007-local-second/adjudication.md'
    ref(moonA,'R1 and NOM-003029','specific later English priority evidence')
    # Lock current source manifests, but materialize only assigned first anchors
    # and the explicit retirement/source-succession windows.
    anchors={}
    effective_items={}
    for s in scope:
        i=s['item_id']
        if i in eu_new:
            a=eu_new[i];p=a['producer_decision_under_review'];anchor=a['first_literal_anchor_adjudication']['required_successor']
            desc=p['local_minimum_meaning']+' '+p['speaker_and_application_limits']+' '+p['necessary_relations']
            if i=='NOM-003390':desc='公孙家在866封仙奖励中为三方承诺组织之一；196世袭宝物只保同名线索。同指未证，不自动合并，也不宣告不同身份；承诺保不得故意刁难条件。'
            effective_items[i]={'item_id':i,'zh_form':a['canonical_zh'],'kind':'organization','context_anchor':anchor,'first_source_unit':anchor.split('-P')[0],'notes':desc}
        else:
            effective_items[i]=dict(item_rows[i])
            if i in changed:effective_items[i]['notes']=changed[i]['current_exact_notes']
    wanted={x['context_anchor'] for x in effective_items.values()}|{'SU-000409-P0044','SU-000899-P0039','SU-000899-P0040','SU-000899-P0041','SU-000899-P0043'}
    for x in eu_new.values():
        if x['item_id'] in ids:wanted.update(y['anchor'] for y in x['producer_decision_under_review'].get('local_anchor_locks',[]))
    for f in ['build/manifests/paragraphs.jsonl','build/manifests/source-units.jsonl','build/zh-critical.txt']:lock(ROOT/f,'D9A4 current literal-anchor witness')
    assert sha(ROOT/'build/zh-critical.txt')=='D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A'
    for n,l in enumerate((ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8'),1):
        x=json.loads(l)
        if x['paragraph_id'] in wanted:anchors[x['paragraph_id']]={'manifest_line':n,'record':x,'text':x['zh_critical'],'sha256_utf8':hashlib.sha256(x['zh_critical'].encode()).hexdigest().upper()}
    for n,l in enumerate((ROOT/'build/manifests/source-units.jsonl').open(encoding='utf-8'),1):
        x=json.loads(l);key=x['source_unit_id']+'#heading'
        if key in wanted:anchors[key]={'manifest_line':n,'record':x,'text':x['heading_critical'],'sha256_utf8':hashlib.sha256(x['heading_critical'].encode()).hexdigest().upper()}
    save_jl('evidence/source-anchors.jsonl',[{'anchor':k,**v} for k,v in sorted(anchors.items())])
    carriers=[];evidence=[];fields=[];entities=[];terms=[];rowmap=[];issues=[];reuse=[]
    for index,s in enumerate(scope,1):
        ident=s['item_id'];num=int(ident.split('-')[1]);it=effective_items[ident];raw=payloads[ident];ptexts=[];current_row=None
        for sr in raw['source_records']:
            rec=sr['record']
            if sr['route']=='EN01-organizations-37-main-form':ptexts.append(rec['P_selected_analysis'])
            for e in rec.get('review_evidence',[]):
                if e.get('role')=='effective-P-decision' or ('role' not in e and e.get('excerpt')):ptexts.append(e['excerpt'])
            if sr['route']=='EN01-effective-main-override':current_row=rec.get('P_preview',{}).get('full_effective_local_row')
        if ident in corrected_p:ptexts=[corrected_p[ident]['text']]
        if ident in bx_rows:current_row=bx_rows[ident]['line']
        ptexts=list(dict.fromkeys(ptexts));assert ptexts,ident
        # New org full phonetic names are explicitly selected, not inferred
        # from an English semantic translation or from an unrelated homograph.
        py='';pystate='unestablished-full-Chinese-transcription';pybasis='当前NAME无全形拼音，受审材料未确立可直接承接的全形转写；保空。'
        known=[n for n in names[ident] if n['status']!='superseded' and n['pinyin_form']]
        if known:py=known[-1]['pinyin_form'];pystate='exact-reviewed-NAME';pybasis=known[-1]['name_analysis_id']
        elif num not in PINYIN_HOLDS:
            en=s['english_main']
            if s['package']=='persons' and re.fullmatch(r"[A-Za-züÜ'’]+",en) and any('（P' in p for p in ptexts):
                py=en;pystate='explicit-P-phonetic-name';pybasis='本项P明确音写路线，复用其整名转写；不改英文、不推姓界或作者唯一读音。'
            elif num in PINYIN_COMPARISONS:
                v=PINYIN_COMPARISONS[num];assert any(v in p for p in ptexts)
                py=v;pystate='explicit-reviewed-transcription-comparator';pybasis='本项受审P已列全形音写比较；仅承接中文转写，英语preferred仍按当前主选。'
            elif num in TITLE_PINYIN:
                py=TITLE_PINYIN[num];assert any(py in p for p in ptexts)
                pystate='explicit-P-whole-name-transcription';pybasis='本项P明确整体保音及未证姓界。'
            elif num in (3361,3366):
                py=en;pystate='explicit-P-whole-organization-transcription';pybasis='本项P明确全名连写保音；词界未证不拆分。'
        if num in PINYIN_HOLDS:pybasis='本项P/C保真实异读余地，未定读音保空；已有英文主选及音读限度分别保存。'
        kind=it['kind'];category_state='representation-proposal-for-final-P'
        if kind=='organization':tbl,cat='entities','organization';catreason='已有中文kind及组织A明确组织义；用契约现有宽类organization，不从英语head推sect/clan。'
        elif kind=='institution':tbl,cat='terms','institution';catreason='沿已裁institution，不改变其机构、制度、地点或仪礼的当地转指。'
        elif s['package']=='titles':
            tbl,cat=('entities','title-person') if num in TITLE_PERSON else ('terms','power-title')
            catreason='依据本项完整P用法提出个人称谓/独立职衔承载；仍需最终P确认此标准表路由，不赋新身份或提高称号资格。'
        elif kind=='epithet':
            tbl,cat=('terms','power-title') if num==2469 else ('entities','title-person')
            catreason='沿epithet最低称名义及已裁单体/群称条件；标准承载选择待最终P确认。'
        else:
            tbl,cat='entities','person';catreason='本项已裁个体称名承载提议；person只作为候选角色owner类别，不从音写补汉姓、种族或人类生物学。'
            if num==3087:cat='manifestation';catreason='沿已裁王林所制第二分体，保章题未揭属主条件；不合王林本人或贝罗。'
            elif num==3120:cat='ancient-god';catreason='本项P明示女性古神；保分魂及后出披露，不将此类写入早场英语。'
        if num in PERSON_CATEGORY_HOLDS:
            cat='';category_state='unresolved-carrier-category';catreason='既有nickname针对兽/金甲巨人或跨载体小名；不能为填表静断person/manifestation，交最终P确认现有类别承载。'
        assert not cat or cat in cn['NOMENCLATURE_KIND_TO_OWNER_CATEGORIES'][kind],(ident,kind,cat)
        local='EY01-OWNER::'+ident
        pending=['standard_id_allocation','final_P_row_confirmation','current_M2_binding']
        if not py:pending.append('pinyin')
        if not cat:pending.append('category')
        preferred=s['english_main'];engstate='exact-current-selection-with-inherited-limits'
        if num in ENGLISH_CONFLICTS:
            other,why=ENGLISH_CONFLICTS[num];pending.append('english_adoption_priority');engstate='held-current-selection-versus-locked-chain';preferred=''
            issues.append({'item_id':ident,'field':'en_preferred','current_selection_exact':s['english_main'],'already_reviewed_other_value':other,'reason':why,'action':'final P reconciles exact existing chain; this job makes no replacement choice'})
        if num in (1996,2732):
            preferred='';engstate='conditional-construction-single-field-hold';pending.append('conditional_single_field_representation')
        if num==2869:
            preferred='';engstate='numeric-name-standard-field-hold';pending.append('numeric_rendering_contract')
            issues.append({'item_id':ident,'field':'en_preferred','current_selection_exact':'4876','reason':'P只在原明确番号/编号处准No. 4876；当前纯数字主选不含Latin letters。保4876及语法，不自行给所有用法补No.。','action':'final P confirms representation within unchanged contract'})
        if num==929:
            cat='';category_state='existing-owner-category-conflict';pending+=['owner_reuse_compatibility','category'];catreason='TERM-0503明确写NOM-000929却为species；本项当前kind=title。保现值，只交回此owner/category接口，不另配标准ID或改species。'
        assert it['zh_form'] in anchors[it['context_anchor']]['text'],ident
        known_fields=['zh_form','first_source_unit','context_anchor','Chinese_scope_and_limits']
        if preferred:known_fields.append('en_preferred')
        if py:known_fields.append('pinyin')
        row={k:'' for k in cn['TERMBASE_TABLE_SCHEMAS'][tbl]}
        row['zh_canonical' if tbl=='entities' else 'zh']=it['zh_form'];row.update(pinyin=py,category=cat,en_preferred=preferred,status='provisional',first_source_unit=it['first_source_unit'])
        # Legacy Chinese table prose is preserved in evidence, but must not
        # overrule the complete effective P's corrected local semantics (e.g.
        # the two仙王 holders, multiple deputy hall masters, or NAME804/832).
        if ident in eu_new or ident in changed:
            active_description=it['notes']
        else:
            prose=current_row or ptexts[-1]
            if prose.startswith('|'):
                cells=prose.split('|')[1:-1]
                active_description=cells[-1].strip()
            else:active_description=prose
        if ident=='NOM-003178':
            # OP10 accepts only named fragments, not the stale full preview.
            # Carry the A's complete bounded disposition as Chinese guidance;
            # retain the unmodified preview exclusively as historical evidence.
            active_description=if06['text']
        row['description' if tbl=='entities' else 'definition_or_scope']=active_description
        row['notes']=f'{ident}; local key {local}; preparation only, not accepted. Exact voice, constructions, conditions and P/C/A payload: evidence/items.jsonl record {index}; actual-use routes: companion JSONL. Final P must confirm representation and binding.'
        if tbl=='terms':row['evidence']=s['selection_locator']+'; '+s['effective_A_path']
        target_list=entities if tbl=='entities' else terms;target_list.append(row)
        rowmap.append({'local_owner_key':local,'item_id':ident,'package':s['package'],'table':tbl,'tsv_line_including_header':str(len(target_list)+1),'standard_owner_id':'','disposition':'one local proposal; final outlet allocates IDs only after final P confirmation'})
        carrier={'local_owner_key':local,'item_id':ident,'package':s['package'],'standard_owner_id':'','table':tbl,'termbase_row':row,
          'current_selected_english_exact':s['english_main'],'english_state':engstate,'category_state':category_state,'category_basis':catreason,
          'pinyin_state':pystate,'pinyin_basis':pybasis,'context_anchor':it['context_anchor'],'exact_carryable_fields':known_fields,
          'final_P_confirmation_fields':pending,'evidence_record':index,'explicit_actual_use_record_numbers':use_lines[ident],
          'actual_use_consumption':'Every listed record is carried with full payload; base P constructions and shared inherited witnesses remain operative except exact scoped successors. No new full-book use review is claimed.'}
        prefs=[]
        for sr in raw['source_records']:
            rec=sr['record'];locator=rec.get('P_locator','')
            if locator:
                match=re.match(r'^(.*):(\d+)$',locator)
                if match:
                    pp,ln=match.groups();pr=ref(ROOT/pp,'line '+ln,'exact P locator as inherited')
                    if pr not in prefs:prefs.append(pr)
        if ident in corrected_p:prefs=[corrected_p[ident]['source']]
        if ident in org_choice_refs:prefs=[org_choice_refs[ident]]
        arefs=[{'path':s['effective_A_path'],'sha256':s['effective_A_sha256'],'selector':s['selection_locator']}]
        if any(x['route']=='EN01-effective-main-override' for x in raw['source_records']):arefs.append(extra_english_As['fourteen'])
        if ident in ('NOM-003366','NOM-003373','NOM-003385'):arefs.append(extra_english_As['five-spans'])
        if ident=='NOM-003029':arefs.append(ref(moonA,'R1; NOM-003029','specific later English priority evidence'))
        afterrefs=[]
        if any(x['route']=='EN01-effective-main-override' for x in raw['source_records']):
            afterrefs.append({**p14_ref,'selector':'operations item_id='+ident+'; preview is not a whole-row installation authority'})
        if ident in bx_rows:afterrefs.append(bx_rows[ident]['source'])
        carrier['provenance']={'P':prefs,'P_after':afterrefs,'A':arefs,'current_selection':{'path':(BASE/'nomenclature/english-main-selections.tsv').relative_to(ROOT).as_posix(),'sha256':sha(BASE/'nomenclature/english-main-selections.tsv'),'selector':'item_id='+ident},'source_anchor':it['context_anchor']}
        carriers.append(carrier)
        evidence.append({'item_id':ident,'selection_as_locked':s,'materialized_source_payload_as_locked':raw,
          'current_Chinese_fields':it,'candidate_NAME_rows_as_locked':names[ident],
          'effective_Chinese_notes_adjudication':changed.get(ident),'effective_NAME_successor':newnames.get(ident),
          'new_organization_EU_adjudication':eu_new.get(ident),'effective_P_full_item_texts':ptexts,
          'current_after_P_row_if_explicit':current_row,'corrected_precise_P_locator':corrected_p.get(ident),
          'preview_application_limit':{'rule':'For fourteen-interface P, only exact operations are adopted. Full previews are evidence, never whole-row replacement authority.','NOM003178_exact_A_disposition':if06 if ident=='NOM-003178' else None} if afterrefs else None,
          'source_anchor':anchors[it['context_anchor']],
          'identity_caution':'Raw upstream role labels/legacy A_task_id strings are source bytes, not signatures. Real chain identities remain in the locked A documents. This preparation signs no receipt.'})
        fields.append({'item_id':ident,'local_owner_key':local,'table':tbl,'zh':it['zh_form'],'kind':kind,'category':cat,'category_state':category_state,
          'pinyin':py,'pinyin_state':pystate,'en_preferred':preferred,'current_selection_exact':s['english_main'],'english_state':engstate,
          'first_source_unit':it['first_source_unit'],'context_anchor':it['context_anchor'],'pending':';'.join(pending)})
        for ow in owners:
            if ow.get('zh_canonical',ow.get('zh'))!=it['zh_form']:continue
            ownerid=ow.get('entity_id',ow.get('term_id'))
            why={929:'同项旧owner但species与title不兼容，不能直接复用或改类。',3336:'该TERM明确属于NOM-000511祭祀活动；本项是人位，同形不足复用。',3337:'该ENT明确属于NOM-001237；两苏道同形同音但人格/阶段与记忆声源不可压成一个owner。',3380:'散灵脱困后的自命共同体与旧仙族不自动合并；中文A及英语A明确这一边界，不能因仙族/Immortal Clan同形复用。'}.get(num,'同形只是发现线索，不证明同指。')
            reuse.append({'item_id':ident,'local_owner_key':local,'existing_owner_id':ownerid,'existing_record_as_locked':ow,'disposition':'hold-interface' if num==929 else 'do-not-reuse-on-surface-match','reason':why})
    save_jl('owner-carriers.jsonl',carriers);save_jl('evidence/items.jsonl',evidence)
    save_tsv('entities.preparation.tsv',cn['TERMBASE_TABLE_SCHEMAS']['entities'],entities)
    save_tsv('terms.preparation.tsv',cn['TERMBASE_TABLE_SCHEMAS']['terms'],terms)
    save_tsv('local-row-map.tsv',list(rowmap[0]),rowmap);save_tsv('field-dispositions.tsv',list(fields[0]),fields)
    save_jl('owner-reuse-suggestions.jsonl',reuse);save_jl('field-conflicts.jsonl',issues)
    # Three requested construction interfaces. No already-owned row is rewritten.
    constructions=[]
    for number in (30,322,1996):
        i=f'NOM-{number:06d}';p=payloads[i];s=next(x for x in selections if x['item_id']==i)
        constructors=[]
        for sr in p['source_records']:
            for e in sr['record'].get('review_evidence',[]):
                if 'role' not in e and e.get('excerpt') and e['excerpt'] not in constructors:constructors.append(e['excerpt'])
        constructions.append({'item_id':i,'existing_owner_id_unchanged':s['standard_owner_id'],'raw_selected_expression':s['raw_selected_expression'],
           'unconditional_en_preferred':None,'complete_P_constructions_as_locked':constructors,'payload_as_locked':p,
           'disposition':'retain constructions, grammatical role and case conditions; final P must confirm single-field representation; no new unconditional head selected'})
    save_jl('conditional-constructions.jsonl',constructions)
    # Small retirement representation proposal, not a new identity adjudication.
    old=next(x for x in owners if x.get('entity_id')=='ENT-0348');new=dict(old)
    new['first_source_unit']=''
    new['notes']='Historical first_source_unit was SU-000899, specifically SU-000899-P0039, in the pre-correction 夜无忧 record; it is preserved here as provenance, not a current literal first-attestation claim. The current destination remains NOM-000514 / ENT-0199 at SU-000409-P0044. This blank current first_source_unit is a representation proposal requiring final P confirmation; it does not certify a new identity or English choice.'
    retire_refs=[]
    for f in ['m3-retired-entities-20261007.adjudication.md','m3-retired-entities-consumption-20261007.adjudication.md']:
        retire_refs.append(ref(ROOT/'data/nomenclature/discovery'/f,'NOM-000813/ENT-0348; history/anchor contract','inherited retirement A'))
    save_json('retired-ENT-0348.proposal.json',{'local_interface_key':'EY01-RETIRED::ENT-0348','status':'representation proposal; final P required',
       'before':old,'proposed_after':new,'changed_fields':['first_source_unit','notes'],'destination_unchanged':{'item_id':'NOM-000514','entity_id':'ENT-0199','current_first_anchor':'SU-000409-P0044'},
       'preserve':'Original ID, 夜字, old pinyin/English, deprecated status and existing description are unchanged. SU899 remains explicit historical provenance; no alias/form/new person claim.',
       'contract':'Current validator permits blank first_source_unit with a warning. No validator change or QA bypass is proposed. Earlier A retained the original structured locator and proposed a code change; this alternative representation has not itself been accepted.',
       'prior_A':retire_refs,'EU_retirement_group':[x for x in eu['group_adjudications'] if x['group_id']=='M2-SCREEN-EXIT-NOM-000813'],
       'source_records':{k:anchors[k] for k in ['SU-000409-P0044','SU-000899-P0039','SU-000899-P0040','SU-000899-P0041','SU-000899-P0043']}})
    report={'scope_count':len(carriers),'packages':dict(collections.Counter(x['package'] for x in carriers)),
      'tables':dict(collections.Counter(x['table'] for x in carriers)),'pinyin_populated':sum(bool(x['termbase_row']['pinyin']) for x in carriers),
      'pinyin_blank':sum(not x['termbase_row']['pinyin'] for x in carriers),'category_blank':sum(not x['termbase_row']['category'] for x in carriers),
      'en_preferred_held':sum(not x['termbase_row']['en_preferred'] for x in carriers),'field_conflict_rows':len(issues),
      'first_anchor_literal_matches':426,'new_organization_anchor_successors':{'NOM-003362':'SU-000247-P0038','NOM-003381':'SU-000655-P0019','NOM-003386':'SU-000645-P0035'},
      'actual_use_payload_rows':len(actual),'items_with_explicit_materialized_use_rows':sum(bool(v) for v in use_lines.values()),
      'inherited_use_shared_containers':len(inherited_use),'scoped_overlay_records':len(overlays),'same_surface_owner_hits':len(reuse),
      'independent_review':False,'formal_validator_run':False,'M2_accepted':False,'M3_accepted':False,
      'source_critical_sha256':'D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A',
      'checks':'Generated-row self-check only: exact scope, standard headers/enums/kind compatibility, unchanged English copies or explicit holds, source literals, no standard IDs, no receipts.'}
    save_json('selfcheck.json',report)
    save_json('input-locks.json',{'status':'exact preparation input locks; no acceptance','files':list(INPUTS.values()),
       'scope':'426 dispatched unowned persons/organizations/titles, NOM30/322/1996 constructions and NOM813 retirement interface',
       'not_consumed':'EW drafts; no internet or new N2/N3 research','outer_root_audit':'Root 9-input/506-output and 357-delta checks inherited from dispatch; not claimed as this job full replay.'})
    print(json.dumps(report,ensure_ascii=False))

if __name__=='__main__':main()
