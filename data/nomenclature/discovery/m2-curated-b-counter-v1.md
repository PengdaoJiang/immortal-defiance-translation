# M2 发现层 B 区独立反审 v1

> 这是 `/root/m2_curate_audit_b` 对 V07–V09 producer 四产物的独立中文反审；不是正式TSV、裁定、英文候选或翻译记忆。

## 覆盖与结论

- item：**498/498**，逐项回读producer critical首锚、相邻上下文、全书字面首见与同形反例。
- scope：**827/827**，逐题头/正文锚反查raw处置、no-new断言、M1边界及跨区库存。
- item disposition：accept **403**、rework **79**、merge **13**、reject **3**。
- 有item链接异议的scope：**84**；有漏召回/形式关系建议的scope：**49**，建议共 **61** 条。
- source-question item：**11**；均保留竞争字形，没有按题头、复现多数或语感选边。

## 关键反审发现

1. **跨词子串**：`龙甲`来自“青龙｜甲乙木”，不存在独立法宝；`古魔星`应为`古魔星点`；`闪电印`、`月牙印`均截掉稳定中心语“印记”。
2. **同一概念重复建项**：雷仙使者/雷仙殿使者、符族/符文族、封界之阵/封界大阵、巨蚊王/蚊兽王、残夜/海日生残夜/残夜之术、蓬莱/蓬莱大陆/蓬莱仙境、七彩钉/七彩神空钉均须收束。
3. **错误kind**：古族、仙族、月族、月噬族、太古之族、蓝丝族是族群共同体；十八罗浮正文称法宝；规则之星是眉心意境显化；旋转规则是长尊会制度；破空五指是破空/五衰境程，不是招式。
4. **姓名结构**：申公虎须按复姓申公；木冰眉为木/冰眉；楚月萱不能截成月萱；罗尘、极贤天、依月、阵星寒不因首字像姓就强切；孙狗子须记录小名/贱名语体。
5. **全书首见与跨区洞**：尘归尘、土归土与天地的尽头均早于B区题头；万幻天魔道、斩罗诀、尸阴宗、雷吉等A区已见却三路未建全书项。
6. **source-question**：原有姚长空/姚长东、碎仙印/封仙印、魔丛道/魔从道全部保留；新增寻栾宗/寻峦宗、葬天木灵/万古木灵、太荒上人/大荒上人、妙音道尊/妙音仙尊，禁止静默选边。
7. **raw漏召回**：producer把多条明确“名为/道号/赐名”证据按suffix噪声拒绝；本反审回收寂灭指、化魔指、源器、血祖、搜神术、定神术、灵种、蓝月、林殇子等，并补八阶宗派列表、贪狼法宝列表。

## M1边界接口

- 本地重号717的两个物理scope保持分立；不因名物首见合并。
- SU-001082→SU-001083跨章引语保持原边界，名词反审不补引号、不并章。
- SU-000749、SU-000750、SU-001103等无题scope不从名物生态猜题。
- 1373/1373#2与1389/1389#2/1390继续继承M1 unresolved-source-condition；反审只记录词项锚，不重编号、不移文。
- `吞丹茫道`、`谁吞谁章`、`准确就绪`仍未仅凭不透明题头成项；本反审新增项均有正文命名、跨区首见或可核文学生态。

## 推荐kind（reject除外）

- `ability`: 23
- `alias`: 8
- `allusion`: 15
- `artifact`: 40
- `cultural-concept`: 5
- `epithet`: 20
- `formation`: 10
- `institution`: 9
- `material`: 11
- `nickname`: 2
- `ordinary-noun`: 1
- `organization`: 62
- `other`: 8
- `person-name`: 61
- `place`: 65
- `poetic-compound`: 36
- `realm`: 15
- `scripture-or-text`: 2
- `species`: 16
- `technique`: 56
- `time-expression`: 1
- `title`: 29

## 哈希自检

- `m2-curated-b-items-v1.jsonl`: `03D7EF483D7C397B002DED5668B2445FCAE7C580E04D3961DB714B599D25E10B`
- `m2-curated-b-raw-dispositions-v1.jsonl`: `025B71F8209ABA3DDCE90A55FA397D63F599FED864EB694AC758E66E5D75FAD0`
- `m2-curated-b-scope-review-v1.jsonl`: `34586D5BA53A7EFD5386504CA6F40A860725AA46268266430073C6BDE89791BA`
- `m2-curated-b-counter-v1.jsonl`: `5ADF6CF099E66B147249BD369B4FDFEA5166DA726B725FABA5B133F098EFE8B3`
- JSONL编码：UTF-8（无BOM），换行：LF；记录数：**1325 = 498 item + 827 scope**。

## 使用边界

本反审只提供发现层反证与合并建议。`accept`仅表示N0中文词项边界可进入下一层，不表示N1来源已经完成；所有seed counter的逐源要求仍须落实。正式数据必须由另一Codex任务裁定，并继续禁止任何既有英文版、英文候选或拼音字段进入M2。
