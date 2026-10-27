# M3 保义正式投影候选

本job只生成当前目录内候选。启动身份来自本job首条 thread.started 记录：01a1146b-f3a2-7822-9f78-30c0504d40f6。这是机械投影制备身份，不是文学P/C/A身份，不签receipt。

## 当前前件与标准计算

- 当前M2入口本调用核验一次并通过：require_m2_external_acceptance_for_m3 返回 PASS。使用快照 data/editorial/m2-chinese-nomenclature-snapshot.json，Chinese projection 为 F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C，源版本为B571 B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0。
- 三包逐项调用标准 nomenclature_item_subject_sha256，并逐包调用 m3_n2n4_batch_subject_sha256。输入manifest按标准函数的canonical payload构造并调用 canonical_payload_sha256；为遵守单次当前M2核验，未再次调用会重跑该gate的输入wrapper，也没有伪造复用proof。
- 完整候选表在 candidate/；标准函数哈希结果在 standard-function-checks.json。

## 包状态

| 包 | 对象 | 精确selected REND | 差分 | 主要未决投影 |
|---|---:|---:|---|---|
| 0078 | 18 | 18 | items:18, name-analysis:18, rendering-candidates:18, english-precedents:14, sources:6, entities:10 | 5条ENPR英文词头含CJK；4处标题仍明确未决 |
| 0079 | 94 | 9 | 无安全正式表行可写 | 85项缺精确REND行；383P77未决 |
| 0080 | 280 | 279 | sources:4, name-analysis:252, rendering-candidates:163, english-precedents:440 | 1项REND行缺口；1594P35及跨包吕子浩接口保留 |

0078继承行号ENPR1712–1730、REND3452–3461、ENT0744–0753。五条CJK ENPR不复制到候选正式表，精确ID、source和field均列在 projection-gaps.json，留真正P确认。FORM-000201八极魔君及FORM-000552黑衣魔君绑定当前正式forms.tsv。2041条positive uses、115条exclusions、8个标题适配及4处未决标题通过完整锁文件/selector连接。

0079不消费旧机械交接的过期技术建议，也不造空壳候选行。可精确复用9个唯一未拒绝的既有REND行；其余所选英语逐项列出现有候选和缺失字段。28个owner空值不补TERM/ENT。14个form、共享构式、条件、猜测、声源、限制及完整路由继续连接原锁稿。383P77只保留有界未决状态。

0080为有明确Pinyin六项判断的选择生成REND候选；NAME英语字段只对decision明确指定标准Hanyu Pinyin的行更新。GB/T、LoC p.7、Meulenbeld和Bokenkamp依锁稿中的不同页码与访问限度投影到sources/ENPR，不以URL相同强行合并。487条delta、553条coverage observations（67条嵌套观察）和52个R06 candidate映射均仍连接原始锁文件。

源版本影响见 source-version-impact.json：只重锁SU-000169-P0097、SU-000289-P0026、SU-000298-P0025。D758仍表示原文学P读稿，当前span hash按B571正式manifest重新绑定；原猜测、条件、观察者/声源范围与自信程度不改写。

三个producer-candidate.json逐项记录M2/M3 subject、selected_rendering_id与实际candidate_ids，并附完整原文学item record与准确用法selector。无唯一精确行的selected ID为null，并有具体P缺口。owner-projection-inventory.jsonl只按中文精确形式列现有候选，不进行身份合并。

本候选须由真正文学P确认，之后由不同Codex任务ID执行独立双语C与明确A。全3318 active对象的正式M3事务和QA仍未完成；本job未运行全量m3-assemble，不宣称任何package accepted，也未启动M4、试译或全文翻译。
