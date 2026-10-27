# 下一批局部最小中文物化：安全 partial

机械组合：`/root/m3_final_combination_astra`。冻结于 2026-10-25T09:42:20Z。本件未安装、不是 M2/M3 资格或 PROJECT 生产稿；没有新收据或未来签名。

## 已物化的准确范围

- `m2-items.append.tsv`：NOM-003412—003419 八行，丹田、气海、祖窍、天罡国、冰风罩、寂灭界、天魔散人、天魔洞。标准中文字段与已裁表示相接；owner 留空，research_status 仅 inventoried。
- `m2-forms.append.tsv`：FORM-000557 虹儿 → 既有 NOM-000199；FORM-000558 丹田穴 → NOM-003412；FORM-000560 气海穴 → NOM-003413。原拟 FORM-000559／000561 的两位置构式不物化，也不改派其拟号。
- `m2-name-analysis.append.tsv`：NAME-001308 → NOM-003418，courtesy-or-style 号式；姓／名未定保空。pinyin_form、recommended_strategy、review_receipt_id 留空，status 仅 proposed。
- `id-allocation.json`：本出口查重后固定上述本批私有编号，以及后续 M3 的 TERM-2003—2006、ENT-1570—1573、REND-007039—007046 对应。不是正式插入或未来 P/C/A 分号；本件不发行 claim/source/receipt ID。
- `claim-source-pointers.json`：准确中文主张、真实来源资格／访问日、原完整用途、有效 CN/EN A 和三份新表示 A 的原件引用。只引用必要原件，不复制证据树或另造 claim 采用状态。

三窍原 36 个完整段载体、三对象计数 24/17/3（有重叠）原样继承；新丹田 14 段／16 称面仅并入同 AP01：207P5/6/8/9/10/16/19/20/21/22/24、210P4/P6、211P73。故 AP01 为旧24＋新14，三窍合50互异段；原黄泉升窍决早期机制不普遍化到后段，碎裂、代婴、声源和重建未知均沿实际原链。后14无新增 FORM，不扩174/184。七局部原93段／99称面不增。残云果／假婴与其他未派件不混入。

天魔洞 other 只为一般索引桶：原 kind:null、物理／制度类别未定、所属而非洞主等限制一起保留。天魔散人号式不转姓—名。虹儿不另人物或全局别名，不改 NOM199 全名／NAME／REND。画龙点睛仍为非词条指导，只有原完整当地用途引用，不强建 N1/NOM/TERM/REND。

## 唯一已知技术接口

八 items 的 depth、cultural_density、recurrence_scope、mistranslation_risk 共32格保空。原实际 P 与 A 没有新作这些分级；不默认 D/low、不将段数换算全书复现，不作为文学欠账。root 已明确交技术角色窄处理，本件不改代码/schema。

准确消费者（均据输入锁所记当前 script 816347…）：

- `scripts/novel_pipeline.py:13213`—13231 对四格无条件枚举校验；本 partial 尚不满足此旧接口，未运行验证器。
- 13828 的中文完成分支、13917 的外源提示与13926 的专业英语提示仍消费 depth，不能仅凭“允许空”推定其他责任已充分。
- 618—620 是现有表字段声明；8370—8372／13986—13988 是既有投影字段接口。这里只定位，不计算未来 subject 或改比较合同。
- `data/nomenclature/schema.md` 保留现行受控字段和词界／准确首锚要求；kind、锚、来源、真实 P/C/A 等检查不因这四格问题被取消。

## 真正还需的承接

这是一份准确可核的行级 partial，不是自包含标准安装候选。中文 origins 的本书义／有限外证与 source 正式行、screening/真实责任、完整候选与 PROJECT subject 尚未物化；完整已裁 claim 文本、应用、限制、访问与父链均在准确指针内，没有丢失研究或将文学接受降成“待研究”。按 root 当前安全交接要求，先停止在此边界，不为技术等待扩造表树。

原作者后续只需核本件精确标准表示的无损承接：P2 的 AP01—03 行、两 FORM、AP01旧新两段域的 notes 合并；P3 的其余中文行、虹儿 FORM、号式 NAME 及空类别限定。寂灭界旧中文责任沿原链，不移署 P3；本人的天罡国 EN 表示仅沿既准单增 semantic-calque 引用，本件没有再写英语表值。此处不要求重新研究或重审完整用途，也不把机械行当原作者已签的 exact bytes。后续若只治理映射变化，应由实际标准稿一次准确签定，不制造重复文学轮次。

## 有限核对与停止边界

三 TSV 分别8/3/1行；编号在当前表无碰撞，owner/REND 预留也无碰撞；另已查本人既有 allocation/reservation/id-plan，不占重复号。11条 item/FORM 首锚均字面存在；词界文学判断仍沿真实原链。指针可达；92个必要输入当前 hash／bytes 同值。32规划格为空，八 owner 为空，NAME 英语／未来责任为空；没有修改旧行、正式文件或历史锁。详见 `finite-checks.json`。

已知 root 随后报告上一轮 M4 真实安装成功；本件不据消息生成安装前态或改已核命名表。没有全 QA、guard、assemble、capture、Git、正式写或新文学判断。冻结本 partial 后停止，等待 root 限定派接。
