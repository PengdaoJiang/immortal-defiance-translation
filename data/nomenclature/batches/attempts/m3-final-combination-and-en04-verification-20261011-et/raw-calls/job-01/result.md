已完成 EN04 机械表示独立核验。结果仅限机械核验，不构成文学 C/A 或正式接受。

- [核验报告](<./build/cli-construction/m3-final-combination-and-en04-verification-20261011-et/job-01/verification-report.md>)：列明范围、版本锚、交根接口和未完边界。
- [逐文件比较结果](<./build/cli-construction/m3-final-combination-and-en04-verification-20261011-et/job-01/replay-comparison.json>)：73/73 输入锁吻合；120 项输出中，119 项逐字一致，`early-focused-check.json` 仅对象键序不同，数据和数组顺序一致。
- [核验锁](<./build/cli-construction/m3-final-combination-and-en04-verification-20261011-et/job-01/verification-locks.json>)：SHA-256 `CCF2188AD96B34541DC3252F52196A342FD4FB7C98AC6A994DE69F2FE263B6CC`。
- 重放副本及输出均在本 job 的 `build/` 下。509 个本地项的 P/A 回指、有效 P 完整记录及哈希核验通过；85 个 FORM 行与基底一致。NOM-003126 差异仍待根端协调；NOM-001389 的七字段 0079 接口已核对，但不代表所有消费者一致。
- 1518 锚的条件与已安装 D9A4 修补相符；1537 的 A07“不设比例、不写合作”限制得到保留。M2 仍 stale；未补标准字段、分配 ID 或改变接受状态。