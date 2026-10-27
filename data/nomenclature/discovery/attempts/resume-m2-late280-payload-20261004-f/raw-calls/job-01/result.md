已完成本份 280 输入挂接生产，产物仅写入当前 job 目录。

- 交接与复现脚本：[handoff.md](/./build/cli-construction/resume-m2-late280-payload-20261004-f/job-01/handoff.md)、[generate_payload.py](/./build/cli-construction/resume-m2-late280-payload-20261004-f/job-01/generate_payload.py)
- 数据：[输入分流片段](/./build/cli-construction/resume-m2-late280-payload-20261004-f/job-01/payload/input-dispositions.fragment.json)、[中文来源claims](/./build/cli-construction/resume-m2-late280-payload-20261004-f/job-01/payload/chinese-origins.tsv)、[来源表](/./build/cli-construction/resume-m2-late280-payload-20261004-f/job-01/payload/sources.tsv)、[280项清册](/./build/cli-construction/resume-m2-late280-payload-20261004-f/job-01/payload/census.tsv)

标准局部验证通过：280/280 输入，179 个继承正向组、101 个无需追加组，295 条 claims、69 条来源记录。全池诊断仍为 280/3,765 且不完整；**本产物未获接受，也未写正式表或receipt**。第二次运行输出字节一致。

清册分别保留了比较、考虑、来源撤挂、旧claim撤回及claim级限缩；NOM-003226 overlay 仅挂接该项。SOUL74/Q2 的 About 页只作来源资格记录，不产生文化claim。