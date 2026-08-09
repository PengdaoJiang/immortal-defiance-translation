# 《仙逆》专业英译工程

本工作区采用“不可变中文基线 + 可审计修订层 + 稳定段落对齐 + 可重建检索/质检”的结构。目标语言已确认为英语，但全面翻译尚未启动。启动前依次完成：中文全文对齐与校勘、中文名词考据、英译命名设计、代表性试译与风格定稿。

## 当前文本层级

1. `仙逆.txt`：用户已审核去除作者附言后的中文基线，字节级冻结。
2. `data/editorial/patches.json`：经证据支持的中文修订，不直接改基线。
3. `build/zh-critical.txt`：应用已批准补丁后生成的翻译工作文本。
4. `build/corpus.sqlite3`：按卷、物理章节单元和稳定段落 ID 建立的中文全文检索库。
5. `translation/en/`：未来英文译文；必须与源段落 ID 对齐。

原文有 13 卷、2,079 个物理章节单元，显示章号最终到 2088。两个范围题头和六组本地重号／边界异常意味着“章号”不能作为数据库主键；流水线使用 `SU-000001` 形式的顺序稳定 ID。所有结构判断只依据本地中文文本及其内部一致性；外部平台目录和既有英译均被全面排除。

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
