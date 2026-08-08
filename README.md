# 《仙逆》专业英译工程

本工作区采用“不可变中文基线 + 可审计修订层 + 稳定段落对齐 + 可重建检索/质检”的结构。全面翻译尚未启动；当前阶段先完成中文清理、结构校勘、考据、术语和启动闸门。译文层暂按英语预配置，须由用户确认目标语言后才启动试译；中文底稿工程不受该选择影响。

## 当前文本层级

1. `仙逆.txt`：用户已审核去除作者附言后的中文基线，字节级冻结。
2. `data/editorial/patches.json`：经证据支持的中文修订，不直接改基线。
3. `build/zh-critical.txt`：应用已批准补丁后生成的翻译工作文本。
4. `build/corpus.sqlite3`：按卷、物理章节单元和稳定段落 ID 建立的中文全文检索库。
5. `translation/en/`：未来英文译文；必须与源段落 ID 对齐。

原文有 13 卷、2,079 个物理章节单元，显示章号最终到 2088。两个范围章和六处本地重号/边界异常意味着“章号”不能作为数据库主键；流水线使用 `SU-000001` 形式的顺序稳定 ID。四组重号已由起点一手目录确认，1373与1389另按版本异常登记，不能一概自动重编号。

## 常用命令

```powershell
python -X utf8 scripts/novel_pipeline.py doctor
python -X utf8 scripts/novel_pipeline.py build
python -X utf8 scripts/novel_pipeline.py audit
python -X utf8 scripts/novel_pipeline.py search "罗天星域" --limit 10
python -X utf8 scripts/novel_pipeline.py gate
python -X utf8 scripts/novel_pipeline.py translation-qa
python -X utf8 -m unittest discover -s tests -v
```

`build` 会校验基线哈希、应用补丁、切分卷章、生成段落对齐模板、建立 SQLite FTS5 检索库和审计报告。`translation-qa` 会检查译文单元的源哈希、状态和段落覆盖；任何锚点不匹配都会中止，不会产生“尽量修”的模糊结果。

## 关键入口

- 中文文本政策：`docs/editorial/source-policy.md`
- 英译风格基线：`docs/editorial/translation-style-guide.md`
- 术语与身份建模政策：`docs/editorial/termbase-policy.md`
- 前置工作闸门：`docs/workflow/pretranslation-gate.md`
- 初步考据与权利边界：`docs/research/baseline-research.md`
- 章节结构证据快照：`data/research/structure-evidence.tsv`
- 问题台账：`data/editorial/issues.tsv`
- 术语库与候选：`data/termbase/terms.tsv`、`data/termbase/candidates.tsv`
- 实体、别名与复杂关系：`data/termbase/entities.tsv`、`data/termbase/aliases.tsv`、`data/termbase/relations.tsv`
