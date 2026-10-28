# next-locals style：同一P的准确安装绑定更正

task_id: /root/produce_m4_local_successor  
role: producer  
stage: M4  
scope_id: PROJECT-M4-STYLE  
context_policy: full-context  
confirmed_at_utc: 2026-10-27T20:44:52.151121+00:00  
input_sha256: 18832460C667F28CF193DFF1EE3DD8BDA3C98AA4C12F4692DD4F173212F3B8E7  
candidate_sha256: 7C4DEE065329AA7BC0D50957EBA38167ED4E06583417C28B7130ADD69064113D  
subject_sha256: 358646EC9F80A4DFF4392FE118FAC2CE637D18782A628FD4915CC9B33112D940  
formal_target: data/editorial/pilots/attempts/M4-next-locals-20261028/style-producer-binding-correction.md

## 确认范围与两处精确差分

**本人确认同领域`style-freeze.install-candidate.json`（7803字节、7C4DEE…113D）作为原完整style生产判断的准确绑定后继。** 本件只更正安装元数据所致的pilot raw绑定，不是新译文或文学返工；不覆盖旧全文/锁，不重审49/7、guide/taste或既准词项。

已完整读同领域`style-input-manifest.install-binding.json`（3659字节、188324…B8E7），并实际解析、逐值比较以下两个完整JSON对象对：

1. `pilot-approval.final.json`（34538字节、4107AC9DF183B35BB5D38B855350AE213581727F4ED5887C694CCADB61FA2187）→`pilot-approval.install.json`（34534字节、608B3E9C84FE2823A73519B3DFFBF38B6FA796C01D109E2F8352E64259294D08）：**唯一变化为`/dossier_path`从本目录pilot-adjudication.md改为真实pilot-producer.md**。三真实角色指针、时间、全部sample对象、49英文、七notes、全部top notes及其它字段均未变。pilot subject沿原592760CA1BC692B5EEDC78024CF3EFAE9104ED4C8E6AD70EC0D12F58B6BBC1BD，不重签pilot文学P/C/A。
2. `style-freeze.candidate.json`（7DC25BB0E4D6B64116D3B27DCBEA7CFBF5D836109247E4AD0D2A3C79B5E2948E）→上述7C4DEE候选：**唯一变化为`/pilot_approval_sha256`从4107改608B**。其余四绑定、全部notes、in-progress及空治理均同值。因该字段属于style内容身份，旧0F9D91主体不能充新358646；本件明确生产确认新主体，仍需不同真实C/A对准确新链作薄确认。

本人只定点读到`scripts/pipeline_governance.py`的现存契约：validate_receipt_chain中producer.output_path必须等于dossier_path（921—924行），未改代码或运行validator。更正把控制入口指向真正P，并不消除A；A仍由adjudication_receipt_id及其真实输出承担。root报告此前只读测试在正式事务前拦住此错、尚未登记M4收据/安装，本人不冒称重新执行该测试或核读全运行结果。

## 新五绑定已核实际原字节

| 字段 | 当前准确SHA256 |
| --- | --- |
| pilot_approval_sha256 | 608B3E9C84FE2823A73519B3DFFBF38B6FA796C01D109E2F8352E64259294D08 |
| nomenclature_manifest_sha256 | 1A99AA295F71589F1B36B46E31E72E92FFC4A76C0057505BBA77398C8486EFA0 |
| termbase_manifest_sha256 | 6F0F66319A5177453D072795E1ACF0AB33FA527BE33806F4E3132027FB71ED3B |
| style_guide_sha256 | 4960182605C21AA274A8819762B7212E61F6EC078F8589B9CB50011E6729ABFC |
| taste_profile_sha256 | 27FE5DE28633C9691273549FDB95C5312B426739159B7DA1A95CCFEDACEDB930 |

五值与相应实际文件全部吻合；后四项没有重新文学阅读或改字。新subject采用root给定标准值，本人没有重跑subject算法、QA、guard、assemble、capture或安装。

## 原完整文学责任原样继承

以下完整原件均在本件同一M4领域，身份已核，不重嵌全文：

- 本人完整`style-producer.md`：9106字节，`784BF47604492044800540F5D927A3187C965A5B213F1592FBC62C4075C0BFEB`。
- `/root/review_m4_local_successor`的完整`style-counter-review.md`：14496字节，`DEBCF498AC4821B7D1C2734FEE272949FE9DDDB3EF62ECBB1990CE9944DE06EC`。
- `/root/adjudicate_m4_local_successor`的完整`style-adjudication.md`：17551字节，`DCFB2A639FEC5D5F248FD62311D97010CE4D83406DE325BE4C017BB727E36942`，原准确对象accepted、无必修。

本人原完整生产判断继续适用；上述真正不同C/A对未变文学的完整处分仍由各自原身份承担，不因这次机械绑定变化失效，也不冒成对新358646已完成的确认。原文中4107与旧治理入口按形成时保史，本次当前绑定以608B及本件明确差分为准。旧文件和锁全部保持原字节。

全部原声音、实际用途、条件、披露、合法未选、未知、TP5局限和hold继续有效。尤其174P13范围外气海及其它中文待定不填平，174P20后证优先限定不改，SU115/121/123等当地hold不清除。旧49段及guide/taste没有新选择；本件不把未变样本重新降draft，也不把旧完整接受直接当新治理接受。

## 真实新读域、冻结及正式出口

本轮新读只有薄manifest、两对JSON的精确差分/身份、五绑定实际身份、现存契约片段及上述原P/C/A头部身份/结论；原C/A全文未在本轮重新通读，更不将它们的读域改署本人。本人既有完整style生产和pilot阅读仍沿其准确原记录，不复制全链或新增搬移体系。

本人现确认并冻结本件原字节，目标即页首现有领域路径；repo外仅作交付载体。root核同bytes/hash后可原样放置并交真正不同C/A，无变化无需再次本人确认。新style最终控制的dossier_path应与其**实际采用的producer receipt输出路径**相符，不能重新指A或拿旧784B主体冒新主体；准确选择/登记仍由root唯一执行。

本件不分号、不登记收据、不改正式控制/旧锁/源/表/Git，不宣新style已接受、M4已恢复或M5整段/整章批准，不扩M6/M7权限。
