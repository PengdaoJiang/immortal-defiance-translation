import sys, json, hashlib, re
from pathlib import Path
from work_support import ROOT, JOB, sha, write, register
sys.dont_write_bytecode = True
BP='build/cli-construction/m3-final-natural-producers-20261007-bp/job-02/'
BY='build/cli-construction/m3-ready-counters-species-local-20261007-by/job-01/'
AC1='build/cli-construction/m3-materials-species-complete-producer-20261007-ac/job-01/'
AC2='build/cli-construction/m3-materials-species-complete-producer-20261007-ac/job-02/'
AY4='build/cli-construction/m3-resume-natural-producers-20261007-ay/job-04/'
BZ='build/cli-construction/m3-local-final-and-long-resume-20261007-bz/job-03/'
BL='build/cli-construction/m3-techniques-cultural-producers-20261007-bl/job-01/'
CG='build/cli-construction/m3-techniques-changzun-counters-20261007-cg/job-01/'
BX='build/cli-construction/m3-artifacts-titles-local-producers-20261007-bx/job-02/'
CB='build/cli-construction/m3-org-chinese-titles-local-counter-20261007-cb/job-02/'
ATT='data/nomenclature/batches/attempts/'
TASK='01a1164e-53a9-7fe1-99a7-9195b72b8018'
ops=[]
def op(path, selector, old, new, group, why):
    p=register(path,'exact affected line/span read; mechanical selector verified')
    text=p.read_text(encoding='utf-8-sig')
    matches=[(i,l) for i,l in enumerate(text.splitlines(),1) if selector in l]
    assert len(matches)==1,(path,selector,len(matches))
    no,line=matches[0]
    assert line.count(old)==1,(path,no,old,line.count(old))
    assert old!=new
    ops.append({'operation_id':f'D{len(ops)+1:03}','group':group,'path':path,'file_sha256':sha(p),
      'selector':{'line_number':no,'line_text':line,'line_sha256':hashlib.sha256(line.encode()).hexdigest().upper(),
      'line_exact_count_in_file':text.splitlines().count(line),'old_span_count_in_line':1},
      'old':old,'new':new,'old_span_sha256':hashlib.sha256(old.encode()).hexdigest().upper(),
      'new_span_sha256':hashlib.sha256(new.encode()).hexdigest().upper(),'reason':why,
      'application':'successor candidate only; replace this span, never the entire row; frozen input remains unchanged'})
def roots_in_line(path,selector,pairs,group,why):
    p=ROOT/path
    line=next(l for l in p.read_text(encoding='utf-8-sig').splitlines() if selector in l)
    # One unique containing span is necessary where the same spelling occurs repeatedly in a row.
    new=line
    for a,b in pairs:new=new.replace(a,b)
    prefix=0
    while prefix<min(len(line),len(new)) and line[prefix]==new[prefix]:prefix+=1
    suffix=0
    while suffix<min(len(line)-prefix,len(new)-prefix) and line[-suffix-1]==new[-suffix-1]:suffix+=1
    old_span=line[prefix:len(line)-suffix if suffix else None]
    new_span=new[prefix:len(new)-suffix if suffix else None]
    if line.count(old_span)!=1: old_span,new_span=line,new
    op(path,selector,old_span,new_span,group,why)

def produce():
    assert not (JOB/'handoff-locks.json').exists(), 'frozen submission; no mutation'
    why='R1：太古是Primordial Starfield地域动员，不是Ancient Clan(s)三族；万灵为动员对象而非待杀总对象。'
    op(BP+'literary.md','| NOM-003033 ',"the Ancient Clans' universal kill order","the Primordial Starfield's universal kill order",'R1',why)
    op(BP+'literary.md','| NOM-003033 ',"形：issue／enforce the order",'形：issue／enforce the kill order；当地短称the kill order／the order','R1',why)
    op(BP+'literary.md','| NOM-003033 ',"Ancient Clans'是本P对当地动员范围的解释，未改派单kind。",'Primordial Starfield明确地域；universal承万灵总动员的宣号力度，周文保向所有族落发令，不是杀尽所有生灵，也不证明每个生灵实际参加。周姓青年的传述与长尊会发令分声源，未改kind。','R1',why)
    op(BP+'literary.md','| NOM-003042 ','oath of the Ancient Clan Alliance','oath of clan allegiance in the Primordial Starfield','R1','全族盟属誓，不造有正式名号的Alliance组织。')
    op(BP+'literary.md','| NOM-003042 ','形：swear the oath／break it','形：swear the oath／break it；当地短称the oath of allegiance／the oath','R1','保族印发誓与违誓反噬。')
    op(BP+'literary.md','| NOM-003042 ','古盟是否制度化国际组织未证，Alliance仅保族盟字面。','clan allegiance表示族群效忠／盟属关系；in the Primordial Starfield为地域限定，不把地域写成受誓者。王林是本场效忠对象，族印是誓媒。','R1','不以译名生造组织或改誓言对象。')
    op(BP+'usage.md','- SU1312—13投影：',"`one of Lan Fei's projected doubles`在身份自述后可用，不能把兰妃本体伤亡与这具身体合并。", "1312P46自述只可`one of Lan Fei's doubles`，保为女子的话，不无条件添projected。1313P6记忆话语`your body`与`my projected double`分主属；P22—26受伤、元神崩溃、魂被取与肉身化血水均属宿体女子。P27才可用`Lan Fei's projected double`指金线所化寄养者，P28—29穿透不伤与无实质形容金线；不把女子之死、魂被取、投影逃离或兰妃本体合成同一受事。",'R2','分身自述不能升级为投影性质事实；保主选与时间顺序。')
    op(BP+'literary.md','| NOM-001088 ','SU1312P46女子已自称兰妃分身之一，此前不以姓名替换未知女子；','SU1312P46女子自称兰妃分身之一，此处仅one of Lan Fei\'s doubles且仍属自述；此前不以姓名替换未知女子；','R2','与usage新边界同读。')
    op(BP+'literary.md','| NOM-001088 ','后者只在投影性质仍被说话者断言时','后者在人物断言／猜测中保声源；1313P27旁白确证金线所化投影后可作其当地短称','R2','不把投影的后期旁白明示反限为永远仅人物猜测。')
    op(BP+'literary.md','| NOM-001524 ','位：赤峰所述与王林打算利用的对象','位：赤峰所述由王林回忆的封印之魂，已成死魂；王林拟吸收的是躯干的木本源','R3','1917P34—36明确拟取受事。')
    op(BP+'literary.md','| NOM-001524 ','形：extract／obtain its soul，不改施受','形：the tree\'s soul／its soul had long since died；取用动词只交木本源或树灵，不许可拟取或已取本魂','R3','撤无据取魂许可。')
    op(BP+'literary.md','| NOM-001524 ','三处均不证明当场已经取魂。树名为跨包接口。','三处仅述封印与魂死；1917拟吸收木本源，1921取七团树灵中的六团。树名统一Mountain-and-Sea Tree，魂soul与资源Tree Essence分开。','R3','消除仅否认已取却保拟取的漏洞。')
    op(BP+'usage.md','| FORM-000057 ','属格全称；死魂与留下树灵不能相换。','属格全称；只称被封及已死之魂，不承extract／obtain或拟取许可；取用受事为木本源或Tree Essence，死魂与留下树灵不能相换。','R3','FORM057同步母项边界。')
    roots_in_line(AC1+'choices.md','|NOM-001525 ',[('Mountain-Sea','Mountain-and-Sea')],'R3','同一树本体限定根与1523/1524一致；Essence不变。')
    op(AC1+'item-use-index.tsv','NOM-001525\t','Mountain-Sea Tree Essence','Mountain-and-Sea Tree Essence','R3','实际用法导航producer_choice同步，索引不升格文学判断。')
    op(AC1+'materials-draft.md','第十七批2251–2356完整新读。','Mountain-Sea Tree Essence','Mountain-and-Sea Tree Essence','R3','锁定过程稿作为继承论证时接有效新根；不改旧文件或旧生产身份。')
    op(AC1+'choices.md','妖／古妖用yao、古神ancient god','Mountain-Sea Tree Essence','Mountain-and-Sea Tree Essence','R3','材料接口段同步。')
    op(AC2+'naming-decisions.md','| NOM-001523 ','树灵the spirit born from…待明确','树灵the Tree Essence born after its soul died；可数团为orbs of Tree Essence','R3','在同树材料接口消除并行Spirit主称；本树主名不变。')
    op(AC2+'species-production.md','- 山海树1917P35','spirits of the Mountain-and-Sea Tree，计数用six spirits','Mountain-and-Sea Tree Essence，计数用six orbs of Tree Essence','R3','族类叙述真正引用材料的全称和数量构式同步。')
    op(AY4+'species-production.md','155–312（SU1687—1949）','山海树之死魂所生spirits','山海树魂死后所生Tree Essence','R3','保残余两颗，避免另一有效材料头。')
    op(AY4+'naming-decisions-final.md','魂/灵/怨/阴保持原词族','均区别soul与spirits','均区别soul与Tree Essence','R3','只动山海树本句，不改其它魂灵根。')
    op(BP+'literary.md','| NOM-000936 ','Ancient Devil star marks','Ancient Demon star marks','R4','与族类有效Ancient Demon同根。')
    op(BP+'literary.md','| NOM-000936 ','Devil与同族另一支yao分清','Demon与同族另一支Yao分清；二者并非同词','R4','yao已分不迫使魔选Devil。')
    op(BP+'literary.md','| NOM-000936 ','魔星短称devil stars须先立瞳中语境','魔星短称demon stars须先立瞳中语境，古魔之星为Ancient Demon star(s)','R4','全称短称同链；非天体。')
    op(BP+'literary.md','| NOM-000936 ','Devil是本份与材料包候选协调的族根，未越包批准整族名；不引基督教撒旦身份。','本局部选Ancient Demon并同步材料气息与功法派生；沿族类真实既有用法，不增现实宗教身世，也不接受相邻整包。','R4','撤伪已协调说明。')
    op(BP+'usage.md','- 古魔星短形F209',"短形`devil stars`继承Ancient Devil的本包候选根，不把妖／魔二者都改成Demon。", "短形`demon stars`、全形`Ancient Demon star marks`及`Ancient Demon stars`只在此古魔瞳星链使用；古妖保持Ancient Yao。源文魔星的数、显隐、碎裂、寄体与归属条件均沿本段，不扩换巨魔星或Green Demon Scorpion。",'R4','保全部阶段与排除。')
    op(AC1+'usage-map.md','possessive-variants.jsonl 27段', 'auras of ancient devils, ancient yao and ancient gods（devil是此处跨包暂接口，不代其接受）','auras of Ancient Demons, Ancient Yao and Ancient Gods（同一古之三族气息链；只协调称名，不代材料整包接受）','R4','1626P25的三族指称与星点／族类一致。')
    for iid in ['NOM-000937','NOM-001601','NOM-001602','NOM-001603','NOM-002558','NOM-002559','NOM-002560','NOM-002743']:
        pairs=[('First Opening—Begin the Devil Dao!','First Opening—Begin the Demon Dao!')] if iid=='NOM-002560' else [('Devil','Demon')]
        roots_in_line(BZ+'selections.tsv',iid+'\t',pairs,'R4','仅古魔族及本场确证派生根；原术的中心词、施受与条件保留。')
    op(BZ+'selections.tsv','NOM-002548\t','古魔devil','古魔Demon','R4','Ancient Yao主名不变；修接口说明。')
    for fid in ['FORM-000081','FORM-000086','FORM-000087','FORM-000397','FORM-000398']:
        roots_in_line(BZ+'forms.tsv',fid+'\t',[('Devil','Demon')],'R4','主项与真实短形同步；只该古魔链。')
    op(BZ+'use-rules.md','6. 妖yao/Ancient Yao，','魔devil/Ancient Devil，神Ancient God依明确种族','古魔Ancient Demon及本链省魔demon，神Ancient God依明确种族；其它魔字只按自己的名称／语境消费','R4','移除一律魔devil的总规则；Heavenly Devil/inner devil/asura不改。')
    op(BZ+'use-rules.md','6. 妖yao/Ancient Yao，','构式形容词devilish只描述名根魔，不添加道德判罪。','其它未改魔名构式的devilish沿原范围；古魔关系修饰用Ancient Demon或of an Ancient Demon，不添加道德判罪。','R4','派生形容关系也不回用旧古魔Devil根。')
    op(BZ+'producer.md','优先序：本续稿的明确主选','妖yao、魔devil。','妖yao；古魔及本次点明派生用Ancient Demon/demon，其它魔名沿各自已锁选择。','R4','后继规则不会被旧总规则反覆盖。')
    op(BZ+'n2-sources.md','| POWER |','primal spirit及yao/devil接口','primal spirit及yao接口；所继承devil/Ancient Devil保原出处记录，古魔链的有效文学选择由本局部改为Ancient Demon/demon','R4','不把新根伪称原力量外源已给，不改元神/本源接口。')
    # Original P remains the semantic authority wherever BZ has no explicit override.
    roots_in_line(BL+'producer.md','古魔之术界限1103 ',[('Ancient Devils','Ancient Demons'),('Ancient Devil','Ancient Demon'),("Devils' Four-Desire Finger","Demons' Four-Desire Finger"),('Devil-Soul Dao Patterns','Demon-Soul Dao Patterns'),('Devil Dao Patterns','Demon Dao Patterns'),('Violet-Qi Devil Tribulation','Violet-Qi Demon Tribulation'),(' / Devil Tribulation',' / Demon Tribulation'),('旧Demon仅草稿','旧根状态已由本局部Ancient Demon覆盖')],'R4','只有效古魔词形；此行旧First Opening早案仍被501及BZ现稿覆盖，不恢复它。')
    op(BL+'producer.md','神震1459／1466／1474','Devil Dao—Life and Death Move in Reverse!','Demon Dao—Life and Death Move in Reverse!','R4','1459/1466古之三族传承中的魔道；不是所有魔修之道。')
    op(BL+'producer.md','古妖吞天1663 ','Ancient Devil Devours Earth!','Ancient Demon Devours Earth!','R4','古妖旧Ancient Demon早案已由BZ Ancient Yao覆盖，不能恢复旧妖根。')
    op(BL+'producer.md','2560原构形','First Opening—Begin the Devil Dao!','First Opening—Begin the Demon Dao!','R4','保始为动词，不创始魔实体。')
    op(BL+'producer.md','2742/2743/2744 ','Ancient Devil Devours Earth','Ancient Demon Devours Earth','R4','只中间古魔术；古妖旧案仍服从BZ，2764 Devil Sovereign不改。')
    op(BL+'producer.md','最终词根表采用n2-sources.md','妖为yao，魔为devil，古妖/古魔为Ancient Yao/Ancient Devil。','妖为yao，古妖/古魔为Ancient Yao/Ancient Demon；只有本次点名的古魔派生省魔用demon，其它魔字沿各自选择。','R4','继承总规则的冲突解除，元神本源未动。')
    op(BL+'n2-sources.md','力量171：只读','yao/Ancient Yao与devil/Ancient Devil','yao/Ancient Yao；原取devil/Ancient Devil的来源记录保史，古魔有效链由本局部改Ancient Demon/demon','R4','仅说明有效覆盖，不篡旧来源访问层级。')
    roots_in_line(BP+'literary.md','| NOM-002662 ',[('Profound Yin','Mystic Yin'),('Mystic Yin Cauldron只是器名接口候选。','Mystic Yin Cauldron接器物755实际主名；本项只组合器属之灵，不另定器名。')],'I1','与器物已裁755同器名；短称及女影披露保留。')
    roots_in_line(BP+'literary.md','| NOM-001437 ',[('Grand Celestial Venerable','Great Heavenly Venerable'),('Great Heavenly Venerable为本份称号接口候选，独立外包后继统一。','Great Heavenly Venerable接0080已裁根及BX→CB锁定称号后继；之阳全称sun of a Great Heavenly Venerable，题名a Great Heavenly Venerable\'s sun服从BX锁定片段，非整题翻译。')],'I2','同称号两种正常属格构式；不把惊呼／轮廓写成已晋阶。')
    roots_in_line(BP+'literary.md','| NOM-001765 ',[('Tu Si','Tusi')],'I3','接人物完整A实际Tusi；consciousness fragments不变。')
    roots_in_line(BP+'handoff.md','3. 英语族名／称号／境阶根仍是明确接口：',[('Ancient Devil','Ancient Demon'),('Grand Celestial Venerable','Great Heavenly Venerable')],'I2/R4','交接接口同文学新根；其它词根仍保独立范围。')
    op(BP+'literary.md','继承M2逐项本书解释','苍龙待安装修订不在本份偷换版本。','苍龙三处1253P16、1265P37、1406P24尚未裁；2146阵的已裁未安装修订不覆盖它们。本份不偷换源版本。','B1','只纠正状态，不产新中文或三处英语。')
    op(BP+'literary.md','| NOM-002145 ','与2146共享龙名接口，待装局部源字修订不私改。','与2146共享龙名接口；2146阵已裁未安装不覆盖1253P16、1265P37、1406P24三处尚未裁疑字，三处不产英语新句、不私改源。','B1','条目本行也明确区分三个未裁处与2146旧A。')
    op(BP+'usage.md','SU966水灵女子','当前读本未安装修订；本份不由字面造会说话的雪域苍龙或龙身朱雀，保留“苍龙”表面待主任务绑定已裁修订后局部复核。','这三处尚未裁，不能称已有待安装修订；2146阵旧A不覆盖它们。本份保原字定位，交独立中文P/C/A，不给三处新译句或私校源。','B1','保未决而非修订已获批准。')
    op(BP+'handoff.md','1. 苍龙当前字面','当前入口已经声明局部修订未安装。','这三处尚未裁，2146阵已裁未安装另属。','B1','准确限定状态。')
    op(BP+'handoff.md','1. 苍龙当前字面','待主任务将已裁修订绑定后局部再核','交独立中文P/C/A裁实际字节，之后只核实际新依赖','B1','不预签中文。')
    op(BP+'handoff-locks.json','"retained_limits":','See handoff.md for pending 苍龙 source installation, two seventh-spirit owners, root interfaces and actual inherited N2 contact limits.','Read with CL local override: 苍龙 at SU1253P16, SU1265P37 and SU1406P24 is not adjudicated; the old 2146 formation decision does not cover these. Other inherited limits and the locked original handoff remain intact.','B1','该JSON字段只列消费更正，绝不重写原交接锁。')
    # Byte-identical archived copies are explicit alternate consumption carriers, not new edits.
    mirrors={AC1+'choices.md':ATT+'M3-materials-20261007-complete/producer-choices.md',AC1+'usage-map.md':ATT+'M3-materials-20261007-complete/producer-usage.md',AC2+'naming-decisions.md':ATT+'M3-species-20261007-complete/decisions-inherited.md',AC2+'species-production.md':ATT+'M3-species-20261007-complete/producer-inherited.md',AY4+'species-production.md':ATT+'M3-species-20261007-complete/producer.md',AY4+'naming-decisions-final.md':ATT+'M3-species-20261007-complete/decisions-final.md'}
    for x in ops:
        if x['path'] in mirrors:
            p=register(mirrors[x['path']],'byte-identical archived mirror of directly read producer carrier')
            assert sha(p)==x['file_sha256'],str(p)
            x['identical_archive_carriers']=[{'path':mirrors[x['path']],'sha256':sha(p)}]
    write('precise-delta.json',{'producer_task_id':TASK,'status':'proposal_not_accepted','scope':'R1-R4, I1-I3, B1 only','application_policy':'All operations refer to locked input bytes. Apply only to a successor representation after distinct C and A. Never alter source, frozen P/C/A or their locks. If another local delta touches the same row, compose only nonoverlapping spans after checking both chains; do not restore an old whole row. Historical rejected alternatives remain historical.', 'operations':ops})
    preview=[]
    for key in dict.fromkeys((x['path'],x['selector']['line_number']) for x in ops):
        subset=[x for x in ops if (x['path'],x['selector']['line_number'])==key]
        old=subset[0]['selector']['line_text']; new=old
        for x in subset:
            assert new.count(x['old'])==1,(key,x['operation_id'])
            new=new.replace(x['old'],x['new'],1)
        preview.append({'path':key[0],'line':key[1],'operations':[x['operation_id'] for x in subset],'old_line':old,'new_line_preview':new,'preview_not_whole_row_install_instruction':True})
    write('combined-preview.json',preview)
    print('operations',len(ops),'affected lines',len(preview))

if __name__=='__main__': produce()
