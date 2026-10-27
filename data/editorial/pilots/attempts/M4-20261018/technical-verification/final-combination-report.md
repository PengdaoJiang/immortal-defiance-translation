# M4 实际最终组合独立技术核验

核验者：`/root/m3_final_delivery_verification_sol`（GPT‑6.1 Sol／xhigh）。2026-10-18。

结果：本次实际最终组合的标准窄 QA 通过，无错误。不是完整构建或总 M4 接受；正式登记、两组门禁更新和最终 build 仍由主任务执行。

## 实际标准返回

使用现行 `scripts/novel_pipeline.py`：`_prepare_task_receipt_merge` → `_temporary_receipt_registry` → `_current_corpus_for_assembly` → `validate_pilot_approval` → `validate_style_freeze`。输入为实际安装的两控制、当前语料与唯一六行候选；entry=True 来自已接受 M3 的现行门禁。未调用 assemble、完整 build 或 nomenclature QA。

| 实际控制 | valid | complete | 链 accepted | 覆盖 | errors |
| --- | --- | --- | --- | --- | --- |
| pilot，approved | true | true | true | 7 类／7 样本／49 段 | [] |
| style，frozen | true | true | true | 实际五项 raw 绑定 | [] |

全部函数完整返回、具体差分、时间和诊断保存在 `final-combination-result.json`，不截断 errors。中文定本为 `D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A`。

六行候选 SHA256 为 `C0CA55E4837A16765F56986DDDDA47F4C69C73B3AABD9F5E1460C39BF2625042`。标准预合并为 3563+6=3569 行；准确临时登记副本留在 `final-combination-receipts-merged.tsv`，SHA256 `BD351A6B65189A4A4894EAEA2FC52B55F189F9096E5D9600A6EEFDD1B1F5699A`。两个标准临时文件均已移除，保留上述可复核副本。

## 身份、版本与传递

两 scope 各自 P/C/A 为真实不同身份：`/root/m3_final_combination_astra` → `/root/m4_bilingual_counter_astra` → `/root/m3_final_places_wanglin_a_20261018`。pilot 收据 7301/7302/7303，style 7311/7312/7313；准确 input→output、review_of、subject、角色、状态、时间及受审文件 SHA 均一致。pilot C 保持真实 `isolated-context`；style C 为 `full-context`，两 A 均为 `full-context/accepted`，未改写其记录。

安装相对锁定 P 的差分仅 pilot 13 处状态／治理字段、style 6 处治理字段；英文、notes 和 governed subject 均不变：pilot `5C9CAACE96C9D36DAA8A3FC000682302233F762FD7E1F68C00F60A622FE5AAB8`，style `137F2FBF4215ED1A108BC99DE3E005B7C824AAA7B1E2C56718DBF3B9B14806C6`。

新增 style C/A 七对原件／归档逐字相等；其 C 29 项、A 23 项输入按既有已核相同锁继承、仅新字节增量实核。guide、taste、TP5 安装字节等于其归档候选；style 五项当前 raw 绑定全部核同。新增 `inputs/accepted-pilot-preflight.json` 与原 build 文件同字，SHA256 `BE3C2BF45303696163FF6E7A09A32E22A715D8C769349F6425031F8379CB3BF7`，仅为归档别名，不变更旧 manifest。49 项本次锁定输入均无漂移。

此前 frozen-pilot-preflight、final-combination-precheck 及 TP5／35+2 对归档核验按原实际范围继承；有意安装的新版本与旧 manifest 的历史路径映射保留，不将其误报为上游漂移。未重读未变 M3 或重跑 TP5。

## 仅两组 M4 门禁待更新

`final-combination-result.json` 的 `M4_gate_lock_update_plan` 列出每项旧值、当前完整 SHA 和是否需改。`pilot_translation_approved` 两项需更新：pilot 控制及其 schema；`style_guide_frozen` 的 style 控制、guide、taste 三项需更新。style schema 锁仍相同，不需改。

当前 pilot schema：`DA5FF11875FF92D0C9D5705DDC1BADC304DB4E2D989BD7EF72B947498138EEB0`；style schema：`FBC1F9D1FBE79A7C393DA0DB2072503746EF4C0E093215F931B38FA93F4953E4`。两门禁决定目前仍 false；本核验未修改决定或任何锁。

## 运行记录与边界

首次内存调用在读取 entry 授权时误用 `decisions` 键，发生于两个 validator 之前。保留具体异常后改用真实 `editorial_decisions`，沿用已完成合并副本继续；未重复预合并、未改输入、未删除任何 validator 错误。随后两项标准返回均完整成功。

官方登记前后仍为 3563 行，SHA256 `23283E984E3E74F6D0773BF7E8C2C5E264D84FDCB17D54240FAEBA8D8A82D9FF`。未写官方登记、控制、上游、代码或门禁，未作文学再裁。主任务完成标准登记／最终构建后方可报告总 M4 接受；本角色本次到此停止。
