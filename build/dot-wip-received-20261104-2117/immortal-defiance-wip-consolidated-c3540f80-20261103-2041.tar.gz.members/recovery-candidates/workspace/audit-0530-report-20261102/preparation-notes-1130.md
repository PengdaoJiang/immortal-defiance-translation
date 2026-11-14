# 11:30准备：参数化既有定报入口（不是采集）

## 已可用

只保留现有运行入口 `audit-0830.py`（历史文件名，不再代表固定08:30），所有模式必传 `--config`。本次用 `report-config-1130.json`；以后仅新增/更新明确相邻基线与目标时点的配置，不再复制脚本。候选代码SHA256：`d2bab3e1f3457b69694a9260ba0d9a23419cf021e934a266cae17beb6b8eb497`；配置SHA256：`b2242f536a306683630db6f2edda3430549f4464eb77f74b12d73370c3ec096a`。

旧08:30运行版原字节保存在非运行历史文件 `audit-0830-before-config-9fde2ca04395.source`，SHA256 `9fde2ca04395f80c18be19a36c0e1dda071f9c5878f6de1f08b72ef5628b1d0c`；`tool-parameterization-history-20261102.json`记有前后代码身份、原05:30工具身份及基线Git。未改任何冻结raw/audit；未做Git写入。

`--baseline-only`现在只做明确相邻raw / enriched正式文件 / 既有audit的身份和语义绑定，不读当前正式树、不重跑固定树/全历史QA。实际执行的 `baseline-preparation-1130.json` 为errors=[]。`preparation-tests-1130.json`的16项实际改动/小算术测试全过：真实08:30 facts结构、actual elapsed与环比、null/zero/零elapsed安全、早采集门、不可变证据，以及9个未变核心函数AST一致。没有生成raw-1130或读取当前进度。

## 11:30自然时点执行

以下从workspace根运行，**仅11:30:00Z及以后**。入口在读任何基线/source/live count前硬拒绝提前capture。保持本次正式writer的HEAD及工作树在短读期间不变；root实际固定HEAD，不得现在预填。

```bash
(
  set -e
  D=audit-0530-report-20261102
  H=$(git -C immortal-defiance-translation rev-parse HEAD)
  python3 "$D/audit-0830.py" --config "$D/report-config-1130.json" \
    --capture --fixed-head "$H" --output "$D/raw-1130.json"
  S=$(sha256sum "$D/raw-1130.json" | cut -d' ' -f1)
  python3 "$D/audit-0830.py" --config "$D/report-config-1130.json" \
    --snapshot "$D/raw-1130.json" --expect-head "$H" --expect-sha "$S" \
    --output "$D/final-audit-1130.json"
)
```

输出exclusive create、不覆盖。capture必须退出0、stable=true、capture_errors=[]；final必须errors=[]并检查warnings。若失败不得回填或把失败raw当定报，处理原因后使用实际成功时点/新明确文件名。若审计时latest Git已更晚，仍只用本次固定raw，明确后稿未纳入。

## 口径与新通用字段

配置固定相邻08:30：raw68863B / `c066e80e2b0f74834d230f0f761760b0731cceed8aa6ab1af04db1a891f42cf9`，Git `85dbcd2a421ed9951a418b011161b2adcba8ef5c`，actual `08:30:38.390437Z`，1765 draft /102765源段；existing final-audit SHA `62267fe05a0a325052e7161e8b7e30f877ffa7d168af814d5966be6d8023b561`。真实正式结构为 `fixed_head`+`facts`+`metrics`，通过核心语义和文件SHA绑定，不要求raw逐key镜像。

- `new_drafts_since_baseline`：本次固定完整draft数 −1765。
- `new_paragraphs_since_baseline`：本次固定完整draft覆盖 −102765。
- `percentage_points_since_baseline`：净源段 /120697×100；单元分母2079另列。
- `actual_elapsed_source_paragraphs_per_hour`：净源段×3600 / (真实collected_at −08:30:38.390437Z)，无硬除3。
- `previous_adjacent_actual_elapsed_rate`：只用08:30真实前窗速度534.9603112470596；不读取05:30的12h context替代。
- `rate_change_percent`：(本次actual rate /534.9603112470596 −1)×100。通用入口对前速null/0或elapsed<=0返回null并写明原因。
- 真实elapsed及相对scheduled interval偏差明确列出，偏离要说明实际窗口，不冒称恰好3h。

修订区间从配置的相邻固定HEAD起；`existing_body_net_revisions_since_baseline`、`historical_formal_revisions_since_baseline`都0新增覆盖。正式完整draft与produced/accepted分别核实，candidate与metadata不混入小说覆盖。工具未变的完整覆盖/固定树/包回执/对齐/metadata检查只在root本次实际capture/final时执行，不在本轮准备重跑全历史。

## 备份边界

root已交接新standalone27实证通过，固定 `f1f2abed`，1785 draft /103890源段；本准备未自行重新核远端、也未获得最终回执，不把后来稿冒纳该固定点。运行入口继续把private_drive_backup留作root独立核实回执，不从Git推断Drive成功。11:30定报应接真正最新已核备份的完整固定HEAD/回执及滞后范围。

本轮仅existing audit scratch与/tmp技术文件，无正式repo/Git/Drive/自动化/用户消息改动。
