# 梦道 781／1169 局部挂接交接

本 job 只把已锁独立 A 映射到当前 M2 候选，未外查、未新研究、未派辅助。产物仍是候选差分，不代表 PROJECT 签收、M2 接受或 M3 启动。当前真实 task ID 由宿主从 `thread.started` 绑定；本交接不代签。

## 受审链

- P：`data/nomenclature/discovery/r1-20260919-retirement-three-rework.producer.json`，SHA-256 `793E1EB01A94BEB8316D0DE7C23F00CBACDDDF26D22E601792D8EED71966DD56`；对应 producer task `/root/r1_v06_rework_producer`。
- C：`data/nomenclature/discovery/r1-20260919-retirement-three-rework.counter-review.md`，SHA-256 `2DBDC1A957B928BC4CA51B224DAB36034C2B4781F394377B4DEA00F753E849C0`；counter task `/root`。
- A：`data/nomenclature/discovery/r1-20260919-retirements.adjudication.md`，SHA-256 `27C506A4658ACF91D1C6DFE1E6277D3A037E185C7B1508FD34A9F3DCEFEB9BBB`；adjudicator task `/root/r1_n1_seven_counter`。

A 明确撤销 1169→781 旧 merge：781 是修道第二步修士所称悟境，kind=`other`；1169 是王林融合梦回远古与散道感悟后创的术，恢复独立研究。1169 的历史词头和治理位置保留，研究批次指向 M2-N1-0059；这不等于该批已接受。FORM-000532、FORM-000537 回到 1169；依据已裁 RET3-FORM-DREAM-ART，为 1169 追加 FORM-000551「梦道」，锚定 SU-001281-P0020。原 TERM-0446 留在 781；不合并 owner。

## 候选差分

- [item-fields.patch.json](item-fields.patch.json)：781 的 kind 与中文 notes；1169 的 research_status、recurrence_scope 与中文 notes。各字段均含 before/after、候选行 canonical 哈希和 P/C/A 指针。
- [forms.patch.json](forms.patch.json)：FORM-000532、FORM-000537 的 owner／notes 差分及 FORM-000551 append 记录与 component 锁。
- [forms.append.tsv](forms.append.tsv)：FORM-000551 的单行 TSV append。候选 forms 中无 FORM-000551，也无「梦道」surface；545—550 保留给原预约。
- [identity-attachments.json](identity-attachments.json)：附上两条 A 已裁 localclaim 原组件，不分配新 ZHOR ID 或新收据；只对仍 supported 且与 A 明确冲突的 ZHOR-006719 提出 supersede。保留原 claim 文本、作者任务 `/root/m2_178_200_close_read` 及 receipt 指针 `RCP-20260828-0553`。其余五条相关 claim 已 superseded，未改。

## 锚点与差分核对

当前关键文本为 D758，SHA-256 `D7587CC49EF6DF29944F00F8FA821E2333D02A842CB28B13CF98A38037958D00`。P 锁的 20 个相关正文段哈希在当前 paragraphs manifest 中全部相同；SU-000831 与 SU-001413 的整条 source-unit heading 锁也相同。核对锚点的 `patch_ids` 均为空。AF047 与 D758 的全局锁不同，因此只据这些具名锚点确认，不延伸成全书复读结论。

现行 pipeline fingerprint 按任务声明记为 `31DF739E561D6E9020823F5BB3420B4BC43AA6475F787B2FB797CB5015480294`。重算了候选 before/after 记录哈希、P 组件 canonical 锁、forms append 行哈希及相关锚点锁；全部吻合，候选三份 base TSV 的输入哈希未变。

| 产物 | SHA-256 |
| --- | --- |
| `item-fields.patch.json` | `D00EBC53E6442D52C6900775C133B49EDCDE5A4E2FC7395DFE72BEB08A38B50E` |
| `forms.patch.json` | `0F979CCD206EDD871FEAE7E1BE83FAC975673EFA36B89DEA0AEE1DA12A74F6DF` |
| `forms.append.tsv` | `99D8D52498C0F47132C802F573937D705093FEDF458DBE2B6C3677E5C97642BC` |
| `identity-attachments.json` | `79A315138A592F0915D993FB24C9FD1C9486F990B0AE08F754DDD9C700A13DFA` |
