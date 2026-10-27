已完成恢复核验，只在当前 job 写入了 [恢复交接说明](./build/cli-construction/m3-resume-0078-handoff-20261007-az/job-01/recovery-handoff.md) 和 [新 handoff 锁](./build/cli-construction/m3-resume-0078-handoff-20261007-az/job-01/handoff-locks.json)。新锁自检通过；旧 handoff 的 49 条引用中，47 条仍匹配。

可供真正 P 确认的完整候选是 [producer-candidate.json](./build/cli-construction/m3-0078-confirmed-delta-materialization-20261007-at/job-01/packages/0078/producer-candidate.json)，SHA-256 `738DF06A912C091D7776A6FCD513954F4A2940F92050C812FB4324534D685F57`，subject `CE3B438A8A026714BA7939DECF68AD541F115BF5775FBD4B6C6D2998AF823EE5`。候选与差分文件的原锁均匹配；机械记录仍显示 18 项选择核对通过、5 条插入、7 条表更新和 6 行用法变化。

已定位两条失配都指向旧 job 的 `materialize_0078.py`：生成时锁为 `3E14…99AFD`（50,634 bytes），当前文件为 `BAA8…8EE5F0`（50,466 bytes）。旧 stdout 显示生成器更新发生在最后一次全锁复核之后。由于没有保留该次源码 diff 或生成时源码副本，无法证明这只是缓存清理，也无法确认当前脚本能复现候选；交接中已明确记录此复现性缺口，未重跑生成器或 M2 gate。

旧 M2 观察仍只按原记录保留，原始返回正文未保存。候选尚待真正 P 确认、独立 C/A 和正式事务；本交接不构成 accepted 或 receipt。