# M1 三字＋M2 两 form：局部机械准备

状态：**候选、未接受；只完成有限机械投影**。本稿只准备锁定裁定中三处 M1 单字和两条 M2 form 迁移，不是新的校勘、M2 研究或 M3 接受。真实 producer task 为 `01a11081-55b4-7210-8c5e-21d6c1b70d6f`，取自本 job `stdout.jsonl` 首条 `thread.started`。

## 候选与试算

| 段落／底本行 | 仅此一处 | 锁定的 M1 source-unit / batch | 试算新段落 hash |
|---|---|---|---|
| SU-000289-P0026 / 17889 | 化身中期 → 化神中期 | SU-000289 / M1-V04-09 | `47D38C1331E4AEA8270CE6CFA380B82B307ABA2E9B260364862FF3947FD8A9E9` |
| SU-000169-P0097 / 9017 | 化身后期 → 化神后期 | SU-000169 / M1-V03-04 | `9C9CE616BE25EFCCFA9988B34978580A343634AC86B8263A141B79270A2E1C97` |
| SU-000298-P0025 / 18517 | 婴便期 → 婴变期 | SU-000298 / M1-V04-10 | `672767274F1C9F38B9A1D11322E2CA2D86E9D97F335ADA283E064FEDA1157354` |

三处都按不可变 `仙逆.txt`（SHA `0C71420F…F92012D3`）的物理行锚作 `replace_text`，每行预期命中 1 次；未扩改鼎期、突破结期、十四层或其它字。`pipeline-trial.json` 记录标准库 `validate_patch_ledger/apply_patches` 与段落切分的只读试算：三处均各一次，当前 critical `D7587CC4…37958D00` → 候选 `B57118A8…139F1EB0`。新 scope hash 与局部锚完整值见 JSON。试算时只在内存临时把候选状态置 `approved` 以执行现有 apply 验证；交付 patch 候选仍是 `proposed`，issues 行也仅为瞬时输入。

## M1 现行事务限制

三个变化只触及 SU-000169、SU-000289、SU-000298 的三个段落；它们属于 M1-V03-04、M1-V04-09、M1-V04-10（当前批范围分别 11、12、12 个 scope）。但当前 pipeline 的每一个 M1 batch manifest 都锁完整 `patches.json`、`issues.tsv`、`issue-scopes.tsv`、`typo-candidates.tsv` 文件 hash。正式加入三条 patch 和相应 issue/scope 行，会使 **182/182 个 deterministic batch manifest** 漂移；只有三个 source-unit 文本/hash 变化，不等于 2,093 个 scope 都要重读。

`m1-assemble --help` 只有通用帮助参数，没有 candidate-root 或 dry-run；正式命令要求每个 batch 的当前 producer→counter-review→adjudicator 链匹配新 manifest，并写入正式 `zh-review.tsv`。所以当前程序没有三 scope 局部续接接口。按现有接口，需让 182 个 batch artifact/receipt 全部重新绑定当前全局输入；未变 scope 的已接受判断可由真实 M1 链明确继承，实质中文复核聚焦三处改字。旧链不能靠机械改锁、旧状态或本稿替代。此前历史跨阶段裁定的 13-batch 范围不覆盖这版全文件锁代码。

## 一次完成的 M2 绑定

1. **FORM-000201** 仍属 NOM-001840，“八极魔君”首锚从 SU-000151-P0006 移至 SU-000145-P0047；保留 P0006 作同位／共指证据，item subject 候选 `F800…2E72 → 5B76…5714E`。
2. **FORM-000552** 作为 NOM-001836“黑衣魔君” title-surface 候选，首锚 SU-000136-P0032、P0037 保留作与上官墨同现证据；当前 forms 表最大号 000551，该号当下空缺。item subject 候选 `0395…9E65 → DC84…32F7`。不新增“上官老魔” form。以上沿用已锁 0078 首轮／返修裁定与既有机械 diff。
3. 临界段 SU-000289-P0026 的 M2 disposition 只命中一组：`M2-SCREEN-F388-0203` / `item:NOM-000604`，模式 reuse，required claim `ZHOR-007524` 不变；local anchor hash 需由 `D0EC…075AA` 绑至试算值 `47D38…F8A9E9`。SU-000169-P0097 与 SU-000298-P0025 不在任何 M2 disposition 的 `local_anchors`。另将 active supported `ZHOR-006643` 的引文中唯一“从化身中期”更新为“从化神中期”，保 status、scope 和 claim 义不变。NOM-000177/193 的当前 M2 义项／来源 claim 锚分别在 SU-000091-P0007、SU-000103-P0058；NOM-000435 的锚在 SU-000298-P0024，均不重研。
4. 保持 M2 3765 input identities、2118 group IDs/membership 与 required-claim membership。新 candidate 必须把 `input-dispositions.json` 的 current critical、上述唯一 local anchor、`tp_source_migration.to_critical_sha256` 与 screening evidence file lock 一次更新；固定 migration 起点仍是 `AF04770D…11FA9A46`，既有 AF→D758 的四份 TP 证据继承，目标改为最终 B571 critical 并附最终 M1 受控修订证据。不重开 TP/N0或重新调查外部 claims。
5. forms、`ZHOR-006643`、stage evidence、manifest/PROJECT input lock 和 M2 projection 全部在同一新 M2 PROJECT P/C/A chain 中绑定；旧 `m2-external-project-20261004.inputs.json`（`9726…3B0F`）只作前版，不能复用。完整 M2 subject/projection/snapshot/gate hash 此刻不报数。

## 最小真实阻碍与标准步骤

M1 当前全文件锁缺少三 scope 局部延续能力，这是先行的真实阻碍；不在本 job 扩管线或放宽验证。根须先依标准 M1 chain/assembly 完成全 182 batch manifest 重绑，再以实际正式 critical 建一次 M2 完整候选。M2 v2 的 `m2-repair-assemble --dry-run` 可用，但代码要求已接受当前 M1、M2 gate 的旧决定已正式重开、正式 M2 snapshot 为 stale，并要求 stage evidence `prior_snapshot` 精确指向该 stale snapshot 的不可变历史副本。现有较早 E32 prior 不能代用；先封存届时确切 stale 字节后才可填 path/hash。完整候选还需全套 nomenclature 表、完整 `sources.tsv` 和 receipt registry。通过 dry-run 后，才由根按授权事务晋升并重捕获 M2。

本任务未修改正式 issues/issue-scopes/patches、M1 ledger/build、M2 tables/stage evidence/manifest、gate、snapshot、registry 或旧稿；未跑 m1-assemble、m2-repair dry-run／正式事务，也没有 receipt、M1/M2 重开或接受。

产物：`m1-patch-candidates.json`、`combined-local-repair-diff.json`、`pipeline-trial.json`；其输出 hash 及全部输入锁见 `handoff-locks.json`。
