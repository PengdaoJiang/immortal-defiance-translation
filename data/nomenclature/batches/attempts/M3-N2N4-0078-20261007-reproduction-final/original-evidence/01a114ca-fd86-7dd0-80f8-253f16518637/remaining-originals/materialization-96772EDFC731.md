# M3-N2N4-0078 精确差分机械落实

状态：本 job 的机械候选，未接受。P 的有效英语和文学判断仅按锁定的 precise-delta 转录；本产物不签 P/C/A、receipt 或正式接受。宿主应从本调用的 `thread.started` 关联真实 task ID；本文件不以 owner 或继承 task ID 代签。

## 输入与落实范围

- 冻结 P：`build/cli-construction/m3-projected-producer-confirmation-20261007-ao/job-01/producer.md`；SHA-256 `1C1EBC424A62A441F9A35C4ACCFA748ECED16DB43B2BA112FD7B98B26E76D49F`。精确差分：`build/cli-construction/m3-projected-producer-confirmation-20261007-ao/job-01/precise-delta.json`；SHA-256 `48F5D60193BA58A1E8D9254A2E84AF2351C2AC0966845B414FA2C5EBE28F7300`。
- 基底：V 的 0078 producer candidate 与 row diff，分别锁为 `A502F0A7CEC66055E866903C4593B9923107E4501E1BBE53ACAEC89A621BFACB`、`31D4608CA0D709599E64DEB21A796F283B9824279ED5AD522E6C1E3C7B10F9E6`；N 的完整 effective-uses 输入锁为 `51DE8FE41B67AA239B52CF24F27C02B6F64E9B812444DD88725751E41FF0496E`。只复制本包所需输入及候选文件，没有复制全表库。
- 仅落实 5 条保留 ENPR-001725—1729 插入、7 条表行字段更新、6 条有效 use 字段更新。表 diff 保留 V 的原 84 行字节并追加 12 条操作；有效 use 文件维持 2041 行，仅六个精确选中行改变。
- 原 P 选择的 18 个 selected REND 与英语逐项相符；所有相关 source ID 均可解。18 项有效 use 共 2040 行，另有 NOM-001080 接口 1 行。115 个处置为 114 个保留排除及 1 个正向重分类；后者不重复计入正文。
- 候选中恰与五条 ENPR 插入对应的五条旧 CJK English projection-gap 引用已移除；N 的四条未决标题记录按原锁保留，仍无 owner／英语分配。历史／前任字段及其余未列字段不变；不生成用法英语、ID、owner 或测试，也不把 history 字段当成 current English。

## 标准哈希与当前版本

- 首次脚本运行已完成唯一 M2 gate 及其状态/源文哈希断言，随后只因本 job 的 inputs 子目录未创建而在复制首个输入时停止；修正目录创建后复用该次通过观察，没有第二次 gate 调用。 gate 观察记录说明原始返回正文未持久化，仅记录实际通过的函数返回字段检查及其后置源文哈希检查；不是 receipt 或接受。当前 M2 snapshot `D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA`、中文 projection `F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C`；当前源文 B571 `B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0`，paragraph manifest `4D6960D72CB039F5C23557820204448EAB82B8301E06C9F21AC8B3FEB40328BD`。
- 18 项 M2 item subject 均与基底相同；canonical M3 input manifest 保持 `38862CCDF4D2BBC7B54C93585B6F911133D19D554A516F188E86107E7EC6B7F2`。
- 使用 pipeline 的 `nomenclature_item_subject_sha256` 与 `m3_n2n4_batch_subject_sha256`。旧 subject `7F4D827598ABFE2D70BE530C0FB0B5107CF45D930435E03E4B4CD3CDC3CE9588` 已被实质差分取代；本包新 subject 为 `CE3B438A8A026714BA7939DECF68AD541F115BF5775FBD4B6C6D2998AF823EE5`。

## 交接文件

- `packages/0078/producer-candidate.json`：完整本包候选，更新 package/item subject 与本地 N4 use 路径/hash，并移除已由五条精确插入解决的旧 CJK English gap 引用；接受字段仍为 null/false。
- `packages/0078/row-diff.jsonl` 与 `packages/0078/effective-use-line-diff.jsonl`：实际有限行差分。
- `packages/0078/effective-uses.jsonl`：完整更新后文件。
- `input-manifest-check.json`、`standard-function-checks.json` 与 `handoff-locks.json`：标准函数值、精确差分检查和交付锁。
- `materialize_0078.py`：本包可复现生成逻辑。V 表仅作为带锁的只读计算输入，不复制整库。

真正 P 仍须确认这些确切候选字节，独立 C 须核实际英语，A 与全量 M3 事务仍待根任务完成。本机械产物不等同于接受。
