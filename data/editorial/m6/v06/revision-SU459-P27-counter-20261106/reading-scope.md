# TR-V06 SU459P27：C 实际读域

C：`/root/m6_v03_counter_next_astra`。新 P：`/root/m6_metadata_adjudicator_astra`。两者真实不同；本人不是原全片 P/C/A。配置沿已核原生 Astra/xhigh，后台路由／服务档不可见，不另作普通档证明。结论为支持准确新 after 交不同 A；不是最终接受。

## 本轮新文学阅读

| 资料 | 真实读域 |
| --- | --- |
| history/paragraphs-BFB1F7BD9B4C.jsonl | 按 paragraph_id 取 SU-000459-P0023—P0041 共19条，完整 zh_critical、ID、critical_sha256、patch_ids；不把 source_line 当JSONL行。 |
| history/source-units-8E0A7047DCB2.jsonl | SU-000459 完整记录，题“坤木石”、58段、heading、critical hash及元数据；未读其他单元记录。 |
| translation/en/units/SU-000459.json | /segments/22—40 共19个完整英文段，与对应中文逐段对读；P27同时比较原完整 before 与新 P 的完整 after。另完整读 /chapter_title_en=Kunwood Stone、/notes、根身份字段。 |
| 候选英语独立顺读 | 双语对读之后，再依P23→P41连续顺读19个完整英文段，只有P27使用新 after；非再看差分清单。 |
| notes | SU459 unit-note字段全文及所指 M5 production-notes全文，含最终Heaven-Defiance附记。字段检查确认整SU459无非空segment notes，本读域也无段注；没有新造／删注。 |

源中 P24 张化林、P40 明玫城等现存形面按原字节读，不将已准英文称面反改中文或开启命名链。P27源hash B7DA55BA8827B929690B39B0977D99922A5A90BD1CC716456846E1EDA51223D4，无patch。源unit critical F2A5011CFBC2187D93319FA7C00FE0A70CC80E0CC3252EE5EC909D2F5E5D3D90。大critical txt只核整字节身份，没有文学全文阅读。

没有另读相邻单元或其他小说段落。本次不是SU459全58段新读，更不是原片511段新读：同unit另39段、片内其余单元不计新覆盖。读完整说明和差分里出现的段文，不计额外逐段双语覆盖。原A接受的510段按真实责任继承，19段内的18个不变邻段只是本次接口实读。

## 完整链件与继承

四域各四件，共16件全文实际读到末尾，未只读summary。准确项目相对路径、bytes/SHA和独立实际读域列于input-locks.json，报告无需再复制整链：

1. `data/editorial/m6/v06/read-458-465-20261106/job-01/`：producer-reading.md、changes.json、input-locks.json、output-locks.json。
2. `data/editorial/m6/v06/counter-458-465-20261106/job-01/`：counter-review.md、reading-scope.md、input-locks.json、output-locks.json。
3. `data/editorial/m6/v06/adjudication-458-465-20261106/job-01/`：adjudication.md、reading-scope.md、input-locks.json、output-locks.json。
4. `data/editorial/m6/v06/revision-SU459-P27-20261106/`：producer-reading.md、changes.json、input-locks.json、output-locks.json。

另完整读 `data/editorial/m5/local-20261029/v06-458-465/production-notes.md`，不递归其中历史地址。L66的六级留空判断在本处不使用，L130旧错误概述按原C/A排除小说用途。旧完成状态、registered P4责任时间、18载体／七整注及全部源疑、文化竞争、声源条件按原A完整结论继承，不冒本人新读其各段或全命名包。

原三角色stdout各只读第一条thread.started固定记录，77bytes，均与锁相同；不读／锁可追加整日志。本人、新P的身份是原生canonical路径，不借三旧UUID或环境根UUID。四规则文件AGENTS、translation-production、style-guide、taste-profile已在此前同一canonical任务完整亲读，本轮核字节与原已读版一致，按C本职继承。未读整执行入口或别职待办。

## 候选与技术读域

新 P changes.json 的 /changes/0 是完整段生产原件。指针 /segments/26/en、source SU-000459-P0027、target SU-000459-T0027 精确对应。唯一文字变动为 below the sixth rank → of the sixth rank or lower，未产生C自写候选。

基底当前19010bytes、SHA F06A57E73828D81FE63D24310348A338ECD170CCF9011734996312669D59AB96，已独立核同。Git edb8cca217b424e02b647f79716cbddfaba9e7fc 同路径原件边来自新P已实际Git读取并锁定的 /base，本C继承这一来源；不声称亲自新读Git，本轮Git调用为0。原十差分在旧changes.json中完整读过，机械核其十锚唯一且与新锚不交叠；只对本unit旧P5核before并在内存合成，不再读取其余七单元的正式文件。不能把这说成重新验证全511段。

实际窄核为25个必要完整文件、4份输出manifest各3输出、3条固定身份记录；19源段的UTF-8 critical哈希及有序映射；source-unit与target字段的critical身份相同；新before对基底和旧P5候选相合；新after只改单短语；撤销新en后整个内存对象与旧P5候选相同。完整文件hash只是身份保证；没有全58段unit重算、旧70表重新全验、全库QA、pipeline正式安装或任何正式写入。

实际文学理由、旧结论处分、新P选择的支持及概述时序的限用见counter-review.md。它明确P38立即收钱藏财，P40再等半日后撤摊离城，不以新P合写概述改变事件次序；无需为此重做范围句。

## 输出与停止边界

只通过apply_patch在本 `revision-SU459-P27-counter-20261106/` 写counter-review.md、reading-scope.md、input-locks.json、output-locks.json。前三件由本人完整回读确认后才锁。没有整章／整链镜像、旧build恢复、全局hash搜索、旧锁改写、正式译稿／源／表／收据／代码／宿主文件变动，未访问既有英译／平台、未远端或Git。无新增源／命名必修，继承未知不关闭。本C支持局部后继但不签A；根另派不同A并独占正式出口。当前仅M6本机，交付即停。
