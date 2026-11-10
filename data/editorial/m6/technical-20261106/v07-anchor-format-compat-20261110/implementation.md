# V07旧字段有界reader兼容候选

状态：仅技术候选，等待独立审阅和唯一正式写入者应用。未修改项目R、Git/index、任何P/C/A锁件或正式译文。

## 结论

真实原43改和SU663P42新1改没有源身份冲突。44条的旧`source_critical_sha256`确为其对应target的整unit hash；同条完整`source_anchors[0]`逐项准确绑定实际段ID、source_line、段hash和patch_ids。当前target的unit hash同时与认证source-unit一致。

真实43＋1完整final A以及选定P/C直接链，通过候选reader全入口的纯内存定向逻辑测试：16 unit、940段，44个确切P after和896保留，所有非en字段完全不变。只计算内存返回值以断言，没有调用正式prepare命令，没有发布正式plan、patch字节或tree，没有运行正式QA/install。测试不作任何文学裁定。

## 最小变更与边界

- 旧`source_critical_sha256`仅在完整段anchor已经验证通过时，才额外允许等于该target已与认证源核对过的unit hash；标准段hash语义继续保留。没有明确完整段anchor时，unit hash仍拒绝。
- 显式`source_unit_critical_sha256`继续独立严格等于同一已认证unit hash。假unit字段、假段字段、矛盾或缺失anchor都不能相互救济。
- 实际V07每条用`base_commit`，root用`base_git_revision`。仅在现有完整source_anchors/base_file组内把它作为revision等义拼写读取；所有并存别名必须是完整commit形状且等于该delta root revision。没有放宽完整组要求，也不打开历史Git对象。
- `before_sha256`/`after_sha256`和既有`*_utf8_sha256`逐个核对实际UTF-8串，并存时均须正确。`base_git_blob`和`target_segment_ids`如显式出现也须准确绑定当前target；before仍须严格等于实际当前en。
- 既有完整source/base/text检查、P/C/A身份和冻结链、source admission、字段作用范围、A条件、重叠检查、HEAD检查都保留。规范化内存结果中的source hash仍是段hash，原件不改、不重签、不复制规范化P。
- 未增加新框架、服务、schema或文学接受层，未改V05 reader。其他旧表示由既有回归覆盖。

## 文件与精确身份

- 原reader SHA256：`d79ef45600a4ce75aa57fd5d70ced6326b656c5a99792c87e27770ff67869001`。
- 候选`./scripts/optimized_translation/combined_adjudication.py` SHA256：`2fd7424df0eb0eb66e8165cb8cf4a2e9ea8cc4f56203c533a9a7b758ae19369a`。
- 最小代码补丁`reader-compat.patch` SHA256：`8dd19987ab1383e13205bd84db934600149094b1bdb7d432d2c4baa23059db71`。
- 永久窄回归`./scripts/optimized_translation/test_v07_anchor_format.py` SHA256：`723c1a738c3d233516188420581dc7697619b4843d89162ed4724ccd5d5f7668`。23个新增test方法，含严格拒绝分支的subtests。
- `candidate-with-tests.patch`包含同一最小代码补丁和永久新测试文件，便于正式写入者自行选择应用方式。
- 所有交付文件的精确SHA256在`SHA256SUMS`。

## 实测证据

1. `evidence/v07-source-fields.json`：独立纯字段核查44条，Snapshot+scoped_source，认证index SHA256 `9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca`。快照`bd82fcc69ad1f57370609588e93a50daf444acb2`，仅读15个有改动unit的881段/584854 source bytes。包含每条段/unit身份及全部对应target身份，无正式准备或文学判断。
2. `evidence/real-candidate-reader.json`：真实final A全入口纯候选reader测试，快照`e4ed578d0308f727caefa87b148e228bb21b1a7c`。认证16 unit/940段/624736 source bytes；原reader在更早的完整V04组检查准确拒绝，候选完整读通43＋1。证据SHA256 `a68072166c69af618631aae11065b397ac482cde416c140d442401f4545e53f4`。读取的确切A和两个delta的bytes/SHA/Git identities均内附。
3. `evidence/unit-tests.stderr`：111项定向测试全通过，包括23个新窄回归、既有combined/V03/V04/retention类和旧single协议测试。每次项目import都先确认唯一/tmp pycache_prefix未存在，再使用`python -B -X pycache_prefix=...`；未清缓存。
4. 首次测试命令误选了整个retained模块，111项通过之外，其中一个无关synthetic tree/QA路线在import `scripts`时因PYTHONPATH不含R失败；它未进入QA。完整原始失败日志保留在`evidence/initial-test-invocation.stderr`，没有隐去。随后将范围限为所需纯reader `RetainedCandidateTests`，111项全部通过。未为修复这一测试调用而扩展工作到tree/QA。

原43 changes SHA256仍为`2e03b50b8254d4713750bdc53446b7c58c995ccd0773ba01476484f58bbc9a38`；新1仍为`c4fae95823e206bdf8d77dd6212f9464628c9ce309f4d9852408ad064064b4db`。

## 复现与应用

在未安装V07、且上述基底身份仍一致的项目R上，设置R后运行`bash reproduce-unit-tests.sh`可重跑永久及既有定向测试。脚本只输出结果，不修改R。真实证据程序`check_v07_source_fields.py`和`check_v07_candidate_reader.py`均显式接收`--repo`、`--index`和指向本候选目录的`--output`；后者对原reader的预期拒绝仅适用于尚未应用补丁的原reader SHA。

独立审阅者应检查最小diff和永久测试。正式写入者应用时只接收候选reader及永久窄回归，证据按现有项目惯例选取。真实候选检查时的HEAD后续可以已正常前进，应用/正式接收仍须由父任务选择当时最新认证快照重新走其原有必要检查。此交付没有正式prepare、QA或install通过的声明，也不授予安装或文学接受。
