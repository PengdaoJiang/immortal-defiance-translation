# M3 安装兼容修复：独立技术核验

核验者：`/root/m3_install_compatibility_independent_sol`；2026-10-18。角色仅为独立技术核验，不是修复作者、文学裁判或正式 writer。

## 结论

**可由根合并所交准确代码候选；本范围未发现阻止合并的问题。** 只针对 pipeline SHA256 `564C2A2EA6C7C198521B5E6A69D4FDF2150497AE17B03B18A2C1DBB767B77094`，及补丁 `9D5D79BE83BE5A14CB45FEA7DF5D38B051E108CD34FA5A6D5B48F55F3308D0D5`。本件不接受数据安装、未安装54收据、PROJECT、M3整体或未来字节，也不证明先前完整QA仅有这两类错误。

## 实际核验

- 根所交报告、119输入锁及26输出锁全部核同；从E77基底与候选独立重建的diff等于冻结补丁。仅新增三个局部helper，并改变既有`validate_m3_n2n4_batch_artifacts`；其余模块AST和四个支持模块字节不变，M2 guard、subject及接收链算法未改。
- 在本任务目录使用相同候选字节复跑41项原/新增回归：0失败、0错误、0跳过。首次迁移运行缺少测试所需baseline目录而产生一个FileNotFoundError；补齐原锁定副本后完整重跑通过，初次记录保留，不是代码缺陷。
- 独立增加8个测试方法，包含33个拒绝变体及1个历史superseded正例：全部通过。覆盖确认身份/上下文/摘要、历史不可变责任字段、priorP阶段/重复ID/stale/越界路径、当前P/C/A输出漂移、证据和条件附件字节漂移、来源资格、ENPR/ID/英语/source移植、重复ENPR及非唯一approved REND。测试身份仅是明确标示的合成夹具，不是项目收据。
- 独立回放真实47条N4声明、273条结构化N2接口：320对象零错误，原字段未改。七个受影响当前P/C/A链均通过标准收据校验，准确输出hash、逐项subject、采用处分、REND与P/C定位核同。真实夹具仅在本目录构造；现有3488行及54未安装行不曾写回正式登记。
- 正式代码仍E77、registry仍C8EB、M2仍4D4D；15个正式候选对应载体连code/registry/M2/gate共19路径前后相等。所有39条列明生命周期处置已在现有registry达到准确after值，没有重追加或重复处置。

## 边界判断

历史作者不是白名单：代码要求当前真实P明确承接，准确直接priorP可经路径/hash与实际历史P收据验证，当前P保留该历史不可变责任，且同item/REND的完整声明、N2或条件载体逐值未变；随后仍走准确当前P/C/A三身份、subject、字节和逐项明确处分。旧作者不换署当前CLI P。真实47条声明均符合这一窄接口，没有需要任意祖先ID集合的对象。

结构化拼音应用必须保持锁定priorP中的完整N2，绑定当前唯一approved REND及实际verified analytical ENPR、合格中文正字法来源、准确source集合/属性/访问日、原作者、应用、非主张、定位与接触范围。不是凭非空数组或短说明放行；中文GB不因兼容成为专业英语整名见证。原无继承、literal/alias及legacy justification字符串路线的保护由原回归确认。

已读七个受影响包当前C/A完整主报告及必要结构，未重裁其文学结论。CULTURE/OTHER旧isolated-context A仍不被升级为有效历史接受；当前真实full-context A承担终裁的边界完整保留。实际读域和机械核查另见reading-scope.md，不冒称重读3355文学条目、全书或全部实际用途。

## 后续限制与复现

没有运行真实项目publicguard、完整QA或assemble，没有修订正式文件、旧冻稿、P/C/A、18绑定或命名选择。根合并后仍须按原冻结候选执行标准安装并保存真实完整candidate report；其他错误须由实际报告定位，本件不预签。

在本目录依次运行`run_tests_reproduction.py`、`independent_checks.py`，可复现测试与局部真实接口回放；`freeze_review.py`只核输入并生成本目录输出锁。结果见unit-tests.json、independent-extra-tests.json、independent-results.json，输入/输出身份以最终锁为准。止M3。
