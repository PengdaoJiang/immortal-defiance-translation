# R1：玄空兵界单条 N1 第三裁定

2026-09-19。adjudicator：`/root/r1_n0_530_541_counter`；旧 producer：`/root/m2_178_200_close_read`；counter-reviewer：`/root`。三者互异。`context_policy=full-context`：保有其他范围反审、裁定及刚完成805/806新生产的背景，不是隔离或盲审。本次目标是旧807完整记录，不是我生产的805/806，也不是我先前的counter产物。

**disposition：accepted，限 NOM-000807 玄空兵界下列精确旧完整文学记录的本书内部结论。** 采纳 root 的单条 ready 推荐，不修改其文字，不借裁定生成新版。正式实施0条；不等于正式M2包已验收、receipt已登记或gate已通过。

## 一、受审链与锁

完整读 root `data/nomenclature/discovery/r1-20260919-xuankong-suzaku-five.counter-review.md`，SHA256 `4D7EDD54D96EF9314D4924D9682249B78AA9A03C11519B7D34202A0142BC778D`。其中808、809、810、812的返工意见只是读到的背景，不在本裁定处置范围。

直接读 `data/nomenclature/discovery/m2-n1-final-producer-literary-ledger.jsonl` 的807完整行及 `data/nomenclature/batches/M2-N1-0041.m2-repair-20260828.producer.json` 的807完整item_record（包括search_scope和upstream）。唯一接受载荷锁：

- 旧完整文学记录 canonical SHA256：`84A364D33643E4E9E221AAA44B46CFFF37E680564A5AAE7E84FFB34FC5B7E481`。
- 包中807完整item_record canonical SHA256：`C1F29243E67C837BDEE722E159071B324B36B220B7F1A0B65D4C2E60FC97DEDC`。
- 旧包807的item_subject_sha256：`AE520AAACFDB751E67A85230F7DEB0CC960EC60D33F33B046C50894840FE2E36`，仅标识既有投影，不新增正式subject或解除旧包全局锁。

本轮核对的文件锁如下；canonical沿仓库UTF-8、JSON排序键及紧凑分隔符、大写SHA256。以表中顺序构造`[{path,sha256},…]`的canonical input manifest为 `D4DB07A640B95DE77F20FB65B47F70009332DBC6289A6B66B982650041E9AD42`。

| path | SHA256 |
| --- | --- |
| AGENTS.md | `1C8D9751F271246599209BAAAA296D7B91587C703DC548882500949A85947DA4` |
| docs/editorial/codex-governance.md | `6C95D5EFD5368E1D7A50548F227FA3E40F84B26B9975CACFACD7565CB44D9242` |
| docs/workflow/route-revision-20260919.md | `3F74A9FA42EA9517182B0B7467465B0404CBCF0E9C08AA5A73F1F07C732139F5` |
| data/nomenclature/discovery/r1-20260919-xuankong-suzaku-five.counter-review.md | `4D7EDD54D96EF9314D4924D9682249B78AA9A03C11519B7D34202A0142BC778D` |
| data/nomenclature/discovery/m2-n1-final-producer-literary-ledger.jsonl | `E64BF1F2423844B1D038F3DC4167D4D2675EEDB7DC5A0E44C4478BA118DF1E98` |
| data/nomenclature/batches/M2-N1-0041.m2-repair-20260828.producer.json | `57BE36CBFAC4598062BEDC432FD2CC6D1A2B804BFC013BFFF9911C72797B8BB9` |
| build/zh-critical.txt | `AF04770D092587E455FE8B4D0A1D286EBC73A8B9312AC3E03337B3EB11FA9A46` |
| build/manifests/paragraphs.jsonl | `11C2D4AC49306A2A6BD43838D88DB741D9DFB4E6C5B6F540377870FC3090E75C` |
| build/manifests/source-units.jsonl | `49FD153FA8C0647812DC5FE9B2306990DAD344F9F32B5DA8DAD8A2C6831455AE` |
| 仙逆.txt | `0C71420FC041FAF60FF23CC4A1C10AB98A862BE243BC27D5F9CAB802F92012D3` |
| data/editorial/patches.json | `D12ACAF61DE97180FD5F20DA21E71BAD45176F95C025B7D6D05B23EE68312FBE` |
| data/nomenclature/items.tsv | `72ACEAC00A61C131B08EDC2E6A11D80F6FB79BF9706DC5CEB0732B663CC3DB7F` |
| data/nomenclature/chinese-origins.tsv | `1C91EB38DD0B87D1913ADAC2D7B5EE3579BF0D680CCC1EF7390D361C188676A2` |
| data/nomenclature/forms.tsv | `F3B0E4C186266D3DD126D66B13389C687141492FA9C7358EFB5DEACB00BB75EC` |

不复制整表或长篇原文；精确旧完整行在上述锁定ledger中可直接重取，其原作者和producer-reviewed历史值未改。

## 二、本轮亲读及三个实质挑战

来源`SRC-LOCAL-CRITICAL`，访问2026-09-19。本輪重新显示并读了SU-000892-P0010–P0024（15段）、SU-000901-P0030–P0050（21段），共36个唯一正文段，未将前轮读过的其他段落算入本轮。全书“玄空兵界”仅两个字面命中892P17/P21，均在此窗；不据此声称无别称的相关术法已全读。源序`[{paragraph_id,critical_sha256}]`投影canonical为`11FB4296836D09A14859AE5DFF8777133ACE1CA80416E2A2FB8519268139C47C`。

1. **基础术是不是被误当白凡专属界地？** 892P16先说需要自身的仙术玄空；P17先定义白凡自创神通，再明确该术表现在白凡身上仿若一界、由他命名玄空兵界。这支持记录的“玄空＋兵界”、基础术与特定显化之分。“上位”在这里是术名/显化的概念关系，不是另设修为等级。kind=ability可采信：此界是术法显化，不因有空间性就变成一个独立地理星域。

2. **“兵”会不会是兵器，或把炼魂步骤夸成完整撒豆成兵？** P13–17连续谈魂魄、禁锢、容纳残魂、烘炉般炼化与撒豆成兵的根本之力。旧记录的容魂炼兵、兵源生成机制在这个语境中指兵众力量的形成，不是铸造兵器、收藏武器，也没有承诺仅有该界就已完成整套撒豆成兵。counterexamples明确排除将它与撒豆成兵本身混同，足以承受这个挑战。

3. **清水与王林的变体会不会推翻“白凡具名界式”边界？** 892P18明确清水未学此界而另创杀戮界；P21明确王林另择生死轮回黄泉道。901P37–46具体演成王林以黄泉与封仙印融合的自身之界，P47并列白凡玄空界、清水画地为牢杀戮界、王林十八层地狱轮回界，P48–50给后者构成和分层容魂。这是共同服务于兵源问题的不同路径，不是三个词当然共指一界。旧反例“不把仙术玄空的所有表现混同”因此合理；它不否定玄空兵界是玄空的一种表现，而是否定把上位术每个实例都直接登记成本条。

关键定位段的critical SHA256：892P17 `7CA479D2F11BD13C3926AF02A656B50385B558CE61E04866C407002A21015866`；892P18 `E2C29969EB51FC4F5926490636164B1B097635D054B23DC79BF4EC1EF8C97DB0`；892P21 `7DB0585F7EA206FE567C081DAC36B9E76D2900518F251CE0A1060CF401AD7771`；901P47 `16FC8A5144D740179ACB686FBA36E6A7D4A86D45663C2BC70DA7C2B57E0127A7`。

## 三、逐字段采纳与不扩张处

身份、批次、名称、kind、892P17锚和摘句可采纳；morphology及rationale有定义顺序和魂兵语境；novel_sense保留白凡特定界式、残魂炼化和兵源用途；counterexamples有效区分普通空间、兵器仓库、全部玄空表现和撒豆成兵本身；uncertainty_confidence的高置信只覆盖其列出的创造者、上下位关系、容纳对象、炼化用途，不外推全部施术步骤或空间尺度。

“创造者”是**小说叙述中的白凡**，不是现实作者创造此词的历史判断。旧包C深度的`local-authorial-recombination`及“未登记完整表层中文上游、不作源流穷尽判断”只能维持本书内部研究角色。本裁定没有认证无外源、作者首创或外源搜索已穷尽，也没有因文化密度/风险字段就伪造一项外部研究。

亲查807的items行、active本书义claim ZHOR-003599及FORM-000035：内容与此边界相容。各选定行数组canonical分别为`AF2A136218B7BA76812D2EB065A79582CA6AC133AB0F7B62BB2FBEC5DC3BCEAD`、`01E0C8A60073E340CE7B6685B351A50C7108AFC15437030B3D3C47E862361E6F`、`E3F3E4ADC17C1C7C54838455472CB6204E5BFFF807E6D6D6E638E3C42B6F0C61`。901P47足以在本次阅读中解释白凡“玄空界”的受限缩称；这只是相容性检查，不分配或接受新的形式关系，不批准邻项NOM-001527整条研究，也不改owner或并项。

结果为1/1精确旧N1文学记录的有界内部义采纳，无返工字段。后续正式装配仍须保存此旧载荷、root反审和本裁定三任务链、原全局锁与当前投影的一致性；任何被采纳文字或依赖变更都不能靠沿用本hash越过复核。没有改中文、正式表、旧包、receipt、registry或gate，不算M2整包、全N0或英语放行。
