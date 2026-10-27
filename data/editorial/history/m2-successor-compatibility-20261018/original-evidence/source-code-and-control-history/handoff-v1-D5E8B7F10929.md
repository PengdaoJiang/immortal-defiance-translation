# 计都中文回代的标准事务候选

主任务 `/root` 负责本次机械实现；文学结论来自真实独立P/C/A。此候选未独立技术接受、未运行正式装配、未改变正式命名或控制状态。

## 准确版本

- `scripts/novel_pipeline.py`：`6F9F9631B5DE21E82640CA39B7ED47008205486572547C5E0B889891C59FF2A0`。
- `tests/test_m2_accepted_successor.py`：`CB7F7A470BCB2B94E74DDFCF2155C23CAACF0B563A14E594EFB18CCFD42F96BE`。
- 未改的 `tests/test_m3_successor.py`：`BC2B23E58BB7983A64FE15F2966D6E085C90F7550BC0FE66A35404A52E325902`。
- 改前脚本准确原件在本目录 `before/novel_pipeline.py`，`5C9F6B5622510A5EFE3111EC9DD337F8C11A672A715F03472EBC4D84FBC76DD1`。它包含先前已通过的M3后继v2，不以Git基线混入本轮外的用户改动。

## 实现边界

现有 `m2-repair-assemble --accepted-successor` 增加默认关闭的v2分支。实际检查现行M2/M3及适用M4接受前态；完整登记只能准确关闭这四条依赖链并追加真实新M2 PROJECT三收据，既有M3包不关闭。仍需完整中文QA与真实PROJECT链，参数本身不构成接受。

新M2 P沿已有 `input_manifest` 和 `candidate_output_locks` 签完整候选。`input_manifest.accepted_successor` 中的 `predecessor_files` 为 `{formal_path,path,sha256}` 列表，精确覆盖 `_m2_successor_formal_paths()`；path指可保留的准确旧字节。另明确签 `preserved_name_english_fields=[pinyin_form,recommended_strategy,status]`。这只是既有字节责任绑定，不是新增文学审理表。候选最终收据不锁进自身P输入，避免签名循环。

NAME候选用“新中文＋原M2英文占位值”；事务只将中文及真实治理引用接入正式表，保留前态M3英文三字段。默认M2 NAME视图仍拒中文漂移；只读候选验证的内部参数仅可保全真正已接受的现有英文，拒新ENPR/REND、英文NAME、M3字段／包声明或成员变动。中文候选许可不授予安装权限。

同一次可回滚事务归档旧M3／pilot／style准确字节并令其stale，保留已被新P签入且以哈希命名的旧M2原件，更新M2锁及下游gate。原M0/M1和所有未授权字节不变，正式与候选输入在提交前再次比对。旧M2原件可在P签署前安全归档，不伪造stale前态。

M3后继识别新M2真实P所签的准确失效结果，不放行任意stale。当前M2 guard仍运行；未变包只在原三收据逐字段不变、原完整manifest／逐项输入与共享中文组及所涉来源未变时保留原input hash。完整当前M3主题、来源、owner和实际用途继续普通QA，不删全局hash字段或改写旧P。改变的计都两个对象不能走未变继承。

## 已运行的检查

`python -X utf8 -m unittest tests.test_m2_accepted_successor tests.test_m3_successor -q`：39项通过（新增21、原18）。覆盖准确四链关闭、错链／缺关／多关／行序／旧身份不可改、NAME阶段拼接、原包M2输入继承、共享中文依赖漂移拒绝、签名输入／输出绑定、dry-run零写、原子安装、写后失败和中途替换失败回滚、历史碰撞、前态漂移及未知stale拒绝。事务测试明确以合成文学验证桩隔离机械事务；不是实际文学接受或完整真实装配测试。

测试中发现并修复Windows临时路径短名与解析长名的比较问题；修复后39项通过。`py_compile`通过。真实只读检查确认当前3569收据有效、1299条NAME的默认M2见证可用，现行M2英文许可为真；正式NAME仍为`9A3B6FF79EAA47A01F9CA30B66A42B59AE2365D9162598802C3CB883481BF290`。

旧 `tests.test_m2_external_route` 29项在改前准确脚本与当前脚本都为2失败／3错误：旧夹具缺当前NAME见证链、旧v1报告字段差异等；未更改其期望。首次未加`-X utf8`另有GBK读取错误，UTF-8重跑后消除该环境错误。不能称所有旧模块全绿。

## 独立核验与后续

请独立检查上述准确diff与必要负面情形，尤其新P精确绑定、stage-owned splice、受控M2→M3衔接和未变包真实继承。39项不是覆盖完备的声明；如有遗漏，应保留失败并修复，不削弱默认校验。

计都三个准确中文after已获局部真实A；完整候选、119治理承接和PROJECT主题尚未交实际P确认。7401／7402／7403由唯一出口只作ID预留，不是未来收据。实际候选产生后还须标准真实dry-run、实际P/C/A及唯一正式写入。不得把本技术候选当作M2／M3／M4接受，也不重开全18包文学、TP5或M5。
