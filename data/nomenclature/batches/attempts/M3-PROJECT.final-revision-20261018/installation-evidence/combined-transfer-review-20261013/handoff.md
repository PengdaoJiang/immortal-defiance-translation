# 两项技术候选的准确合并稿：供同一独立通道核验

主任务 01a0b8cd-4168-7bb2-a7fd-afa33b150d85 于2026-10-13准备。本稿不是文学P/C/A、新的数据合成出口、M2/M3接受或正式安装。正式pipeline仍C1C084B790F4A75990EFA5B9AAC39B3918BD85D989605A63E6317FBB35F87750。

候选pipeline为 `candidate/scripts/novel_pipeline.py`，SHA FBE3535141AE557552AADF17C9D4E7BC17F78C99222E544ABED2C1D36053B59C。候选政策为 `candidate/docs/editorial/termbase-policy.md`，SHA F2E9A3EC063E05115CC3E61C4B4213A27778AE1E868575AFFE47FD73080E7CC9。

准确生成：先原字节复制已冻 `build/cli-construction/m3-literary-carrier-compatibility-technical-20261013/job-01/candidate/`（pipeline A624DA59694E413300EC606F66C2CC2D5C27CDBBF84DE4D78D41621786FD9F77），再以 apply_patch 原样应用 `build/cli-construction/m3-m2-view-boundary-technical-20261013/job-01/m2-name-view.patch` 的三个实质hunk（SHA36EB0E4478CE96FF341FF0F2A8B6BBAA66FC5D4CA9134775AB40FE55A43782CC）。没有手改逻辑或表格。政策和四个支持模块原字节复制，两个测试文件同已冻兼容候选；baseline保正式原字节，供测试断言未变合同。

历史视图候选输出锁0067B002138A548698A7BEE253B748B9054F2F91EB05228E42F640578C2FAA8C；原作者01a133e7-19bf-7671-9f21-44e1e0a08a83，真实运行completed。主任务全文读handoff、完整patch、三测试脚本，核3831输入输出entries无差；其48检查和真实guard声明仍属原作者，独立通道正在复跑，不冒称主任务已完成独立复核。

字段/GB兼容候选输出锁1072347A3095B3A4444B5D62C0A58A06518797C53F57357EF969719A9B1A4DE3；真实作者01a133f8-2d48-7311-a384-1fe45566d5c0。它已落完整handoff/候选/测试/锁，但随后因Selected model is at capacity结束，宿主request维持failed，不改成completed。主任务完整读handoff与相对F177的patch/政策差分，核104输入30输出无差；只将实际已存冻结候选交独立核验，不以失败运行声明成功或免除验证。更早F177表示候选及其16测试阅读/复跑已完成，原锁保留。

主任务在本准确合并稿执行31项调用路径单元测试，31通过、0失败、0错误，实际进程exit0。命令为 `python -B -X utf8 -m unittest discover -s build/native-construction/root-m3-technical-combined-review-20261013/candidate/tests -p test_*.py -v`。这包括原16测试和15新增方法；测试fixture是隔离synthetic schema-1/测试身份，不是项目接受。本稿尚未跑合并后的真实M2 guard、正式安装后QA或最终3355命名接受。

独立核验应确认：历史M2 NAME视图仍从真正接受P的原锁读取而不改旧hash；中文、notes、身份/状态变化和来源仍严格；原P的两套字段表达与FORM/TERMVAR条件原样被核而不迫使文学改写；中文正字法规范只在真正接受的明确proper-name-pinyin-route内适用，不冒作英语术语出处或增加专业英语/attested计数。所有实际链、完整subject/字节/三身份和当前表绑定不得放宽。无新表单/分数/文学规则引擎。

本稿冻结后不原地修改。独立通道可在自己的副本继续准确测试，复用已经通过且未改变的技术片段但核清合并接口。只有主任务收独立明确结论后才可正式安装；真实文学P/C/A及18包完整交付仍走现有流程。M3后停止。
