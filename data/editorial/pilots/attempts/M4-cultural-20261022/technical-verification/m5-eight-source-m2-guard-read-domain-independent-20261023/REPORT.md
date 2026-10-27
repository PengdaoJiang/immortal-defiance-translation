# 历史metadata与guard观察器：独立窄核

检查者 `/root/m3_final_delivery_verification_sol`，GPT-6.1 Sol / xhigh / ordinary。结论：本次准确差分在所查范围内通过，可接入；未发现新增必修。不是第四次真实M2事务成功回执，也不改变文学接受或未决。

## 准确版本与原因

完整读固定诊断、实际两文件误拒证据、冻结报告/差分/测试及现行观察器与上下文。正式基底 raw `14E7964610211AF0D08FC5CBC6E1644B2107C9D8F288DB18939BF19281E3B2AE`；patch `BB132CE3DAC99DFB62AAF49ECA6137076A858DE6C5AA89BA4FED62EF05B653C8`；内存候选 LF `64B7D656E78F3435D53BB6788EB7856A262ED52032C0318F0376A22FF4E76DC6`。由准确基底重建patch逐字节相同；作者75输入/9输出核同。

原guard不是六个独立部件失败：旧metadata句柄fstat对应EBE/EA50，而logical path的stat对应当前BFB1/8E0A，原观察器据不同物理身份拒绝。候选只把已验证Path原件读成bytes，再沿既有BytesIO/StringIO分支；旧物理读取仍重新进入原观察器，外层logical不再误持外来文件描述符。没有改观察器、接受合同、源/M1前检、十绑定、24前态、watched hash或finally。AST确认仅 `_m2_source_predecessor_reads` 一处既有定义变化，没有新增函数或接受开关。

## 本人实际执行

- `alias_checks.py` 是本人独立的隔离分支小例：用四个真实metadata文件，原两别名均重现stat/fstat误拒，候选均读到准确旧字节；readset同时包含四个logical/physical端点，四端漂移及两写操作均拒，故意异常恢复。该两绑定fixture仅用于分支机械行为，不冒充十文件签定proof或M1/M2接受。
- `review_checks.py` 对冻结现成检查只重定向save输出，然后真实执行一次完整源/M1前检及十文件旧D9上下文，**一次原 `require_m2_external_acceptance_for_m3`＋原 `M3M2GuardReadSet` 组合**，无替换validator或预存report。标准guard返回valid/chinese_research_complete、errors空；projection为 `F757B30DBBD0E50B8EC399FB507973D3BEE32F7EB00CBFC68075F59F47958D6C`。readset实际freeze 3991依赖，含两个准确旧物理metadata及两个当前formal路径。
- 该真实组合的14负例全拒：四端stat漂移、两文件各w/wb/a/r+的8写模式、两错误签定hash。故意异常后Path.open及当前B180/BFB1/8E0A恢复，24正式前态逐字节不变，正式脚本仍为基底。两个私有调用均exit 0；完整有限结果见 `results.json` / `alias-results.json`，独立汇总见 `review-results.json`。

真实proof使用现有receipt context仅限其一次同步调用，结束后才进入旧registry读域及原guard；没有跨域缓存或伪复用。guard本身当然包含其必要Chinese-only校验；本轮没有运行外层完整M3/全书QA、1251/27旧套件、29回归套件、assembler、安装或Git。

## 保全与限制

一次paragraphs打开临时读入80,836,323 bytes（约77.1 MiB），units为1,370,066 bytes；文本句柄还需解码/缓冲，未实测峰值RSS，不保证仅一份拷贝。没有持久cache或复制源树。原当前源/anchor、签定旧原件hash、真实身份/链和异常退出锁复核仍沿原合同，不因观察器兼容放宽。

输入锁记录有限显式读集和必要依赖hash保全，不表示文学逐件重读或给3991依赖逐件新增接受。前轮已冻三类生成证据等结果按原范围继承，不覆盖其未测内容。真实后续标准事务由根唯一执行；本报告不证明其尚未执行的完整写后验证成功。

复现先运行本目录 `alias_checks.py`，再运行 `review_checks.py`（既有Python、`-B`、仓库根）。两者只写私有结果；冻结目录不要重跑覆写，应另设私有输出位置复现。
