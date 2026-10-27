# M2 NAME 见证格式窄技术修复交接

本次真实技术任务 `01a13f5f-4f2a-7cb3-87bf-1484670805b7`，身份取本 job 宿主 stdout 的首个 `thread.started`；未用 owner 或继承环境 ID。这里只交技术候选，不担任文学 P/C/A，不发行收据、不改变接受状态。所有产物仅在本 job。

候选 `candidate/scripts/novel_pipeline.py` SHA-256：
`E77B7927467D23DC379F0DA365018B20DD37E4DA3C010CD82DCB08D393C1444B`。

准确基底是指定 FBE353…，只改 `_m2_external_accepted_name_view`。`novel_pipeline.patch` 是相对 FBE 的准确补丁；`change-observation.json` 记录补丁实际 check/apply 和逐字节复原结果。其余函数与函数外字节不变。四个支持模块和原两份测试按原字节附带；`baseline/scripts/` 只是原测试的比较输入。政策不变，继续使用已接受的 F2E9A3…；旧 N4 两种表达、中文正字法授权和专业计数均未改。

## 具体读取逻辑

先沿既有标准函数核当前 accepted PROJECT P/C/A，要求真实 registry 有效、三身份独立、角色/状态/subject/链边及各输出字节有效。P 的 task_id、subject 和中文 projection 继续精确绑定。两种格式均核 P 所签 input_manifest 的实际字节，并要求其 SHA 等于 P receipt.input_sha256；保留旧引用附带的计数等元数据形式。

旧格式继续要求 candidate_root 为带 path 的对象，输出锁内 root/subject/task_id 精确对应真正 P，且 NAME 相对条目唯一。旧真实 P receipt 的 input SHA 也确为其 input_manifest 的 027A6D…，没有改变旧输入绑定含义。

新格式允许 P 已签的字符串 candidate_root；机械输出锁提供 repo-root 完整路径。其文学绑定来自同一真正 P 已签、且等于该 P 收据输入的 canonical manifest：stage=M2、scope=PROJECT、subject、projection、screening 均匹配；candidate_files 与输出锁都必须有唯一的 exact `${candidate_root}/nomenclature/name-analysis.tsv`，两者 SHA 相同且实际文件字节吻合。没有 basename 搜索、备用路径、日期或作者 ID 硬编码。机械准备者与 `actual_producer_not_signed_here` 历史标记均不充当文学作者，不要求真实 P/C/A 重签。

路径须在 workspace 内；结构错误正常抛 PipelineError。原中文逐字段比较、NAME 集合/重复检查和 status 规则完全保留：只允许既有 proposed/reviewed → approved 的 M3 提升，不能退休、复活或降级。仅恢复 pinyin_form/recommended_strategy/status 的历史 M2 视图，review_receipt_id 仍排除于中文保护；当前实际 M3 英文单元不改写，也未新增英语权限。

## 实际验证与界限

`python -B -m unittest discover -s candidate/tests -p test_*.py -v`：43 项通过，0 失败/0 错误，18.257 秒。原 31 项测试原样复用，新增 12 项带参数反例，实际调用 registry 校验和本 helper。覆盖两种合法结构、缺/错 P input_manifest 绑定、错误 subject/projection/screening/scope、重复/缺失/别路径 NAME、manifest 与输出锁哈希不一致、实际字节漂移、根及引用越界、失效/缺链/同身份/错误边、中文 notes/name 结构、行成员和退休状态。所有其他代码 AST 同基底一致。测试只重定向隔离路径，不 mock guard 或 whole-project valid；原 suite 的 schema-2 缺接受负例仍只运行于隔离 fixture。详见 `test-observation.json` 和新增测试。

`python -B verify_real_locked_shape.py`：准确核对指定新真实 P/C/A、v2 canonical manifest、plain 输出锁、NAME 和 install-ready v3 registry 的给定 SHA。只将冻结 registry 的三条原始行以只读内存视图交给实际 governance validator，真实计算有效与 accepted chain；不写任何真实或派生 registry 文件，不把剩余 3399 行说成已校验。由冻结 subject payload 构造一次性 snapshot 并仅重定向 snapshot 常量，ROOT 保持真实 repo，读取准确锁定路径；原 FBE 真实复现 `'str' object has no attribute 'get'`，候选 helper 成功核对全部 1299 行 NAME 及一个隔离 M3 提升探针，当前英文值未改写，八项冻结输入检查前后哈希相同。见 `real-locked-shape-observation.json`。

这只是冻结新 P 锁结构的窄检查，**不是完整实际 M2 guard，也不是全 registry 或全项目 QA**。没有运行正式 publicguard，没有并发改正式代码、数据、registry、gate、snapshot 或宿主文件。旧独立报告的 31 项/旧 M2 guard/47 表示/273 拼音接口事实按指定有效版本继承，未冒称本轮重做。没有重开中文文学范围或 3355 池。

## 交给主任务

输入锁 `input-locks.json`；输出锁 `output-locks.json`（不自锁，不包含宿主动态文件或未来产物）。后者锁定实际候选、测试、补丁、观察、复现脚本和本交接。已冻结后不再改写本稿。

下一步由另一真实技术任务独立核验准确候选和上述边界；唯一正式 writer 再按主任务提供的稳定窗口受控安装，完成需要的正式 guard/QA。本 job 未安装，也未授权或宣称 M3 通过。
