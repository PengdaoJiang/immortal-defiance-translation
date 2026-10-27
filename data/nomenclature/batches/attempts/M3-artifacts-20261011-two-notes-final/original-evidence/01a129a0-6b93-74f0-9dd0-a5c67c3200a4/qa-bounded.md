# 两句后继：有限只读核验

2026-10-11，P `01a129a0-6b93-74f0-9dd0-a5c67c3200a4`。在当前job执行 `python -B .\verify-readonly.py --preflight`，退出码0，输出 `byte-checks-pass`。该命令只读取文件并向stdout报告，不生成文件、不安装候选。

| 已完成比对 | 结果与限度 |
| --- | --- |
| 13个直接输入锁 | 现行AGENTS、收据schema、根A、CJ/CV各3个指定稿件、生成中文、段落清单、M2快照、items全部与输入锁相符。 |
| 2个历史阅读范围锁 | CJ与CV的source-read-scope原文件哈希相符；没有把其阅读量算成本次亲读。 |
| 4个保护文件 | patches、task-receipts、forms、chinese-origins与读前哈希相符；未写入。 |
| 三个CLI身份 | 本份、CJ、CV均取各自stdout首个thread.started，三者互异。根A身份依指定已锁裁定承接。 |
| 2条正式旧值 | 本份old_value＝当前items.notes＝CJ old_value，逐字相等。 |
| 2条CJ候选旧值 | cj_proposed_old_value＝CJ new_value；CV reviewed_delta与CJ对应完整记录相等。 |
| 3处精确替换 | D08首句1处；D12义界1处、末尾证据锚1处。每个旧片段仅出现1次，按列示替换后逐字等于完整new_value，其余候选字节未变。 |
| 19个新读源段 | 清单一基行号、source_line、完整zh_critical及段落SHA256均相符；每个引文在B571生成读本中均有唯一实际字节位置。 |
| 21个载荷basis锚 | 均在4D69清单定位且文字哈希相符；其中回鼎10个继承锚仅机械定位，没有借核验冒称重新阅读。 |

输入清单SHA256：`DFA25B0F28B73C3E895A74C50C4D18CF4BAFC5E0614141C860818CD1BBE17E82`。

载荷SHA256：`9D48B4B0CF728DC20808F4839835525CE5400D46B9BD0BCA10F5CACAD192CBDE`。

复核完整冻结包可执行 `python -B .\verify-readonly.py`；该模式另核producer的subject行、handoff输入摘要、输出哈希与字节数。这里记录的是已完成的preflight结果，不预签尚未写出的handoff字节。handoff自身不含自哈希，其最终哈希由交接时只读计算。

未运行PROJECT或全包门禁，未重算中文projection，未执行正式安装，也未核定任何新的forms枚举或未来收据。脚本不判断句意、声源或两处所指是否同物；这些属于producer论证及后续独立C/A。文学采用尚未发生。
