# 实际 A 阅读范围与继承条件

实际任务：`/root/resume_m6_and_backup/adjudicate_v09_1323_1346`。本文件记录本人实际完成的阅读，不将 P/C 的范围声明借作本人完成量。

## 版本和读取方式

- 固定阅读 HEAD：`1690805f41a8367fd1263bd0ac35a5f7eac01300`。
- 24 个目标英语 BASE：`54d62566155c1b6035b4422de4847f85e1934809`。
- 身份核验时另观察到工作树 HEAD `f695c866de67b0a5635dc645bda84a03ff2c46c4`；父任务推进不改变本 A 固定读取点。
- 索引：项目同级 `../pinned-source-index-v2.json`，539241 bytes，SHA256 `9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca`。
- 以 source-aware Snapshot 和 scoped_source.read 读取选定单元。索引认证、所选字节范围认证及 source/patch/original blob guard 与个人文学阅读各有职责。源文件全容器 byte/SHA 身份是认证元数据继承，未重新 hash 全源，未经普通 Path.read_bytes 等入口整读源。
- 候选只在内存以 BASE 原字节作 P 的十一处完整 before→after 替换。24 个精确候选字节身份均已独立重构并与 P 声明对应，五个文件改变、十九个不变；未写正文镜像。本 A 不创造 after。

## 两轮正文：全部单元、全部段落

第一轮按序实读所有 critical 中文与精确候选英语，不以 hit list 代替。第二轮重新按同一序列连续完整读全部最终英语，不以只复查十一处改动代替。以下各单元均同时读完整中英题名、完整 unit.notes 字段值和所有存在的段注：

- SU-001323：P1–54，54 段；SU-001324：P1–47，47 段；SU-001325：P1–58，58 段。
- SU-001326：P1–58，58 段，完整 notes 位于 P31；SU-001327：P1–55，55 段；SU-001328：P1–48，48 段。
- SU-001329：P1–55，55 段，完整 notes 位于 P3；SU-001330：P1–51，51 段。前八单元合计 426 段。
- SU-001331：P1–57，57 段；SU-001332：P1–57，57 段；SU-001333：P1–61，61 段。
- SU-001334：P1–51，51 段，完整 notes 位于 P22/P30；SU-001335：P1–55，55 段；SU-001336：P1–57，57 段，完整 notes 位于 P44。
- SU-001337：P1–54，54 段，完整 notes 位于 P4；SU-001338：P1–54，54 段。中八单元合计 446 段。
- SU-001339：P1–51，51 段，完整 notes 位于 P12/P24；SU-001340：P1–56，56 段；SU-001341：P1–52，52 段。
- SU-001342：P1–53，53 段，完整 notes 位于 P47；SU-001343：P1–47，47 段；SU-001344：P1–51，51 段。
- SU-001345：P1–48，48 段；SU-001346：P1–57，57 段。末八单元合计 415 段。

两轮各 1287 段；24 题名；24 完整 unit.notes 字段；9 完整段注；1278 notes 缺键；空 notes 0。计数只是阅读范围佐证，不替代阅读。先前可能截断的 P/C 大文件与命名条目实义已分段补全；最终范围内无未读尾段。

unit.notes 是指向生产说明的完整字段字符串，不等同于所有被指向文档全文均读过：
- 1323–1328 指向 v09-1323-1330/production-notes.md；1329–1330 指向该域 resumed-production-notes.md。
- 1331–1338 指向 v09-1331-1338/production-notes.md。
- 1339–1342 指向 v09-1339-1346/production-current-forms-01.md。
- 1343、1344、1345、1346 分别指向该域 production-SU-001343.md 至 production-SU-001346.md。
以上共同前缀为 data/editorial/m5/local-20261030/。生产文档额外直接读的是 1331–1338 文件中 SU1335 完整小节 L80–88；没有冒称全部生产说明全文。

## 必要接口：合计二十段，不扩成整章接受

- SU-001322 P46–55：十段完整双语；完整中英题名（Entering the Flashing Thunder Roll）；完整 unit.notes 字段，指向 v09-1315-1322/production-resumption-20261030.md；所选段无段注。注意榜单数额、三日可变和试炼星数量的承接。
- SU-001347 P1–10：十段完整双语；完整中英题名（Get Down Here!）；完整 unit.notes 字段，指向 v09-1347-1354/production-SU1347.md；P4 完整 notes 已读，保留惊人而非静校竟然的责任。
- 接口只作邻接判断，不计入 1287，不授权修改接口全文或将两接口单元纳入本 A 候选。

## 本轮当前 P/C 原件：两根六子全部全文

P 根目录 data/editorial/m6/v09/read-1323-1346-resumed-20261111/：
1. output-locks.json，4266 bytes，SHA256 c72932f8fc463e6a67bf123a9632c3e51359b6a6a06d774471e61d2b54d48b2f。
2. producer-reading.md，13432 bytes，SHA256 8800476b67a0cd109622ad1965b027bbdc0f232bae7dafb7d329b380d7600ba8。
3. changes.json，26008 bytes，SHA256 b5143ec8b78b72718dbc4ae77af69954cd55a6568dc903dd9c831880094bd8f3。
4. input-locks.json，99046 bytes，SHA256 b14f107519bb077f64d751bfd213eb8f55f5393ce34e626915f64a3484654420。

C 根目录 data/editorial/m6/v09/counter-1323-1346-resumed-20261111/：
1. output-locks.json，5075 bytes，SHA256 f6698c26db42ff7433032f5e21b98f6fb42d68936de53a64abbcfe1ca4e74215。
2. counter-review.md，14498 bytes，SHA256 878d2045eb0380589012205b0f5939dc7f1b05162d79e266751b6f4df0e07000。
3. reading-scope.md，5729 bytes，SHA256 69d00fa9ab1bc2a5f92a5771155b976b756449aa479f00c801de913ef49edafd。
4. input-locks.json，46253 bytes，SHA256 4ce68ca590f6b76e2275c7d0569b35e8a5512c2538608448e725677574ea5eb6。

十一条完整 before/after、理由、定位及外围说明全部已读。C 的固定读点 a715a07d2460493907790c26f1b0504faea27878 不是本 A 的固定 HEAD。接受不依票数，P 摘要误述的正文纠偏见 adjudication.md；不回写已冻 P/C。

## 实际必要域原件和有限继承

AGENTS.md 全文；docs/editorial/taste-profile.md 与 translation-style-guide.md 全文；docs/workflow/continuation-20260919.md 开头当前有效规则及固定 HEAD 的现行尾段（开头 L1–92、尾部约 L610–620），不宣称全文历史。既有 1307–1322 A 仅查看 canonical 字段结构，不承袭它对其他域的文学判断。

以下八份旧局部 A 均完整亲读，完整路径/身份绑定于 input-locks.json。相对共同前缀 data/editorial/m5/local-20261030/：
1. v09-1323-1330/local-issues/adjudication/1326-1329-surfaces-A.md。
2. v09-1331-1338/local-issues/adjudication/1334-mouth-control-A.md。
3. v09-1331-1338/local-issues/adjudication/three-source-surfaces-A.md。
4. v09-1339-1346/local-issues-01/adjudication/1339-1342-half-origin-seven-A.md。
5. v09-1339-1346/local-names-01/adjudication/N01-chaos-thunder-A.md。
6. 同域 N02-N04-A.md。
7. 同域 N05-N07-A.md。
8. 同域 N08-P2-A.md。

其原裁定人是 /root/adjudicate_v09_pending_chains，不是本轮 A。本人在原 A 的具体载体、保留注、损失与生效条件内继承上游 P/C 的责任；没有递归这些旧根，也没有把其历史作者的已读声称归作自己的实读。九注的竞争读法与损失、1339 P39 及 1343 P3/P25/P37 的局部许可，均由本轮对实际段落再次判断后保留。

命名文件共同前缀 data/nomenclature/batches/attempts/：
- M3-N2N4-20261011-0079.cultural-20261022.producer.reading.json：通过 read_judgment_view 验证与原 producer.json 全对象等价；文学阅读只限 item_records 77/NOM-002699、87/NOM-002974 的完整实义字段、选择、owner、N2/N3/N4、effective 与文化/用法链。未宣称机械哈希数组或整包其他资产文学全文读完。原 producer.json 身份和等价凭据沿锁定 P 原件绑定。
- M3-N2N4-20261011-0079.cultural-20261022-adjudication/adjudication.json：item_adjudications/77 和 /87 两项完整记录。其未另读的上游当前 C 不假装新一轮全文阅读。
- M3-N2N4-0079-20261011-remaining/P-n-item-choices.jsonl：NOM-002699、NOM-002974 两项完整记录。
- 同目录 P-BA-use-confirmation.md、adjudication.md：两份全文。旧规定只在未被现行文化根覆盖的部分有效，不恢复 Void-Nie 或宗教排斥。
- M3-abilities-20261007-complete/producer-inherited.md：L88–100，涉及 FORM37/46/47/48 的完整实际条文。
- 同目录 counter-form-review.md：表头及 FORM37/46/47/48 的完整行。其他被工具一起显示的行不扩大本裁定对象。
- 同目录 adjudication.md：全文。保留 sacred 的人物祈请、undying 而非 indestructible 及 FORM48 具体同物适用；不将旧 servant 套替本域 slave。

## 形式接口和未做的事

输入采用 combined-final-adjudication-inputs/v1；输出采用 combined-final-adjudication/v1；单一候选组件 v09-1323-1346-original-11。直接 P 输入从 P 自己的 target_bases、两个 interface base、两个 source_inputs 经 collect_rows 选取；直接 C 输入是 C 自己 input manifest 实际列出的 P input-locks.json 一行。两方 outputs 只作角色原件证据，不伪装为该角色直接 inputs。目标 BASE 与候选输出身份明确分开，外置源索引不放进要求项目相对路径的直接边。

只允许本域四件；三子首次成稿后逐字全文回读，再首次冻结根。无正文、旧锁、代码、派生同伴报告、其他域写入；无 Git/远端修改；无 prepare/QA/native/cold、旧 source guard 技术测试或全源重哈希；无外部英译对照；无 M1–M5 重开。本人完成的是本域最终文学 A，正式安装和更大阶段验收留给唯一父任务，M6 后停止，不启动 M7。
