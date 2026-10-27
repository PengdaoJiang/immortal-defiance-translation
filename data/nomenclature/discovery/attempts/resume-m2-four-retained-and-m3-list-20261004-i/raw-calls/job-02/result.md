已完成本 job 的隔离候选，没有安装，也没有修改主线文件。

- [完整 milestones 候选](./build/cli-construction/resume-m2-four-retained-and-m3-list-20261004-i/job-02/candidate/milestones.json) 的结构化差异只有 M3 `deliverables` 删除指定三项；五张 termbase 表仍保留。候选 SHA 为 `F555E653…5E27B767`。
- [三项精确 diff](./build/cli-construction/resume-m2-four-retained-and-m3-list-20261004-i/job-02/candidate/milestones.diff) 从锁定 CRLF 文件删除三行后，byte-exact after SHA 为 `431772D8…96FA4C72`。完整候选因 `apply_patch` 生成 LF，安装时应以 diff 物化 CRLF after，并由 C 锁定该字节版本。
- [有限 successor 代码补丁](./build/cli-construction/resume-m2-four-retained-and-m3-list-20261004-i/job-02/candidate/m2_recovery_successor.py.patch) 与 [兼容证据方案](./build/cli-construction/resume-m2-four-retained-and-m3-list-20261004-i/job-02/candidate/technical-evidence-proposal.md) 锁定父证明、单一 milestones 路径、精确字节差分与稳定 M0 投影；不创建文学接受。稳定投影 SHA 为 `38A2EAE1…6D86F652`。
- 定向验证通过：现有 milestones 校验、五表保留、非授权 M2/M4 改动及 source、patch、receipt、gate 路径拒绝；代码补丁内存编译和两份补丁的 `git apply --check` 均通过。详情见[验证记录](./build/cli-construction/resume-m2-four-retained-and-m3-list-20261004-i/job-02/candidate/verification.md)和[主任务 handoff](./build/cli-construction/resume-m2-four-retained-and-m3-list-20261004-i/job-02/candidate/handoff.md)。

输入锁哈希复核一致。独立技术 C 尚未执行；候选未接受，M0/M1 状态未改。