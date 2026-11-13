# 六件已审脚本精确备份准入：独立复核

2026-11-13 UTC；reviewer `/root/resume_translation_work/review_m6_final_reuse_design`。

**结论：接受此精确候选的有限白名单扩展。** 可由正式出口替换指定旧builder并按既有范围继续备份；本复核未替换builder、未build或上传，也不声明备份已经成功。

## 精确身份

- base SHA256 `b5d094eade0f6ef68b5f66746e77cea2c4e3cdb95fcd857f4a9170df10d71103`，与现场指定旧builder相同。
- `FROZEN.json` 669B / `b49210110ab87622720ff695b7fbb5ce26730c680659a3029b4e7fff69f44152`，四成员长度与SHA逐项核实。
- `next.py` 14900B / `0e8527b924700f3a900b3c8ae8166d669c861f4b4f480968a89dabfa3725a747`。

## 审查结果

1. 新增集合恰为六个准确脚本路径，没有scripts前缀通配。每件after长度/SHA与已独立接受的V2 frozen manifest相等，亦与本轮只读的六件实际安装脚本字节相等。
2. pipeline只允许准确原字节→准确V2字节的M；五个新helper只允许无前件的A。现有Git每commit差分提供A/M含义，删除/重命名/复制/类型变更仍由原入口拒绝。随后再次M、回退再改、不同旧pipeline、单字节漂移等不被此例外允许。
3. 检查位于每一个包含commit的变更循环内，不是仅检查最终diff；checkpoint cut再次核全部touched reviewed脚本的准确after身份。中间不允许藏一次越界改动再恢复。
4. AST及文本diff确认仅增加literal表、两个纯校验函数、allowed中的六路径分支、build中的逐commit/最终cut检查。所有既有常量原样，所有其他函数原样；剥离这两处新增build检查后AST与原build相等。
5. 原CORE精确例外、BASE/PREV身份、路径/commit/object/字节/bundle/ZIP限制、每commit无merge及A/M规则、六成员私有恢复格式均未放宽。13卷齐批边界、PROJECT状态与M7限制仍在；本扩展不准入未来M6最终ZIP/PROJECT接受，需要另行精确审查。

## 测试

原8项纯predicate/AST测试复跑通过，先验证base身份才执行。新增 `independent_tests.py` 四项通过：
- 六路径及V2/现场安装字节精确对应；
- 每件重复M与D/R/C/T/U拒绝（含仅mode变化的重复M）；
- 路径别名/近似名不获准；
- 每commit和cut检查在打包/输出步骤前执行。

结果见 `INDEPENDENT_TEST_RESULTS.txt`。只AST提取纯函数；没有import builder顶层、没有调用build、没有创建Git仓库或读取正文/全源/全目标，没有提交/上传。

## 限定

本次批准仅覆盖上述old→new脚本转换和固定builder身份。后续脚本版本或backup BASE/PREV变化不能冒用本结论自动放宽。真实备份仍需实际运行后核验输出及远端回读，不能把这些测试当已备份。

父线程另报告早先旧freeze误启动及中断；本复核不评估那次读取extent，不因本候选通过而将事故改写成未发生。这里只核备份白名单候选及六件现安装字节身份。
