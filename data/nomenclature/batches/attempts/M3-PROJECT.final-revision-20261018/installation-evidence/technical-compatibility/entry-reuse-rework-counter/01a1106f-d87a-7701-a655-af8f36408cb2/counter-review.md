建议采用本次有限返修，交根作技术 A；本稿不等于合入、安装验证或文学接受。未发现本次实际调用范围内需要返修的阻断缺陷。复用仍为可选减负，不作为其它文学 P/C 的前置。

独立技术 C：`01a1106f-d87a-7701-a655-af8f36408cb2`，取本 job 首条 `thread.started`。受审 P：`01a11055-dff6-7200-b7d9-b7146d4afc55`，亦核其首条身份记录。已完整读 P 的说明、helper、patch、10 项测试、结果和锁，以及首轮根 A 和原 C 的 F1—F3 审稿、复现代码与结果。P handoff 为 `FD65120131227D159971394108BAA3E1687549599660EC803B33ED744A53781F`；45 输入、5 输出均独立核符。当前入口沿宿主摘文，未重读入口页或历史。

对首轮问题的判断如下：

| 原问题 | 本轮结论和依据 |
|---|---|
| F1 普通回调自报 proof | 已修。patch 第 102 行固定调用真实 guard，第 120 行才构造 proof；报告成功、当前 critical、snapshot、代码及读集均核过。生产 API 无 validator/callback 工厂。失败会退出，中文分支排除复用，未引入递归。私有 seal 不是任意 Python 执行安全边界，本任务也不要求该能力。 |
| F2 当前语料和实际依赖 | 已修本轮所指缺口。critical 沿真实语料生成参数下传，未从 snapshot 回填；helper 第 107、152、180 行观测读文件／存在性／glob，第 278、306 行在 freeze 和每次复用前复查。正式 guard 所读路径与外层 M3 英文候选分开，无候选整表相等要求。依赖复查的 stat 边界见下段。 |
| F3 schema 降级绕开 | 已修。patch 第 38 行先处理 supplied proof，再进入无 proof 的 v2 严格分支；实际候选 manifest 对 schema=1、schema=null、stale、异路径均拒绝。 |

I/O 静态核查沿根 `require_m2_external_acceptance_for_m3` 第 7495 行：当前语料、中文 nomenclature／snapshot、gate／M1 以及 governance／M0 successor 上游证据的现行读取均走 Path 文件接口。根内命名调用闭包的 79 个函数及 I/O 位置列于 [boundary-results.json](boundary-results.json)，跨模块的 governance／recovery 调用另直接读代码确认；该清单是静态覆盖，不冒充实际全库读集。现行解释器 Python 3.13.7 的 `read_bytes`／`read_text` 经过 `Path.open`。recall 模块的浅层 glob 实现也已读；不能仅因模块被导入便声称本次真实 guard 动态走过它，更未把其旧 lru_cache 扩作通用缓存。本轮未发现当前入口中绕开这些接口的实际数据读取；以后新增后台读取、其它 I/O 或递归枚举不在本结论内。

包装器按当前调用每次新建、同步使用。独立实测正常文本／字节读取、缺失 open、RuntimeError／KeyboardInterrupt 均还原四个 Path 方法；不同收集器的嵌套进入被拒，外层仍继续跟踪；其它线程正常读不计入当前读集，另一捕获线程在外层退出后才进入并正确还原。未把同一收集器反复／递归使用或跨线程消费未关闭迭代器当作生产支持接口。当前 guard 不使用这些模式。

**stat 的内容漂移边界必须保留。** 普通编辑、删除、原子替换、缺失文件出现、捕获期间改写及 glob 成员增删／修改均实测拒绝。但在本机 Windows，用普通文件 API 同长度原位改写，再以 `os.utime` 恢复 mtime，文件身份、size、mtime、ctime 等整组签名可以相同，helper 会放行；不必假设恶意攻击者，保留元数据的工具也可能如此。它因此不是每包重新散列全部内容的等价证明，只适用于本次受控同步调用、期间无此类改写的既定使用范围。若运行环境出现此类写入，应保留严格入口，不扩建监控框架。另实测恢复目录 stat 后新增 `.jsonl`，完整浅层成员集合仍独立拒绝。详见补充结果；未声称抵御任意 Python 执行或提供原子文件系统快照。

实际验证分层如下：

- [review_probe.py](review_probe.py) 的 11 组独立断言通过，结果见 [verification-bounded.json](verification-bounded.json)。完整候选模块由 6 个精确 patch hunks 在内存导入；实际 manifest 使用合成 proof／guard 条件，四次复用均不再调用 guard，hash 与原协议相同。失败 guard 不产 proof，默认路径仍调用 guard 并传播拒绝；当前 critical 不同被拒。英文方案、英文 precedent 与 owner 晋升的内存候选可生成同协议 manifest，不代表完整候选 QA 或文学接受。未重复运行 P 的 10 项单测。
- 为核真实语料 I/O 包装兼容性，仅一次调用未改写的 `_current_corpus_for_assembly`，生成 2079 source units；捕获 project、底本、patch、issues 四文件，当前 critical 实得 `D7587CC49EF6DF29944F00F8FA821E2333D02A842CB28B13CF98A38037958D00`。这只是实际组件验证，真实全库 M2 guard 次数为 0。
- [boundary_probe.py](boundary_probe.py) 实跑上述两项 stat／glob 边界。`git apply --check` 通过，未应用差分。主复现 52 个明确保护文件前后 hash 一致，最终锁另复核；不声称全仓均逐文件检查。首启主脚本曾因本人夹具的 Windows 文本换行断言失败，发生在真实语料组件之前；改本人未交审夹具为明确 bytes 后第二次完整通过，未改 P 或根代码。

主体 `nomenclature_item_subject_sha256`、M3 batch subject、manifest 返回负载以及 `assemble_m3_naming_system` 的 AST 均未改变；artifact 的改动只有两项参数和透传。逐包 subject、英文项目／候选及 receipt 检查仍在。正式 assembly 的真实 M2 前置、完整包三收据集合、英文／canonical promotion、冻结中文比较、原子事务和写后核验均保留（根第 17054 行起）。没有用代码退出码替代这些判断。

未执行完整 `validate_nomenclature`、真实全库 M2 guard、正式装配或事务；未生成文学 receipt，也未安装候选。候选内存模块的 `__file__` 指根旧文件，所以当前测试不证明已安装代码自锁。内存 LF 规范化 hash 为 `08E66F0C0D44CC9007F04ED07BBF16E9C5CBD199EB0040E1E28526B0C9C580DD`，不能当作安装后原字节 hash。没有规模／性能基准。

根技术 A 若采用，安装后仅需一次只读有限集成，不重复十分钟入口：

1. 在新 Python 进程从正式安装路径导入，核 helper 原字节与本 P 一致、pipeline 正是本冻结差分，并记录安装后实际 code hash 元组；核正式资料仍为授权版本。
2. 在一个有限驱动中，以真实当前 corpus／critical、正式 snapshot 和原样的候选 capture 代码块调用**未替换的真实 guard 一次**。可抽取原样代码块驱动有限 manifest 检验；批次触发夹具必须标明，不能称完整 `validate_nomenclature` 已运行，更不能手造成功报告或把手造 proof 冒作真实成功。记录 guard 实际 valid／complete、projection、read-set 和退出后 Path 还原；freeze 及立即复用均须通过，所有真实数据读取必须落在已说明接口边界。
3. 同次真实 proof 对两个有限实际 item 集生成 manifest，核每次复用不再执行 guard、返回负载与未变协议一致、锁内文件及正式保护资料未变；无需再次走无 proof 的昂贵 guard。此处只通过已安装入口／复用集成，不宣称文学包或正式事务通过。若它失败，保持默认严格路径并局部处理实际失败，文学工作继续。

本 C 的建议无需生产代码再修；待根明确 A 后才能合入。所有实际输入及本 job 输出由 `handoff-locks.json` 锁定，宿主日志只提取身份记录，不锁运行中的整份 stdout／request。稿件冻结后结束。
