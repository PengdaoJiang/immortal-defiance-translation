# G consumer compatibility candidate

状态：技术 P 候选，待根任务派独立技术 C；不是正式写入或 accepted。只在本job保存候选和测试，没有改根pipeline、termbase、gate、receipt或milestone。

## 输入与差分

- G裁定：`data/governance/incidents/legacy-assets-G-20261004.adjudication.md`，SHA-256 `133CADF78D6C87134E65C35D7BF35E6557196C4C11DA3A5D8EEA79DE3B86AD9B`。
- 锁定反审：`build/cli-construction/legacy-assets-G-counter-20261004-a/job-01/counter-review.md`，SHA-256 `D771A33084E70B3338E8F9C4A7137361724BD1F6F713060FFF2BC38EB95788DC`。
- 候选基于指定主线 `scripts/novel_pipeline.py` SHA-256 `8A68D1C1BB4BFCB54CCF26177B80B47204363550564B6B3BF4053045AA5C6951` 的精确副本。

候选在 `novel_pipeline.py` 中只实施本裁定消费差分：

1. 活动`TERMBASE_TABLE_SCHEMAS`、验证、报告和fingerprint只消费entities、terms、aliases、relations、term-variants。旧candidate计数、count manifest读取、candidate与canonical英语相等校验及promoted统计退出；报告明确写`legacy_candidate_audit: retired-not-revalidated`，不记成零条或已复核。三份旧文件的正式原字节未改。
2. `DECISION_REQUIRED_LOCK_PATHS`不再要求旧manifest及两候选表。保留M4 style-freeze已有的manifest历史引用；它不进入M3候选校验或当前fingerprint。
3. M3 item promotion subject继续哈希当前owner整行、匹配alias、variant、relation行及英语／notes字段，只移除候选表投影。M2 seed只有在`external_route and v2_english_history`时读entities/terms；其余路径仍读五表。
4. M3候选装配不再读写旧manifest，只原子写入当前五表及原有Nomenclature、source、receipt输出。M1/M2 accepted前置、current M2 snapshot、input/output hashes、三互异P/C/A、全active batch集合、coverage及post-write验证均保留。

源代码哈希：8A基线 → 候选 `896C88E934C53438C7CB6B57BF59931FA8B200DBF959AD324414B928961496BF`。测试哈希：原`tests/test_termbase.py` `D95600076A6366A5EBF145EFACE154E28034F119D04AE7372AB6DDF4B531951C` → 候选 `92761142A2E1B6461F5EE63E3317D7B886027D5F7B58BE744EC4C47677084F25`；新增`test_g_compat.py` SHA-256 `01C7282ED4E12302A010273A6B37008236195D6D01D910060C968CECD015A144`。

## 验证

从job目录可复现：

```powershell
python -B -m py_compile candidate\novel_pipeline.py candidate\tests\test_termbase.py candidate\tests\test_g_compat.py
python -B -m unittest discover -s candidate\tests -p 'test_*.py' -v
```

结果：编译通过；27项定向测试通过。覆盖旧候选/count/manifest缺失或历史字节漂移、fingerprint不受旧字节影响、五表坏owner/时间/锚拒绝、现行M3 owner英语/alias/variant/relation/notes改变subject、M3 input和output投影漂移拒绝，以及M1或M2未接受、重复task身份、缺batch item coverage和缺PROJECT链时的现有拒绝路径。M3全batch集合和原子post-write条件由候选结构断言确认。

未运行根build/doctor或M3正式装配。当前五表QA在本地数据`entities.tsv`第349数据行仍报告`夜无忧`不在`SU-000899`锚中；候选保留该拒绝，不改数据或裁定身份。M2当前未accepted，故不把候选测试结果称为M2/M3验收。

## 根目录后续交接

根`milestones.json`当前SHA仍为`03DDB6FC687453802C1C2180253EAE58F3D26EB42C10B9DAA2B5B9CC2DC32E56`。M3的`deliverables`数组中，建议精确删除以下三项（当前零基位置`/milestones/3/deliverables/9..11`）：

- `data/termbase/corpus-manifest.json`
- `data/termbase/candidates.tsv`
- `data/termbase/candidate-links.tsv`

这是H-02/H-03七差分之后的独立增量，不能加入或改写正在审查的七差分兼容subject。待七差分链闭合后，最小proof接口应作为独立后继证据，连接核心job指明的`data/governance/incidents/M0-M2-LEGACY-ASSETS-COMPATIBILITY-20261004.json` successor记录，由现有`m0_external_route_compatibility`路线消费，并在fingerprint中加入其证据路径：绑定父兼容记录ID/SHA、G裁定SHA、`milestones.json` before/after SHA、上述三个JSON路径的精确remove操作，以及milestone contract定向复验结果。独立技术C核对该锁定P后，再由根主任务正式消费。不要刷新旧gate锁或借旧签名确认这项新变更。

本job运行时根pipeline当前SHA已观察为`AF88D8CD837121343A778F44CE8BDB56441D74707E378C3E7BC33DAF6C14067E`，与本候选基线不同。候选未重基或覆盖根文件；合并时将此处G差分移植到届时current版本，尤其保留并行core/new-ID任务可能加入的fingerprint证据路径，仅移除旧termbase manifest依赖。
