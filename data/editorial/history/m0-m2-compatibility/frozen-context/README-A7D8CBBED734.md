# 《仙逆》文学英译项目

本项目的主体工作是中文通读、校勘、名词考据和文学英译，关注原作的语义、人物声音与叙事节奏。文本版本、段落对齐、检索和程序检查为这些工作提供辅助，不是项目成果本身。目标语言已确认为英语，但全面翻译尚未启动。启动前依次完成：中文全文对齐与校勘、中文名词考据、英译命名设计、代表性试译与风格定稿。

## 当前文本层级

1. `仙逆.txt`：用户已审核去除作者附言后的中文基线，字节级冻结。
2. `data/editorial/patches.json`：经证据支持的中文修订，不直接改基线。
3. `build/zh-critical.txt`：应用已批准补丁后生成的翻译工作文本。
4. `build/corpus.sqlite3`：按卷、物理章节单元和稳定段落 ID 建立的中文全文检索库。
5. `translation/en/`：未来英文译文；必须与源段落 ID 对齐。

原文有 13 卷、2,079 个物理章节单元，显示章号最终到 2088。两个范围题头和六组本地重号／边界异常意味着“章号”不能作为数据库主键；流水线使用 `SU-000001` 形式的顺序稳定 ID。所有结构判断只依据本地中文文本及其内部一致性；外部平台目录和既有英译均被全面排除。

## 当前授权与译前特化入口

2026-10-02，用户授权在本项目由专用任务推进[译前骨架特化 TP1—TP4](docs/research/translation-preparation/milestones.md)。它复用通用研究项目的方法，但只为《仙逆》英译筛选必要的前置信息；不把翻译取舍推广为其他文学／影视项目的共同目标。试验材料仍是候选，不替代正式文学验收。

2026-09-20 对原施工主任务的暂停继续有效。以下 M2 路线作为恢复施工后的入口留存，不是当前开工指令；TP5 仅在既有门禁允许后进入 M4，不自动恢复施工、英文命名或试译。

## 原施工恢复后的入口（2026-09-19 修订）

按 [路线修订与修正方案](docs/workflow/route-revision-20260919.md) 及 [续作交接](docs/workflow/continuation-20260919.md) 继续。当前首要节点是 **M2 反审证据修复**，不是批量生成裁定：部分最终反审文字没有跟上生产稿的语义修订，部分新增 N0 记录由生产稿改写模板形成。已落盘不等于独立反审完成；此前“4,943 条反审完成、零分歧”及约 78% 的文学验收进度不再作为现行依据。

保留有效中文成果与历史批次身份，先核对哪些旧链可复用、哪些必须重新核读，再完成 M2 项目裁定与冻结。M1/M2 各自全量通过后才进入 M3，M3 通过后才重做 M4。全书目标不变；文学关系决定工作包，代码负责证据完整性，不代替阅读和判断。

2026-09-20 用户进一步收敛 M2：本层为英译定名准备中文书外上游与文化参考，不建设剧情、人物或器物百科。书内核读只保留词形、词义、必要同指与使用边界；完整人物生平、器物流转／效力史、动机与战力细账不再是常规交付或阶段阻塞。旧研究留存，范围外余疑退出当前施工，不以清退冒充完成。具体执行见[名词考据的职责边界](docs/workflow/nomenclature-research.md#m2-的职责边界2026-09-20-收敛)。

## 常用命令

```powershell
python -X utf8 scripts/novel_pipeline.py doctor
python -X utf8 scripts/novel_pipeline.py build
python -X utf8 scripts/novel_pipeline.py audit
python -X utf8 scripts/novel_pipeline.py search "罗天星域" --limit 10
python -X utf8 scripts/novel_pipeline.py gate
python -X utf8 scripts/novel_pipeline.py chinese-qa
python -X utf8 scripts/novel_pipeline.py nomenclature-qa
python -X utf8 scripts/novel_pipeline.py translation-qa
python -X utf8 scripts/novel_pipeline.py milestones
# 未来在相应机器条件满足后：
python -X utf8 scripts/novel_pipeline.py freeze-stage M5
python -X utf8 scripts/novel_pipeline.py freeze-stage M6
python -X utf8 scripts/novel_pipeline.py master
python -X utf8 -m unittest discover -s tests -v
```

`build` 会校验基线哈希、应用补丁、切分卷章、生成中文审查模板、建立 SQLite FTS5 检索库和审计报告。`chinese-qa` 核验 2,093 个中文审查范围（前置文本、13 个卷题、2,079 个物理单元）的覆盖与 Codex 三任务裁定链；`nomenclature-qa` 分开报告 N0–N1 中文名词考据和 N2–N4 英译命名设计；`translation-qa` 留给将来的译文单元；`milestones` 显示完全由证据计算的 M0–M7 状态、进度与锁状态。达到 M5/M6 机器条件后，`freeze-stage` 生成可离线重放 QA 的完整阶段归档；M6 接受后，`master` 才能从当前全量获批目标树确定性生成三项本地主母版。冻结与生成命令不能替代 producer 的文学档案、独立 counter-review、adjudication 或 artifact lock。任何源哈希失配都会使依赖记录失效。

## 文学工作与代码边界

项目的权威文学成果是可读的中文校勘／考据档案、译稿、反审意见与裁定；代码只负责不可变身份、精确锚点、稳定 ID、覆盖、引用、哈希、阶段顺序、失效传播和可重建导出。它不裁定错字、词义源流、人物声音、英语措辞或译文优劣。所有文学接受均由三个真实且不同的 Codex 任务形成 producer → counter-reviewer → adjudicator 收据链，用户不承担生产、审核或签字工作。

SQLite 值得保留，但只作为可删除并从受控输入重建的中文语料检索／concordance 缓存：它关联卷、物理单元、稳定段落和全文命中，不是原文、考据结论、译名或审批的权威存储，也不得把查询频次回写成文学判断。当前治理迁移完成后停止预先扩建远期工程，代码只随 M1/M2 的真实工作出现明确完整性需求时增补。

### 当前施工的收敛要求

按用户“这是文学项目，收敛”的方向执行；这是既有治理边界内的工作安排，不新增验收层、配额或机器门槛。

- **按本阶段用途成组处理。** M2 优先按共享中文上游、词族和文化语义组织研究，书内关系只服务必要辨义；后续翻译才按实际场景需要使用人物与叙事材料。逐项结论仍可追踪，不把一个措辞修改扩成独立课题，也不为了凑数拆包。
- **实质论证写清，不重复抄账。** 保留关键原文锚、争点、理由及余疑。已有 manifest、收据和结构化载荷中的长哈希／输入清单以引用承接，不在多份正文和进度汇报中重复铺陈。合同必需元数据（含 producer subject、多输入 manifest）及 schema 必需字段照常保留，不另造一套索引系统。
- **补正集中，可信的未变部分继承。** 提交前把同包已发现问题一起处理；锁定后不回写旧稿，真实语义变更仍须独立反审和第三裁定，未变但旧审查不可信的内容也须实审。裁定清楚指出最终已受审的有效版本或组合及未决项，避免后继反复拼读多轮补丁才能知道结论；不因此增设一轮“汇总文学批准”。
- **先按职责清退，再收口必要工作。** 在途稿保全到安全点；仅为完整内部故事而开的续查不因“已开工”继续扩写。保留必要名物返工与文化研究，处理现阶段必要的登记／装配准备。全量覆盖不降低，未达 R2 或阶段门槛不擅自写正式表；也不为机械重包装要求重读未变内容。
- **当前交接只维护最新摘要。** 写清已定结论、未决争点与下一动作，详细证据指向原档案；历史原样保留，不再一层层追加“覆盖上条”的完整复述。向用户报告文学进展，不以脚本、文件或哈希数量冒充完成度。
- **代码只解眼前完整性问题。** 不预建远期框架，不把本次事故恢复的全局锁和特例推广为常规文学流程。优化不能删除历史证据、放松真实审查或绕过现有锁。

## 关键入口

- 中文文本政策：`docs/editorial/source-policy.md`
- 中文全文对齐：`docs/workflow/full-text-alignment.md`
- 英译风格基线：`docs/editorial/translation-style-guide.md`
- 项目品味档案：`docs/editorial/taste-profile.md`
- Codex-only 文学治理与机器边界：`docs/editorial/codex-governance.md`
- 中文名词考据与英译命名设计：`docs/workflow/nomenclature-research.md`
- 术语与身份建模政策：`docs/editorial/termbase-policy.md`
- 前置工作闸门：`docs/workflow/pretranslation-gate.md`
- 里程碑合同与状态语义：`docs/workflow/milestones.md`
- 正式翻译与卷级交付：`docs/workflow/translation-production.md`
- 初步考据与权利边界：`docs/research/baseline-research.md`
- 章节结构证据快照：`data/research/structure-evidence.tsv`
- 问题台账：`data/editorial/issues.tsv`
- 术语库与候选：`data/termbase/terms.tsv`、`data/termbase/candidates.tsv`
- 实体、别名与复杂关系：`data/termbase/entities.tsv`、`data/termbase/aliases.tsv`、`data/termbase/relations.tsv`
