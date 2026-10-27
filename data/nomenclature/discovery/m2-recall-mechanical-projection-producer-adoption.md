# M2 recall mechanical projection producer adoption

## 审阅责任与锁定对象

- producer task：`/root/m2_178_200_close_read`
- projection manifest：`data/nomenclature/discovery/m2-recall-mechanical-projection/manifest.json`
- manifest SHA-256：`629B451169FC68B17C4A21A9954CD3573DC77CDF2F9EBB2BB6CAD113C6E41B3D`
- 审阅队列：`build/staging/m2-recall-projection-producer-review-queue-20260831.jsonl`，1082 行，SHA-256 `73FC4BC3E29AF2AC2485F585A40769FC26DA6ACB25B422AABF9D12B78ACC2A97`。
- 采纳请求：`build/staging/m2-recall-projection-producer-adoption-request-20260831.json`，SHA-256 `C5BC87A26EB861E88E4EAD30AF4935F46CD487278DF62D230A9BED1BD95B66F6`。
- 文学权威总装说明：`data/nomenclature/discovery/m2-final-authority-refresh-20260831.producer.md`，SHA-256 `360303160FF7B59BADF2DC195D9FF165BC2E4B89BAA43185D271732D7C3BBE71`。
- 待采纳记录：1082 条，分属九族。

本次审阅只确认机械迁出的记录忠实承接已经由本 task 锁定的中文文学判断与结构关系，不把机械迁移本身视为新的文学判断来源。核读使用中文 critical、最终 N0/N1 文学账、N0 routing、中文上游账、正式候选表及相应逐字锚；未使用既有英译。本文和 accompanying JSON 的状态仅为 `producer-reviewed`，不代替后续 counter-review 或 adjudication。

## 五项重迁纠正

旧迁移曾把五个整体称名无据拆作汉姓—名结构；当前有效 projection 已纠正如下：

- `NOM-001598` 武东禅：`SU-000910-P0050` 只见“请武东禅前辈”，后接出场描写，未给姓氏回指，故保留整体称名、姓—名边界未定。
- `NOM-001812` 柳三：`SU-000058-P0017` 确认天水城威武镖局大镖头及开山掌身份，但“三”仍可能带排行或俗称色彩，不能仅据字形断为柳姓。
- `NOM-001850` 徐离：`SU-000195-P0022` 确认麦国荣之师、浩然宗炼丹大师这一人物所指；“徐离”既可能整体姓氏，也可能徐姓单名，正文未裁开。
- `NOM-001901` 展白：`SU-000314-P0047` 以三十年后再次走出蛮荒维持同一人物链，却没有“展某”等姓氏证据。
- `NOM-001902` 铁岩：`SU-000317-P0045` 以“另一个大长老铁岩”确认人物与职分；“铁”可作姓并不足以证明此处切分。

五项 `new_item` 有效记录均逐字段采用最终 N1 后继形态、小说义和排异边界；旧拆分的 `name_analysis` 已退出待采纳集合，并由既有 name correction 保存纠正。待采纳 `name_analysis` 只余 `NOM-001984` 莫厉海一项。

## 本轮上游权威重锁

上游文学决定已从会把后继产物哈希反向写入自身来源链的旧结构中分离，稳定记录于 `data/nomenclature/discovery/m2-pending-upstream-producer-literary-ledger.jsonl`。该账共 454 条，SHA-256 为 `23CF74679A45E69397C32DEC90EB0112D472E0195843FECBC05398F68D6B9D1C`；逐条保留本 producer 已确认的中文上游决定，并同载五项深度覆写。重锁后的 1791 行上游契约 SHA-256 为 `CF116C2BE9B2F6B09152EA73765C5A01A9FF8EE846C3BDC50B260C48715EF143`。

36 个 `new_item` shard 的 1791 条记录已统一锁向当前权威来源。逐 shard 复算后，全部文件哈希、行数与 manifest 相合；本次 manifest 还纳入两项末端新增、三批自然范围和相关文学修订，故待采纳子集由 1079 条增至 1082 条。机械记录没有取代文学权威：每项变化都回指总装说明所锁定的 N0、N1、修正、称形、上游或新增项账。

本轮在 M1 修复后重新核读 N0 双账：十三个旧范围续接当前中文正文哈希，其中 SU-001126、SU-001129 分别改正紫目蟒同形复称边界，SU-001226 改正寻栾宗、冯海、赵龙三项身份编号；其余十处只更新正文锁。新 manifest 因此把 139 条 `batch_scope` 与 139 条 `n0_change` 的 authority metadata 改锁当前 1626 行 N0 文学账 SHA `ACBAE9E17235ECDFDDFBE89FAE2F568567F31F76DF9FD53047C72B6E21B4FC5F` 及 routing 账 SHA `4E537C7C52E6E67C5960248400B6B37801F68FC7EF775D3CF0387F1170A3A05C`。逐条比较确认这两族的 canonical payload 没有变化；其余七族的 metadata 与载荷均未漂移。1082 条队列仍全部标为 `metadata-only-or-unchanged`，九族 payload hash 与上一轮采纳完全相同。

## 本次终态专项复审

七项返工逐条核对了投影载荷与中文文学权威。`NOM-000752` 保持姓西名子凤，并由西家、西子墨与嫡系关系锁定姓界；`NOM-000929` 保持可由多个个体持有的蚊兽王称号；`NOM-001111` 以王林遁入凡尘、隐息并炼雷为章题主线；`NOM-001456` 保留动作、谋局与情感回首的三层递进；`NOM-001500` 把云霞星的地点义与望月星球状身体的物理同指分层；`NOM-001502` 连续记录抽骨、归还一半、天逆吸收金属性及余骨毁损；`NOM-003004` 是人工祭炼的复数仿天逆失败品类别，推算至崩溃只属于其中一颗。七项均未被机械投影压回旧义。

莫厉海链中，`NOM-001984` 已迁至 `SU-000530-P0012`，并与莫力海及云／墨讹写分开；`NOM-002214` 十崩拳意与 `NOM-002217` 妖海百浪均归莫厉海的术法链，后者的自然落位为 `SU-000549-P0010`。`NOM-002757` 以 `SU-000485-P0054` 的“黄泉指”为主表层，只把 `SU-000548-P0103`“一指黄泉”和 P0105“黄泉一指”作为同术受限称形；候选追溯键不会生成第三个正式表层。`NOM-003004` 的类别边界与上段返工结论一致。

末端两项保持根裁后的分层：`NOM-003336` 是绿魔蝎族可被呼告、跨代延续但未证血缘世袭的礼官职衔，与 `NOM-000511` 的祭礼行为以 `distinct-related-owner` 相连；`NOM-003337` 是七彩仙尊的原初人名，`NOM-001253` 以 `title-held-by` 指向它，赵国大儒 `NOM-001237` 则以 `third-soul-reincarnation-persona-of` 保留第三魂轮回阶段的人格与年代边界。苏道的人物重要性不改变词项研究深度：这是作品内部虚构人名，故由 B 调整为 C，并继续采用书内构名判断；不为满足高深度路线而虚构外源。三条关系的方向、锚点和理由均与末端关系根裁一致。

三批新增拓扑逐项复核为完整十二范围：`M2-N0-V06-07` 为 SU-000530—SU-000541，`M2-N0-V11-14` 为 SU-001760—SU-001771，`M2-N0-V12-09` 为 SU-001881—SU-001892。`batch_scope` 保存完整范围；待采纳的 `n0_change` 只表达实际新增落位，分别为 SU-000530 的 `NOM-001984`、SU-001770 的 `NOM-003337`、SU-001882 的 `NOM-003336`，没有把空范围伪造成遗漏。

## 九族逐族审阅

### 1. new_item：454 条

范围为 `NOM-001528` 至 `NOM-001984` 中仍需本 producer 承接的活动记录。逐条比较后，`zh_form`、`kind`、`context_anchor`、`morphology`、`novel_sense`、`boundary` 与最终 N1 文学账一致；深度、文化密度、复现范围和误译风险与候选正式表一致；`upstream_decision` 与中文上游契约一致；N0 batch、首 source unit 和最终 N0 落位一致。454 个首锚都逐字包含相应表层，没有以批次发出处代替真实首锚。

其中文化既有词形与本书再语义化保持分层：例如“火遁”由中文“五遁”材料证明传统词形，而本书左目火焰裹身位移的机制仍由 critical 承担；“人走茶凉”只借机构中文来源确认通行熟语义；“目鱼”的区域海产同形不被写成小说凶兽的来源证明。

### 2. form：180 条

关系分布为 alias-surface 65、other 54、abbreviation 39、title-surface 16、orthographic-variant 6。全部表层在所列中文锚逐字出现，owner、首 unit、关系类型与当前正式 forms 投影一致，且 boundary 已进入受限说明。`other` 只表示正文证成的有限关系，不授予自由互换：如“光影遁”仍保留与“光影盾”的竞争字形边界，“血海妖魔”只限妖神涂司类别场景，“十龙鼎天”只限鼎天术十龙显化的强化长式。

本轮重建另核正了 authority-adopted 的火雀称形：`NOM-001005|火雀|SU-001363#heading` 已从旧“火雀族”内部子串锚迁至章题“初遇火雀”这一最早独立短表层，仍以 abbreviation 受限指向火雀族及其族称链；它不另立物种，也不允许脱离族群语境自由替换。该行由更新后的 accepted-forms 文学账直接锁定，不属于仍待本次采纳的 180 条 form 子集，故 pending census 与 payload hash 均不变。

### 3. relation：202 条

202 条均有存在的中文锚、活动或历史可追溯的两端 item、非空关系和具体理由，无自环。91 种关系标签分别表达体系成员、称号持有、同形异主、显化、阶段、材料与术法等不同文学关系，未把近形词机械并项。重点复核包括：`NOM-001084` 并入较早承担四境体系的 `NOM-001051`；个体古神涂司与可复数化的妖神涂司保持不同 owner；朱雀子持号链只记录正文明确的持有者与任期线索；天地人三府成员、术法子式和品级成员均保留成员与总体系的层级差。

### 4. name_analysis：1 条

`NOM-001984` 莫厉海采用汉姓—名结构：`SU-000552-P0059` 的“莫某”直接回指该人物，足以确认姓莫、名厉海。关系范围仅限古妖城左翼妖将莫厉海，不把早出的莫力海倒并进来，也不把后期身份倒灌首见。

### 5. form_rejection：31 条

31 个拒收表层全部在所列中文锚逐字出现，理由均说明为何不能成为稳定称形或独立 owner。代表性边界为：“神震一拳”“道古神震一拳”是当场动作长描述；“罗天老祖鲁夫子”“六欲魔君徐离青”是称号与持有者同位结构；追魂所凝“血剑”随即化雾，不能并入后得法宝血剑；“地裂山崩／山崩地裂”是两式并施，不冒充单一术名。

### 6. source_addition：3 条

三条均与 `data/research/sources.tsv` 的中文来源记录逐字段一致：国家教育研究院／教育云“五遁”词条、中央纪委国家监委网站“人走茶凉”文章、马祖日报“目（墨）鱼”区域写法。三者只支持各自允许的既有词形或义域，不主张最早出处、作者影响或小说机制来源。

### 7. n0_change：139 条

139 个自然 batch 的聚合变化与最终 N0 literary/routing 两账的 batch 与 scope 拓扑一致。新增落位均出现在最终相应 scope，移除项不再占据终态 scope，拒收表层均命中其中文锚；relabel 只重开并注明既有项的重新归类或首锚关系，不被误当作新增实体。每个投影新增实体在 additions 中恰出现一次。

### 8. extension_batch_scope：21 条

early、middle、late 三个历史扩展分别贡献 4、5、12 个 batch scope 记录。21 条 scope 序列与最终 N0 两账按 batch 汇出的自然顺序完全一致，无重叠、漏 scope 或借用相邻批次。

### 9. extension_n0_change：51 条

51 条历史扩展变化共包含 additions 137、relabels 48、rejections 16，未另含 removals。逐 scope 检查后，它们全部是上述 136 个聚合 N0 变化的精确子集；新增落位、拒收锚和 relabel 引用均能回到相同自然 batch，不因保留历史模块来源而重复投影 owner。

## 机械与文学闭合结果

- manifest、所有 shard、authority ledger 的字节哈希、JSON schema、稳定键、家族计数与家族 payload hash 均通过严格 loader。
- N0 双账的十三处 M1 源锁延续已反映在 authority metadata；`batch_scope` 与 `n0_change` 各 139 条只重锁来源，不改变批次范围或落位载荷。
- 九族计数精确为：new_item 454、form 180、relation 202、name_analysis 1、form_rejection 31、source_addition 3、n0_change 139、extension_batch_scope 21、extension_n0_change 51；合计 1082。
- 新增项逐字首锚缺失 0；称形逐字锚缺失 0；拒收逐字锚缺失 0；关系空锚、空理由、未知端点与自环均为 0。
- 五项旧姓名拆分冲突在 active/effective pending 中为 0；它们不再要求采纳旧 name analysis。
- 火雀 form 已从旧内部子串锚迁至独立章题锚，并保持为受限 abbreviation；这条已经由权威账直接锁定，本身不增加待采纳记录。当前 1082 条待采纳记录逐项复审未发现新的文学差异，故采纳 manifest 锁定的精确子集。
- 本轮队列的每条机械记录均能回到 manifest 所列权威账；七项返工、两项末端新增、三条末端关系与三批范围均未发现文学漂移。

结论：上述 1082 条可由 `/root/m2_178_200_close_read` 以 `producer-reviewed` 状态承接。该结论只锁定生产者责任与机械投影的文学一致性，不宣称反审或裁决已完成。
