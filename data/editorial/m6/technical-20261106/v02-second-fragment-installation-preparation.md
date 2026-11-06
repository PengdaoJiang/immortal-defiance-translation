# V02 SU64–70：已裁第二片窄安装准备

技术辅助：`/root/m6_entry_support_sol`。2026-11-06，Asia/Shanghai。本片已单独先交根，不等待后续V03或整批。仅新增本文，不改旧冻报告、文学原件、正式译文/表/收据/ID、Git或远端；未调用writer、派生或重新测旧同态/全树。

## 1. 结论与真实责任

最终候选为明确 `edb8cca217b424e02b647f79716cbddfaba9e7fc` 七基底＋原P的22个exact en after，320全段/7题/全部notes获实际A接受。7unit当前before仍同原锁；仅6unit有变化，SU65原字节不写。一次现有scoped `validate_translation_units(validation_only=True)`：7候选/320源段/7条当前draft状态，valid true，0 errors、0 warnings。`_prepare_install_evidence_handoff(6 payloads, None)`只读预检通过、返回None。

三真实独立角色：

- P `01a1ae69-228a-7c20-9a21-afa719c28c1e`
- C `01a1ae91-4f41-72f3-9473-25cd5c08956a`
- A `01a1aea1-8af5-7612-acce-0159e5b33bf9`

P output-locks仍为 `791FBBC044450D360887CC5278A2157234CEE72698350E06BC45BE90143D7DAF`；C仍为 `9D5D44C7BD5633A7EF46A06663887D2B5AB2232BE3F898ACAA2B7AD9877A9A29`。同版本P技术接收复用 `next-v02-v04-v05-and-first-c-reception.md`；没有重审正文/原P链。该P的 `files` 55条是实际输入，`inputs` 7条是unit范围/题/源选择说明，不当generic文件别名，也不改锁。

## 2. 新 A 的必要增量

准确原件：`data/editorial/m6/v02/adjudication-064-070-20261106/job-01/output-locks.json`，8831B，SHA `37FF01E33EC5C312621A3883651F30AAD4D48354F35D431738FB9660D0F4DD4A`。实际唯一thread.started/turn.completed与completed request相同UUID；requested/args均Astra/xhigh。其77B首身份行含LF，SHA `E5B463C4017C1705956F4C914D5F1BAB6CD127A45806E442969C427C8B45AD24`已核。只证明宿主请求/记录一致，不伪称服务端路由或旧任务仍运行。

根已完整读A。本文只核A冻结确认、精确accepted组合/无mandatory/hold及版本关系，不代第四次文学裁定。A60条直接输入与已有P/C清单/输出版本比较，59条同hash/bytes复用；唯一新增直接边是C output-locks，5832B、SHA `9D5D44C7BD5633A7EF46A06663887D2B5AB2232BE3F898ACAA2B7AD9877A9A29`，已核。不把前片合法安装视为整书漂移，不重放全部60项或原55项旧树。

新A三输出由现有 `verify_handoff_files` 核合：

| 路径（前缀 data/editorial/m6/） | bytes | SHA256 |
|---|---:|---|
| v02/adjudication-064-070-20261106/job-01/adjudication.md | 20378 | D8C97E848E836F79F7B02D4746B4DEE74771B2B83BFFC2C2F1E44F86CE6B739C |
| v02/adjudication-064-070-20261106/job-01/reading-scope.md | 4957 | 6CC85225F9F985A4822D01A4B67BBAB4A36E41E5BC78D7607BE4CD5D4F2A386E |
| v02/adjudication-064-070-20261106/job-01/input-locks.json | 30429 | 48C491B7C6E342E3F207B3239EBDB2141047E19518A31E27F480A11E42A42FD0 |

A的7处P说明误概述排除是接受条件而非新正文待修，准确处置保在A的 `disposition/description_anchors` 及可读论证：65P31、67P43–47、68P14、70P35、67P8–10、67P30/51–52、68P2/13/18–19/34。下游不把旧P的被排除概述当事实；不改冻结P、正确正文或notes，不制造第23改或作者返工清单。

## 3. 最终对象/强制说明保护

从准确before重放22项原 `target_path/target_json_pointer/target_segment_id/source_paragraph_ids/before→after`，无重复或越界。源范围只取已留source-units/paragraphs领域原件中这7unit/320段，不重新生成全书源。内存范围视图只选择7个候选、320个既有源段和status header＋7条当前draft行，调用原validator一次；没有新脚本/代码或整章镜像。

全部unit/segment notes、题名、源锚/hash、状态和非en字段值逐对象保留。特别核：SU68T0010、SU69T0018的完整mandatory notes非空且整segment与基底相等。以下7个已准complete carrier也逐完整对象相等：67T0043、68T0010、68T0011、69T0018、65T0015、65T0016、70T0032。没有把保留这些载荷变成新增文学审查或重签。

## 4. 6个实际写入对象

固定UTF-8 `json.dumps(candidate, ensure_ascii=False, indent=2)+'\n'`；raw hash与canonical hash分开。检查结束时下列目标仍为before，SU65不在payload；若根随后已合法写入，以其postverify为准，不再要求旧锁等于当前bytes。

| 单元（translation/en/units/ID.json） | before bytes | before raw SHA256 | after bytes | after raw SHA256 |
|---|---:|---|---:|---|
| SU-000064 | 13748 | CAC9B34B1E956CD1F77CDEEB8360A9EDEC912F64CF3381EA45A5876CF2391643 | 13815 | 0601CF87CF28B408219F87F7598B339E78C40A09E8787EB32909014B4B52C317 |
| SU-000066 | 12474 | 21DFCE55A06AEC1282DEDE18DFFC23A76DAA558889CF3A360B689598B22724F0 | 12485 | 94BAA501DA17ED07E29567E70062065E3EEB4925B49F9719CA46E4592CBB9457 |
| SU-000067 | 18979 | D340811690606EFE75F7905D94073E9658AEB1B282C489471CC384A867C8659A | 19003 | D491299A2C1BAB1FF26AC8A6776CB51ABCF7A854593074B8FD6E6C6D094308CD |
| SU-000068 | 19235 | 9664DF99F33138D5298A8BFBFF8938705FF87D1AA48A8B97ADB2AF171C951ADB | 19258 | 2504F8E3271563832E2F0045AD906829F29721A7FC8B6802C44CEE3435E92612 |
| SU-000069 | 19223 | 5FD1712FFEEBB10E6D2D04BBBD3A022C82B6DE74B032C7BE36A49E9175BEFEE7 | 19296 | 87CAAF295C5910EE1E451B382BBE416D3F8ECF5AD89FE571584E8D106454FD3E |
| SU-000070 | 18347 | 4230CA27686B214EC2BBDA82D5F784DCAF4AE35FF96B93BA8985DD49FDBA47CA | 18362 | CFCFADC15A2E1C5D905A3DDFE242FB0A7EEA7386E12149C14E9B57A18665096E |

唯一一次最终QA的7个对象 canonical content hash（不是fragment subject）：

| 单元 | canonical SHA256 |
|---|---|
| SU-000064 | C092625FD0B237172D359A377417AD01E99DEECA92D112C1406E61519C177195 |
| SU-000065 | 63F63A691C2A9913E4EDBB9538C0B9101257F9608195AD1308E1A3FE3FC92397 |
| SU-000066 | A201DCBAF9BFBDFA14FAD7FB5D4E44DB8C3CFF23C447491C847D9C720DC45154 |
| SU-000067 | 52F2F9A9FB484BAB4DE27AC1D09C4E6C184DACCA56F61452D92D0952EE9105F0 |
| SU-000068 | C0FB90F4398A32C10A70AED1B874AB83F1FA44A8238176AB4E3AB02570323D63 |
| SU-000069 | EB0BAB2F3F568F22F4C1E98C6FFBF8A73FD048A2550424827C50832752712D48 |
| SU-000070 | 094168BDAD00308BE2338F0D157F00935E0FC02CDA67CDDA1ADD5098008BD7B6 |

## 5. 写入与停止边界

根可重放exact22改、核上述当前before及已过QA候选，然后沿现成atomic writer仅写6payload；postverify只核实际最终bytes/未改字段与保护文件，不再同态重跑本320QA或旧链。所有unit/status保持draft，TR-V02.m6仍not-started，M5/metadata/正式收据/包级状态不改；不造fragment receipt或subject。

本辅助不writer/配ID/改表/Git/远端/派生。该单片准备完成已先交根；新增V03任务另写指定文件，不改本文或旧报告、也不反向拖延本片。
