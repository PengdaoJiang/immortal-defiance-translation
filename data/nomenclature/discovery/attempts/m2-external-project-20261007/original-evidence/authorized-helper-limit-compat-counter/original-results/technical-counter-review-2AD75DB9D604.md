# 唯一操作兼容修复：独立技术C

意见：未发现阻塞问题，候选可由主任务明确裁定后合入；无需返修。本意见仅覆盖本次授权的辅助上限操作兼容，不是根裁定、正式安装或M2接受。

本次真实task_id为`01a1145c-ddc9-76d1-b946-6e9f1035b52f`，取本job宿主`stdout.jsonl`首条`thread.started`，摘录及摘要见`identity-evidence.json`；未使用owner或继承环境ID。独立复核对象为P任务`01a11453-2835-75f0-91d5-0bcbd55af408`的冻结产物，P的`handoff-locks.json`实测为`11320B9C06FFFAC84025B97B4FC205B19FFB62BED665C1FEBD0CE9ECAD753B41`，29输入、6输出全符。候选模块为`F7300FB538C155D726B8F3F18BE54FEB87FCF3199CC8F7D751BD50E5B3C3D6D0`，根原模块仍为`6B88C81286804E0BF92C2FAA82D33EB5C98ACB4EEB7B2C8DA10727D68701BEF6`。授权事实沿用本份短任务中根对两个直接用户turn的核实，不另审用户是否可以改变上限。

我独立生成并完整检查实际差分，与P补丁一致；通读新增函数、`validate_legacy_asset_successor`及其继承凭证、M3名单函数和实际入口，并检查pipeline的M0继承、M2装配与M3前置调用。实际边界如下：

- 前件仍须通过固定predecessor、历史before/after哈希、路径集合与仓库内路径检查；七处既有已裁编辑重建必须与after完全相等，之后才调用新匹配函数。新函数本身不是独立的前件认证器，唯一生产调用在这些检查之后，不构成任意前件入口。
- 仅在路径精确为`AGENTS.md`时，允许把唯一旧句替换为授权新句；旧句须出现一次，新句不得已存在。实测`8DE8BF93BDF59AEE9A98BFC83B8EF8EB185C1EC67D4BBA843FFE98D274411FB5`准确复算到现行`6BC8D9B1797D3D1E103A7297526D8BE58E6FA67D3B415C62B67251969B72985F`。十六施工辅助、主任务另计、TP权限和限额不变均完整保留。旧受审字节仍可用，额外换行或其他规则漂移不能通过。
- 实际入口仍强制`verify_live=True`。旧M3名单承接函数逐字未改，仍校验固定parent、历史before、真实P/C和三个精确删除行；其新后件仍为`431772D89BB829A2677E6D07E2D11908C0DDEAA4568310F73B30C05B96FA4C72`。缺失文件现在直接报明确的PipelineError，未增加放行分支。
- 完整差分和AST比较确认仅新增两个窄函数、两段字节常量，并改变上述实时匹配分支。源、英语目标、M0/M1历史身份及收据审裁链、M2 subject/projection/screening、既有QA和正式事务要求均未修改。

实际独立执行`python -B independent-tests.py`：14项通过，零失败、零错误，详见`independent-tests.txt`。覆盖旧/新字节、重复或缺失旧句、路径变体、额外漂移、缺失live、before/after漂移、自行重算after哈希仍在重建处被拒、越界路径、强制live调用、M3旧/新名单及额外漂移、M0身份重复、缺失技术审查、英语目标漂移，以及其余函数不变。正常路径执行真实候选validator；负例只在内存扰动读值。测试使用正式registry中三条原样M0收据，在本job副本经原验证器核其真实dossier。稳定M0拓扑来自已锁`build/reports/source-audit.json`，并核不可变底本哈希与既有拓扑锁；该audit的critical仍为D758，测试不将其用于当前M1/M2接受，也不冒称重新执行整库QA。测试进程禁止job外写入。

P的3+7+29测试作为冻结既有证据保留，不记为本C重跑。已解析并核实18,081,449字节真实dry-run报告，另执行`python -B check-dry-run-evidence.py`核关键结果、q候选哈希，并用未改pipeline从报告和B571候选源版本复算subject：`4A1F772882D4D5C5844B26DF26FD3839AB34AD23051476BD87528C8D11EB297B`；projection仍为`F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C`，screening仍为`83ACC5C2193ED3A6F25DF305BA013CA8EBEB9FEBE67AAF61BA3EF12B07CC53D4`。报告M0 valid，M2 valid、Chinese complete、English incomplete、snapshot complete，3765/3765输入有处置，1457/1457必要外查满足，3338项/3318 active；24条既有warning仍保留，本C不新增文学结论或关闭warning。`dry_run=true`、`formal_acceptance=false`；`formal_write_count=12`仅指拟写目的文件数，不能写成已安装12文件。未重复整库试算。

交付前再核见`final-verification.json`：12正式目标与P前后值及本C开始时完全一致，根原模块、现行AGENTS、q候选和P锁稿均未改；正式M2快照仍stale，gate的中文命名研究接受仍false。所有实际项目输入、宿主稳定身份事件和本job输出由`handoff-locks.json`锁定；宿主stdout只锁首条稳定事件，不把后续追加日志伪作冻结文件。产物冻结待主任务读取P/C明确裁定，本C不记录任何替代A或正式accepted。
