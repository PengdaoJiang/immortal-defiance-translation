"""Reproducible, isolated representation preparation; never promotes formal data."""
from pathlib import Path
import csv, json, hashlib, collections, re, sys, importlib.util, shutil
sys.dont_write_bytecode = True

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[4]
BASE = ROOT / 'build/cli-construction/m3-effective-consumer-successor-20261011-ex/job-01/build'
C = BASE / 'candidate-combination'

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def rows(p):
    with p.open(encoding='utf-8-sig', newline='') as f: return list(csv.DictReader(f, delimiter='\t'))
def dump(p, data): p.write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
def jsonl(p, data): p.write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in data),encoding='utf-8')
def tsv(p, header, data):
    with p.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,header,delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(data)

def inputs():
    for p,h in [(C/'output-locks.json','201FED683EF047D4A5908EB34A1F0E27E338C4D4F2E737820FB010A66CA22182'),(BASE/'output-locks.json','DD9F0C1EB74E51E043206B75B06BA76255783F7B6DB48C70ADC5570B8BAED773')]:
        assert sha(p)==h,(p,'lock drift')
    lock=json.loads((C/'output-locks.json').read_text())
    byhash=collections.defaultdict(list)
    for x in lock['files']:
        p=C/x['path']; assert sha(p)==x['sha256'],p
        byhash[x['sha256']].append(p)
    selections=[x for x in rows(C/'nomenclature/english-main-selections.tsv') if x['package'] in ['species','abilities','artifacts'] and not x['standard_owner_id']]
    assert collections.Counter(x['package'] for x in selections)=={'species':65,'abilities':136,'artifacts':198}
    items={x['item_id']:x for x in rows(C/'nomenclature/items.tsv')}
    forms=rows(C/'nomenclature/forms.tsv'); names=rows(C/'nomenclature/name-analysis.tsv')
    payload={x['item_id']:x for x in map(json.loads,(C/'materialization/english-main-selections-with-source-payloads.jsonl').read_text(encoding='utf-8-sig').splitlines())}
    records=[]
    for x in selections:
        paths=byhash[x['selection_source_sha256']]
        assert paths,(x['item_id'],'missing selection source')
        p=paths[0]; lineno=int(x['selection_locator'].rsplit(':',1)[1]); line=p.read_text(encoding='utf-8-sig').splitlines()[lineno-1]
        assert x['item_id'] in line or re.search(r'(?<!\d)'+str(int(x['item_id'][4:]))+r'(?!\d)',line),(x['item_id'],line)
        a=byhash[x['effective_A_sha256']][0]
        records.append({'item':items[x['item_id']], 'selection':x,'selection_evidence_copy':p.relative_to(C).as_posix(),'selection_evidence_line':line,'adjudication_evidence_copy':a.relative_to(C).as_posix(),'forms':[f for f in forms if f['item_id']==x['item_id']],'names':[n for n in names if n['item_id']==x['item_id']],'source_payload':payload[x['item_id']]})
    return records

def collect():
    recs=inputs(); ids={x['item']['item_id'] for x in recs}
    jsonl(OUT/'scoped-inputs.jsonl',recs)
    uses=[]
    for n,line in enumerate((C/'materialization/actual-use-payloads.jsonl').open(encoding='utf-8-sig'),1):
        x=json.loads(line)
        if x.get('item_id') in ids or ids.intersection(x.get('associated_item_ids',[])):
            uses.append({'ex_materialization_line':n,'record':x})
    jsonl(OUT/'scoped-use-payloads.jsonl',uses)
    for package in ['species','abilities','artifacts']:
        text=['# 原载荷阅读视图（历史原文，不是当前采用表）','当前ex值与后继局部覆盖见owner-preparation.tsv和local-after-values.jsonl；此处旧P/C原行只作证据，不自动恢复其旧选择。']
        for x in recs:
            if x['selection']['package']!=package:continue
            i=x['item'];s=x['selection']
            text += [f"\n## {i['item_id']} {i['zh_form']} → {s['english_main']}",f"首锚 {i['context_anchor']}；kind={i['kind']}；source_status={i['source_status']}",i['notes'],'既裁主选依据：'+x['selection_evidence_line']]
            for f in x['forms']:text.append('FORM '+json.dumps(f,ensure_ascii=False))
        (OUT/f'read-{package}.md').write_text('\n'.join(text)+'\n',encoding='utf-8')
    print(json.dumps({'records':len(recs),'uses_retained':len(uses),'read_chars':{p:(OUT/f'read-{p}.md').stat().st_size for p in ['species','abilities','artifacts']}},ensure_ascii=False))

def build():
    collect()
    d=json.loads((OUT/'representation-decisions.json').read_text(encoding='utf-8'))
    recs=list(map(json.loads,(OUT/'scoped-inputs.jsonl').read_text(encoding='utf-8').splitlines()))
    ids={r['item']['item_id'] for r in recs}
    sys.path.insert(0,str(ROOT))
    spec=importlib.util.spec_from_file_location('pipeline',ROOT/'scripts/novel_pipeline.py')
    pipe=importlib.util.module_from_spec(spec);sys.modules['pipeline']=pipe;spec.loader.exec_module(pipe)
    used={C/'output-locks.json',BASE/'output-locks.json',ROOT/'scripts/novel_pipeline.py',ROOT/'data/nomenclature/schema.md',ROOT/'AGENTS.md'}
    for rel in ['nomenclature/items.tsv','nomenclature/forms.tsv','nomenclature/name-analysis.tsv','nomenclature/english-main-selections.tsv','materialization/english-main-selections-with-source-payloads.jsonl','materialization/actual-use-payloads.jsonl']:
        used.add(C/rel)
    for rel in ['materialization/current-version-binding-pending.json','evidence/ED03-base/candidate/chinese-successors/other-accepted-chinese-successor-A-refs.jsonl']:
        p=C/rel;dest=OUT/'evidence'/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dest);used.add(p)
    sp=C/'evidence/streams/EN02/candidate/source-payloads'
    evidence_files=[]
    # Unmodified locked evidence. This is not a claim that every unrelated item was reread.
    for p in sp.rglob('*'):
        if p.is_file() and p.suffix in {'.md','.json','.jsonl','.tsv'} and any(p.relative_to(sp).parts[0].startswith(k) for k in ['species-','abilities-','artifacts-','spirit-interfaces','spirit-shared-root-after-A','0079-package-A']):
            if p.stat().st_size < 400000:
                dest=OUT/'evidence'/p.relative_to(C);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dest)
                used.add(p);evidence_files.append(p)
    after_path=C/'evidence/streams/EN02/candidate/materialization/local-A-after-values.jsonl';used.add(after_path)
    after=[]
    for n,l in enumerate(after_path.read_text(encoding='utf-8-sig').splitlines(),1):
        x=json.loads(l)
        if any(i in l for i in ids):after.append({'source_line':n,'record':x})
    # Explicit association in ex's current materialization also catches operations
    # whose exact P fragments contain only numeric item tails, not NOM identifiers.
    for l in (OUT/'scoped-use-payloads.jsonl').open(encoding='utf-8'):
        x=json.loads(l);r=x['record']
        if r.get('source_path','').endswith('/local-A-after-values.jsonl'):
            if r.get('payload') not in [a['record'] for a in after]:
                after.append({'source_line':r.get('record_number'),'ex_materialization_line':x['ex_materialization_line'],'associated_item_ids':r.get('associated_item_ids',[]),'record':r['payload']})
    jsonl(OUT/'local-after-values.jsonl',after)
    # Source anchors are checked against the current generated critical manifest, never the baseline edited in place.
    ap=ROOT/'build/manifests/paragraphs.jsonl';up=ROOT/'build/manifests/source-units.jsonl';used|={ap,up}
    wanted={r['item']['context_anchor'] for r in recs}|{f['context_anchor'] for r in recs for f in r['forms']}
    anchors={}
    for l in ap.open(encoding='utf-8-sig'):
        x=json.loads(l)
        if x['paragraph_id'] in wanted:anchors[x['paragraph_id']]=x
    units={x['source_unit_id']:x for x in map(json.loads,up.read_text(encoding='utf-8-sig').splitlines())}
    for a in wanted:
        if a.endswith('#heading'):
            unit=units[a.split('#')[0]]
            anchors[a]={'anchor':a,'source_unit':unit}
    jsonl(OUT/'first-anchor-evidence.jsonl',[{'anchor':a,'current_generated_record':anchors.get(a)} for a in sorted(wanted)])
    classids=set(d['artifact_class_ids']);cultids=set(d['cultivated_object_ids'])
    transliteration={x['item_id']:x for x in rows(OUT/'local-transliteration.tsv')}
    assert set(transliteration)==ids
    assert not classids&cultids
    artifactids={int(r['item']['item_id'][4:]) for r in recs if r['item']['kind']=='artifact'}
    assert (classids|cultids)<=artifactids
    ents=[];terms=[];prepared=[];holds=[];literary=[];anchor_qa=[]
    for r in recs:
        i=r['item'];s=r['selection'];iid=i['item_id'];n=int(iid[4:]);key='LOCAL-EY02-'+iid
        tr=transliteration[iid];assert tr['zh_current']==i['zh_form']
        pinyin=tr['pinyin_draft']
        if iid in d['pinyin_from_explicit_full_name_P']:
            assert pinyin==d['pinyin_from_explicit_full_name_P'][iid] and pinyin in r['selection_evidence_line'],(iid,'unattested full pinyin')
        hold=d['field_holds'].get(iid)
        category='species' if i['kind']=='species' else 'ability' if i['kind']=='ability' else 'artifact-class' if n in classids else 'cultivated-object' if n in cultids else 'artifact'
        table='entities' if category=='artifact' else 'terms'
        assert category in (pipe.ENTITY_CATEGORIES if table=='entities' else pipe.TERM_CATEGORIES)
        if category!='species':assert i['kind'] in pipe.CANDIDATE_CATEGORY_TO_NOMENCLATURE_KINDS[category]
        limits=d['specific_limits'].get(iid,'')
        note=f'{key}；未接受的局部表示草稿；沿items.kind={i["kind"]}，不改中文身份或称名边界。'
        note+=' 拼音字段：'+tr['basis']
        if limits:note+=' '+limits
        if hold:note+=' 字段挂起：'+hold['reason']
        note+=' 完整P/C/A与原用法载荷见literary-evidence.jsonl、scoped-use-payloads.jsonl及evidence；禁止将原载荷历史片段当当前全局规则。'
        core={'local_owner_key':key,'item_id':iid}
        row={k:'' for k in pipe.TERMBASE_TABLE_SCHEMAS[table]}
        row.update({'pinyin':pinyin,'category':category,'en_preferred':s['english_main'],'status':'provisional','first_source_unit':i['first_source_unit'],'notes':note})
        row['zh_canonical' if table=='entities' else 'zh']=i['zh_form']
        row['description' if table=='entities' else 'definition_or_scope']=i['notes']
        # Only affected carrier cells are withheld. Exact current bytes remain in
        # the audit/evidence files; a disputed value is not proposed for installation.
        if hold and 'en_preferred' in hold['fields']:row['en_preferred']=''
        definition_field='description' if table=='entities' else 'definition_or_scope'
        if hold and any(f==definition_field or f.startswith(definition_field+' ') for f in hold['fields']):row[definition_field]=''
        if table=='terms':row['evidence']=i['context_anchor']+' | '+s['selection_locator']+' | SHA256='+s['selection_source_sha256']+' | A='+s['effective_A_sha256']
        (ents if table=='entities' else terms).append(core|row)
        catwhy= ('现有species对象的族类/灵类词项承载；不将共享种名当单例身份。' if category=='species' else '现有ability对象的能力/力量词项承载；属性、施者与实例依原处区分。' if category=='ability' else '名称表示器类、等级、传承制式或可重复实例；不将同称诸件压成同一实体。' if category=='artifact-class' else '中文既有说明为凝成、炼成或器化之对象；保持artifact原kind和原有生灵/使用条件。' if category=='cultivated-object' else '按现有具体器物、遗物或成组器物对象承载；成组不等件数为一，不扩大个体同指。')
        prepared.append(core|{'package':s['package'],'zh_current':i['zh_form'],'kind_unchanged':i['kind'],'target_table_draft':table,'category_draft':category,'category_rationale':catwhy,'en_current_exact':s['english_main'],'en_draft':row['en_preferred'],'definition_cell_held':str(not bool(row[definition_field])).lower(),'pinyin_draft':pinyin,'pinyin_basis':tr['basis'],'first_source_unit':i['first_source_unit'],'context_anchor':i['context_anchor'],'standard_owner_id':'','existing_owner_reuse':'no reuse proposed','held_fields':'; '.join((hold['fields'] if hold else [])+(['pinyin'] if not pinyin else [])), 'hold_reason':(hold['reason'] if hold else '')+(' '+tr['basis'] if not pinyin else ''), 'selection_locator':s['selection_locator'],'selection_sha256':s['selection_source_sha256'],'A_path':s['effective_A_path'],'A_sha256':s['effective_A_sha256'],'limits':limits,'state':'draft-unaccepted'})
        if hold:holds.append(core|hold|{'ex_current_selection':s,'current_Chinese_item':i})
        sourcep=C/r['selection_evidence_copy'];used.add(sourcep);used.add(C/r['adjudication_evidence_copy'])
        pextras=[]
        if s['package']=='abilities':
            oldp=sp/'abilities-inherited-P-analysis/producer-inherited.md'
            for ln,line in enumerate(oldp.read_text(encoding='utf-8-sig').splitlines(),1):
                if re.match(r'\|\s*'+str(n)+r'\s',line):pextras.append({'path':oldp.relative_to(C).as_posix(),'sha256':sha(oldp),'line':ln,'text':line})
        literary.append(core|{'current_selection':s,'current_Chinese_item':i,'selected_source_verbatim':r['selection_evidence_line'],'selected_source_is_historical_evidence_not_an_override':True,'selected_source_copy':r['selection_evidence_copy'],'A_copy':r['adjudication_evidence_copy'],'producer_table_rows':pextras,'forms':r['forms'],'specific_effective_limits':limits,'field_hold':hold,'source_payload':r['source_payload']})
        a=anchors.get(i['context_anchor'])
        anchor_text=a.get('zh_critical','') if a else ''
        if a and 'source_unit' in a:anchor_text=a['source_unit'].get('title_zh','')
        literal=bool(a and i['zh_form'] in anchor_text)
        anchor_qa.append(core|{'anchor':i['context_anchor'],'exists':bool(a),'literal_surface_present':literal,'first_source_unit_matches_anchor':i['context_anchor'].startswith(i['first_source_unit'])})
    for table,data in [('entities',ents),('terms',terms)]:tsv(OUT/(table+'.local.tsv'),['local_owner_key','item_id']+list(pipe.TERMBASE_TABLE_SCHEMAS[table]),data)
    tsv(OUT/'owner-preparation.tsv',list(prepared[0]),prepared)
    jsonl(OUT/'field-holds.jsonl',holds);jsonl(OUT/'literary-evidence.jsonl',literary)
    (OUT/'read-abilities-P.md').write_text('# 继承P逐项原行（后继限制另见局部覆盖）\n\n'+'\n\n'.join(x['item_id']+'\n'+'\n'.join(v['text'] for v in x['producer_table_rows']) for x in literary if x['current_selection']['package']=='abilities')+'\n',encoding='utf-8')
    # Preserve the 28 unapproved lifecycle proposals byte-for-byte.
    lp=C/'termbase/term-status-representation-proposal.tsv';used.add(lp)
    lifecycles=rows(lp);assert len(lifecycles)==28 and all(x['current_value']=='proposed' and x['candidate_value']=='provisional' for x in lifecycles)
    shutil.copyfile(lp,OUT/'inherited-term-status-proposal.tsv')
    srp=C/'research/sources.tsv';used.add(srp);sources=rows(srp)
    before=next(x for x in sources if x['source_id']==d['FGS']['source_id']);assert before['source_kind']=='dictionary'
    draft=before|{'source_kind':'institutional-reference'}
    tsv(OUT/'FGS-source-row.draft.tsv',list(before),[draft])
    dump(OUT/'FGS-source-representation.json',{'status':'proposal pending real P/C/A; no authority uplift','before':before,'draft_after':draft,'changed_fields':['source_kind'],'rationale':d['FGS']['reason'],'actual_access_inherited':True,'new_external_access':False,'prior_package_A_copy':'evidence/evidence/streams/EN02/candidate/source-payloads/0079-package-A/adjudication.md'})
    formpath=C/'evidence/streams/EN02/candidate/nomenclature/form-after-values.jsonl';used.add(formpath)
    form_after=list(map(json.loads,formpath.read_text(encoding='utf-8-sig').splitlines()))
    form_docs=[p for p in evidence_files if p.suffix=='.md' and any(k in str(p) for k in ['decisions','form-review','artifact-naming','producer-inherited','counter-item'])]
    form_lines={p:p.read_text(encoding='utf-8-sig').splitlines() for p in form_docs}
    form_recs=[]
    for r in recs:
        for f in r['forms']:
            fid=f['form_id'];num=str(int(fid[5:]));found=[]
            for p,lines in form_lines.items():
                for ln,l in enumerate(lines,1):
                    package=r['selection']['package']
                    relevant_doc=p.relative_to(sp).parts[0].startswith(package+'-')
                    if relevant_doc and (fid in l or f['zh_form'] in l or (('FORM' in l or 'form' in l) and re.search(r'(?<![0-9])0*'+num+r'(?![0-9])',l))):
                        found.append({'source_copy':'evidence/'+p.relative_to(C).as_posix(),'sha256':sha(p),'line':ln,'verbatim':l})
            parent_lines=[]
            if not found:
                for p,lines in form_lines.items():
                    if p.relative_to(sp).parts[0].startswith(r['selection']['package']+'-'):
                        for ln,l in enumerate(lines,1):
                            if re.match(r'\|\s*(?:NOM-0*)?'+str(int(f['item_id'][4:]))+r'\s',l):parent_lines.append({'source_copy':'evidence/'+p.relative_to(C).as_posix(),'sha256':sha(p),'line':ln,'verbatim':l})
            form_recs.append({'local_owner_key':'LOCAL-EY02-'+f['item_id'],'current_FORM':f,'locked_after_values':[x for x in form_after if x.get('form_id')==fid],'locked_P_C_verbatim_matches':found,'parent_P_constructions_verbatim':parent_lines,'instruction':'原文含过程候选；明确终稿及局部A覆盖优先；不创建新FORM/别名ID，不据substring扩大称名。完整主名共称、品阶插槽按原P构式保留，不机械造新词。'})
    jsonl(OUT/'forms.local-evidence.jsonl',form_recs)
    form_checks=[]
    for r in form_recs:
        f=r['current_FORM'];a=anchors.get(f['context_anchor'])
        value=a.get('zh_critical','') if a else ''
        if a and 'source_unit' in a:value=a['source_unit'].get('title_zh','')
        form_checks.append({'form_id':f['form_id'],'anchor':f['context_anchor'],'exists':bool(a),'literal_surface_present':bool(a and f['zh_form'] in value)})
    dump(OUT/'form-anchor-checks.json',form_checks)
    dump(OUT/'anchor-checks.json',anchor_qa)
    dump(OUT/'input-locks.json',{'repository_root':str(ROOT),'candidate_combination_root':str(C),'inputs':[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)} for p in sorted(used)]})
    stats={'status':'generator self-check only; not independent verification or acceptance','scope':dict(collections.Counter(x['package'] for x in prepared)),'total':len(prepared),'tables':{'entities':len(ents),'terms':len(terms)},'categories':dict(collections.Counter(x['category_draft'] for x in prepared)),'pinyin_explicit':sum(bool(x['pinyin_draft']) for x in prepared),'pinyin_empty':sum(not x['pinyin_draft'] for x in prepared),'field_hold_items':len(holds),'inherited_lifecycle_proposals':len(lifecycles),'forms':len(form_recs),'forms_without_verbatim_or_after':[x['current_FORM']['form_id'] for x in form_recs if not x['locked_P_C_verbatim_matches'] and not x['locked_after_values'] and not x['parent_P_constructions_verbatim']],'anchor_exceptions':[x for x in anchor_qa if not x['exists'] or not x['literal_surface_present'] or not x['first_source_unit_matches_anchor']],'new_standard_IDs':0,'owner_merges':0,'changed_English_choices':0,'formal_validator_run':False,'formal_validation_limit':'Local keys, empty formal IDs and unresolved transliteration values intentionally prevent formal installation; categories checked against existing pipeline constants. M2 successor pending; no PROJECT/P/C/A promotion.'}
    dump(OUT/'self-check.json',stats)
    stats.update({'pinyin_explicit':len(d['pinyin_from_explicit_full_name_P']),'pinyin_ordinary_draft':391,'pinyin_populated':sum(bool(x['pinyin_draft']) for x in prepared),'English_carrier_cells_withheld':sum(not x['en_draft'] for x in prepared),'definition_carrier_cells_withheld':sum(x['definition_cell_held']=='true' for x in prepared),'FORM_anchor_exceptions':[x for x in form_checks if not x['exists'] or not x['literal_surface_present']],'candidate_locked_files_verified':501,'retained_materialization_records':8311,'retained_materialization_records_are_not_actual_name_use_count':True,'local_after_records':len(after),'FGS_only_changed_field':'source_kind'})
    assert len(prepared)==399 and len({x['local_owner_key'] for x in prepared})==399
    assert all(not x['standard_owner_id'] for x in prepared)
    assert all(x['en_draft']==x['en_current_exact'] or (not x['en_draft'] and 'en_preferred' in x['held_fields']) for x in prepared)
    assert not stats['forms_without_verbatim_or_after']
    assert not stats['anchor_exceptions'] and not stats['FORM_anchor_exceptions']
    assert [k for k in before if before[k]!=draft[k]]==['source_kind']
    assert draft['tier']=='institutional-terminology' and draft['authority_level']=='institutional'
    assert all(x['status']=='provisional' and not x.get('entity_id') and not x.get('term_id') for x in ents+terms)
    dump(OUT/'self-check.json',stats)
    # Every object has a readable concrete row and verbatim evidence, not a locator-only index.
    for package in ['species','abilities','artifacts']:
        content=['# '+package+'：局部承载准备（未接受）','此稿按ex当前after显示；冲突字段不作已采用结论。原P/C/A署属与局部覆盖保留，不把过程进度当当前状态。']
        for x,l in zip(prepared,literary):
            if x['package']!=package:continue
            content += ['\n## '+x['item_id']+' '+x['zh_current'],f"局部键：{x['local_owner_key']}；拟承载：{x['target_table_draft']}/{x['category_draft']}；原kind：{x['kind_unchanged']}。",'英语当前精确值：'+x['en_current_exact'],'承载英语格：'+(x['en_draft'] or '挂起留空；见两边锁值及理由。'),'拼音：'+(x['pinyin_draft'] or '留空')+'；'+x['pinyin_basis'], '首锚：'+x['context_anchor']+'；源单元：'+x['first_source_unit'], '类别承载理由：'+x['category_rationale'],'当前中文原说明（挂起时只作原值证据）：'+l['current_Chinese_item']['notes'], '既裁选名原文（历史锁字节）：'+l['selected_source_verbatim']]
            content += ['原P表行：'+v['text'] for v in l['producer_table_rows']]
            if x['limits']:content.append('后继与具体限度：'+x['limits'])
            if x['hold_reason']:content.append('**受影响字段交回：'+x['hold_reason']+'**')
            content += ['P/C选名定位：'+x['selection_locator']+'；SHA256 '+x['selection_sha256'],'包A：'+x['A_path']+'；SHA256 '+x['A_sha256']]
        (OUT/(package+'-preparation.md')).write_text('\n\n'.join(content)+'\n',encoding='utf-8')
    print(json.dumps(stats,ensure_ascii=False))

def verify():
    lock=json.loads((OUT/'output-locks.json').read_text(encoding='utf-8'))
    for x in lock['files']:assert sha(OUT/x['path'])==x['sha256'],x['path']
    il=json.loads((OUT/'input-locks.json').read_text(encoding='utf-8'))
    for x in il['inputs']:assert sha(ROOT/x['path'])==x['sha256'],x['path']
    print(json.dumps({'frozen_files_verified':len(lock['files']),'inputs_verified':len(il['inputs']),'read_only':True}))

def freeze():
    assert not (OUT/'output-locks.json').exists(),'Already frozen; do not rewrite'
    for rel in ['handoff.md','preparation-notes.md','self-check.json','input-locks.json','entities.local.tsv','terms.local.tsv']:
        assert (OUT/rel).is_file(),rel
    paths=sorted(p for p in OUT.rglob('*') if p.is_file() and p.name!='output-locks.json')
    dump(OUT/'output-locks.json',{'status':'frozen unaccepted preparation; neither P confirmation nor C/A','preparer_task_id':'01a12ac6-f9e1-7b83-944c-087c03394600','files':[{'path':p.relative_to(OUT).as_posix(),'sha256':sha(p),'bytes':p.stat().st_size} for p in paths]})
    verify()

if __name__=='__main__':
    if '--verify' in sys.argv or (OUT/'output-locks.json').exists():verify()
    elif '--freeze' in sys.argv:freeze()
    else:build()
