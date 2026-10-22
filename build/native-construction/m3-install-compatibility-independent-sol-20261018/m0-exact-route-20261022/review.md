# M0 精确授权后值：独立限定技术核验

核验者 `/root/m3_install_compatibility_independent_sol`，2026-10-22；仅技术核验，不是候选作者、文学裁判或正式写入者。已读当前 AGENTS 和当前执行入口，仅取本任务必要依赖。

## 结论

**候选代码可按准确字节合并；冻结 `.patch` 不适合直接 `git apply`。**

代码 before 为 `CE88A25F2D152378BD0BAA10FB7EDF6359A70E1FEFA35EA2A8BA56B9F187C6A9`，准确候选为 `9FD1396A78CE179C7462ED61DB953AF452F804AFDB20C057550472F8B01D92AA`。候选保留严格 dispatch 前值、旧允许后值及其余拒绝路径；真实 M0/gate/英文许可恢复，无新的文学接受或历史重签。

冻结补丁 `849FB55FFA10185BDBF37240A510F0603B44D5BD59D86517104E393509F668F2` 末尾缺一条空白 context 行，hunk 仍标11/14；只读 `git apply --check` 报第17行 corrupt patch。根已明确不用该 hunk、不改作者冻稿，而按准确三行作既有受控编辑，并核完整脚本达到上述候选 hash；若只有行尾不符也应停核，不自行扩改。这个包装问题不影响候选本体，不需要重新文学生产或接受。

## 实际检查

- 核同所交 output-locks `71E14081829487BD0ABC31C0AC5D65B74FBEE3C4B9F2206689BCD3E2814B274B`、10件输出及24件作者输入。完整 raw bytes 证明仅增加两行注释与一个 BA0 字符串行，原 CRLF 区域及其余混合行尾字节不变。
- 独立 AST 对照：仅 `_legacy_live_target_matches` 的既有完整后值集合新增 BA0。移去这一常量后函数 AST 与前稿相同；模块其他 AST 相同。dispatch SHA 仍严格为 `94026F6BECFB6150A1D9569C35EB06D28E7B05BB70D47D13F924BCD940012EB1`。
- 旧 reviewed、operational、dispatch、F7BF、68D 五种允许值均在改前／候选通过；当前真实 BA0 在改前拒绝、候选通过。19个负例通过：10种非准确 live 字节、6种错路径、3种漂移前驱。额外核了可形成但 hash 已漂移的 dispatch 不能放行 BA0；非 AGENTS 路径的原始逐字同值行为保留。
- 真实 registry 标准校验有效；改前完整 M0 重现准确 AGENTS 阻断。候选只在本私有进程替换标准导入绑定，未改任何校验器返回或输入；通过真实 `_m2_external_english_permission` → 标准 gate → 完整 M0 调用取得实果。捕获 wrapper 只保存真实返回，没有替代结果。
- 实际候选 M0 `valid=true`，binding 为原七处受审变更及三项M3清单删除；`new_literary_acceptance=false`、`m1_re_signed=false`、`receipt_input_rewritten=false`。gate 的 local_source_structure_policy_accepted 由 false 变 true；既有中文、英语命名、pilot/style 四锁改前／改后均 true。真实英文许可由 false 变 true。

仅执行一次候选完整 M0，由上述标准 gate 调用；没有另跑 nomenclature 长报告、全库文学扫描或 m2-repair-assemble。未重新审裁 M1—M4、计都／632或任何译名。

## 保护与读域

按准确合装 manifest 核24个正式前态及其24份旧 byte witness 全部匹配，并核运行前后不变；作者旧锁及正式代码、AGENTS、M2/M3、gate、milestones、pilot/style 等必要直接依赖未写。84件输入锁见 input-locks.json；完整 M0 的必要传递锁由未改标准函数实际核验，没有刷新历史接受 hash。

运行时已有5份M5单位 `SU-000002/000003/000004/000008/000011` 的 bytes 与各自完整状态行前后相同，均仍 draft。只保护这些已有行，未把并行更新的整张status表锁成文学依赖，也不排斥其他新单位；未覆盖或回写任何M5成果。

实读 diagnosis、完整补丁、候选／前稿相关 matcher 和完整 M0 调用路径、gate／英文许可调用路径、必要 manifest 前态与锁结构；原小说正文、3355条文学档案和上游全史没有重新文学阅读。milestones 旧差分仅为本次未改兼容分支的依赖，不从中产生新判断。

结果保存在 results.json；verify.py 可复现限定检查。freeze.py 仅复核本次输入与已有M5行并生成本目录输出锁，不做安装。根仍须执行真实标准安装；本件不预签其成功、后续错误或任何新阶段接受。
