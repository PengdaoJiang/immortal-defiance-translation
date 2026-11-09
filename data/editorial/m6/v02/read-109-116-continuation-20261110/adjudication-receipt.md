# SU109—116：原P接回最终A与安装结果

接回者为原真实P `/root/continue_m6_translation/produce_v02_next_slice`。实际最终A为 `/root/continue_m6_translation/adjudicate_v02_next_slice`，实际C为 `/root/continue_m6_translation/review_v02_next_slice`；唯一正式出口仍为父 `/root/continue_m6_translation`。本件是原P实际读后收悉，不是新A、新批准、原P重签或新增正文候选。

## 实际读到的准确文件

本次完整读完以下六件，非只核hash或摘录：

- `data/editorial/m6/v02/adjudication-109-116-continuation-20261110/adjudication.md`，20663B，SHA256 `f83489b0417aacbd4aed0b87a9093bc44a0661603fede4fb994a20277941132c`。
- 同目录 `reading-scope.md`，5338B，SHA256 `108d402bd9a34ee845c9b7ad6fcf6b7aa9f36e0d7a077405e452538692daa136`。
- 同目录 `source-location-clarification.md`，4033B，SHA256 `53e5ff4b0a3549238158f389c69ac1d2c1d907b0d0e342b550491372293e8729`。
- 同目录 `output-locks.json`，4396B，SHA256 `f331a0431c13b9c7f4a85fcf73001ba393cb20ade4f7c344eb47f3181b4c4b2e`。
- `data/editorial/m6/v02/installation-109-116-continuation-20261110.md`，2394B，SHA256 `ee98db50e845a964e754ed5d99651f1430c72b73b6a9e18754a08dc1f2259ec4`。
- `data/editorial/m6/technical-20261106/v02-109-116-reception-20261110/INSTALLATION_CHECKS.json`，5169B，SHA256 `648a52cecde4a1731f7222952ecdefef0dbc7b0f553008c72a075c02540d4f19`。

观察到已安装提交为 `453c9365f13b6cec85a25e1eccb10f7f89a9834b`。A根中的not installed是其首次冻结时状态，后来的正式安装由以上独立安装证据承担，不回写A根。未重读全部A input-locks或递归再读其旧链，不能把本次收悉说成另一轮458段文学终裁。

## 接回21改、437留与安装范围

最终A逐条接受原P `changes.json` 的 `/changes/0`—`/changes/20`，没有自造after。21个en字段中的22次primordial spirit改original spirit，114P52连带a→an；437段en不变。8题、完整单元notes、111P31唯一完整非空段注、457个缺失notes键、source/TID绑定、presentation及draft状态均保持。

本次另作只读内存核对：当前8个目标JSON对象，准确等于原P基底0ead029e592cab613fa5a197cbba47e304e43098的对应对象，加上原冻21个after；所有其它字段相同。这是准确安装复核，不是再执行QA或再判文学合格。正式安装证据记录8单元/458段、2个目标文件变化、没有新增notes。现有范围QA曾跑一次且零error/warning；我只读其安装记录，没有重跑。累积331单元/19118段属于安装台账，不成为整卷或M6整体批准。

接口仍仅108P43—55和117P1—10，合23段，未计入新增批准覆盖。左侧驱魂入阵、右侧孙有财误判化神后地行逃窜的连续性限制接回，不据接口阅读批准完整108、117，更不提前解释117之后的火山变化。

## 两项本P源字误记：接受A更正及其英语处分

我接受并在本件记下这两项错误；原四件冻结文件不回写。往后不可沿我的错误概述引用底本。

1. 原P报告把115人物写成“李七庆”，准确源字为**李奇庆**。本次再次按锁定reader直接读SU-000115-P0031及已装完整英语：底本原行锚source_line=5207，critical SHA256 `2A82BC3B9DEFF9064945C529927101FC12593915A32435F9AE57EC96EB2187B2`，原自报“在下洛河门李奇庆”。现Li Qiqing与此相合。A纠正的是我报告的中文源引，未要求换英文名、合并人物或修中文。
2. 原P报告把116命令说成“死”，准确源字是**灭**。本次直接读116P20和P38及已装完整英语：P20原行锚5248、hash `5A6156727853F0B19E328ECF0EAC60586117B02687212DAA98ABCBCEEAB9619F`；P38原行锚5266、hash `02EDE854441164E10011CA18925D61E881B5CADC18D534F1DD970549651A99E1`。前者低语“灭！”，后者明确回声“一个‘灭’字”。A独立比较了Annihilate、Be extinguished与Die后，保留两处Die：冷短的一字命令直接对准活人并立即毁识致死，P38与P20回声一致；毁灭强度另由相邻destructive force、collapsing into nothing、souls were annihilated承载。我接回这个完整当地处分，不再以“源本来写死”作理由，也不推广成所有“灭”均译Die的全书规则。

## 源定位与持续有效的限制

按A另件更正，source_line是锁定外交底本 `仙逆.txt` 的从1计数的**原物理行锚**，所指为current_clean_baseline，不是paragraphs JSONL的行号/记录序号、章内段序、critical正文下标或出版页码，也不能混用provenance_original的旧行号。替换/拆分记录仍可保留原锚。A reading-scope的JSONL物理行说法、A正文“源JSONL第5207行”、A input-locks的source_line_is_jsonl_line=true应按该另件的明确范围读为已撤回说明；原数值、paragraph_id及hash没有变化。本P自己的输入锁原来已写false，不借此重签。实际取源仍按认证v2索引的单元offset/bytes及paragraph_id，不按source_line截取JSONL。

111P31完整英语与以下整注共同保留，不能缩写、丢失、变null或只留前半：

> Source-name note: This paragraph reads 鸾凤始祖, rendered here as Founding Ancestor Luanfeng. The accepted name 凤栾 / Fengluan elsewhere has different character order and uses 栾 rather than 鸾. This local rendering preserves the present source form; it does not resolve whether the forms denote one person, establish a separate new person, or correct the Chinese. The title remains Huo Hongfei's respectful designation, not independent proof of a founding event.

旧11个完整载体继续有效，113P21的two shichen不回退two double-hours。Hong'er的独立链不复活撤回P5，不证幼龄、血亲或未披露姓名；115P24是她自语已干预，不成为永久安全保证。Tranquil Extinction旧八用途九称面不自动批准新用，本片八处space of构式由本片A实际处置；静/止灭文化负载、Nirvana/Quiescent Extinction等合法竞争路线与认识时点都保。P6美貌描写是当前A独立保留，不谎称旧局部A已接受或已经证实直接借傅玄。

original spirit不等于魂、神识或Primordial Infant，不保证纯善、不灭或完整意识恢复；近指清楚的spirit及人物化he不强行扩写。114P52保In his eyes，仍不是永恒种属判定。后章游魂性质限制不得倒灌。前片103P41、108P9/P13的完整源注与one could say，以及戾气/褫/彤/吞魂的正确源标签继续生效。本片戒律、不如继续纠缠、趋势、将过补功、碧波环境、116P31缺字及力量尺度张力，均不因英文可读而宣布M1修毕。2073P29、2073P34、2074P1三处远章源疑与整注义务也不消失。空new holds/pending仅指本准确候选没有阻塞返修。

## 另发现的A概要源述问题：已向父报告，不改A

读A第3节时发现两处概要不能继续作准确源事实。为避免仅凭旧记忆，我本次用同一认证索引再读完整源段与已装英语：

- A写109“踢动杨姓尸身”。109P26实际是“杨雄暗叹一声，上前一脚把那干尸踢出传送阵”，杨雄是施事。原行锚4820，hash `D7A12E3491F288FB2797F6E9A3D645001DC8859F960596C7702F759E0F3835A0`。现英语准确写Yang Xiong…kicked the corpse，不把杨雄当尸身。
- A写110“后来近九百黑丝”。110P18实际为几十道黑丝冲破近九百个符号后能量散尽；原行锚4865，hash `24E599311711A2F732C9DCAD0D5184552E59CE6C2E3B02A4B490E6B4630B9593`。现英语准确写dozens of black threads pierced nearly nine hundred symbols。

已将这两处报告给父正式出口。这是收悉中的事实警示，不是本P修改或重新批准A，也不是新delta或对已装21改的追加。已装两段英语不需要据这两个错误概要反改；原A及本P四件都不动。若需A说明，应由其真实责任角色处理，不能由我替其签署。

## 停止范围

本次只另写本件adjudication-receipt.md；原P四件hash再次核同：producer-reading为8b71d66c…、changes为e43ada50…、input-locks为cdbe6ec8…、output-locks为afabf355…，完整值仍在原锁及父此前接收记录。没有改正式目标、源、Git、状态或任何既有证据，没有清理缓存。新Python均在启动前检查PYTHONPYCACHEPREFIX未设/空，使用-B并在导入项目代码前断言dont_write_bytecode为真、sys.pycache_prefix为None。没有派生、互投、外访、全库QA或新增安装动作。

本件写毕后完整回读，并向父报告准确hash。无额外正文修改、无新批准；V02整卷及M6整体仍不得由本片收悉推定完成，M7和发布/共享不启动。
