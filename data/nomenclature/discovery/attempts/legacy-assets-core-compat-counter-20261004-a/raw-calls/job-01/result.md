已完成并冻结，结论：**修改后采用技术候选**。

- [反审报告](./build/cli-construction/legacy-assets-core-compat-counter-20261004-a/job-01/counter-review.md)
- [候选、补丁及测试锁清单](./build/cli-construction/legacy-assets-core-compat-counter-20261004-a/job-01/freeze-manifest.json)

38项相关测试通过，真实P/C绑定的finalizer运行成功。旧recovery套件的receipt快照漂移如实保留。

未写主线、registry或gate；保持`new_literary_acceptance:false`，不表示M2通过。