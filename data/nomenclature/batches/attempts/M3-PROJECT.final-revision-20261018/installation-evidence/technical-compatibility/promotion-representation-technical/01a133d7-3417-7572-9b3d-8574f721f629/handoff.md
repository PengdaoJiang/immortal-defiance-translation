本 job 已完成必要技术表示候选，未安装、未作文学 P/C/A、未写正式收据，未改变任何对象编号或接受状态。真实执行身份为 `01a133d7-3417-7572-9b3d-8574f721f629`，只取本 job `stdout.jsonl` 第一条 `thread.started.thread_id`；不是 owner、继承环境 ID 或原文学 P 身份。派单模型为 GPT-6.1 Sol/xhigh。

交付入口为 `pipeline.patch`、`termbase-policy.patch`；对应完整候选在 `candidate/scripts/novel_pipeline.py` 与 `candidate/docs/editorial/termbase-policy.md`。正式 pipeline 基底 SHA 为 `C1C084B790F4A75990EFA5B9AAC39B3918BD85D989605A63E6317FBB35F87750`，候选 SHA 为 `F1772427E1CC6EF3E264C450A4577437926AA72D357C7B51A08AF524D65B7B0E`。仅增一个绑定核验 helper、增量修改现有 `validate_m3_n2n4_batch_artifacts` 和 `validate_nomenclature` 两函数；207个其他顶层函数／类的原始字节锁及四个未改支持模块锁见 `unchanged-code-locks.json`。完整基底副本在 `baseline/`。两份 patch 已在隔离 baseline 通过实际 `git apply --check --verbose`。

候选路径如何成立：

- 原字面相同、既有 alias、中文 term variant 晋升路径逐行保留。没有准确声明的大小写差异继续失败；没有英文 term variant 列假设、casefold、近似、词形变换或47项 allowlist。
- 可选 `item_records[].n4_system_review.promotion_representation` 使用原P提案字段名；准确核 item ID、selected approved REND ID／英文、canonical owner ID、双方中文、owner 英文及 producer task ID。owner 必须唯一、approved，且存在于其 TERM／ENT 类型对应表。原完整入口的 category 兼容校验继续执行，不另建文学种类本体。
- `relation`、`literary_reason`、`conditions_and_limits` 必须明确承载；只核它们存在且为非空文字，不设枚举、额外字数、字段数量或质量分数。evidence 沿已有 `_m2_locked_reference` 路径／哈希校验，允许原样保留 locators。内容是否准确充分仍交真实文学 P/C/A。
- 标准 P/C/A artifact 核验全包成功后，才返回逐 item 声明。声明被 producer 完整输出字节锁住；核当前 package／item subject、C→P 和 A→C 精确版本、独立任务、accepted A、各输出当前字节、链 input 哈希。声明所在 producer 不改现有 subject 算法，也不重写 M2 投影。
- 为防直接调用者伪填收据字典，artifact 函数新增可选 `receipt_path` 参数，默认为现有正式 registry；核这三行与该实际 registry 的全部既有字段一致。标准外层调用传入其实际 receipt_path。此处只是同一 registry 的绑定补核，不创建新接受层或另跑全 registry 文学审读。
- `validate_nomenclature` 仅在本次调用自己验证的 accepted package 分支内收集声明，再供 canonical promotion 使用；没有调用方 override 参数。报告新增 `accepted_promotion_representations`，保留原声明及 batch、三收据 ID、producer 输出 SHA、dossier 路径、item subject，方便核验者定位完整链。该报告字段本身不能授权或被倒灌作接受依据。

实际测试结果见 `qa.json` 与 `test-results.txt`：16个针对性测试和4个现有回归方法全部通过。针对性测试执行真实 `validate_nomenclature → registry/chain → 标准 P/C/A artifacts → canonical promotion` 调用链，包含 TERM／ENT 正例、原字面／alias／variant 正例、双方中英文与 ID 漂移、未 approved／错误表类型／重复 owner、REND 漂移／重复／未 approved、缺链／旧链／错 subject／非独立身份／非 accepted A、草稿与跨 item 挪用、关系／条件／理由缺失、证据漂移／逃逸、调用方伪填收据及未声明的 case 差。原回归方法正文未改，执行时只替换为候选模块与隔离 ROOT，并为其无需 corpus 的方法提供测试锚点。

测试的 M2 正向输入是明确的 synthetic schema-1 fixture；它故意没有外围 M2/N0 接受链，整个 fixture 项目不 valid／不 English complete。另有 schema-2 缺接受的负例真实执行现有 guard 并拒绝；没有 mock 正式 M2 guard、伪造 reuse proof 或宣称当前正式 M2 通过。正式安装后当前 M2 入口和实际最终数据的完整 QA 仍须主任务独立真跑。

原culture P的45项 after 已逐项读入，所有中英文、关系、理由、限制和证据保持输入原值。对 v3 对照表的45项精确绑定／证据 hash 检查均无错误；`qa.json` 明确把这列为只读载体兼容检查，没有构造真实 P/C/A 或把45项置 accepted。标准 v2 producer 只用于 JSON 形状检查。species 53／138尚未收到真实说明，未替它们构造声明；通用接口的 ENT／TERM 支持由明确 synthetic 测试证明。原P全文输出锁 `F3A6B3C031AA8C35BA6A38F290B8539FA80DC5202BA3ECF9E68EA30F1BAEC7C6` 与 v3 输出锁 `04E011FF4694F89BB637D23CCE02E6E068CF4A9D550F1E2E487BE60BDDAAB8ED` 保持不变。

29份直接有效输入锁在 `input-locks.json`；原P input/output及 v3 output 清单中的8／4／46项曾逐一核 SHA，无差异，未据此宣称读审全部附件。最终输出锁在 `output-locks.json`。宿主文件没有改写，正式 scripts/docs/data、原稿、全表、编号、收据均未改。

独立复核可从本 job 执行 `python -B -X utf8 -m unittest discover -s candidate/tests -p test_promotion_representation.py -v`。`run_checks.py` 可在同层级隔离副本重做4个回归方法、45项绑定检查与 patch 生成；它会生成该副本的测试日志、QA、输入锁和 patches，不应在已冻结交付目录覆盖这些产物。

后续仍由唯一 Astra 出口等值物化原P声明，再交同一P准确确认最终输出，随后真实独立C/A审完整后继。主任务独占正式技术安装与写入，并在同一最终准确版本上真跑现有 M2 和 M3 检查。这个 job 没有触及 M4／试译／全文翻译，也没有派生辅助或改变接受质量与 authority。
