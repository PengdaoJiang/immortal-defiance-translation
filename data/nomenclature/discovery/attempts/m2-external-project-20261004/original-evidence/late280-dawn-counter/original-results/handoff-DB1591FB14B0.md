# 后280独立载荷C交稿

真实C：`01a104f8-58b0-7011-865b-271d4b87265a`，以本job stdout的thread.started核验；gpt-6-astra/xhigh。受审P：`01a104b4-6a44-7561-8522-f4b03213ce0f`，原job `resume-m2-late280-payload-20261004-f/job-01`。原五主锁全部符合任务指定值。

结论：原P需修订。请主任务读取完整[counter-review.md](counter-review.md)及[field-changes.json](field-changes.json)后裁定；本C建议限度采用本job完整替换三载荷。未写receipt、未更改正式表或任何接受状态；非M2／PROJECT接受，无M3或翻译。

## 交付与主锁

| 文件 | SHA256 |
| --- | --- |
| counter-review.md | 6CB5F60B6F0AC215756FA682BAD2BDE6973E9C47AB2EC0CFC2941AD70E29FBC9 |
| payload/chinese-origins.tsv | 870D1FE6A2B17697196F00ADBCED534DFE4B7C86C2354FA9131E84FE2061D98C |
| payload/sources.tsv | EF4FAE1F0150674BA850DDC2C7C5EB1666D57EE7781D3C6316D457D70A709994 |
| payload/input-dispositions.fragment.json | ACC6960B2E68FCEA0CDBA988688960ACD685FFC9C59CA5F43E553437D11A24D5 |
| payload/census.tsv | 61DEE1ACE38C4EAA1DDF884994CB972EAFCEC86B62A444700777BFA4B3CEBB98 |
| rebuild_review.py | 3841B5A827751ED2EE73E7DEB4E84F5EADCD2F56E20A639A809594EB8F085EF6 |
| field-changes.json | 4C36B1B5A99CB34F4CEF8ACC3B1E440A076664F8BCB80E1989DB32E60F4CA85E |
| input-locks.json | 0D5CC415D93EDDF630F59E172E6E707BF6FE399410B02DA1B38EB8ADAB1B2B14 |
| validation.json | 58B5A3917EDECF5E6F0B09AF2ED8FA7207C2C8433231EA41F4CF14ECB4C64A37 |

所有交付文件的完整清单与锁见output-locks.json。checked-inputs.tsv为280项实核范围；checked-claims.tsv为295条原claim的保留／修订／撤出清单；checked-sources.tsv为69来源的资格、用途及实际改动。

## 必须消费的改动

- 2514仅直挂FB-C02／FB-C03；撤出ZHOR-011342—011345四个误展开claim，保其原编号与原行在差分，不重新编号。291有效claim，69来源，无新增source，070—199未使用。
- Q2的038／039改用锁C真实成功的“氣”题名入口；About040原P已无文化claim，维持资格源。016／017／020／029日期改到实际已锁C核验日2026-10-04，原2026-08-28历史及A27请求失败／检索成功区别保留。
- 21个lineage字段按采用义修正，避免否定、邻义或古籍转引触发错误归属；六处source用途事实与六个“道”成员claim收窄；15项补比较标记，不确指直接借用。
- 24项当前解释按原C/A具体差分落实，尤其凤灵、怨灵、金仙之力、神识锁国和太／大阿罗声源。正式items／kind／forms及旧锁未改。
- 总计51条原claim修订、14条source登记修订、69组及16条census同步。精确字段前后值全部保留，不让旧任务签未来包装。

## 标准验证及边界

固定pipeline `31DF739E561D6E9020823F5BB3420B4BC43AA6475F787B2FB797CB5015480294`。局部仅缩census与owners：valid=true、complete=true、280/280、179继承成员、零错误。全3765原census：valid=false、complete=false、280/3765，缺3485输入；标准错误列出的前12项只是示例。机器valid不是文学接受。

实际运行 `py -3 rebuild_review.py --check --validate`，三载荷、同步census、差分与清单逐字节复现；标准判断函数未改。脚本落盘使用本地apply_patch实现，仅在本job；没有启动新任务。后续中文names合并与PROJECT应按实际内容重新投影。

本C逐正向核179项；101个负向仅核正确撤挂／不误回流，不声称穷尽无源。未外查、未重做TP/N0、未重读全书窗口、未核其他3485项。主任务可独立裁定后受控消费；本job产物本身不自动accepted。
