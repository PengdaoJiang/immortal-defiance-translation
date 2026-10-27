# G 技术 C 交接

状态：已冻结交审，modify；不是 accepted，未正式写入。

- 本 C：`01a10499-5c6f-7fd1-b33a-60d134002101`；P：`01a10475-fe6a-7631-a421-a2630f4dc19d`。
- 阅读 [counter-review.md](counter-review.md)，按 [g-edits.json](g-edits.json)／[g-only.patch](g-only.patch) 作窄合并。重放基线 `FAE7B1BED207134FA1D0E07C92F3A2BC2F800C10ECF68C01983A4572855FD07B`，修正后 `31DF739E561D6E9020823F5BB3420B4BC43AA6475F787B2FB797CB5015480294`。不要整文件覆盖主线。
- 修正 P fingerprint 的两条间接旧文件消费路径；保留 runtime、新 ID、E、F2、core 改动。27 原回归＋14 C 测试通过；原 P 在同 14 C 测试上有两项真实失败。
- milestones 三项删除只有精确数据候选和 [后继接口](milestone-interface.json)，现父兼容器会拒绝其新字节。另走技术 P/C 后继；不要直接合 milestones、修改父七差分或刷新旧 gate。
- 既有“夜无忧／SU-000899”锚错仍拒绝，由根挂接已有 813 裁定。M0/M1 只读复验通过，D758、2283 receipt 与三历史文件原字节不变；未运行正式装配。

复测仅写本 job。标准命令：

```powershell
python -B -m unittest discover -s candidate/tests -p 'test_*.py' -v
python -B -m unittest discover -s tests -p 'test_g_counter.py' -v
python -B read_only_checks.py
python -B audit_delta.py
```

冻结后不得在此 job 执行会覆盖冻结证据的重放脚本。需要重新生成时，将本交付复制到新的受控 job，保留原锁稿；`prepare_candidate.py` 使用锁定主线副本与逐块差分重建候选，只写其脚本所在目录。`evidence/reconstructed-baseline.py`、`opcodes.json`、早期 `g-rebased.py`／diff 是未采用的中间检查材料，不是 8A 原锁或正式合并输入；冻结清单明确列出可交审产物。
