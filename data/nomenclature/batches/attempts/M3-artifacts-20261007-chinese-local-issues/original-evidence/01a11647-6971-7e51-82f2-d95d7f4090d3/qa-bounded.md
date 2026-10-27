# 有界只读 QA

**责任边界：** QA仅检查本份P提案的版本、字段精确性、段落锚和文件边界；不执行C/A、不判accepted，也不跑项目测试套件。

## 结果

- `proposed-local-repair.json` 可解析；状态明确为 `producer-proposal-only-not-counter-reviewed-not-adjudicated-not-accepted`，含12条notes差分和7条M3局部挂接建议。
- 12条每个 `old_value` 均与当前 `data/nomenclature/items.tsv` 对应 `item_id` 的 `notes` 字段逐字一致；拟改承载仅此12个notes字段。
- 12条差分引用的全部B571锚均出现在 `source-read-scope.json`；该清单包含14个限定主题组、147个段落。每个段落正文SHA-256均与清单内 `critical_sha256` 相符；段落清单本身及B571读本输入哈希、字节数与提案锁定值相符。
- 当前 `data/nomenclature/items.tsv`、`forms.tsv`、`chinese-origins.tsv`、`dossiers.tsv`、M2快照及 `build/zh-critical.txt` 的实际SHA-256/字节数逐一复核，均匹配开始读取时锁定值；没有正式表、快照或源文改动。冻结M2 claim只作M3本地证据补挂建议，未改 claim、receipt、snapshot或版本。
- B571锚读取限器物任务列出的局部冲突和不改项；未扫全书另找候选，未重读W/AY/C的316项完整稿。C、根A文件哈希按本份派单逐一核实。接受后继 `data/nomenclature/batches/attempts/M3-artifacts-20261007-local-final/adjudication.md`（SHA-256 `2BBB1153F4F90F1C04DF3EB8B3B84398D6D74D6361275B64B81ADE3E1B080F99`）只处理NOM-001107/R1与NOM-002309/R2，与本稿目标不重叠。
- 点仙笔身份核验已回到连续原文：608P8–14小矮老者持笔施符、P47–50王林追笔；610P5–6许立国追回，P31老者自报黄玉，P33–34称自废弃洞府所得；611P1及P11–12另载青霜父亲自述及王林推断。现注“贪狼所得”的排他说法因此不成立。
- 369P16显示魂幡与禁幡制作玉简分别问答并指向不同去处；此项对根A合并说法形成有界异议。373P54与404P4仅按各自紧邻文字挂接，不据此作全局合并。源字保持原样，无窄补丁。
- 四项指定不改结果：魂魔舟现注未把幻中九层写成真实布局；傀儡/人傀现注保留晚揭时点；七魔针现注不声称已毁；FORM-000183、000123、000124、000216、000217均保持原值。
- 未创建英语候选、外部来源、M2新版本、正式表ID或收据；没有写入 `prompt.txt`、`request.json`、stdout/stderr或 `result.md`。

## 仍待主任务处理

独立反审与根裁定尚未发生。主任务应审阅精确notes差分、无正式ID的局部形式/声源挂接及369P16这一窄异议；本稿不替任何未来字节预签、不据本QA宣称对象或M3接受。

