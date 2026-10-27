# 计都中文三字段的完整 M2 候选交接

主任务 `/root` 仅作机械准备。三个中文后值已获局部真实 P/C/A 接受；此处把它们接入完整现行 M2 候选，等待原文学 P 确认准确字节，再由互异 C/A 审理。没有签发新收据、运行正式 dry-run 或安装，M2/M3/M4 正式状态未变。

## 准确候选

- `candidate-root/` 是完整候选；`PROJECT-input-manifest.json` 为待 P 确认的规范输入，SHA-256 `AAC721A1B3D9739E7DCD02698E81E1EEECF3D6D98104F5755931123A2C30FB8E`。
- `output-locks.json` 为机械文件锁，SHA-256 `0F5E9278CC07073FB290C8333A71E65D029F7C86792B2D6E87EEAB3A2004C0FF`。它不是文学签名；P 必须明确确认该锁和准确规范输入。
- 标准计算 subject：`233F455B5F6CF1BB660932D971C1F2EE513F601F42D701149948264412EE45CB`；中文投影：`F757B30DBBD0E50B8EC399FB507973D3BEE32F7EB00CBFC68075F59F47958D6C`；screening：`A63AE9ADB0353F651272DC0116D3D6BB387C5416A77B1D8A00DCC367DB3FA321`。
- `mechanical-check.json`：`0682C4E7F9EC1BDC3E4C8CCC12C07B6A678B74776C787A0CA3653F90E47A82EA`。完整标准报告在 `standard-Chinese-validation-full-report.json`，不是正式接受报告。

## 文学实值与继承边界

仅接既裁 items1444／1445 的 notes 和 NAME-001275.literal_elements，准确 before/after 来自原 P 的 `jidu-chinese-carryover-20261018/exact-chinese-field-delta.jsonl`，SHA `64ACB857837404C717D043162BB07F1AE7E2111CA4AE52438982277652544358`。真正 A 为 `D54142A5245899EE1456911C3C8B589EBE570890527DA4BB7169EF74A14FFDEC`；当地声音、同行关系、首见未知与后出披露全部按该完整链继承。

2156 个 screening 组记录逐条同值，含已正确的 M391-0017 和 M391-0099。只把 screening 顶层 prior 指向当前 captured M2 的准确历史原件，不改变组、成员、证据或 checked 集合。旧 C/A 实际有 1566 组判断，剩余组并不因此获得“重新实读／全体反审”的声明。`PROJECT-old-C-A-exact-inheritance-map.jsonl` 保留每组完整当前记录及旧 C/A 完整记录，未查项旧记录为空；这是继承材料，不是机器作新文学接受。

`PROJECT-119-complete-current-responsibility-records.jsonl` 给出13条 origin 与106条 NAME的完整前后值，仅拟将治理引用7004→7401、7005→7402。其未变实值与原证据、声源、条件、实际用途和限制须由真实新 P/C/A 明确承担，不重新研究119项。NAME1275的新中文不藏进“未变119条”责任中，必须独立明确承接此前准确局部 A。

NAME 候选1299行采用“当前中文＋原 M2 见证的英文占位三字段”。受控安装只接入获裁中文和真实治理引用，正式现有 `pinyin_form/recommended_strategy/status` 三字段来自准确前态 M3，不由整份 M2 见证覆盖。NAME1276完整安装后行不变；现有 ENPR、REND、M3包声明、owner与所有术语表也不变。这里没有 Ketu 等新英文命名生产，它们在另一个真正文学后继中处理。

## 当前诊断及实际前态

标准中文筛查有效，3802输入、2156组；总报告尚为 invalid。132 条诊断精确为13条 origin各两条“预留P收据未知／不是该项M2生产者”加106条 NAME的“预留C未知”。这只是新7401／7402尚未实际签发的后果，不是允许跳过真正新链。正式 dry-run 尚未运行，完整 PROJECT A 和准确最终登记也未生成。

现有24份正式前态文件完整保存在 `before/`，由规范输入的 `accepted_successor.predecessor_files` 精确锁定。原 captured M2 `4D4DC08565F74F1E07C38214E16FADFD005F968DC0DD60CC5DE67DEEF9DD5418` 已原字节归入现有 `data/editorial/history/`；没有伪造 stale 前态。诊断候选登记只关闭原 M2 PROJECT、M3 PROJECT和M4两链共12行，不新增任何收据；`PROJECT-registry-lifecycle-only.json` 如实说明。最终登记须由主任务依据实际新链另行组成，不能用诊断登记安装。

## 原有效责任与实际确认

旧 P 是 `data/nomenclature/discovery/m2-canglong-2146-successor-20261015.producer.json`，SHA `15DA598EF6BAD6B3043761E7ECD0DB3A64AE9AAD9F23A522F25FC858E12D367B`。

旧 C 是 `data/nomenclature/discovery/attempts/m2-canglong-2146-successor-20261015-counter/counter-review.json`，SHA `DB2497FB41010C816A27E995903AD4F5E789D86014331914405B32897B4652A6`；同目录 `review.md` 保留其实际完整解释。

旧 A 是 `data/nomenclature/discovery/attempts/m2-canglong-2146-successor-20261015-adjudication/adjudication.json`，SHA `2597E754C0A3F4E11D6D0A932054CA56193390D5A32A45F39CB50E510EC7D61E`；实际可读解释按其锁定引用读取。继承这些未变有效判断，不重读全部历史研究，也不重开 TP/N0。

实际 P `/root/m3_final_four_repairs_c_20261018` 确认后，沿现有 schema_version=2、stage=M2、scope_id=PROJECT 生产准确 JSON 和可读说明，锁本规范输入、候选目录、输出锁、subject、projection、screening、prior及真实继承范围。候选根使用本目录下 `candidate-root` 的仓库相对字符串，不是未来路径。应明确确认 stage-owned NAME拼接和24个准确前态，以及119治理承接；不得把机械作者误署为文学作者。

原唯一出口只预留7401／7402／7403，分别对应真实P、独立C和真正A；本说明不签它们。主任务会将实际确认的文件原字节放到现有 `data/nomenclature/discovery/attempts/m2-ketu-successor-20261018/`，再按既有收据合同处理。新 C/A须审准确完整链、继承1566组原判断和未变checked集合，不能用本说明代替真正结论。

标准代码 v1 的独立技术核验尚在进行，代码准确版本与限制见同级上游 `m2-successor-implementation/handoff-v1.md`。本候选通过该实现的只读候选验证形成，不充作代码独立通过或未来正式安装证明。重现入口是该目录的 `prepare-jidu-candidate.py`，它拒覆盖已准备目录；需要新版本时由主任务另行明确准备。
