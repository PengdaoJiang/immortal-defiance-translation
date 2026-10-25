# 四旧规划字段：v2 精确空值兼容候选

技术作者 `/root/m3_install_compatibility_independent_sol`，GPT-6.1 Sol / xhigh / ordinary。只提交私域技术候选，不作文学评分或接受。正式代码、schema、表、收据和控制均未改；没有 Git、真实 guard、全库 QA、build、capture 或 assemble。

## 最小结论与准确版本

可安全交不同技术身份核验：代码只改 `validate_nomenclature` 的四个枚举谓词（13213—13231），精确 `external_route` 且字段值为 `""` 才不报枚举错误；非空仍用原枚举，空白字符也拒绝。`_m2_external_route` 仍必须同时匹配 schema 2 和 `zh-external-screening-v2`；不改字段、列、来源、状态或接受链，不增加默认值、豁免名单或配置。

- 正式 raw base：`81634765813850C7223C2E324AB7BDD183EF89A9F971CEF8166C02CC4525436F`。
- base LF：`AB08E787272D8C9E7CB87A32B0F5B9FA0616878D0A8A2C7FA5B54E6429A861F8`。
- candidate LF：`22BDEA7229F552C79F3CC19873B31C92B8B7AC55DFE2A1DC516800AA1EA0EBD5`。
- schema raw base：`66285F31A15D89EF29B58ECF9555B90022CA97DE3DBAC02CA6B8E09A2AE06E1A`；candidate LF：`52645CF5830AAF41A3E743FE73BC58F36AABD9C96AC634B8699F8B9AB101E47A`。
- `candidate.patch`：`836E664851FFDA8CDE3B29AD11EC43B52F1641A87DC1DAF077172FDC73C69657`，与 `edits.diff()` 精确相同；代码 4 增 / 4 删，契约仅增一段（2行）。反向还原四谓词后，整模块 AST 与正式 base 完全相同。

契约在 Controlled values 前明确：v2 未建立的规划评分可空；空不是 D、low、已准、穷搜无源或研究豁免；历史 v1 仍必填。原列和已有值保留，精确空/非空仍在 subject 与投影中。不能用本修复擦掉旧分值并沿用旧签章。

## 全部实际读取点

本次有限 `rg` 范围为 `scripts/**/*.py`、相关 schema 与 tests，不遍历文学全史。生产路径只有 `scripts/novel_pipeline.py` 使用四格：

| 位置 | 现有含义及处置 |
| --- | --- |
| 617—620 | items 的四列保持必有；不删表头。 |
| 8369—8372、13985—13988 | 原 M2/M3 item subject 与中文投影逐值锁四格；原样保留，不填默认分值。 |
| 9662—9686、9725—9729 | depth A/B 推荐的来源支系/候选数量、非 D 的 low-risk route 提示均为 warnings；不改，不把空解释成低风险。实际 source IDs、候选/选择及专业来源检查原样。 |
| 13213—13231 | 唯一代码改动：v2 精确空值可保留，已填仍严格枚举；v1 空仍拒绝。 |
| 8273—8288、12881、13811 | seed 表本身仍冻结 A—D，类型/owner/主表面/active 与 depth 条件全不改。正式 v2 在 `required_seed_forms=None` 时原本不加载已退役的旧 seed 表；显式 seed 测试入口遇空 depth 仍不能填该义务，本修复不扩其语义。 |
| 13828 | 旧中文完成的 A/B 外源或 bounded N1 义务不改。v2 在 13842 之后按实际 screening、required claims、N1 真链、来源资格和 NAME 结构另行确定完成，不靠空评分跳过。 |
| 13917、13926 | 原外源/专业对应提示不改；空 depth 既不生成 A/B 分值，也不被当成 D 免提示。 |
| 14088、14235、14806—14816 | seed 诊断/展示和导出保原值；不产生评分。 |

另外 `scripts/research/translation-preparation/project_eighteen_known.py:74—77` 是既有 TP 研究提案物化脚本，明确所写是 routing proposals，不是当前 validator 或默认评分器；本次没有调用、修改或将其提案用作八新项分值。历史 `data/nomenclature/history/schema-v1-20260828.md` 保留旧枚举，不改。

## 实际窄测与失败记录

最终调用：`python -X utf8 -B build/native-construction/m3-install-compatibility-independent-sol-20261018/m5-optional-planning-fields-20261025/checks.py`。2026-10-25 09:43:00—09:43:11 UTC，exit 0。

`results.json` 记录 **85 条通过检查 / 0 条最终失败**，其中一条汇总 **17 个原有小型 unittest 方法**，不是“原19全过”。原 `tests/test_m2_external_route.py` 只在内存重定向 `p` 导入及 TEST_AREA 至私域；未改生产测试。夹具只有一卷、一单元、一源段；其虚构 P/C/A 仅验证既有机械合同，不是真实文学接受，更不签未来八新项。

实测包括：旧代码恰报四空值错误；v2 四空值可过该小型 no-additional-external 合同且无 N1/外源 claim 自动产生；所有现有合法非空枚举在 v1/v2 的完整小型报告与 base 逐值相同；非法字符串、空格、小写误值、v1 空及四列缺失仍拒。当前 3391 行 / 13564 个非空评分格只读枚举核对无行为变化，未对这些行重跑文学/阶段 QA。

源锚、zh_form/kind、源问题、必要 NAME、缺 required claim/N1、未 accepted N1、同 P/C 身份、英语或平台外源/无权威来源等仍拒；小型新建的空评分 N1 / PROJECT subject 合同正例成立。擦旧评分后原 N1 subject/input 不符仍拒。M2/M3 每格空值相对于任一既有分值会改变原 subject；v2 空值的中文投影 hash 与原代码对同一输入算出的 hash 相同，没有默认分值投影。17 原回归还覆盖输入全集/锁、证据漂移、来源漂移、PROJECT 覆盖、英文候选前置与独立身份。

失败如实保留：初次原19选测为 17 正 / 1 error / 1 fail（`initial-selected19-observed.log` 是实际输出的明确标注逐字转录，不冒原始文件字节）。error 为 Windows 默认 GBK 对 UTF-8 JSON 的无参读；最终使用实际 `-X utf8`，不改生产 reader。fail 为同一原测试第二 mode 清空前次 PROJECT 收据却留下 captured snapshot，现行 accepted NAME reader 正确拒绝。这两个原方法均未计入最终17，未声称改用UTF-8后第一个原方法已完整重跑通过；相关合同改由每用例独立 fresh fixture 的 N1/PROJECT 正例替代覆盖，不把替代覆盖算原方法通过。

另一次本人夹具把临时 PROJECT snapshot 放在后续 seed 用例之前，亦被原 accepted NAME 保护拒绝；该次实际日志在 `first-failure.json`。后改为独立 fixture，不改生产行为。最初19选测的中间 JSON 在这个未冻结调试阶段曾被后一次失败覆盖，因此另保上述实际工具输出转录；不声称拥有其已丢失的原始 JSON。最终结果、该失败记录与输出转录均入锁。

根随后交来真实本批 `m5-next-locals-materialization-20261025/m2-items.append.tsv`，SHA `C4C8E3B2E569460ADCFD1EACF9FF7A1B406ED3A050E8DFC19B17A6E05642B9AD`。09:47:32 UTC 仅对其8行/32精确空串调用从准确生产函数 AST 提取的四个原谓词：base v2报32错、candidate v2报0错、candidate v1报32错，原字节未变；见 `append8-results.json`。这次只给现有 `checks.py` 新增独立的 `check_actual_append()` 并单独调用，未重跑已完成85条，也未调用整个 validator。该 partial 尚缺 source/origins/screening、作者 exact 确认及实际责任链，绝不是完整阶段 fixture 或批准。

## 边界与下一步

最后一条实际检查核 19 个正式代码/契约/表/registry/M2/M3/gate/pilot/style/seed 文件前后 hash 相同；未把并行 M5 稿/continuation 的进展误作本输入漂移。输入锁仅列直接读取/测试及保护对象，不虚称完整导入运行时或全书读域。

本轮真实八行只读到上述四格接口，不核其未到完整候选、没有完整阶段正向或安装成功结果。下一步只需不同真实技术身份审此精确 4 谓词 + 契约及窄证据，再由根唯一接入；其后的实际候选仍须原来的完整 source、screening、required N1、NAME、P/C/A、subject、专业路线与标准事务校验。无需为这四格重创文学评分。
