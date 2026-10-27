# 0078 停机后机械恢复交接

状态：本 job 只核验并交接旧 job 已生成的候选，未接受。旧 at task `01a114ca-fd86-7dd0-80f8-253f16518637` 因停机 failed，不视为完成；其原 handoff 保留，SHA-256 `03C72829156323000FEC7A7FE0BE6E81A06D8C4F62DB1516C6747F9909F3B689`。

## 核验结果

旧 job 的最后复核事件（`stdout.jsonl` 第 137–138 条，`item_71`）报告 33 条输入锁和 16 条输出锁全部匹配、无失败。随后第 139–140 条（`item_72`）记录的文件更新只指向 `materialize_0078.py`。当前复核得到 49 个引用中 47 个仍匹配；仅该脚本在 handoff 的输入、输出两处引用失配：旧锁 `3E14DFB5FFE4806DF9B917B8828FE010906FBF031AACCCB72E89098875799AFD`（50,634 bytes），当前文件 `BAA8AC51E65CF7693F1C05ABF1546670162931372C5B5A0F64198A14AA8EE5F0`（50,466 bytes）。其余 47 个引用均匹配，包括候选、两份差分、完整用法文件、检查记录及交接说明。

因此，问题来源可定位为最终一致性复核之后的生成器文件更新。末次事件未保存源码 diff，当前目录也没有被旧锁定的源码字节副本；留存 `.pyc` 对应 50,566-byte 的更早源码，不能代替生成时锁定的 50,634-byte 版本。现有证据不足以把更新定性为仅清缓存，也不足以证明当前脚本可复现已生成字节。候选文件本身未失锁，生成器复现性则明确保留为未决项；本交接不改旧脚本、不重跑生成器或 M2 gate。

## 可交真正 P 确认的候选

完整候选：`build/cli-construction/m3-0078-confirmed-delta-materialization-20261007-at/job-01/packages/0078/producer-candidate.json`，SHA-256 `738DF06A912C091D7776A6FCD513954F4A2940F92050C812FB4324534D685F57`，subject `CE3B438A8A026714BA7939DECF68AD541F115BF5775FBD4B6C6D2998AF823EE5`，输入 manifest `38862CCDF4D2BBC7B54C93585B6F911133D19D554A516F188E86107E7EC6B7F2`。候选保留 `formal_receipt: null`、`formal_acceptance: false`、剩余 projection gaps 为 0。

同包材料：`row-diff.jsonl` SHA-256 `E4F88F3F1F89576956E68CA6547C6F237651DB6992AF7F9F56837885F933777F`；`effective-uses.jsonl` SHA-256 `4A15326CE0C142B1F749CC2BCC08A20B3B27EC73E32E2BF6D77310846EFBFDEA`；`effective-use-line-diff.jsonl` SHA-256 `A9F4A618AB9C9EA4F791F38C7C820E825829C8BE3BECEC49DA4B3AFFF9063FD8`。

锁定差分核对仍显示：84 条基底 row-diff 字节原样保留并追加 12 条操作（5 插入、7 更新）；2,041 行 effective-uses 中仅第 118、137、140、187、215、1167 行变化。旧标准检查记录 18 项 selected REND/英语相符、来源 ID 可解、未列字段/行未变、四条未决标题仍未分配；这些是机械转录核查，不是文学确认。

## 版本与责任边界

当前锁仍为 B571 `B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0`、paragraph manifest `4D6960D72CB039F5C23557820204448EAB82B8301E06C9F21AC8B3FEB40328BD`、M2 snapshot D82B `D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA`、中文 projection F0CA `F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C`；pipeline 仍为 B614 `B614575A80AB01119019D0C228A26513F5DC1909D8489F4886DADA2D937E761A`。旧 gate 观察仅记一次调用、有效且中文研究完成；原始返回正文未保存，不补造 proof。

真正 P 仍需确认上述候选确切字节；独立双语 C、A 和正式事务未完成。当前生成器与生成时锁之间的源码差异及可复现性是明确缺口。身份不在本产物自填，由宿主按本 job 首条 `thread.started` 记录关联。此交接不是 accepted、签收或 receipt；止于 M3。