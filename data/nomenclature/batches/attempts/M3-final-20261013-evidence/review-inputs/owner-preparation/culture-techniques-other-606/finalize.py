"""Reproduce this job's local drafts and mechanical checks, never formal tables.

Before freezing: python build/finalize.py
After freezing:  python build/finalize.py verify
To reproduce frozen drafts, copy the authored inputs and these scripts to a NEW
unsubmitted job at the same repository depth, then run prepare.py, context.py,
finalize.py there. Never run a writer against this frozen delivery.
"""
from prepare import *
import re
from collections import Counter

LOCAL_A='data/nomenclature/batches/attempts/M3-other-20261011-local-final/adjudication.md'
CULTURE_A='data/nomenclature/batches/attempts/M3-cultural-20261011-local-final/adjudication.md'
PINYIN_HOLD='现有P/A确认散财复得及人物声源，未锁定“还”的读音；hai（再／仍）与huan（返回）的音读在本路未据既有材料定妥，整字段留空，交最终P/C/A，不自动猜读。'
SPECIAL={
 'TERM-0795':'三损内含两、两、三劫；2033定位用P50，1994P51仍存；不据旧notes的前三重重分类。',
 'TERM-0838':'决保当前源字，拼音jue不暗校为诀。',
 'TERM-0867':'三重据三层／三重术义用chong，非重量的zhong。',
 'TERM-0875':'天、地、君、亲、师按A逐项列举，空格不新增对象。',
 'TERM-0876':'朴按返朴的质朴义用pu，不按姓氏读piao；源字不改。',
 'TERM-0879':'现行A保四字音节呼令，不强定内部句法；四音节分写。',
 'TERM-0885':'薄按命薄义用bo。',
 'TERM-0906':'末羊保末字，mo；不校未羊。',
 'TERM-0919':'背刃依剑童背负刀刃语境用bei，不另立背向之术。',
 'TERM-0925':'决保原字；升窍不改其它构形。',
 'TERM-0932':'五行按五种属性行读xing，非行业hang。',
 'TERM-0938':'传毒为传递施毒，chuan，非传记zhuan。',
 'TERM-0953':'决保当前源字，jue不暗校诀。',
 'TERM-0954':'经脉为人工脉络，mai，不读含情脉脉的mo。',
 'TERM-0955':'经脉为血性人工控制结构，mai。',
 'TERM-0976':'本字段仅转写规范魂飞魄散；SU1344P8魂飞破散归NOM-002009当地实际用法，不是NOM-001344 Yunkong。',
 'TERM-1006':'辟谷按不需常食的修行状态读bi，不取开辟pi。',
 'TERM-1015':'仙天为现行字；不把同音拼音反向校成先天。',
 'TERM-1024':'三分为分识，fen；不另推三完整人格。',
 'TERM-1083':'南斗、北斗按星斗构件转写dou；主死／主生仍保既有说法和声源。',
 'TERM-1085':'浮尘保浮字，不暗校拂尘；器物般构形不改变既定术法归属。',
 'TERM-1105':'重凝为重新凝成，chong。',
 'TERM-1110':'种道为培植机制的动词种；无调字段zhong不新增名词种类。',
 'TERM-1130':'无相按形相／相的构件读xiang，既定整体术名不变。',
 'TERM-1219':'决保源字，jue。',
 'TERM-1234':'印决保决字；不校成印诀。',
 'TERM-1266':'六合为上下四方总称，he，非地名Luhe。',
 'TERM-1275':'璇按源字xuan；不凭Vortex改为漩。',
 'TERM-1283':'本项海日升残夜保升，sheng；不并海日生残夜的相邻owner。',
 'TERM-1285':'看为观看kan；还是在三层返观中读hai，保原三重复句。',
 'TERM-1295':'吹弹中弹为弹触tan，非子弹dan；不新增器乐动作。',
 'TERM-1297':'脔为luan；禁脔的占有义不添情色实体。',
 'TERM-1304':'履读lü，保ü，不用lu代替。',
 'TERM-1306':'衣钵为传承转义，yi bo；不造实际授衣仪式。',
 'NOM-001765':'分识为意识片段，识读shi；涂司的转写tusi不解决本行现有英文接口冲突。',
 'NOM-001801':'缝隙为裂隙，fengxi；无调字段不声称缝纫义。',
 'NOM-003066':'天牛为封印巨牛相关称名，非因字形改作昆虫。',
 'NOM-003123':'神脉为神脉修炼构件，mai，不取含情脉脉的mo。'
}

def stable_json(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'),sort_keys=True)
def local_map(name,cols):
    rows=[s.split('|',cols-1) for s in (OUT/name).read_text(encoding='utf-8').splitlines() if s]
    assert len(rows)==len({r[0] for r in rows})
    return {r[0]:r[1:] for r in rows}
def write_jl(name,rows):
    (OUT/name).write_text(''.join(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n' for r in rows),encoding='utf-8')
def verified_inputs():
    old=json.loads((OUT/'input-locks.json').read_text(encoding='utf-8'))
    for f in old['files']:
        read(ROOT/f['path']);assert READ[f['path']]==f['sha256'],f['path']
    return old

def main():
    assert not (OUT/'output-locks.json').exists(),'Frozen output: use verify; do not overwrite'
    verified_inputs()
    records=jl(OUT/'scoped-evidence.jsonl')
    contexts=json.loads((OUT/'supplemental-context.json').read_text(encoding='utf-8'))
    for b in contexts:
        raw=read(ROOT/b['path']);assert READ[b['path']]==b['sha256']
        assert raw.splitlines()[b['start']-1:b['end']]==b['lines']
    tree=ast.parse(read(ROOT/'scripts/novel_pipeline.py'))
    const={}
    for n in tree.body:
        if isinstance(n,ast.Assign):
            for t in n.targets:
                if isinstance(t,ast.Name) and t.id in {'TERM_CATEGORIES','NOMENCLATURE_KIND_TO_OWNER_CATEGORIES'}:const[t.id]=ast.literal_eval(n.value)
    cats=const['TERM_CATEGORIES']; compat=const['NOMENCLATURE_KIND_TO_OWNER_CATEGORIES']
    py=local_map('pinyin-terms.txt',2); po=local_map('pinyin-other.txt',2); cd=local_map('category-decisions.txt',3)
    assert set(py)=={f'{i:04d}' for i in range(789,1310)}
    assert set(cd)=={r['existing_term']['term_id'][5:] for r in records if r['existing_term'] and not r['existing_term']['category']}
    assert set(po)=={r['item_id'][4:] for r in records if not r['existing_term']}
    manifests={}
    for a in (r['source_anchor'] for r in records):
        p=a['anchor_manifest_path']
        if p not in manifests:
            raw=read(ROOT/p);assert READ[p]==a['anchor_manifest_sha256']
            data=[json.loads(l) for l in raw.splitlines()]
            key='paragraph_id' if a['anchor_type']=='novel-paragraph' else 'source_unit_id'
            manifests[p]={row[key]:(n,row) for n,row in enumerate(data,1)}
    def anchor_check(a):
        key=a['context_anchor'].split('#')[0]
        n,row=manifests[a['anchor_manifest_path']][key]
        zh=row['zh_critical'] if a['anchor_type']=='novel-paragraph' else row['heading_critical']
        assert zh==a['zh_critical'] and sha(zh.encode())==a['critical_text_sha256']
        return n
    tables={}
    def locate(path,key,value):
        if path not in tables:
            raw=read(ROOT/path);lines=raw.splitlines()
            if path.endswith('.jsonl'): data=[json.loads(s) for s in lines];offset=1
            else:data=list(csv.DictReader(lines,delimiter='\t'));offset=2
            tables[path]=(lines,data,offset)
        lines,data,offset=tables[path]
        ix=[j for j,r in enumerate(data) if r.get(key)==value]; assert len(ix)==1,(path,key,value)
        n=ix[0]+offset
        return {'path':path,'sha256':READ[path],'line':n,'line_sha256':sha(lines[n-1].encode())}
    rel=str(CAND.relative_to(ROOT)).replace('\\','/')
    sources=[];terms=[];owners=[];deltas=[];holds=[];other_dossiers=[];term_dossiers=[]
    conflicts={
      'NOM-001765':('D055',"fragments of Tusi's consciousness"),
      'NOM-002662':('D053','spirit of the Mystic Yin Cauldron')
    }
    for line,r in enumerate(records,1):
        item=r['item_id'];zh=r['chinese_item']['zh_form'];t=r['existing_term'];sel=r['current_english_selection'];anchor=r['source_anchor'];use=r['effective_use_payload']
        anchor_line=anchor_check(anchor)
        kind=r['chinese_item']['kind'];ref=f'item-source-locks.jsonl:{line}'
        local=r['pending_or_owner_input'].get('local_key',r['pending_or_owner_input'].get('local_or_existing_owner_ref'))
        assert local.startswith('LOCAL-OWNER-')
        source={
          'item_id':item,'scope':r['scope'],'local_owner_ref':local,'term_id_unchanged':t['term_id'] if t else '',
          'scoped_evidence':{'path':'scoped-evidence.jsonl','line':line,'record_sha256':sha(stable_json(r).encode())},
          'current_selection':locate(rel+'/nomenclature/english-main-selections.tsv','item_id',item),
          'current_chinese_item':locate(rel+'/nomenclature/items.tsv','item_id',item),
          'current_full_selection':locate(rel+'/materialization/english-main-selections-with-source-payloads.jsonl','item_id',item),
          'inherited_use_payload':locate(rel+'/evidence/streams/EN03/selected-rendering-uses.jsonl','item_id',item),
          'locked_P_selection':use['selection_source'],'locked_package_A':use['effective_A'],
          'anchor':dict(anchor,manifest_line=anchor_line),
          'supplemental_context_blocks':[j for j,b in enumerate(contexts) if item in b['items']],
          'precedence':'ex current after fields are preserved; original P/A history remains verbatim; local A is a scoped limit, never a new acceptance'
        }
        if t:
            k=t['term_id'][5:];pinyin=py[k][0];category=t['category'] or cd[k][0]
            assert t['en_preferred']==sel['english_main'] and t['zh']==zh and not t['pinyin']
            assert category in cats and category in compat[kind]
            reason=cd[k][1] if not t['category'] else '继承已有类别；本路不重分类。'
            note=SPECIAL.get(t['term_id'],'按该项现行中文及已裁本书义作无调拼音转写；不更改英文preferred或称名边界。')
            if not pinyin:note=PINYIN_HOLD
            row=dict(term_id=t['term_id'],item_id=item,local_owner_ref=local,zh=zh,kind_unchanged=kind,
              pinyin_before=t['pinyin'],pinyin_after_draft=pinyin,pinyin_state='hold' if not pinyin else 'draft',
              category_before=t['category'],category_after_draft=category,category_reason=reason,
              en_preferred_unchanged=t['en_preferred'],first_source_unit=t['first_source_unit'],context_anchor=anchor['context_anchor'],
              transcription_note=note,source_lock=ref,review_state='preparation-only; not accepted')
            terms.append(row)
            source['existing_term']=locate(rel+'/termbase/terms.tsv','term_id',t['term_id'])
            source['pending_field_input']=locate(rel+'/materialization/pending-term-fields.tsv','term_id',t['term_id'])
            source['authored_pinyin']={'path':'pinyin-terms.txt','line':list(py).index(k)+1}
            if not t['category']:source['authored_category']={'path':'category-decisions.txt','line':list(cd).index(k)+1}
            for field,after in [('pinyin',pinyin),('category',category)]:
                if t[field]!=after:deltas.append(dict(term_id=t['term_id'],item_id=item,field=field,before=t[field],after_draft=after,source_lock=ref,review_state='preparation-only; not accepted'))
            if not pinyin:holds.append(dict(item_id=item,term_id=t['term_id'],local_owner_ref=local,field='pinyin',current_value='',conflicting_inherited_value='',reason=PINYIN_HOLD,source_lock=ref,disposition='留最终P/C/A；不生成字段补值'))
            term_dossiers.append(f"| {t['term_id']} / {item} | {zh} | {pinyin or '留空：还字读音待定'} | {category} | {reason} | {note} | {anchor['context_anchor']} / {ref} |")
        else:
            assert kind=='other' and not sel['standard_owner_id'] and not r['pending_or_owner_input']['candidate_standard_owner_id']
            assert 'other' in compat[kind] and 'other' in cats
            pinyin=po[item[4:]][0];p=use['package_specific_actual_use_payload'];effective=p['P_selection_row']
            for d in p.get('adopted_local_A_deltas',[]):
                if d['old'] in effective:effective=effective.replace(d['old'],d['new'],1)
            cells=effective.split('|');meaning=cells[3].strip()
            assert meaning.startswith('义：'),item
            if item in conflicts:
                op,want=conflicts[item];assert want in effective
                holds.append(dict(item_id=item,term_id='',local_owner_ref=local,field='en_preferred interface',current_value=sel['english_main'],conflicting_inherited_value=want,reason=f'ex当前主选与已采用局部A {op} 的器名／人名接口不一致；本路只保存当前值和双方原载荷，不择优改写。',source_lock=ref,disposition='仅英文接口交回最终组合出口及适格P/C/A；route/category/pinyin草案继续交付'))
            rationale='当前kind为other，terms/other承载现有称名义及实际用法；不由灵体、群体或事件表层新造人物、组织或物种实体。'+meaning.split('；位：')[0]
            owners.append(dict(local_owner_ref=local,item_id=item,owner_table_draft='terms',zh=zh,kind_unchanged=kind,
              pinyin_draft=pinyin,category_draft='other',en_preferred_current_unchanged=sel['english_main'],first_source_unit=anchor['source_unit_id'],
              context_anchor=anchor['context_anchor'],definition_or_scope_draft=meaning.split('；位：')[0],
              inherited_PA_representation_payload=meaning,
              inherited_payload_limit='原P/A中的待装、未接受等状态保其历史时点；当前选择与源版本用ex after及D9A4锚，不把旧状态当当前结论。'+('1253P16保字／修辞未决，1265P37与1406P24两处源校不生成NOM-002145称名；三处均不并本实体。' if item=='NOM-002145' else ''),route_reason=rationale,
              transcription_note=SPECIAL.get(item,'按当前中文及既有P/A本书义作无调拼音转写，不作为新英文译名。'),
              english_interface_state='hold-current-vs-local-A' if item in conflicts else 'current-preserved',source_lock=ref,review_state='preparation-only; not accepted'))
            source['projection_input']=locate(rel+'/materialization/item-owner-projection-after.tsv','item_id',item)
            source['authored_pinyin']={'path':'pinyin-other.txt','line':list(po).index(item[4:])+1}
            source['adopted_local_A_deltas_unchanged']=p.get('adopted_local_A_deltas',[])
            source['local_A']={'path':LOCAL_A,'sha256':sha((ROOT/LOCAL_A).read_bytes())}
            other_dossiers.append(f"### {local} · {zh}\n\n当前英文实值：`{sel['english_main']}`。路线草案：terms / other；拼音：`{pinyin}`。\n\n{rationale}\n\n既有P按局部A精确差分展开的历史表示（原稿不改，安装／接受状态按原时点）：\n\n{effective}\n\n{owners[-1]['inherited_payload_limit']}\n\n锚：{anchor['context_anchor']}。{ref}。"+("\n\n英文接口冲突另见holds.tsv；这里的A展开不覆盖ex当前字段。" if item in conflicts else ''))
        if kind=='cultural-concept':source['local_A']={'path':CULTURE_A,'sha256':sha((ROOT/CULTURE_A).read_bytes()),'scope_limit':'三损对应三行仅改2033P51→P50；其他局部修订不自动扩至本项'}
        sources.append(source)
    assert len(terms)==521 and len(owners)==85 and len(sources)==606 and len(deltas)==652 and len(holds)==3
    assert sum(x['category_before']=='' for x in terms)==132
    assert sum(x['pinyin_after_draft']!='' for x in terms)==520
    for r in terms:
        if r['category_before']:assert r['category_before']==r['category_after_draft']
    assert all(re.fullmatch('[a-zü ,\'-]+',x['pinyin_after_draft']) for x in terms if x['pinyin_after_draft'])
    assert all(re.fullmatch('[a-zü ,\'-]+',x['pinyin_draft']) for x in owners)
    # Explicit cross-package guard; do not create a row for NOM-001344 or NOM-000936.
    selections={r['item_id']:r for r in table(CAND/'nomenclature/english-main-selections.tsv')}
    guard={i:selections[i]['english_main'] for i in ['NOM-003033','NOM-003042','NOM-000936','NOM-001344']}
    assert guard['NOM-000936']=='Ancient Demon star marks'
    assert 'NOM-001344' not in {s['item_id'] for s in sources}
    n,para=manifests['build/manifests/paragraphs.jsonl']['SU-001344-P0008']
    assert '魂飞破散' in para['zh_critical']
    supplement={'item_id':'NOM-002009','context_anchor':'SU-001344-P0008','manifest_line':n,'zh_critical':para['zh_critical'],'critical_sha256':sha(para['zh_critical'].encode()),'guard_values_unchanged':guard,'disposition':'定位属于NOM-002009；不迁包，不改中文源字或正式form，NOM-001344无输出行。'}
    dump(OUT/'boundary-guards.json',supplement)
    write_tsv(OUT/'existing-term-field-drafts.tsv',terms)
    write_tsv(OUT/'existing-term-field-deltas.tsv',deltas)
    write_tsv(OUT/'other-local-owner-drafts.tsv',owners)
    write_tsv(OUT/'holds.tsv',holds)
    write_jl('item-source-locks.jsonl',sources)
    (OUT/'representation-dossiers.md').write_text('# 本路文学表示准备稿\n\n606项，未接受。身份由宿主thread.started绑定，本稿不代签。既有英文实值只按ex当前表携带；完整历史载荷在scoped-evidence.jsonl，所读补充P/A上下文在supplemental-context.json。拼音为中文无调转写草案，沿现有字段写法；空格仅辅助读音，不新增中文称名边界。\n\n## 85项局部承载\n\n'+'\n\n'.join(other_dossiers)+'\n\n## 521项既有TERM字段准备\n\n所有TERM编号、中文及preferred不动；仅132空类别提出补值，其余389继承。表中理由不是新N3散文槽。当前英文实值见existing-term-field-drafts.tsv同一term_id行。\n\n| 编号 | 中文 | 拼音草案 | 类别草案 | 类别说明 | 转写限度 | 锚及来源锁 |\n|---|---|---|---|---|---|---|\n'+'\n'.join(term_dossiers)+'\n',encoding='utf-8')
    # Lock every read source at its current bytes, excluding local derived records.
    basis=[{'path':p,'sha256':h} for p,h in sorted(READ.items()) if not str(ROOT/p).startswith(str(OUT))]
    dump(OUT/'source-file-locks.json',{'status':'preparation source lock; no acceptance','files':basis,'access_date':'2026-10-11','external_access':'none'})
    qa={'status':'generator self-check only; not independent review or formal validation','scope':{'other_local_owners':85,'existing_terms':521,'total_items':606},
      'draft_fields':{'other_routes_terms_other':85,'other_pinyin':85,'term_pinyin_populated':520,'term_pinyin_hold':1,'term_blank_categories_filled':132,'term_existing_categories_preserved':389,'atomic_term_deltas':652},
      'checks':{'all_606_current_anchors_text_and_hash_verified':True,'all_521_ids_zh_preferred_unchanged':True,'all_606_current_english_values_preserved':True,'categories_checked_against_existing_pipeline_constants':True,'new_standard_ids_allocated':0,'external_research_performed':False,'formal_files_written':False,'protected_successors_preserved':guard},
      'source_files_rehashed':len(basis),'holds':{'pronunciation':1,'current_vs_inherited_English_interfaces':2},
      'reading_limits':'本路逐项读中文解释、当前锚和与字段有关的有效P/A。EN03及ex materialization提供的逐项英译实际用法／P/A载荷完整保留，未宣称另包全部原案卷均已复制或本任务重读全书。BZ魂身只补读含肉身／第二／第三神的相关完整用法段，其余作为已锁历史保留。外部链接未访问；未重跑正式PROJECT validator。'}
    dump(OUT/'self-check.json',qa)
    (OUT/'handoff.md').write_text('''# 交接：既裁英文表示准备（job-03）

本份为本路冻结交稿，非最终PROJECT P、非accepted。宿主从本次thread.started绑定真实身份；没有借owner键、环境ID或继承P/A身份代签。M2当前版本后继仍待独立接受；本稿只整理已有英语与中文解释，不等待未来M2，也不改变M1/M2/M3状态。

已交85项空standard_owner_id的局部terms/other路线、类别与拼音；未分配标准ID。另交TERM-0789—1309全部521行字段草案：520个拼音补值、1个读音保留，132个空类别补值，389个已有类别原样继承。所有既有TERM编号、中文kind/称名边界及英文preferred不动。

- `other-local-owner-drafts.tsv`：85行局部可消费值，键为原LOCAL-OWNER-NOM-*。不直接安装为正式表。
- `existing-term-field-drafts.tsv`：521行完整before/after字段准备；`existing-term-field-deltas.tsv`：652个实际字段差分（520拼音、132类别）。
- `representation-dossiers.md`：85项逐项承载理由及既有P/A表示，521项类别与转写说明。
- `item-source-locks.jsonl`：606项逐项锁，含精确输入行、原P/A定位、当前锚文本和摘要；完整旧载荷在`scoped-evidence.jsonl`，补充P/A原文在`supplemental-context.json`。历史原稿未改。
- `holds.tsv`：三处保留；`boundary-guards.json`保存特别边界；`self-check.json`只报告生成者自检。

TERM-1284“千金散去还复来”的“还”读音未据既有材料定妥，pinyin留空。NOM-001765当前ex为fragments of Tu Si's consciousness，但继承局部A D055为fragments of Tusi's consciousness；NOM-002662当前ex为spirit of the Profound Yin Cauldron，但D053为spirit of the Mystic Yin Cauldron。两项当前值原样携带，冲突只退回英文接口，路线／类别／转写仍有独立可消费草案，不在本路择优改写。

NOM-003033、NOM-003042及只读核对的NOM-000936后继值保留；SU-001344-P0008魂飞破散属于NOM-002009当地用法，不是NOM-001344 Yunkong，不迁包。不得从无调拼音反向校字。普通名词、凝句、群体、灵体没有被程序强制改成人物或组织。

机械自检核606当前锚的文本／摘要、521既有编号与preferred一致性、132类别在既有pipeline兼容枚举内及389类别不变。未把这当独立核验或文学接受；未运行正式PROJECT完整validator、未安装表、未写task-receipts。最终生产者须确认本稿确切值，后续仍需三身份有效P/C/A及唯一编号／正式写出口。

准确基底为ex/job-01/build。candidate-combination/output-locks.json摘要201FED683EF047D4A5908EB34A1F0E27E338C4D4F2E737820FB010A66CA22182；build/output-locks.json摘要DD9F0C1EB74E51E043206B75B06BA76255783F7B6DB48C70ADC5570B8BAED773。本路只实核所用源文件与606项；不把宿主所述9输入／506输出核验冒作本任务重新全核，也不拿旧ED 3338行声称完整M2，37新增未正式入表状态未改。

交稿即冻结。`output-locks.json`绑定本build交付文件；`source-file-locks.json`锁本路所读仓库源，`input-locks.json`保最初抽取基底。运行`python build/finalize.py verify`只读复核。可复现输入为三份手工字段文件与三个脚本；如需重建，只在新的未交审同层job副本运行prepare.py、context.py、finalize.py，本交稿不得覆写。脚本仅生成局部准备，不绕开正式novel_pipeline.py接受校验，不新增规则或修改validator。
''',encoding='utf-8')
    print(json.dumps(qa,ensure_ascii=False))

def verify():
    for filename,base in [('output-locks.json',OUT),('source-file-locks.json',ROOT)]:
        lock=json.loads((OUT/filename).read_text(encoding='utf-8'))
        for f in lock['files']:assert sha((base/f['path']).read_bytes())==f['sha256'],(filename,f['path'])
    print('Frozen local output and source hashes verified; no files written; not independent acceptance.')

def freeze():
    assert not (OUT/'output-locks.json').exists(),'Already frozen'
    expected={'prepare.py','context.py','finalize.py','pinyin-terms.txt','pinyin-other.txt','category-decisions.txt',
      'input-locks.json','source-file-locks.json','scoped-evidence.jsonl','supplemental-context.json',
      'item-source-locks.jsonl','existing-term-field-drafts.tsv','existing-term-field-deltas.tsv',
      'other-local-owner-drafts.tsv','representation-dossiers.md','holds.tsv','boundary-guards.json','self-check.json','handoff.md'}
    assert {p.name for p in OUT.iterdir() if p.is_file()}==expected
    dump(OUT/'output-locks.json',{'status':'frozen preparation submission; not accepted','identity_binding':'Host records this task from thread.started; no signature by owner key or inherited task ID',
      'files':[{'path':name,'sha256':sha((OUT/name).read_bytes()),'bytes':(OUT/name).stat().st_size} for name in sorted(expected)],
      'exclusions':['output-locks.json itself','interpreter __pycache__; not a literary deliverable'],
      'changes_after_submission':'none; any revision requires a new unlocked successor'})
    print('Frozen 19 delivery files; output-locks.json SHA256 '+sha((OUT/'output-locks.json').read_bytes()))

if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='verify':verify()
    elif len(sys.argv)>1 and sys.argv[1]=='freeze':freeze()
    else:main()
