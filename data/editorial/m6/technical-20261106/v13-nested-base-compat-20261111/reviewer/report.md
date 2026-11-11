# V13 nested source/base：独立技术 C

- 独立 C：`/root/resume_m6_and_backup/review_v13_nested_base`；技术 P：`/root/resume_m6_and_backup/support_v13_nested_base`。两者不同。本C没有文学判断、code应用或正式安装权。
- 结论：**技术准入** exact compat.patch。未发现需要改candidate的阻断项。准入只覆盖已观察的完整 nested source/base 内存视图，不是22条真实source/BASE或869段QA已经通过。
- 唯一正式writer仍为 `/root/resume_m6_and_backup`，完成M6即停；没有恢复旧端、启动M7或效率研究。

## 精确输入与完整阅读

P根3190B，SHA256 `4e1f29659d732c5dfe4f033b9b9330cc1ae8cc2e4c2a53c528d2d85346ccd2c7`。独立验证根声明全部10份输出的bytes/SHA及领域副本与外置原件一致，完整读取report、patch、test、results、identity、commands、两份最终日志及两份首试失败摘要。

旧正式reader与before逐字一致：68065B，SHA256 `865e3028179aa896917cc81f5eb1c0c5447b2ff412a1a50d2f971b31cd4cdd94`。候选71422B，SHA256 `034d082084643d3ab3b967cba16923eee886dd244ee8eef554f74f3e9f9445c2`。精确patch19632B，SHA256 `a2ab1c06e3ebb3134ab43d097c876bd056b4748552ff333f84845b1535c7238a`；用before/candidate及完整278行tiny test重建unified diff，逐字等于锁定patch，两个目标均正确。完整读取候选880行、原认证源和Snapshot guard实现；没有将P说明替代代码审阅。

## fail-closed审阅

1. 仅显式base_target进入新分支。完整source identity及唯一五键nested descriptor必需；未知nested key、未知base身份字段、flat/旧source/target别名混入和bool数值拒绝。nested commit、change revision与delta revision必须全相等；nested path与change path全相等，仍受A的target allowlist约束。
2. revision只保历史出处。nested bytes/SHA与A当前整文件精确BASE比对，blob与当前snapshot.ref比对。不要求当前commit等于历史commit，不读旧对象，也不因“有hash”默认接受。
3. source line、paragraph hash、paragraph ID、unit、TID及有序patch list仍与原已认证source选区逐项比对。映射patch_ids后，原source_patch_ids也继续核验。nested禁止source_anchors，不能借V07的unit-hash兼容把unit hash当paragraph hash。说明性source文本不成为源权威；它不能补救错hash。
4. 新增58行只构造内存dict并在既有accepted-change入口调用。P/C/A根、delta原始bytes和pointer均不改；后续typed before、presence、en replace、notes add/remove、精确链与三真实角色校验没有旁路。未知unit-note等协议不借nested分支放行。
5. _index、check_basis、scoped_source.read、Snapshot.read/evidence/verify全部不在patch变更范围。保持外部index SHA、admission guards、source basis blob、选区hash核验；认证缺失不fallback全文读取/散列，未增加native或cold入口。

## C独立验证与P结果处置

C首轮7 methods、25条结果记录全部通过（0.127秒）。只复用现有tiny Fixture，自行构造非空且有序patch列表及对抗变体：

- 完整正例保留原fixture全部bytes、两来源真实角色、delta path/pointer与历史revision，只生成准确en替换；拒绝全部source容器read和旧Git调用仍通过。
- A/P合法改选当前整文件后，旧nested BASE仍拒；9种unknown/mixed/missing/bool在source调用前拒。
- 错paragraph hash、unit hash冒充paragraph、patch重排/伪造、错TID/paragraph/line均拒。
- guard/index不一致、未知index和synthetic选区破坏均拒；未重锁delta、错before及nested冒充unit-note协议均拒。
- 用真实Snapshot方法但无仓库/真实源字节验证：已认证source evidence/verify只取身份，全文read拒；无认证时verify拒，sha/Git内容读取均不能发生。

P的19项新tiny与17项旧定向通过，基于锁定代码和完整日志予以继承；C不重复整套。P两次早期fixture构造/断言失败均保留且已读取，不宣称P首试通过。

非阻断文档项DOC-1：P commands.md第26–42行打印的旧测试selector重复method尾部，不能直接照抄执行。最小勘误是在每条selector中只保留一次module.Class.method，具体method与selected-regressions.log对应。本C以此补充，不改写或重签P冻结原件；17旧测只称P已记录通过，不称C独立重跑。无需改candidate。

## 下游边界

C没有读/hash任何真实source容器，也没有真实范围reader、869段读取、真实scoped QA、全测试/全库QA、native、cold或Git操作。仅写本reviewer四份必要领域文件，合成程序和临时数据位于checkout外。

root可在正式reader仍等于上述旧SHA时精确应用本patch；若base变化则停止，不盲目apply。本C不重新签署三个真实文学P/C/A。实际A13 prepare、唯一一次scoped QA、真实source/BASE差异的拒绝或安装，由唯一正式出口负责。技术准入不是文学批准、安装或后续未知格式授权。
