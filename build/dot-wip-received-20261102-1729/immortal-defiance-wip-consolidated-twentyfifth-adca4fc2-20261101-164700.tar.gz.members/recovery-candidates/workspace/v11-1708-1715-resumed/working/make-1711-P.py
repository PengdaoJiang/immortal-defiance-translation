from pathlib import Path
import json,hashlib
b=Path(__file__).resolve().parents[1];x=json.loads((b/'source-reading.json').read_text());p=next(p for p in x['paragraphs'] if p['paragraph_id']=='SU-001711-P0049');en=(b/'working/1711-en.txt').read_text().splitlines()[48];note="The source reads 在天运子的对方. The English takes this as a position opposite Tianyunzi, rather than simply identifying the other party; it does not alter 对方 to 对面."
d=b/'local-surfaces-03/producer';d.mkdir(parents=True,exist_ok=True)
c={'source_paragraph_id':p['paragraph_id'],'source_critical_sha256':p['critical_sha256'],'zh':p['zh_critical'],'en':en,'notes':note};(d/'carriers.jsonl').write_text(json.dumps(c,ensure_ascii=False)+'\n')
def lock(s):q=s.encode();return f'{len(q)}B/{hashlib.sha256(q).hexdigest().upper()}'
t=f'''# SU1711 P49 对方：位置读取的完整联合载体薄P

P=/root/resume_1315_1322_drafts，2026-11-01 UTC。仅SU-001711显示1721《天运中计！》P49。拟正式本说明 data/editorial/m5/local-20261101/v11-1708-1715/local-surfaces-03/producer/1711-P49-P.md；完整carriers.jsonl同producer域。root原字节放后本人cmp冻才交不同C/A。没有校中文或已接受英文的声明，本56稿仅此联合对象待审，其余章不连坐。

## 当前源与必要读责

native global B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0。14:14:53标准_current_corpus_for_assembly生成，14:39:47已读1711全56源；14:45:43再次展开原源接续，14:47:39全56英文完成。P49 patch_ids为空；本章P27实际PATCH-GLOBAL-0001，一摸一样→一模一样，与P49无关。正式源历史 data/source/history/paragraphs-BFB1F7BD9B4C.jsonl /BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD；本锚以native zh_critical及下锁为准，不因题头normal宣全章未补。

完整中文：{p['zh_critical'].strip()}

完整英文：{en}

完整必注：{note}

## 所选读取及真实竞争

我选Opposite Tianyunzi为对方的空间读取。“在天运子的对方”现字不像常见“在天运子的对面”，但不能因此自动把方改面。整个在……的……结构是位置短语，后接“赫然还盘膝坐着一个昏迷过去的老者”，两个人在同陨石内呈盘坐对景，P50再说天运子盘膝坐在那里，P52他盯着凌天侯吞噬，给相对方位一定支持。因此英语把老者置于天运子对面；不是只用英语中性代词躲过本处方向取舍。

实质竞争：对方可普通指另一方/另一当事人，于是the other party facing Tianyunzi或Tianyunzi's counterpart可保人物关系，但facing仍补空间或面向，counterpart易增等同职能/对等身位。His opponent也可能以吞噬冲突支持敌对，但本刻老者昏迷，没有清醒对战或身份对立的明文，若写opponent会添加关系判断。另一方的存在不必在正对位置，there was also another person in the meteor把同域保住、却完全消除对的相向意味，仍非无成本直译。on the other side of Tianyunzi可保“另一边”却暗引未明观察坐标；beside/in front of同样各自定位。The other man was Lingtianhou能抓对象但将位置结构变人物主语，且未现的第一人与第二人之间仍有重组成本。

我的opposite不是文本已明唯一正解，也不因为P52能凝视便证明一定相对坐：侧坐也可盯视，昏迷也不证明面朝天运子。所选只作空间对位，不加face-to-face、distance、两人互相看着或两人同一姿势朝向。against Tianyunzi容易把关系落实为对抗，我不用。注承认英文本体读成position opposite，列other-party竞争；不以typographical error或intended对面向读者认证校字。Chinese remains unchanged无需再加冗句，末半直接点出未改对方→对面。

## 整句而非局部词检查

星空仍召河，先熟悉再辨地点，不将梦中图景说成当下本尊亲身到了旧陨石。陨石外浮星空、二人在陨石内的inside关系保，inside不是表面/on，不能为常识改空间。Wang Lin看到天运子后又见昏迷老者；unconscious不写dead/meditating voluntarily。盘膝保legs crossed，不加莲花座宗教姿势。老者立即由本段叙述确认为Lingtianhou，非猜测；下一P50血的身份才带if Wang Lin was not mistaken，不将那不确定性移给老者。

英语两次He saw与最后It was保持视觉分层及辨人收束；Opposite置句首让相对位置成为读者默认，是真解释负担，不能靠脚注免掉正文需独立判断。注中“rather than simply identifying”不是宣布对方不可能指人，而是交代此英语没有采用纯人物另一方读法。注会中断揭露节奏且显露源面问题，仍为透明承担这项位置补释保整注，不把正文/注拆开声称无注也已准。

## 已准名称继承而非本案新根

Tianyunzi当前PERSONS/9 NOM323完整原P/C/A及本批1708实际读责继承；这里不泄露天道身份。Lingtianhou当前PERSONS cultural-20261022 /item_records/12 NOM447，14:46:16实读完整有效record/C/A；不是之前11号Mozhi误定位。旧current-decisions.md L21（82C1E516B181FB5DE9019B432651E8E0DCE7ADAC38A5681C6E5FA19020E4E478）本人已读，完整称名侯/候不作新爵号、不是Hou姓，旧A3415B2C2D81753D6548150B3CB2C43CF9FA16E29CE108C437821808AE61DE2C1有效继承；不因小说既有英形让本整句自动accepted。Zhaohe为同一召河星域的既准省形，不把对方看成新地点或新人物名。

这些都是本职继承输入，本地争点是现字语法与空间/人物关系，不新增外部文化或训诂权威，没有为普通“另一方”另建研究门槛。未查英文小说，也不做全史无准断言。若C/A不同意，按真实退点另名后继保原锁，原其余55段有效自核随后继承。

## 完整联合精确锁

zh {lock(c['zh'])}；en {lock(en)}；notes {lock(note)}。完整载体文件同时存当前source_critical_sha256与原zh，不只存diff。请独立C/A审全文与整注共同承担的取舍，非仅签一个opposite。
'''
(d/'1711-P49-P.md').write_text(t)
for f in d.iterdir():q=f.read_bytes();print(str(f),len(q),hashlib.sha256(q).hexdigest().upper())
