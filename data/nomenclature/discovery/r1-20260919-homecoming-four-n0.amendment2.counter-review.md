# R1 返乡四范围第二次补正：独立反审

2026-09-19。counter-reviewer task_id：`/root`；context_policy：`full-context`。新生产为 `/root/r1_v06_rework_producer`，后继裁定仍须 `/root/r1_n0_530_541_counter`。本人曾反审原稿及第一补正，不把本次写成盲审，也不兼任本链裁定。

结论：**ready-for-adjudication，仅限第二补正及其显列组合**。R-HOME4-ADJ-01 的两处概括错误已撤回；既有三范围接受、其他候选与未决边界不重签。

## 受审版本与实际阅读

完整读本次 MD、JSON（composition 因首轮输出省略另完整读回），并读新组合的完整 SU872 record。此前已完整读原第三裁定；本次未重称通读原四范围。重新亲读当前 critical 的 SU872 P0035–P0053 全19段，源为 SRC-LOCAL-CRITICAL，访问2026-09-19。

| 工件（data/nomenclature/discovery/） | bytes | SHA-256 |
| --- | ---: | --- |
| r1-20260919-homecoming-four-n0.amendment2.producer.md | 8790 | `B1BBBC72D79E00162E819F1E0A470ECA2BD40EF5D1A25C2D81B854C2322756C6` |
| r1-20260919-homecoming-four-n0.amendment2.producer.json | 14541 | `3F8F83E43BE49931187EB0DC2E3B25CDF52CF721E53A62092B073A46F40252BE` |
| r1-20260919-homecoming-four-n0.adjudication.md | 20813 | `35F2035C7AEB8E72C6D980E8EFE4E8C4EF5E9080CAAA9E719C289E34706679AC` |

原稿和第一补正七件审链文件均按新 JSON 的 input_locks 重算相合；全部16文件的字节数/hash、19段源锚亦相合。源段投影 `[{paragraph_id,critical_sha256}]` canonical 为 `FCC3217134DCCC41BF6C1770C2609B347737851FB302A74DB100BEB125AA5FA8`。不冒领原 producer 238段、原 counter 451段或第三任务499段为本次新读。

## 文学反审

1. P0038–46的参与方是罗天修士与联盟一方；修真联盟不反击、炎雷子疑惑、雷仙殿为对照，东临星只被用来比拟战斗经验。没有姚家的明称或可唯一落到姚家的省称。P0035–37返家、P0047–53司徒南出关亦未补出该家族。删除路线和 MD 中“姚家、”必要且充分，不应从别章战争背景替这一窗补证。
2. P0042的中心词确是修真星：七级以上不出面、被占六级、七级难寻；P0044才写六级修真国的战斗力。新路线并列六级修真星、七级及以上修真星与六级修真国，恢复了本窗两个中心词。“七级及以上”作为这里七级与七级以上两种表述的合列可用；不据此声明星与国有固定等级换算。MD原“国级战争”可由P0044成立，故仅撤姚家而不重写全句合理。
3. “联盟西部不是独立新星域”及东临星比拟身份均未变。P0042原“消失了一半”未被顺手校成别字，符合补正边界。人物集体像东临星修士不等于他们均从东临星来。

第二点是 producer 准备后继时提出并由第三任务纳入正式退回理由；不改写成本人先前已经发现。本次对其新文字作独立核查并支持，不追认旧错误。

## 组合与差异核验

在内存先重放第一补正9次JSON edit及2次派生更新，再重放本次1次replace及1次派生更新；MD按第一补正7次唯一串替换、本次1次唯一串替换。使用现有 pipeline 的 canonical_payload_sha256，无写出组合稿。重放的前值、数组长度、唯一出现数及目标锁均逐项相合。

本次相对第一组合只有两条逐值差异：

```text
/scope_replacements/1/revised_record/recall_routes/2/1
/scope_replacements/1/revised_record_sha256
```

第二条只是同record派生锁。其余三个scope wrapper和其余十个顶层组件逐值、逐锁不变；旧证据数组没有被新19锚重排。完整新SU872记录是待第三裁定对象，不仅仅是一句游离备注。

| 对象 | 核验后的 canonical / 字节 SHA-256 |
| --- | --- |
| 本次 amendment_payload | `FC8C81971FD6FA68C83EEF309802FFBF9D1F4C123F592CE44EFA0ABAE7A550F5` |
| 新SU872 record | `F5D4A3D64CB5815C9E8E5AE2AADAED00DB2260B5755D822A5A1C8CA4AD1E083A` |
| 新完整组合payload | `6A74CCBB604952D5AF128A61D48617D07B01D8608C6249BD2B00521CBB5BE988` |
| 新组合MD，15602 bytes | `81590FFD02C7103D8F7E0AD97ADFCAC61A6F824F8A04CA8BE257AE9D05F4D0E7` |

前一组合payload `2FB1EB6ADE6030BD7DA92A0B02FA8185896D5768DC7071B893D8AF19FFB3F149` 与MD `209B19639A275E8D3B63D468C0CEB7C190EF29C3B998060351F728737DDE1FC3`仍是历史版本，不原地换锁。MD减少9字节只对应“姚家、”。新JSON中的其他record、wrapper、字段及组件锁与重放结果相合。

## 后继边界

请第三任务裁本次锁稿和新组合；不能用本人的ready覆盖上一裁定对旧SU872的退回。10候选、8表层、12关系、6范围外owner队列及首补的文化表达路线/874惊逃保持原裁定限制。青龙同一性、冯孙M1、中文外源及N1研究、稳定编号、正式subject与receipt均未被本次关闭。原三scope不因这次新差异再次扩大接受范围。

本轮仅新增此反审MD；未改原文、patch、旧工件、正式或候选表、receipt及gate，不作全M2或英语阶段放行声明。
