# 七处旧资产精简：技术兼容裁定

日期：2026-10-04。裁定任务：`01a0b8cd-4168-7bb2-a7fd-afa33b150d85`。

本裁只实施 A01／A02、B06—B08、H02／H03 已独立审裁的七处文字和清单精简，不新作文学接受，不改既有 M0／M1 接受稿、receipt、底本、patch 或旧研究锁。对应原 A／B／H 裁稿及修订清单保持原字节。

生产任务 `01a10449-3ecb-7af0-97fb-ad0b15e74bad` 的原 handoff 锁为 `B023B8387A740BB91156C8C0D5F2CDF5B6F687BE2313CC5497834ABCF88D249D`，原兼容候选锁为 `0BC550B5FA9E016DADCBD12D060E4C190F55D7B3E9AECA627B201DD6FD7214A1`。独立反审任务 `01a1046e-a516-7373-bbcc-827c1be8b4e7` 的报告锁为 `64E9D9F02771826A4F89AA82CD664DEC600C070F3422FFA364E0620A8005172A`，技术审查清单锁为 `D657488B48A455004D2BDC9E3137706A99A601B61F23AF96C2CF462F29D112E9`。主任务已读取原交接、完整反审、技术清单、最终清单、七处精确差分及修正代码。

裁定：采用反审修正版。拒绝原收尾器要求生产者为后来才生成的包装 JSON 补签的办法；以生产者实际原交接及真实运行身份、反审者自己审过并锁定的材料建立技术证据。保留原先运行前提及 M0 接受身份核验。七处 after 必须能由原已裁清单逐字重建；任何未列字段变动均不属于本裁。新增兼容材料及其递归引用纳入正常输入指纹，不能因说明为“技术”就免除失效检测。

采用文件为反审 job 的 `candidate/m2_recovery_successor.py`（`FF7A7BA093B6A19129E753EE58FC23574F4F60D924242CB111146CDB9E08DC81`）、仅增加兼容材料指纹入口的 `candidate/novel_pipeline.patch`（`0DA66C175C3B2BC03019500B231E1BA80B1E9F1B5DC66478435241497C85119E`）以及 `candidate/compatibility-finalized.json`（`2D632F3B3AECED562E16214B0519ED969B76738C9778E5338B852DE49DB3E1E7`）。最后一项原字节安放于 `data/governance/incidents/M0-M2-LEGACY-ASSETS-COMPATIBILITY-20261004.json`。保留当前管线中的 E 退役、可读文学链直继承和新增 ID 绑定改动，不用旧整文件覆盖。

三个目标文件及 after 锁：AGENTS.md 为 `8DE8BF93BDF59AEE9A98BFC83B8EF8EB185C1EC67D4BBA843FFE98D274411FB5`；docs/editorial/codex-governance.md 为 `449BA75277B684A09263BD1F4E24962170D8B163022FE56326A04D8D87253500`；data/editorial/milestones.json 为 `02FB84EECA8E66A5D1DF557BFDB89D310086F77E5E2379C27BDA66E79CD54B1E`。保留全正向独立审查、负向有限核查、三任务责任、M1/M2/M3 阶段顺序和 M3 后停止。尚未独立审裁的 G 消费器及 M3 清单改变不夹带在这七处内。

反审实际验证 38 项相关检查通过；旧恢复测试依赖已陈旧的 receipt 字节，其中 9 失败、2 错误如实保留，不改真实 registry 或旧快照迁就测试。落地后另走当前标准 build，只有实际结果能够说明当前 M0/M1 状态；不据本技术裁稿宣布 M2 或 M3 完成。

落地复核：三个目标 after 哈希均与上文精确相合，收尾器采用文件也相合。首次 build 在新兼容文件尚未复制完时启动，报告暂时 stale，保留该运行事实；完整落地后的第二次标准 build 已确认 M0 12/12、M1 2093/2093 均 accepted，M2 in_progress、M3 blocked，critical D758 不变。没有改旧 gate。旧路由的合成测试原先从当前文件取历史治理/里程碑，七处修改后产生2失败2错误；现仅改其夹具来源到本P冻结 before 两文件，不改任何测试断言或生产条件。与后继运行身份、F2差分合并后126项定向测试全通过。
