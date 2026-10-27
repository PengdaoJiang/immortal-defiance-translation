# EM 中文候选独立机械核验

日期：2026-10-11  
本 job 身份：`01a12a2f-6a3e-7663-91ee-ee87f1ee60fa`，取自本 job `stdout.jsonl` 首行 `thread.started`。  
状态：机械重放与限定差分核验通过；未做文学 C/A，未接受、未安装、未写正式表或收据。

## 输入与复现

逐项核对 EM 声明的 handoff、67 文件 output lock、delivery、verification、input lock 和原脚本散列，均与派单一致。原脚本 `436A013E…` 未改写；隔离适配器 [replay_chinese_candidate.py](replay_chinese_candidate.py) 只把历史 B571 正文及段落清单路径映射到 AY job-01 的只读见证，并把脚本输出定位到本 job。复现由仓库根执行：

```powershell
python build/cli-construction/m2-d9a4-producer-and-chinese-verification-20261011-eo/job-02/build/replay_chinese_candidate.py
```

输入旧版本见证散列：B571 正文 `B57118A8…`、段落清单 `4D6960D7…`、D82 快照 `D82BBFAF…`；D82 同时与 `root-m1-thirty-install-20261011/prestate` 快照字节一致。它们是 EM 形成时的历史版本映射，不是当前正式读本。

当前仓库的 `build/zh-critical.txt` 为 D9A4 `D9A4BA1E…`，段落清单为 `EBE43470…`；安装记录 `DEB69530…` 确认 M1 已安装，当前 M2 版本与 M3 尚未完成。当前正式 M2 快照散列为 `BFBA13B4…`，其状态明确为 `stale`；候选继承的 `candidate/m2/current-snapshot.json` 仍是 D82/B571 旧快照，散列 `D82BBFAF…`。因此重放用 AY 字节映射验证旧锚，不把正式 D9A4 误判成输入漂移，也不把继承的旧快照当作当前绑定。重放产出的 EM 风格 delivery/verification 中“D9A4 尚未安装”等静态字段仅复现原 producer 模板；当前版本状态以本节上述安装记录和散列为准。

## 候选实际字段

- `items.tsv` 从继承的 3,338 行增至 3,375 行，新增保留号恰为 NOM-003359—NOM-003395。37 行均为 organization；canonical owner、depth、cultural density、recurrence scope、mistranslation risk 均留空。锚点在 B571 与锁定的 D9A4 段落清单中逐项核过。R025 实际表层为“吕家”，R038 为“朱雀圣族”；这里只核实其锚中文字，不裁定 canonical form。
- 旧、最终组织处分表各 69 行。重算得到恰好 7 个行键、12 个差分字段：E006「最小中文义与词界」；E018「处分」「P既有报告与理由」「声源／条件／同指限制」；R006「声源／条件／同指限制」；R009「本案挂接提案」；R016「P既有报告与理由」「声源／条件／同指限制」；R037「固定表对照」「本案挂接提案」；R043「固定表对照」「最小中文义与词界」。
- 37 条真实 M2 筛查材料仍在 `m2-screening-additions-37.jsonl` sidecar：逐条指向本候选完整 69 行最终处分表，并携带对应最终行；状态仍为 pending。正式 `nomenclature/input-dispositions.json` 未改，仍为 2,118 组／3,765 个输入。因此这 37 条尚未成为正式处分或接受结论。
- `chinese-origins.tsv` 从 8,895 行增至 8,896 行，只新增 ZHOR-020256，实际插在 020255 与 020257 之间；八个保留号中原有七行均在且逐行不变。新行只对 `evidence_excerpt_or_fact` 作 JSON 字符串内容转义，回解与 sidecar 原值逐字一致；ZHOR-004197 原行及 `accessed_at=2026-08-28` 未变，原始 sidecar 未改。
- 继承关联共 26 条：19 条 A 链引用和 7 条器物用法附记。另核实化灵草 7 个旧摘要值均进入 NOM-000058 当前 notes；两条 DS 完整值、3 条 dossier successor 均有对应实际落点；7 条器物附记的表层、范围锚及限制均落入对应 notes；2 条 claim-support 仍只是既有 claim 附件，没有新建 M2 版本。乾风 N02 旧筛查组未变，NAME-001299 仍为 NOM-000463 的「乾＋风」中文结构。

## 继承、保护与差分

ED02、EM 与本次重放的锁中，以下继承文件散列一致：候选 source registry `BC698099…`、English precedents `B66591E9…`、N0 coverage `B93C2175…`、正式 input dispositions `83ACC5C2…`、FORM `62E6616D…`、NAME `94CF0A2E…`、ZHOR sidecar `43941565…`、旧 current-snapshot `D82BBFAF…`。英文及 N0 文件仅核对锁散列，未读其内容。M1 安装记录也列明根 source、English、N0 等正式表在安装时受保护。

EM output-lock 为 `39BFAE61…`；本 job 独立重放 output-lock 为 `78991691…`。67 项中 65 项散列相同。另两项仅因必须使用本 job 输出路径而不同：`field-diff.jsonl` 的 37 个新路径及随值变化的 `new_sha256_utf8`，以及 37 条 sidecar 的处分表路径。只在内存中将路径归一到 EM job 并重算对应值散列后，两份 JSONL 均与 EM 文件逐字相同；没有发现其他差异。源脚本未在 EM 目录运行或写入。

## 本 job 锁与边界

- 适配脚本：`B87516F9…`
- 实际输入锁：`2E526FD9…`
- 本 job 候选 67 文件 output-lock：`78991691…`
- 本 job handoff：`565FE625…`
- 本 job verification：`061DBEFD…`

这些锁只证明上述机械重放和字段／继承核验。37 个筛查输入、ZHOR-020256、候选版本绑定及后续 P/C/A 均仍待各自流程；本交付不宣告 M2 或 M3 接受。
