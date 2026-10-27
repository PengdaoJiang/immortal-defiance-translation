已完成本 job 的24输入载荷：21项真实新增、3项残余正向输入，共56条claim、13条新增source和24个去向组。建议的 NOM-003336 单行 notes 在 handoff 中。

- [输入去向片段](./build/cli-construction/resume-m2-last24-payload-20261004-e/job-01/payload/input-dispositions.fragment.json)
- [chinese-origins.tsv](./build/cli-construction/resume-m2-last24-payload-20261004-e/job-01/payload/chinese-origins.tsv) · [sources.tsv](./build/cli-construction/resume-m2-last24-payload-20261004-e/job-01/payload/sources.tsv)
- [可复现生成脚本](./build/cli-construction/resume-m2-last24-payload-20261004-e/job-01/generate_payload.py) · [handoff](./build/cli-construction/resume-m2-last24-payload-20261004-e/job-01/handoff.md)

标准筛查器对这24项局部范围验证通过，23条继承链无错误；重跑输出一致。这不代表全池完成或 M2 正式接受。任务指定的 FAE7 校验版本来自锁定副本；执行时主线脚本实测为 31DF，已只读记录，未修改。