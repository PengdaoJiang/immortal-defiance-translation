已在本job交付**未接受的技术P候选**：[代码候选](./build/cli-construction/legacy-assets-G-consumer-compat-20261004-a/job-01/candidate/novel_pipeline.py)、[定向测试](./build/cli-construction/legacy-assets-G-consumer-compat-20261004-a/job-01/candidate/tests/test_g_compat.py)和[交接说明](./build/cli-construction/legacy-assets-G-consumer-compat-20261004-a/job-01/candidate/handoff.md)。

候选基于指定的 `8A68…6951`，SHA-256 为 `896C…96BF`。定向测试 **27项通过**，覆盖旧文件缺失或漂移、五表锚点与外键、M3 subject和输入漂移、M1/M2前置、P/C/A身份及coverage约束。未运行根目录build、doctor或正式M3装配。

根pipeline目前已变为 `AF88…067E`；本job未修改根文件，合并时需把候选差分移植到届时版本。交接说明列出了milestones中建议删除的三条M3 deliverables，以及不扩七差分兼容subject的后续proof接口。当前五表QA仍报告`entities.tsv`第349行“夜无忧”与`SU-000899`锚点不匹配，候选保留了该校验。

自动审核阻止了清理job内测试生成的`__pycache__`文件和空fixture目录；它们留在candidate目录内，不影响候选和测试结果。