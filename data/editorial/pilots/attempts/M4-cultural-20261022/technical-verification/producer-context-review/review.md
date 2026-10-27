# Producer context 窄兼容：独立技术核验

核验者 `/root/m3_final_delivery_verification_sol`，实际 GPT-6.1 Sol/xhigh。**本次窄核通过。** 只允许 producer 如实记录 full-context 或 isolated-context；blind/unknown 仍拒，A 仍必须 full-context，身份互异、哈希和 chain 约束未放松。

## 准确版本及依据

完整核 29B559D8→`13B90C17F581B92AD17D927AD70590365A3F850FEC94D0D9315BD4375C80FEF6` 的生产代码窄 diff，以及 E3CE3834→`D105872978B12D4D6D8C0C8AA37C9A6831539CDB9D6AA4234F0C4AD04195D5BE` 的测试 diff。AST 仅 `validate_task_receipts` 一函数变化；具体只改 producer context 角色分支。准确 before、被审副本及 diff 均锁定。

核读 schema 的 context/角色/链合同及章程的上下文策略。full-context 是适用于综合生产的策略，并非要求伪称继承派单者会话；schema 允许实际策略记录。此修正与有界受控输入的 producer 实际 isolated 声明相容，不把 isolated 视为读证据充分或文学质量的机器证明。真实锁定 P/C/A 内容及 context 原值不改。

## 实际候选与检查

使用根声明澄清 notes 后的准确候选登记 SHA256 `F6C6E387C0A8137FFE763B9BF4D8633DA860492A78173CF7728B42D8FC1FAACE`。当前标准治理登记检查 valid=true，3572 行，errors=[]。真实 7401/7402/7403 的三角色 task ID 互异，context 分别 isolated/isolated/full；逐件核 dossier hash、JSON task/context/subject、P 输入 manifest 哈希及 P→C→A 两条精确 hash edge。完整 chain 检查 errors=[]，subject 为 `233F455B5F6CF1BB660932D971C1F2EE513F601F42D701149948264412EE45CB`。P 字节仍 `6F656BB2708A0FCEF7547397FF58DA4D957FF4ADBD648BFAB9B7F439A7BA101B`。

**6/6 独立检查通过**，完整日志和结果在 `independent-tests.log` / `independent-results.json`：

- 精确改前模块检查同一实际候选，仅有一个 producer must use full-context 错误，复现真实阻塞。
- 私有 TSV 副本中 P 坏输出 hash、C/A 坏输入 hash 全拒；P blind/unknown 和 A isolated/blind/unknown 全拒。
- 任意两角色共用 task ID 均被完整 chain 检查拒绝。注册表语法检查本身允许 canonical 重复身份，因此必须保留后续 chain 检查，不能只拿 registry valid 当接受。

另独立重跑治理模块 **19/19 回归通过**，见 `governance-regression.log/.json`。仅将测试 ROOT 与其独立 pipeline 工作区 ROOT 改指本目录私有 fixture-workspace，使全部临时文件留在 build；没有 mock validator 或返回值。真实候选检查始终使用真实工作区和真实 dossier。运行时为 `[historical staging]/nlp-py313/Scripts/python.exe`，禁写 bytecode。

首轮私有 harness 因 before 文件的非 .py 后缀未自动找到 loader，在任何测试前退出；已显式 SourceFileLoader 载入同字节原件，错误记录保留。未据此改变产品、收据或期望。

## 限制与安全停点

本次只有收据数据合同与链式绑定检查，不做文学复审，也不独立证明 task ID 的历史运行存在性；真实身份沿主任务冻结运行记录继承，不把 canonical 正则当身份证明。未运行 CLI 全预演、M2/M3/rules 全套、nomenclature QA、guard、build 或安装；真实 M2 后继能否装配仍由标准实际预演与受控事务负责。

正式 AGENTS、registry、M2/M3 snapshots、pilot/style/gate、被审治理代码，以及候选登记和真实三稿共 12 件检查前后哈希全同。只写本目录私有测试、负例及结果，不改 formal、候选或历史 context。19 件直接输入和所有本目录输出准确锁定；到此安全停止，不启动 M5。
