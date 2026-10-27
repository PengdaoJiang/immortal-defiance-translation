# M2 有限抽查政策最小适配：独立技术反审

2026-10-04。C 为 `01a0b8cd-4168-7bb2-a7fd-afa33b150d85`；P 为 `01a102c7-f463-72f3-88fc-018d058ffd45`，三段文学验收之外的独立技术检查，不是 M0/M1 重签或 M2 文学接受。

## 受审锁定组合

本 C 核验 `build/cli-construction/resume-m2-bounded-review-technical-20261004-a/job-02/freeze-manifest.json` 全部列项实际字节及十个当前正式输入锁一致。完整阅读 technical.md（`39AD07D4C99F3B2856A0503E84D7FE2FD36A29E43B18D7F47A39891F4BB14964`）、change-manifest、两个生产模块的全部差异、新增完整测试、schema 与旧测试路径差异、候选兼容证明及其实际执行函数、P JSON 和只读探针。P JSON 为 `FF12D4E395132C3BC8FFFCDD2DDD1DF38A87EAE5FED511BA71BE464A129B19CB`，subject 为 `BBE912D5DE2EF75FD3FA91D5D04B323ECE7EF3501FF37E74E3E4E1530B873BA4`。

## 判断

1. P 继续绑定全池；C/A 只对实际检查的负向输入记载覆盖，且集合必须一致。所有正向 reuse/new-research 和身份改变必须全部受审；未知、重复、错锁、不通过或漏必审项均拒绝。没有随机比例硬指标，也没有让未读负向输入伪装通过的自动补行。
2. identity_change 显式声明补足程序不能理解语义的边界；两份原有 witness 另行捕获字形、kind、重定向、移除与退并。false 不豁免这些变化。以组为原子，某组包含实质改变就必须整组受审；实际装配宜把不同审查范围分组，不因此另建逐项门槛。该技术检查不保证文学声明从未漏报。
3. 固定旧证明 C8CDA… 原字节保留，唯一政策增量是 AGENTS after 锁；原 M0 操作基点、其他 transition、milestone DAG、核心用途/语言/底本均保持。新旧两组技术 P/C 同时受锁定检查，历史文学收据仍解析原主体，没有用新技术身份顶替历史人选。
4. 从现有 manifest／compatibility 两根纳入所指本地文件的实际字节，避免只锁引用字符串而漏失下游变动；路径限制仓库内、去重防环，缺失或畸形仍使缓存失效并由原校验拒绝。该改动是缓存依赖补全，不是新的证据架构。

## 独立复验与明确范围

C 在冻结 candidate 工作树独立执行 `python -B -X utf8 -m unittest discover -s tests -p test_m2_*.py -v`，48 项通过，4.308 秒，退出 0。覆盖实际抽查集合、所有正向/身份组、错锁/重复/未知输入、缓存依赖、保留旧证明及旧 C、新 C 缺失和 M3 仍受正式 M1/M2 约束；不是整库回归或全池文学审理。P 自报的中间失败保持原记录。

本 C 对上述确切代码、契约和候选技术承接组合给出 **verified-technical-only**，可受控采用。当前候选只有 P，故缺独立 C 的拒绝仍是正确行为；采用须追加本 C 的独立 JSON，与 P 同 subject 且锁定 P 输出。实际正式入口的完整承接、M0/M1 状态及 registry 原字节保持，须在追加真实 C 后运行只读探针和标准复验，另存运行结果，不预报成功。采用仅 change-manifest 列出的文件，不覆盖测试支撑 AGENTS、milestones、pipeline_governance 或 m2_recall_projection；不触及底本、补丁、正式文学表或收据。

此结论不接受任何 M2 条目、背景联系或 PROJECT，不将 48 项测试等同于 M2 完成。旧证明和两组技术锁稿均保持可追溯；文学研究继续独立开展。
