已在本job目录交付N4实际用法底稿，任务身份取自本job的`thread.started`：`01a10fc8-75c1-7751-bff0-ef7cccc21a13`。

**范围与边界：**锁定276项、310个称名表面，共生成85,278条候选映射。已裁定378处具体位置，涉及778条item映射；这不是全量审读。129个章节标题映射、1处卷前说明命中及大多数正文候选仍未裁定，产物明确标为**部分、未接受**。

底稿记录了六组同形称名的身份区分与当地称呼功能，并报告两项待根处理的问题：`NOM-001622`在`SU-001607-P0005`出现`周瑾／周进`异字；王林假名`许木`有书内依据但未列入正式形式表，437处命中中尚有413处未读。我没有修改正式中文表或文本，也没有提出英文名。

**产物**

- [use-review.md](/./build/cli-construction/m3-han-names-uses-20261006-b/job-01/use-review.md)：阅读判断、证据限制和未读边界。
- [use-candidates.jsonl](/./build/cli-construction/m3-han-names-uses-20261006-b/job-01/use-candidates.jsonl)：逐item、表面、锚点和字符位置的完整候选映射。
- [naming-issues.json](/./build/cli-construction/m3-han-names-uses-20261006-b/job-01/naming-issues.json)：两项具体命名问题及影响。
- [m2-selected-claims.jsonl](/./build/cli-construction/m3-han-names-uses-20261006-b/job-01/m2-selected-claims.jsonl)：仅本范围选中的4条M2 claims及来源键、定位、访问日期和来源记录。
- [handoff-locks.json](/./build/cli-construction/m3-han-names-uses-20261006-b/job-01/handoff-locks.json)：输入与产物锁、计数和部分状态。
- [rebuild_use_candidates.py](/./build/cli-construction/m3-han-names-uses-20261006-b/job-01/rebuild_use_candidates.py)：从job目录运行`py -3 .\rebuild_use_candidates.py`可重建索引和锁。

重建成功，8项产物哈希核对通过。首轮诊断曾短暂输出旧termbase英语列；之后未使用或带入判断，交付物不含英语候选。