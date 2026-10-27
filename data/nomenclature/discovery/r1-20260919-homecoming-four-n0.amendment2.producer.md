# R1 返乡四范围 N0：第二次最小补正生产稿

日期：2026-09-19。真实 producer task_id：`/root/r1_v06_rework_producer`；context_policy：`full-context`。本任务是原完整稿及两次补正的生产者，不兼任本稿反审或裁定。状态为 **proposed-for-independent-counter-review**；formal_subject_sha256 为 null。

本稿响应第三任务 `/root/r1_n0_530_541_counter` 最终锁定裁定的 R-HOME4-ADJ-01。范围严格限 SU-000872 一条 recall_routes 文字和原 MD §三对应一句。前一补正、原稿及全部审链原样保留；三项已采纳 scope 和候选、表层、关系不借此重写。后继仍须 root 对本次新锁稿独立反审，再交 N0 第三任务复裁。

## 一、实际核读与文学判断

本补正完整读第三裁定、第一补正的 MD 与反审，核对 SU872 完整旧 scope 记录和原 MD 对应节。亲读当前 critical 的 **SU-000872-P0035–P0053，共19个唯一完整正文段**，包括核心召回窗 P0038–P0046 的全部9段及前后转场。原稿四范围238段的完整阅读是原生产事实；本补正没有重新通读四范围，也不把第三任务499段阅读改署给本人。本轮不查外章姚家、不查外源、不查英译或平台资料。

1. **撤回姚家。** P0038由王林回乡转到联盟星域战争，P0039写修真联盟沉默，P0040写炎雷子等罗天修士疑惑，P0041以雷仙殿会立即反击作对照。P0042–P0045描述占领层级和战力落差，P0046以东临星比拟联盟修士的杀伐经验。这里没有姚家明称，也没有必须解释为姚家的省称、代词或家族行动。P0035–37仍是李慕婉回家，P0047后转司徒南出关，也不能替核心窗造出姚家。本人原稿把姚家纳入召回不成立，直接撤去；不以本书别处背景替本窗补证。
2. **区分星与国。** P0042“七级以上修真星”不出面，随后写所占修真星均是六级、七级修真星难寻；P0044才说“联盟星域六级修真国的战斗力”。旧“六/七级国”把不同中心词压成国家层级，误导了实际指称。改列六级修真星、七级及以上修真星与六级修真国，仅恢复本窗词界，不制定全书星国等级对应规则，不校改正文“仿若消失了一半”等源字。
3. **MD不多改。** §三“国级战争”能由P0044支撑，并未把七级写成国；按第三裁定只撤“姚家、”。东临星是罗天一方对战斗经验的比拟，不把联盟全体人物迁成东临星出身。既有“联盟西部不是独立新星域”保留。

第二点由本人准备后继时独立发现，报 root 转第三任务，第三任务复核后纳入最终裁定；不冒称原 root counter 已经指出这一中心词错误。两点均是同一字段的有限新判断，其他阅读和作者责任仍沿原链。

## 二、精确差异

JSON 的唯一文学字段：
`/scope_replacements/1/revised_record/recall_routes/2/1`

旧：

> 罗天星域/联盟星域、修真联盟、姚家、东临星和六/七级国；战争复现，联盟西部不是独立新星域。

新：

> 罗天星域/联盟星域、修真联盟、东临星和六级修真星、七级及以上修真星与六级修真国；战争复现，联盟西部不是独立新星域。

显列两项子差异：删除“姚家、”；将“六/七级国”替为“六级修真星、七级及以上修真星与六级修真国”。不变更该路线的 P0038–46 范围，不改 batch ID、首见 owner、scope 状态或其他路线。仅追加重算同 wrapper 的 `revised_record_sha256`，不把哈希更新说成第二个文学字段。

MD旧唯一串：

> P0038—46还盘到罗天、联盟、姚家、东临星和国级战争；西部等方位分区不新造国家。

MD新唯一串：

> P0038—46还盘到罗天、联盟、东临星和国级战争；西部等方位分区不新造国家。

这一替换在第一补正组成的 MD 中恰出现一次；先应用第一补正原7次唯一替换，再应用本次1次。保持原 UTF-8 换行，不落盘覆盖组合稿。

## 三、输入冻结与装配身份

以下七个直接审链输入逐个复算原字节，均与声明相合：

| 文件（data/nomenclature/discovery/） | bytes | SHA-256 |
| --- | ---: | --- |
| r1-20260919-homecoming-four-n0.producer.md | 15162 | `7465C46150B62C266B6F635784A73CF2F57C6E3BB820756E8156CD573F131ACF` |
| r1-20260919-homecoming-four-n0.producer.json | 95008 | `A710B43EFD3BF43027E89CBB57FD9F4B3F332338D416F9E4A4EDC94FBCAE51AF` |
| r1-20260919-homecoming-four-n0.counter-review.md | 11396 | `4BCB1E9D3992D688B698D04CCDCC6FB13E68D05C76C35F0D6C0F90C5855DC7D1` |
| r1-20260919-homecoming-four-n0.amendment.producer.md | 9636 | `6EF599127AD82C50855039F292E5B59B5F83576C04ECE2D1F5FD0F82C1E6BB9C` |
| r1-20260919-homecoming-four-n0.amendment.producer.json | 39934 | `A7F8503DCC8C4E450DF8EE4011935F8123DC775CF7DF000AC312F8093FF9E436` |
| r1-20260919-homecoming-four-n0.amendment.counter-review.md | 6484 | `9C09B47B2D0DDC80083DB24C03899F57F2DB0D036E08E8CAE06DF9F99AD39CEA` |
| r1-20260919-homecoming-four-n0.adjudication.md | 20813 | `35F2035C7AEB8E72C6D980E8EFE4E8C4EF5E9080CAAA9E719C289E34706679AC` |

配套本次 JSON 为 `r1-20260919-homecoming-four-n0.amendment2.producer.json`，14541 bytes，字节 SHA-256：
`3F8F83E43BE49931187EB0DC2E3B25CDF52CF721E53A62092B073A46F40252BE`。

JSON共16个输入锁，另含AGENTS、治理、修订路线、标准pipeline以及baseline/patches/critical/两manifest；源身份依赖未迁移、未漂移。原稿和第一补正其他深层依赖仍由其锁链保护，不在此重署为新研究。所有新源段锚只保存在本补正 reading，不追加或重排旧 payload 的89项 evidence_anchors。

canonical 使用现有 `scripts/novel_pipeline.py::canonical_payload_sha256`（UTF-8、ensure_ascii=False、sort_keys=True、紧凑分隔、无尾换行）。机械重放不代替上面的文学理由。

| 对象 | 旧 canonical SHA-256 | 新 canonical SHA-256 |
| --- | --- | --- |
| 唯一召回字段 | `C478A89B16DD67E6941AF59B96F2EBEB380AD8DCBDB8B1B0401CA37C567B675B` | `C0425027FDE4D2772A5D01F090BA67435D1193D653381523AB36654817A4E510` |
| SU872完整revised_record | `66721254BE7D8EAF4C8C15677A242E161B9799FEB7A90E2FDB5942BCD381BF22` | `F5D4A3D64CB5815C9E8E5AE2AADAED00DB2260B5755D822A5A1C8CA4AD1E083A` |
| SU872完整wrapper | `7F9A114D34F87BC357384D30B89E3EEC53F5A0EC85946CE0C944F9EC9409E92E` | `CEE8ED2CD46C8171781CC6955C96FBD12DB2650691F6480694F941FB665575F4` |
| 四scope wrapper数组 | `73F0E11BFAC3B72B7F2BCC0597FB87A5413951EDA3696540CA0705F78AE41EF7` | `08529B6FF800AA3747F8F56EE5A44E59061B8514662E1884AE5E7682C11C3B78` |
| 完整组合payload | `2FB1EB6ADE6030BD7DA92A0B02FA8185896D5768DC7071B893D8AF19FFB3F149` | `6A74CCBB604952D5AF128A61D48617D07B01D8608C6249BD2B00521CBB5BE988` |

原 payload：`85F6A079106FD3110046492406CB658A53A7826FB1E080EB79E1A2019DEF9EA6`；第一补正 payload：`9331213519B79940989FF112B6484F5BE109C5A3798D9FDA9DE0C48FA4EF3C8E`；**本次 amendment_payload**：`FC8C81971FD6FA68C83EEF309802FFBF9D1F4C123F592CE44EFA0ABAE7A550F5`。

旧组合MD 15611 bytes，`209B19639A275E8D3B63D468C0CEB7C190EF29C3B998060351F728737DDE1FC3`；
新组合MD 15602 bytes，`81590FFD02C7103D8F7E0AD97ADFCAC61A6F824F8A04CA8BE257AE9D05F4D0E7`。减少9个UTF-8字节恰为删除“姚家、”。原MD正文内旧锁说明仍指旧输入，不能作为修后组合的签名。

JSON保存其他3个scope wrapper及全部10个未改顶层组件的canonical锁。逐值比较必须恰得两条payload差异路径：上列召回字段及 `/scope_replacements/1/revised_record_sha256`；不能以整体哈希相合代替这个差异边界检查。新组合不是复制整套候选的新生产包，只是可按原件和两补正确定重建的有限提案。

## 四、源锚与不变义务

19段按源顺序的 `[{paragraph_id,critical_sha256}]` 投影：
`FCC3217134DCCC41BF6C1770C2609B347737851FB302A74DB100BEB125AA5FA8`。全19个锚在JSON保存，关键两段为：

- P0042：`D408ACFCBDC8EE4FE05D4C2199BDF6FE2C5328D14C9E956DD8D545C776DC8AD2`。
- P0044：`A35E5229AAD10068BCE368980D18FCFBC063B785D3D4357FCBCE3E2D72C8975A`。

不新增候选、表层、关系或外范围首见队列；原10候选、8表层、6既有形式复用、12有界关系和6外范围owner队列完整保留。青龙同一性、冯孙等M1问题、中文外源与N1深度义务、稳定ID及受控装配约束均未关闭。873的文化表达新增和874撤跪拜保持第一补正原字，不利用本次修正回滚。

本稿仅新建这一对补正工件。原文、补丁、所有旧锁稿、正式表、receipt及gate均未写入；无任何完整批、全书N0/N1、英语阶段或发布权限的放行声明。
