# EN02 无 ENPR 行的局部载荷准备

状态：本 job 的机械准备候选，输出文件已哈希锁以供交接；仍待文学生产者单独确认并冻结确切内容。未写正式表、未分配标准 ENPR ID、未产生收据，也不构成接受。

## 基底与现表核对

- FB candidate-combination/output-locks.json：SHA-256 4AB385BBCB54784765B29C4C00BE39F5D84D14A5943E124630372B3DCA6175CB；独立 FD 报告：C46F3BACA4570845DE66ECC2C6C19CD71F66ED5C6EF793D0B17B8BA4FDBCB747。两者沿用，未重放全树校验。
- 目标集合为 EN02 锁定 selected-main-values.tsv 的 687 个唯一 item_id：species 106、abilities 171、artifacts 316、0079 94。
- FB 当前 english-precedents.tsv 有 2,170 行；目标中已有 298 行、覆盖272项。EN02 冻结 english-precedent-records.tsv 的这298行与 FB 当前表按 precedent_id 和全部13个标准列逐行相同，未复制或改写。
- 缺 ENPR 行的是415项。显式英语来源绑定只覆盖其中12项、共21个 item/source 组合；本稿据此准备21行：16条 analytical-equivalent / verified 构件或母名对应，5条 attested / excluded 的 kalpa 负控。precedent_id 均为 EN02-LOCAL-... 局部键。
- 其余403项没有显式英语来源绑定；其中3项只有中文 N2 来源，另400项没有显式 EN02 N2 来源绑定。按锁定处置保留无外源或透明本地构造，不为它们造来源、事实或英语先例。
- DILA kalpa 仅作时间单位负控；001982行把其范围限于早期“第三灾劫”说法，后续 Gift of the Ancient Ancestor 不作 kalpa 对应。0079 的选词、源限和这一区分来自冻结 P/C/A 链及原 C-S07 访问记录。原P-BA-source-mapping.json说明当时不新发ENPR行，并明确限定后续物化规则；本稿只将既裁来源对应和限度排成局部标准列，不扩写结论。
- IEP / SEP / Pregadio 来源只支持 yin–yang、qi 的构件背景；Kyushu 来源只支持朱雀母名 Vermilion Bird。虚构的 Insight、Qi Condensation 层级和 Fourth Awakening 整体均未标成外部直证。保留原 source_id、source locator、source version 与登记访问日期；没有外访。
- EN02 主选旧载荷与当前 FB consumer 在 NOM-001389 有一处跨包覆盖：旧值 Celestial Venerable’s Nie Trials，当前 FB 值 Heavenly Venerable’s Nie Trials。该项不在本稿21条缺口载荷中；采用当前 FB after 消费者，本稿不据旧值派生 ENPR 行。

## 准确定位

P/C/A项目定位见 input-locks.json 的逐文件 SHA-256：M3-N2N4-0079-20261011-remaining/P-n-item-choices.jsonl 按 item_id 和行号；同目录 P-BA-source-mapping.json 的 english_precedent_policy；同目录 C-BF-counter-review.md 的“专业来源、用途与访问限度”；同目录 adjudication.md 的来源段。沿用 build/cli-construction/m3-0079-literary-counter-20261006-r/job-01/external-source-review.md 的 C-S01、C-S02、C-S03、C-S04、C-S07、C-S10 原始源事实和访问边界，以及 build/cli-construction/m3-bounded-literary-counters-20261007-i/job-01/source-limits.md 的版本与定位修正。

## 交付

- enpr-local-payload.tsv：13列标准字段、21条局部载荷。
- input-locks.json：锁定本稿用到的基底、schema/validator、EN02 现值及准确 P/C/A 和来源限制。
- output-locks.json：锁定载荷、说明和输入锁；自身不做递归哈希。

本稿没有更新英文候选、来源注册、名称选择、M2 版本绑定或正式验收状态。status=verified / excluded 表示来源材料中已裁的证据处置，不表示本局部载荷已经接受或正式安装。
