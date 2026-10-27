已完成供独立反审的来源字段 P。产物均在本job目录：

- [逐行补丁与锁定信息](./build/cli-construction/resume-m2-fullpool-finite-repairs-20261004-j/job-01/source-fields.patch.json)
- [P说明](./build/cli-construction/resume-m2-fullpool-finite-repairs-20261004-j/job-01/source-fields-projection.producer.md)
- [完整sources候选](./build/cli-construction/resume-m2-fullpool-finite-repairs-20261004-j/job-01/sources.candidate.tsv)
- [候选生成与验证脚本](./build/cli-construction/resume-m2-fullpool-finite-repairs-20261004-j/job-01/materialize_source_fields_patch.py)

修正了91行：73条教育部辞书改用现有 `authoritative-reference` 层级；其余18行映射到现有来源类型，并保留来源资格与载体说明。共改74个tier字段、18个source_kind字段，未改authority或其他来源事实。补丁记录了逐行前后锁、当前claim及成员外部claim关联和C/A证据哈希。

冻结pipeline对完整候选校验后，来源表错误为0。整包校验仍为 `valid=false`；输入报告记录388条错误，这次候选调用报告609条，差异已记录但未扩查。产物未获接受，也未宣告M2通过；可交Astra独立反审。