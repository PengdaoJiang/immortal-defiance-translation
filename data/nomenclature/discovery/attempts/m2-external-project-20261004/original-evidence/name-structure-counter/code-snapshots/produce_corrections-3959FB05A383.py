"""Materialize this C's explicit editorial decisions, not automated judgments.

Only the reviewed append is changed. No source/formal table is written.
"""
import copy,csv,io,json,sqlite3
from verify_review import ROOT,JOB,PJOB,read_json,table,sha,canonical,write_json,emit_bytes,LOCKS

TASK='01a104b9-bd38-7f31-a81a-4e6efcaa30c2'
CRITICAL='D7587CC49EF6DF29944F00F8FA821E2333D02A842CB28B13CF98A38037958D00'
data=read_json(PJOB/'carryover.json')
rows=table(PJOB/'payload/name-analysis.append.tsv')
original=copy.deepcopy(rows)
byid={r['item_id']:r for r in rows}
mapping={q['item_id']:q for q in data['items']}
changes=[]

def change(number, fields, reason, anchors):
    ident=f'NOM-{number:06}'
    row=byid[ident]
    before={k:row[k] for k in fields}
    assert any(before[k]!=fields[k] for k in fields)
    row.update(fields)
    changes.append({'item_id':ident,'name_analysis_id':row['name_analysis_id'],
        'before':before,'after':fields,'reason':reason,'anchors':anchors,
        'original_chain_batch':mapping[ident]['accepted_m2_n1_batch_chain']['batch_id'],
        'responsibility':'本C的限改建议，待真实第三裁；不是改写原P或原A。'})

change(2,{'relationship_scope':'作者署名／笔名，仅属元数据；不建立小说人物的本名、别名或分身关系。',
    'disclosure_constraint':'笔名取义动机未见中文内证；正文人体器官或六根义的同形“耳根”不能转作作者称名证据。'},
    '当前释义已把耳根限定为作者署名；旧“canonical人物owner待确认”和化名／分身模板不适用于这层称名。', ['PT-000001-P0002'])

for num,relation,anchor,reason in [
    (31,'对资深修真强者的非正式类称；可用于不同人物，不据本称号建立单一人物身份。','SU-000002-P0034','“数位元婴期老怪”明确是可数多人类称。'),
    (40,'宗门职衔；具体任职者须按宗门、人物和时点区分，不把通称当作独立人物。','SU-000009-P0016','“由长老定夺”建立职位功能，后出马长老、李长老是具体持衔称呼。'),
    (160,'奉派巡查的职分称号；此锚限定为上级尸阴宗来使，不据职分另立本名身份。','SU-000081-P0039','派出方、巡查行为与“使者”的职分一致，非一个独立本名。'),
    (259,'高位长老职衔；本锚持衔者为钱坤，不把职衔本身另立为独立人物。','SU-000133-P0011','“大长老钱坤”是职衔加姓名，旧关系栏抹去了二者关系。'),
    (315,'家族或宗门的高辈尊号；本锚为藤家尊称，不按通称跨家族、跨时点合并持号者。','SU-000075-P0052','“藤家老祖”以家族限定持号者，不能让通称承担独立身份。'),
    (442,'族群继承性高位职衔；本锚由叱虎自称巨魔族少族长，不另立称号人物。','SU-000298-P0054','自报名叱虎与少族长明确同句，职衔不是另一人物。'),
    (481,'许立国内心对法轮中女魂的恭维称呼；不据称呼确认仙人身份或新增人物。','SU-000385-P0024','“仙子小妹妹”属于许立国语气与欲念，不能被“独立人物”关系栏实化为新身份。'),
    (516,'修真联盟派遣代表的职衔；具体派遣及持衔者分开记录，不以职号固定为一个独立人物。','SU-000452#heading','锁定P已明说不同派遣可有不同持衔者；旧关系模板与之不合。'),
    (588,'妖灵军制中的副帅职衔；本锚为莫厉海设想的晋升目标，不表示他已经就任。','SU-000552-P0057','“若……真心助我”“出来后”“副帅之一”同时限定条件、时间和可复用职位。'),
]:
    change(num,{'relationship_scope':relation},reason,[anchor])

change(41,{'surname_zh':'马'},'已锁构形明确“马（姓）＋长老”；记录已证姓氏，名字仍空，title保持。',['SU-000009-P0026'])
change(42,{'surname_zh':'李'},'已锁构形明确“李（姓）＋长老”；不凭职衔补本名，也不改变title。',['SU-000010-P0001'])
change(771,{'disclosure_constraint':'正文自称“姚长东”与章题“姚长空”按当前定本并存；保留竞争字形，不在称名结构中静默统一或据此另造人物。'},
    '旧限制写成等待M1复核，不能承接为新的阶段前置；当前姓名结构只须保留既存字形竞争，不改M1状态或两形身份裁定。',['SU-000809#heading','SU-000809-P0059','SU-000810-P0031'])
change(850,{
    'literal_elements':'[一（成组道号共用字）]＋[尘（个体道号核心，与“尘道三子”相应）]＋[子（道号后缀）]。',
    'allusion_or_resonance':'构形说明：自报“尘道三子之一，一尘子”锁定道号；其二、三师弟分别号一龙子、一星子，故三号共用“一……子”格式，不能据“一”判为排行第一，也不能称“尘”为三号共用字。；局部排除：一粒尘土、尘道三子整体、一龙子和一星子均不归入；一字是否另有取义动机未证。'},
    '三份锁定称名证据直接反驳“序位”和“尘道三子共用核心”的强说；只修构形解释，不动三人身份。',['SU-000949-P0029','SU-000951-P0039','SU-000951-P0041'])
change(927,{
    'allusion_or_resonance':'构形说明：SU-001697-P0047以“道古一脉皇尊”称古国统治者；SU-001699-P0001又说三脉受三个皇尊统治，支持皇位尊号。；局部排除：SU-001082-P0001等“圣皇／尊下”的跨词片段不属本词；不同支系、时代的持号者须区分，不据同称合人，也不把潜在继承者写成已任皇尊。',
    'notes':'中文结构提案；有效词形与构形依据SU-001697-P0047，三脉称号旁证SU-001699-P0001；原批次M2-N1-0047。当前items仍挂SU-001082-P0001，该处是“圣皇／尊下”跨词误命中；当前PROJECT须采用本C的item-attachment-corrections.json联动修正，不能把本行单独并入后称挂接已通过。旧NAME、原P/C/A和旧错误锚记录不改。'},
    '结构title可保留，但旧对象锚并不含皇尊词项。已读当前D758三个早期伪命中及后出最早有效命中；只提出同一条目的来源挂接修正。',['SU-001082-P0001','SU-001082-P0004','SU-001082-P0010','SU-001697-P0047','SU-001699-P0001'])
change(956,{'surname_zh':'吕','given_name_zh':'子浩'},
    '锁定释义明确借用历史人物的吕姓、子浩名；字段记录冒名形式的构成，不给王林虚构吕氏血缘，meaning-name及alias不改。',['SU-001132-P0027','SU-001132-P0038'])
change(992,{'relationship_scope':'七彩界中失去自身之道而徘徊的一类存在之称；不视作褒誉，也不建立单一人物身份。'},
    '苍松子恐惧地命名危险存在，不是授予或称誉；保留其是否仍算活人的未决边界。',['SU-001170-P0024'])
change(998,{'relationship_scope':'苍松子对读道经后道心崩溃所留执念道魂的类别称呼；可指多个存在，不是个人荣号。'},
    '“他们是铭志者”与已锁本书义建立类别称呼，旧“授予、敬称或外部称誉”关系模板不准确。',['SU-001174-P0046'])
change(1243,{'allusion_or_resonance':'构形说明：本锚转述仙妃的说法，称能引动万空骨门者“若没有夭折”日后必成大尊；保留转述声源和存活条件。后文明确仙罡大陆把空劫修士称为大尊，动词“成为”和可数人物群支持阶位称号。；局部排除：“五大尊者”中的连续字串、蓝梦道尊等含“尊”称号、泛称德高望重者以及“大尊敬”之类句法拼接均不属于此阶位。'},
    '称号定义不依赖把转述预言升级为无条件事实；恢复原句的声源和“若没有夭折”。',['SU-001611-P0054','SU-001900-P0003'])
change(1253,{'allusion_or_resonance':'构形说明：首锚把七道宗的道侣宗主之一称为“七彩仙尊”；“七彩”是标志性光色及个体名号根，“仙尊”是尊号中心，不按姓—名切分。；局部排除：七彩光芒、雕像、仙妃和仙尊泛称均不等同此号；后文七彩仙尊、七彩道人及魂魄的称呼须守住时间与状态边界，不能自由互换。本结构不裁定早年人物史或七彩意象的完整得名因果。'},
    'final C对魂魄／全盛身份仍有限制，P承接却带入早年苏道人物史和七道本源得名因果；本任务仅承接足以定中文构形的有据范围，删去不必要且不能由旧C完整支持的扩展。',['SU-001630-P0017'])
change(1384,{'allusion_or_resonance':'构形说明：“双子”不是泛指一对孩子，而是成对人物共同呈现这一尊号的个体限定；“大天尊”标示顶层强者称号。；局部排除：普通双胞胎、两名普通天尊的合称和任一人物的单独本名均不等于此号；首锚没有解释是否必须合击才达到相应修为，不把后期合体机制写入本项结构接受。'},
    '原A接受成对人物共同呈现的尊号，final C保留是否须合击的未决；P新增的后期合体叙述不必用于本次中文结构承接。保留双方已有的最小同指，不新增身份或合体结论。',['SU-001908-P0019'])
change(1413,{
    'structure_type':'han-surname-given','surname_zh':'连','given_name_zh':'云决',
    'allusion_or_resonance':'构形说明：SU-001939-P0043中王林明确说“姓连”，随后的“莫非”悬置的是其与连道非、仙祖的身份联系；SU-001948-P0008自报“吾为连云决”，P0029再确认仙祖之名。姓连、名云决的结构不应与旧空字段并存。；局部排除：不是以“决”结尾的功法，也不是连道非本人；不从姓氏相同补写未证家族关系。',
    'disclosure_constraint':'首锚SU-001939-P0037只给出怒斥中的姓名；P0043是王林的姓氏判断及身份疑问，SU-001948-P0008、P0029后才可据当地文本落实仙祖之名，不倒写到更早叙述。'},
    '原批次P/C已明确转述“按surname=连,given=云决记录”，却沿用未决类型；当前P又给出确定拆分。本C以原链和必要短窗消除字段矛盾，不依据常见姓氏臆造。',['SU-001939-P0037','SU-001939-P0043','SU-001948-P0008','SU-001948-P0029'])
change(1430,{'surname_zh':'王','given_name_zh':'林'},
    '黑发是阶段性修饰，王林是已确证姓—名的完整核心；按schema保留已证成分，不把title改成另一独立本名。',['PT-000001-P0004','SU-001972#heading','SU-001973-P0002'])
change(1431,{'allusion_or_resonance':'构形说明：SU-001973-P0002以“我的名字……应该叫做……戮默”开始自称，保留初次认名的迟疑；双字整体承担第二本尊人名功能，不作普通“杀戮／沉默”短语，也不拆汉姓。后授“刑罚”道号须分期记录。；局部排除：不是一般杀戮意念、王林所有形态的通称或“刑罚”的可任意替换形式；其与本尊的后期关系不倒写为首锚已完整说明。'},
    '采用原A的独立真身名与分期边界，并落实final C明确指出的“应该叫做”迟疑；不在本结构提案中代签P后来补写的完整回融史。',['SU-001973-P0002','SU-002037-P0048'])
change(1452,{'surname_zh':'宋','given_name_zh':'天'},
    '同批宋天姓名结构已拆宋／天，SU-002043-P0042本人以宋某自称可核；全称仍为姓名＋大天尊的title。',['SU-001998-P0008','SU-002043-P0042'])
change(1481,{'allusion_or_resonance':'构形说明：“王”为姓，“石”为单名；SU-002058-P0041由叙述者明示“他的名字，叫做王石，石头的石”，不是人物当场自报。简短质朴的名字与前世“十三”称号分属两世。；局部排除：其他王姓石名者、石头材料及仅因性格坚硬产生的比喻均排除；“十三”是前世称号，不是王石姓名的一部分。'},
    '原句为叙述句，P把它改称人物自报。final C只保留轮回回响的不确定性，故本C另核同章P60记忆恢复、P61自称十三，允许保留P的两世称名区别，但不得提前到P41的叙述者措辞里；此短窗复核归本C。',['SU-002058-P0041','SU-002058-P0060','SU-002058-P0061'])
change(1497,{'notes':'中文结构提案；后期阶位义“天尊”在SU-001900-P0004已独立出现为“也叫天尊”，P0009是其后续说明；来源批次M2-N1-0076。当前items仍挂P0009，当前PROJECT须采用本C的item-attachment-corrections.json联动更正。早期NOM-000537的个人尊号义继续分立；不把虚天尊、大天尊、跃天尊中的子串当本词独立首见。原NAME与旧锁历史不改。'},
    '同一必要词义短窗P4早于P9且明确“也叫天尊”，不能把后出解释当首锚。只修同一后期阶位条目的挂接，不与537并项。',['SU-001900-P0004','SU-001900-P0009'])
change(1498,{'structure_type':'non-han-or-uncertain','surname_zh':'','given_name_zh':''},
    '当前P自己的构形文字明确“整体道号／人名根，不是可证姓—名”，而旧字段为黄／龙。P4“黄龙道友”及P6“黄龙真人”只证整体称名；保持未决姓氏，不把更早泛化汉姓模板当实证。恒岳身份及554远古同形项均不改。',['SU-000040-P0004','SU-000040-P0006'])

# Every local correction is explicit above; unchanged rows retain their bytes.
raw=(PJOB/'payload/name-analysis.append.tsv').read_bytes().splitlines(keepends=True)
fields=list(rows[0]);out=[raw[0]]
changed_ids={v['item_id'] for v in changes}
for i,row in enumerate(rows):
    if row['item_id'] not in changed_ids: out.append(raw[i+1]);continue
    buffer=io.StringIO(newline='');writer=csv.DictWriter(buffer,fieldnames=fields,delimiter='\t',lineterminator='\r\n');writer.writerow(row)
    out.append(buffer.getvalue().encode('utf-8'))
emit_bytes(JOB/'name-analysis.corrected.append.tsv',b''.join(out))
assert table(JOB/'name-analysis.corrected.append.tsv')==rows
assert all(a['item_id']==b['item_id'] and a['name_analysis_id']==b['name_analysis_id'] for a,b in zip(original,rows))
assert all(not any('\t' in value or '\n' in value or '\r' in value for value in row.values()) for row in rows)
write_json(JOB/'corrections.json',{'task_id':TASK,'producer_append_sha256':LOCKS['payload/name-analysis.append.tsv'],
    'status':'C-proposed-corrections-awaiting-A','changes':changes})

special={ident:{key:copy.deepcopy(data['inputs'][key]) for key in roles} for ident,roles in data['inputs']['special_A_adjudications'].items()}
write_json(JOB/'corrected-special-sources.json',{'task_id':TASK,'replaces_pointer':'/inputs/special_A_adjudications',
    'producer_carryover_sha256':LOCKS['carryover.json'],'value':special,
    'reason':'原嵌套字典把六个值都写成other-kind-form A，五个发生错指；直接输入与逐项case_specific_adjudication中的六份独立路径／哈希才是准确来源。'})

items={v['item_id']:v for v in table(ROOT/data['inputs']['items']['path'])}
attachment=[]
for num,unit,anchor in [(927,'SU-001697','SU-001697-P0047'),(1497,'SU-001900','SU-001900-P0004')]:
    ident=f'NOM-{num:06}';cur=items[ident]
    attachment.append({'item_id':ident,'before':{k:cur[k] for k in ['first_source_unit','context_anchor']},
        'after':{'first_source_unit':unit,'context_anchor':anchor},'critical_sha256':CRITICAL,
        'related_name_analysis_id':byid[ident]['name_analysis_id'],
        'adjudication_needed':True,'change_kind':'same-identity Chinese source attachment only; no item/form/owner mutation performed'})
write_json(JOB/'item-attachment-corrections.json',{'task_id':TASK,'input_items_sha256':data['inputs']['items']['sha256'],
    'status':'C-proposed, not formally applied','changes':attachment})

db=sqlite3.connect((ROOT/'build/corpus.sqlite3').as_uri()+'?mode=ro',uri=True)
assert dict(db.execute('select * from metadata'))['critical_sha256']==CRITICAL
assert sha((ROOT/'build/zh-critical.txt').read_bytes())==CRITICAL
anchors=set(a for v in changes for a in v['anchors'])
anchors.update(['SU-000409-P0044','SU-000409-P0048','SU-000409-P0049','SU-000425-P0025','SU-001090-P0006'])
evidence=[]
for a in sorted(anchors):
    if a.startswith('PT-'):
        # Metadata is checked against the locked generated text; P supplies its stable ID.
        q=next(q for q in data['items'] if q['current_item']['context_anchor']==a)
        text=q['m2_n1_literary_ledgers']['producer']['fields']['anchor_excerpt']
        assert text in (ROOT/'build/zh-critical.txt').read_text(encoding='utf-8-sig')
        evidence.append({'anchor':a,'text':text,'text_sha256':sha(text.encode()),'note':'元数据稳定ID沿已锁ledger，正文文本在D758核实。'})
    elif a.endswith('#heading'):
        text=db.execute('select heading_critical from source_units where source_unit_id=?',(a.split('#')[0],)).fetchone()[0]
        evidence.append({'anchor':a,'text':text,'text_sha256':sha(text.encode())})
    else:
        text,h=db.execute('select zh_critical,critical_sha256 from paragraphs where paragraph_id=?',(a,)).fetchone()
        assert sha(text.encode())==h
        evidence.append({'anchor':a,'text':text,'text_sha256':h})
write_json(JOB/'local-evidence.json',{'critical_path':'build/zh-critical.txt','critical_sha256':CRITICAL,
    'purpose':'Only necessary name structure, voice, conditions and attachment checks; not a renewed whole-book census.',
    'anchors':evidence})

with io.StringIO(newline='') as f:
    w=csv.writer(f,delimiter='\t',lineterminator='\n')
    w.writerow(['item_id','name_analysis_id','zh_form','C_disposition','P_row_canonical_sha256','C_row_canonical_sha256','reason_locator'])
    for before,after in zip(original,rows):
        ident=after['item_id'];changed=ident in changed_ids
        disposition='限改建议采用' if changed else '当前323范围内建议承接'
        if ident in {'NOM-000927','NOM-001497'}: disposition='结构可采用；挂接差分须同裁同装配'
        w.writerow([ident,after['name_analysis_id'],mapping[ident]['current_item']['zh_form'],disposition,
            canonical(before),canonical(after),'corrections.json#'+ident if changed else 'counter-review.md；carryover.json对应item_id的原链及本次逐项审读'])
    emit_bytes(JOB/'reviewed-scope.tsv',f.getvalue().encode('utf-8'))

result={'task_id':TASK,'rows':len(rows),'changed_rows':len(changed_ids),'unchanged_rows':len(rows)-len(changed_ids),
    'changed_cells':sum(sum(v['before'][k]!=new for k,new in v['after'].items()) for v in changes),
    'attachment_corrections':len(attachment),'special_pointer_corrections':5,
    'new_structure_type_changes':[v['item_id'] for v in changes if 'structure_type' in v['after']],
    'all_proposed':all(v['status']=='proposed' for v in rows),
    'M3_and_review_fields_blank':all(all(not v[k] for k in ['pinyin_form','recommended_strategy','review_receipt_id']) for v in rows),
    'output_sha256':sha((JOB/'name-analysis.corrected.append.tsv').read_bytes()),
    'literary_acceptance':'none; root A and current PROJECT remain required'}
assert result['all_proposed'] and result['M3_and_review_fields_blank']
assert len(rows)==323 and len({v['name_analysis_id'] for v in rows})==323
write_json(JOB/'correction-validation.json',result)
print(json.dumps(result,ensure_ascii=False,indent=2))
