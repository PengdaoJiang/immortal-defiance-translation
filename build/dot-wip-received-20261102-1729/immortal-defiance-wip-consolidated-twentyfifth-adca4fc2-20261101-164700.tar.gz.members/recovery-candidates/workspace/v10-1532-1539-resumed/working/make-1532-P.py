from pathlib import Path
import json,hashlib
b=Path(__file__).resolve().parents[1];d=json.loads((b/'source-reading.json').read_text());ps={x['paragraph_id']:x for x in d['paragraphs']};es=(b/'working/1532-en.txt').read_text().splitlines();out=b/'local-surfaces-01/producer';notes={29:'The Chinese reads 向前一会, an uneven phrase after the raising of the right hand. The translation interprets this as a forward sweep of the hand in the casting sequence; it does not establish a correction of 会 to 挥.',38:'At the start of this paragraph the Chinese reads 此抢, with 抢 rather than 枪, “spear.” The translation follows the spear just formed and its point in the same sentence; the Chinese reading is retained, not corrected.'};cs=[]
for i in notes:
 p=ps[f'SU-001532-P{i:04d}'];cs.append({'source_paragraph_id':p['paragraph_id'],'source_sha256':p['critical_sha256'],'zh_critical':p['zh_critical'],'en':es[i-1],'notes':notes[i]})
(out/'carriers.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in cs));body='''# SU1532 P29 / P38：会、抢两源面完整载体 P

实际生产者 `/root/resume_1315_1322_drafts`。拟正式域 `data/editorial/m5/local-20261031/v10-1532-1539/local-surfaces-01/producer/`。仅两完整载体各与整注联合请求不同真实 C/A；不是中文校字、全章接受或名称裁决。root 原字节放域、本人 cmp 确认后才冻结；目前为候选。

## 当前源、阅读和范围

SU001532 显示第1542章《惊吓》，52段，单元 critical `B8C813529EBCB80A9DF24396436409AA432D1B126A095F6C7BC46773DF0AA5C5`。整部生成中文 critical `B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0`。必要中文原件为 `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`，80836528 B / `BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD`；同目录 `source-units-8E0A7047DCB2.jsonl`，1370066 B / `8E0A7047DCB2B6A968360736C9C8F6B8F2CE8A27A87B0ECB0BE37D7A449E6141`。两个实际段的 patch_ids 都为空；本章 P34 却有 PATCH-GLOBAL-0001，不能从题头 normal/空 patch 推全章没有补丁。

本作者在 2026-10-31 13:14–15 UTC 完整读1531前接及1532–39全部450段生成中文；13:21再完整读本52段。13:24完成本章52段英文初稿，本P两整段及两整注已单独回读核对。全章双自核此刻尚未完成，不以两段P代替。1532场景是疯子夸示多种术、故意不教，王林既惊讶又继续诱导；这些段落不是一种已客观完全掌握的能力清单。昵称与前批独立接口不在本次签核。

## S01 — SU-001532-P0029

'''
for k,c in enumerate(cs):
 if k:body+='\n## S02 — SU-001532-P0038\n\n'
 body+=f"源 hash `{c['source_sha256']}`。完整源：\n\n> {c['zh_critical'].strip()}\n\n完整英文：\n\n> {c['en']}\n\n**不可拆整注：**\n\n> {c['notes']}\n\n"
 if not k:body+='''原文当前是“向前一会”，不是“向前一挥”。“一会”可作一段短时间；会也可表示会合、领会、会做等。英文 **swept it forward** 明确选择右手的施术动作，不冒称会的字面英语。其具体正证是本句“得意的抬起右手”后紧接天暗、火海、伞显；P33又明说右手一挥让伞散去，P36有掐诀、向天猛挥。旁邻动作支持手势读法，但不能凭常见施法套路认证当前字有误，也不能把P33消散动作的细节全部挪来。本版只给向前扫动，不加掌印、指诀或次数。

真实竞争：
1. **forward sweep + 整注**（拟取）：保明确右手、向前方位、紧接显化的运动性；成本是从不整短语选出源未明写的扫动。注揭明成本，不自动抵消它。
2. **held his right hand out before him for a moment**：把一会按时间保留，把向前接姿态；并非毫无根据。它可能更贴可见字，却补held和持续，把下文骤然开始前加了静止间隔。抬起右手本身并不排除停顿，故不能称此读已被证明不可能。
3. **raised his right hand forward**：少加一个具体手势，但吸收/丢掉一会，正文仍选择修通句法，不能称原字全部无损；节奏较僵，却可作保守竞争。
4. **met forward / a meeting ahead**：激活会合义却没有对象，给此独自炫技增加会合事件；本句没有这项支持，故不取。
5. 把中文改为挥：不在本申请权限或目标内；不以英文接受获得中文补丁许可。

英文的 canopy 尚未在本段出现；这里只一把巨大 parasol 显化，下一段才说天作伞幕、火作杆。本句不据后章造新的实物法器、术名或持伞人；scarlet 是当前赤红外观，非角色物种/品阶。
'''
 else:body+='''当前开头“此抢”中抢可指夺取、争先、冲抢等，不能说它本来就等于枪。但P37刚明确“一杆七彩长枪”，本句随后两次“枪尖”，运动、占天和刺目七彩连续同指。英文 **This spear** 把抢处也接为该具象长枪；这是真正指称解释，不因为后面有枪字便自动免独立处分。P39另说七彩之芒影响情绪，是后续机制，不能倒加进本段所见冷汗。

真实竞争：
1. **This spear + 整注**（拟取）：保当前同一长枪和尖端的照应、巨大压迫及王林感受；代价是正文不呈抢的夺取/冲抢可能，整注使原异字可知，未把字面损失消除。
2. **This onslaught shook heaven and earth…**：可从抢的冲进动作取攻势，接下文尖端；但原本此词后的占据天空是静态规模，前段只成枪未发动攻击。这样会把已发生的攻击加进动作序列。
3. **This seizure / snatching…**：保夺取义，但没有受事或被夺物，会令整段变新夺宝事件；不是此处最可靠的局部读法。
4. **It shook heaven and earth…**：回指前段也可流畅且少一个实体名，仍实质把抢吞入代词、选择长枪为指代，不能靠去名宣称无解释；本版让整注直接承认选择。
5. 保中文夹字于英语主体或擅校枪：前者把未解字丢给英文读者，后者越本职权限，本版不取。

seven-hued 在本句为光与长枪外观的普通描述，不凭“七彩＋枪”宣布当前完整术名或新族名；此载体没有呼名、没有发明现实光谱理论。sky 的比拟毁裂与实际冷汗各保其语气，seemed/as though 没有把危险认证为已裂开。
'''
body+='''
## 接收边界

两项可分别准退，不互为证据，不连坐已准旧术名或整卷。必须实际比较完整中文、完整英文、整注和各真竞争，不能只核字符是否同音或觉得“明显错字”就略过。此处没有新增外部宗教/历史借用主张，中文最低义由当前真实句法与连读形成，未借英语版或平台目录。若需改文，另名后继保原冻件；当前只交 root 放域，不提前宣 accepted。
'''
(out/'1532-P29-P38-P.md').write_text(body)
for p in out.iterdir():a=p.read_bytes();print(p,len(a),hashlib.sha256(a).hexdigest().upper())
