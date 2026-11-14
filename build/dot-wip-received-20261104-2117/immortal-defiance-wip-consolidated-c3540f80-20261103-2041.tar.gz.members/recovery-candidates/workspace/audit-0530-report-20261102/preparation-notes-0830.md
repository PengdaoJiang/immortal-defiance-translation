# 2026-11-02 08:30 定报：既有工具的相邻05:30适配

这只是准备，不是08:30采集，也没有读取/报告当前正式稿数量。原 `audit.py`、`raw-0530.json`、`final-audit.json` 均未改。新增同级 `audit-0830.py`，沿用既有 fixed-tree、capture、完整覆盖、包/回执、对齐、metadata、区间修订审计；仅更换到相邻05:30基线、08:30时间门、真实窗口算术和字段标签。原17:30审计模块只作为既有 inspect/alignment/metadata函数库导入，不执行它的main、不回放更早历史。

## 已实际验证

- 基线准备 `baseline-preparation-0830.json`：errors=[]。
- `preparation-tests-0830.json`：13项纯合成检查全过，包括非整3h窗口、净draft/段/百分点、source/hour、零elapsed保护、前窗null不可环比、08:30前在任何source/count读前拒绝capture、未写新raw。合成数值不是项目进度。
- 05:30 raw：67937B，SHA256 `353ce0370adc9e8734ba7d8bad685173259de24298d51f8a12214d72389cfec7`。
- 05:30 final audit：SHA256 `d467b13ece310705c0ce78f12d8ccd19b61d302d7959deabe9ae5b5413442038`。
- 05:30固定基线：`4bff85b74f133e414d85befb34b6c3b4aebe3c8d`，实际采集 `2026-11-02T05:29:23.565001Z`，1736 draft / 101149 source paragraphs；分母120697段 / 2079单元。
- 已送出正式core与immutable raw一致，delivery为05:35:13.791806Z。前窗 standard_3h_rate=null；47.2486是更早约12h context，绝非环比前速。

## root于08:30自然时点单次capture

从workspace根运行。先使本次正式writer在固定HEAD/读期间不变；不要提前执行或以临问/checksnap替代。新入口硬拒绝08:30:00Z以前的capture。所有输出仍限本audit目录，使用exclusive create；已有文件不覆盖。

```bash
H=$(git -C immortal-defiance-translation rev-parse HEAD)
python3 audit-0530-report-20261102/audit-0830.py \
  --capture --fixed-head "$H" \
  --output audit-0530-report-20261102/raw-0830.json
```

必须先确认退出0、stable=true、capture_errors=[]；live-before/live-after与该固定Git树完全相等。若失败，不得把失败raw当正式快照；root处理原因后只采用实际成功的不可变raw并说明实际时间，不回填。

```bash
S=$(sha256sum audit-0530-report-20261102/raw-0830.json | cut -d' ' -f1)
python3 audit-0530-report-20261102/audit-0830.py \
  --snapshot audit-0530-report-20261102/raw-0830.json \
  --expect-head "$H" --expect-sha "$S" \
  --output audit-0530-report-20261102/final-audit-0830.json
```

报告只用固定raw结果，不追着最新HEAD改数。若审计时latest HEAD更晚，审计明确warning并不纳入后稿。source字段另列分母；metadata不纳入小说段/单元。候选在正式目录之外不算；完整draft/produced不是accepted，包/阶段实际状态现场复核。

## 算法与读数

- `new_drafts_since_0530` = 当前固定完整draft数 −1736。
- `new_paragraphs_since_0530` = 当前固定完整draft源段覆盖 −101149。
- `percentage_points_since_0530` = 净源段 /120697×100。
- `actual_elapsed_source_paragraphs_per_hour` = 净源段×3600 / (实际collected_at −05:29:23.565001Z)。**没有硬除3**。
- `actual_elapsed_seconds/hours`、`elapsed_deviation_from_exact_3h_seconds`及相对08:30槽位偏差明列；若偏离，应在定报说明实际窗口，勿继续称“恰好近3小时”。
- `previous_adjacent_3h_rate=null`、`rate_change_percent=null`，故环比必须写“无法计算”。
- `new_draft_ids_since_0530`只计一次新增完整draft。`existing_body_net_revisions_since_0530`及`historical_formal_revisions_since_0530`分别列净修订/含中途回改事件，全部0新增覆盖。区间只从05:30固定HEAD起，不重全历史验收。

## 已核备份边界（root交接证据，不等同本次08:30）

截至本次准备，root已明确核验的0808备份固定在 `26267bcfb9474ddede469056da18c59675347aec`，1760 draft /102491源段，standalone26+2链（三份WIP归档）。本地既有回执 `backups/RESTORE-increment-26267bcf-20261102-0808.md`：1810B，SHA256 `cf05bf281d372a9479310a9345e188cbbe0fdb933677a8eb4dcba0745238d628`；receipt Drive ID `1offVcQSPhq8mxC_PMSSEjiGGX3INbpia`。本子任务只读本地回执并信任root的实际远端核验交接，未重新下载、上传或全历史恢复。

不能把08:30或其后稿冒纳进这份0808备份。最终工具有意将 `private_drive_backup` 留为pending separate root-supplied verified receipt，不从本地Git推断Drive成功；root在定报时接入真正最新已核备份的固定HEAD/回执/边界，如仍0808就明确滞后。该0808回执已明确排除其capture后才出现的文件；后稿不自动受保。

本准备未改正式repo、Git、Drive、自动化或用户消息；未创建raw-0830/final-audit-0830，未提前形成08:30报告。
