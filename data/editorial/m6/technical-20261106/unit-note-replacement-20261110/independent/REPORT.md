# unit.notes replacement 独立技术审查

结论：**PASS，无技术 blocker。** 审查对象仍是未应用候选，不是修复完成、文学接受、真实 QA 或安装证明。没有读取真实中文、英文 unit 或 P/C/A 正文，没有承担文学 P/C/A。

## 审查范围与结果

- 已读 AGENTS、软件工程 skill、候选短规范/报告/manifest/小 patch，以及相关 Python；未读全库/全书/历史链。四个候选及四个精确基线的 bytes/SHA 均独立核准，候选共 142789B，基线共 128639B，净增 14150B（约 11.0%）。各文件净增：combined 5556B、scoped source 1821B、checker 2822B、receiver 3951B。
- 新入口仅 `/notes` replace，精确 18 字段。完整 target 文件 bytes/SHA/blob、delta 对应完整 revision、P 直接选择的 target/source 原件、完整 critical unit 与现 target source binding、恰一四字段原段锚都有检查。完整非空 before/after、双 true presence、双 UTF-8 值 hash 均验证；片段 before 即便自洽重算 hash，仍被原有 typed application 拒绝。未扩 FIELD、底层 mainline_bridge 或新增通用框架。
- 8 组独立 AST/纯函数与内存合成测试 PASS，见 RESULTS.json 和 independent_checks.py。包含 32 个形状/完整值反例、17 个 base/source 绑定反例、完整 unit 逆恢复及 9 个未选字段漂移反例。3 en + 1 unit note 分开计数，unit note 不进段注新增/替换或累计新增。
- 内存实际 16 unit / 1077 段完整 census 与单次完整 scope QA 合同通过，锚计数 4 = 3 paragraph + 0 title + 1 unit-note 操作。QA 测试是合同纯函数，未执行实际 source.qa 或 pipeline QA。原唯一 validate_translation_units 调用 AST 完全未变；安装新增 QA 调用为零，native/cold/全库调用无新增。
- 老 en/title/segment-note add/replace 仍通过定点合成。原 mainline_bridge 的 missing/null/empty typed 区分保持，新 unit-note replace 另拒 missing/null/empty 原值。
- 独立内存文件系统运行草稿 checker，只读自身 root + 3 children，共 4 文件/2476B，dependency_files_read=0，acceptance_checked=false、author_statements_verified=false；第五 child 在读 root 后即判不适用，未扩读。无实际源/依赖读取。
- AST 对比：combined 除 prepare 外的全部旧函数不变；prepare 移除新增 unit-note 分支并还原唯一 pointer allowlist 调用后，与旧 prepare 完全相同。checker 同样成立。故已有真实 P/C/A 身份、锁定输出、A 终局状态、holds、源/target 基线、current HEAD 等保护未绕过。receiver preflight、pinned、checked_totals、semantic_plan、pycache guard 与 PROTECTED/COUNT_KEYS/OUTLET/INDEX_SHA 不变；install 仅新增三段说明输出。source read/build/check_basis 和所有旧 source pins 不变。

## 规模与应用限制

四处接入分别处于 authenticated combined、已有 source anchor QA、只读自身文件的预冻 shape checker、已有正式 reception 四个既存边界；没有新增第五输出、接受层、FIELD 泛化、源索引扫描或依赖。局部重复校验分别承担真实认证与本地提示，不是重跑文学链。不能宣称理论字节最少，但按现架构属于合理有界最小接入；不建议为缩短数 KB 再抽通用框架。

接收器候选基于 reviewed configured-v2。独立核准当前 applied 文件 SHA 为 83acb1d552bbfcd1c0a3f46a82bb48a6c09be4286f3a84f08a133f0d37ec6e43，AST 除 SLICES 外与 v2 完全一致，确实仅后增 v07-740-755、v09-1179-1194。父应用必须保留这两行以及应用时已有的后来授权小配置，不可整份覆盖候选。

**可以把 UNIT_NOTES_CONTRACT.md 的精确 18 字段规范交 P 做未冻准备。** 首冻前由父确认 accepted 技术版本已应用，三个 repository Python 已进入精确本地 scripts 提交；entry.verify_pipeline 仍按实际 scripts Git blobs 核当前文件、拒未提交/额外 Python。18 字段不是文学判断授权；真实 P/C/A 仍须核实际完整 note 值、保留原 production-notes 引用、旧冻结件和不属于此操作的正文。此审未核这些真实内容。v04 配置仅允许 3en + SU353 /notes；未来安装仍必须等待真实最终独立 A 和正常的一次全 scope QA。

## 成本、证据与未测

最终独立测试 0.343032 秒，工具命令壁钟 0.452425 秒；最终脚本计量 12 次本地代码/manifest 读取，共 345400B。另独立 hash contract/patch 27546B，合 372946B。先前两次是本独立测试夹具自身缺少 Rejected 类和错误断言 verify_pipeline 的方法名，均只修正独立测试，候选未改；三次脚本累计计量 1036200B，连交付 hash 共 1063746B。读码与手工检查的早期 shell 读取没有逐次字节/总耗时仪表，以上不冒充全会话成本；其范围仅上述明确代码及协议。

RESULTS.json 保留每份所读代码的 bytes/SHA 和具体覆盖；DELIVERY_IDENTITIES.json 保留小 patch/规范身份。未复制候选/基线源码或文学树到本目录。作者 56 项及任何旧全套均未重跑。项目模块 imports=0（仅 AST 抽取，标准库 namespace），Git/index/remote 调用=0。真实 reader/prepare/QA/install/native/cold 次数=0；没有 Git 写入、正式源码/正文/冻结原件写入、缓存删除或重签。写入仅本独立目录。没有验证真实最终 A、真实目标/源当前值、实际安装或真实 QA 结果，这些仍属未来正常授权流程。
