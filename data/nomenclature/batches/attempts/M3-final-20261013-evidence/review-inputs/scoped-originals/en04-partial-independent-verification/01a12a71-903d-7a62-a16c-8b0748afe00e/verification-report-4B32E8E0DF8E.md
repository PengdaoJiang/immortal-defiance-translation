# EN04 机械表示独立核验

**结论范围：**核验已交付机械表示及隔离重放；不是文学 C/A、根端合并或正式接受。未重选词、未补标准字段、未分配标准 ID，也未写正式表或收据。

## 重放与锁

- 原生成器 prepare_m3_route.py SHA-256：5D3A2D4BE71A8A9EFA41940214944057AED26B49A6402A898409058FB2A8C0D7；job-01 内副本逐字一致。只运行副本，输出写入本 job 的 build/candidate-delivery/。
- 源 handoff-locks.json SHA-256：BCF9E968BA72FB041C25BE7A23AC4A51EC238F19AFD861C0129DCD9591A3A89C，与给定 BCF9… 一致；其中 **73 个输入锁全部吻合**，ED03/ 12 条别名均按 ED03 candidate-delivery 解析并验证；四个 ED03 基底锁也全部吻合。
- 源交付 **120 项输出锁**均与源目录一致。隔离重放比较为 **119 项逐字一致**，另有 1 项 early-focused-check.json 仅 JSON 对象键序变化：差异限于 checks/1/detail/gaps 的键序，排序后的 JSON 内容相同，列表顺序与值均相同；没有输出相对路径差异。

逐文件比较和输入锁结果见 replay-comparison.json；哈希清单见 verification-locks.json。

## 范围与表示

- 644 项：places 369、materials 146、formations 78、measures 18、Wang Lin 15、0078 18。
- 509 个本地键与 135 条继承行并集覆盖 644 项；没有新 REND ID。509 项分布为 498 个无精确旧行、7 个同形历史行已拒绝、4 个单字段多表达限制。4 个受限值完整保留、不拆分；其他含斜线的已选表达也未拆写。
- 85 个现存 FORM 行与 ED03 基底逐行相同（places 55、formations 13、materials 9、0078 2、Wang Lin 5、measures 1）；未新增 FORM ID。
- 509/509 的 P 源文件哈希与行锚、当前有效 P 副本中的完整逐字记录、A 文件哈希均核对通过；选择投影源的 509 个哈希均吻合，494 个数字行号有效，15 个 inherited-selection 定位均由对应 places A 行支撑。508 项英语值与其完整有效 P 记录一致；唯一差异 NOM-003126 被明确保留给根端，不视为已落地。
- 现存 item-bound ENPR 关联 237 条；282 项没有既存 ENPR 行。此计数仅说明输入关联状态，不作文学证据缺失判断。

## 用法与 after 载荷

- places：182 个操作、175 条实际 use；A 的 175 条 use 记录与交付逐值相同。
- materials：10 个有效替换；4 个历史 retirements 未应用。
- formations：21 个精确操作、3,175 条 surface-use。
- measures：18 个 use-row override、3 个 base-map override、3 个 prose span。
- Wang Lin：51 条 late-A use-after。
- 0078：2,041 条 effective-use；producer candidate 与两份 diff 一并从 ED03 原件逐字复制（四项源/副本哈希均吻合）。

版本锚 SU-001518-P0010 与 SU-001537-P0030 已对照当前 build/zh-critical.txt（D9A4…）及 paragraph manifest（EBE4…）：两段在清洁文本中各出现一次，段落哈希和 manifest 记录吻合；对应 places A delta 的操作 5、6 也逐一匹配其 P 文件哈希、行锚和 after 值。1518 的 A08 有条件命名仅在中文边界修补安装后生效；PATCH-M3-1518P10-BOUNDARY-0001 已在当前 manifest/patch log 安装。1537 的 A07 明确保留“似”与原因，并要求不给比例、不写合作；after 为“held partly by our side and partly by those cultivators of the Primordial Starfield”，不表成一半一半。

## 三份交根接口

- **NOM-003126：**本地值仍为 Temple of Green Demon Scorpion；锁定 P 与 places A 回指 AY/job-02/producer.md:441，选定形为 the Temple of the Green Demon Scorpion，另有当地短式 the Green Demon Temple。差异按原值保留并交根局部协调，报告不代选、不称已落地。
- **NOM-001389 / 0079：**接口保留 ED03 的 Celestial Venerable’s Nie Trials → proposed REND-004319 旧投影，以及锁定 BX delta 的 7 个精确字段（40–43、45–47）转为 Heavenly Venerable’s Nie Trials。NOM-001390 的 after 值依此新词头。本交付不改 0079，也不据接口声称所有消费者已一致。
- **NOM-000813 / ENT-0348：**旧夜无忧行仅作退休历史定位；现行 NOM-000813 无 owner，活动身份为 NOM-000514 → ENT-0199（Ye Wuyou，SU-000409）。四条 item/entity 行与 ED03 相同；未改人物或组织表。

## 未完边界

仍未完成根端合并、标准 ID 分配、全管线验证、M2 后继接受及最终版本绑定；缺失的 strategy/register 等标准字段保持未补。旧 B571/D82B 见证限度不变。源 handoff 的 formal_acceptance 为空、new_standard_ids 为空；本报告不改变该状态。无 ENPR 行不等于文学缺证，NOM-001389 接口也不等于 0079 全体消费者一致。
