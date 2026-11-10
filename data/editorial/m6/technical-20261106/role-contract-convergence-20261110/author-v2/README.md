# v2：只修超限分流次序

依据独立报告 `../role-contract-independent-20261110/REVIEW.md`（5711B，SHA256 `0bbc275c36a75bdf9c66209f7c8a8159b2cebb16ff34bdcb270a1500f79ae160`），本目录是单独v2候选。v1五件保持原样；工作流补充和原27项测试继续引用v1，不复制、不改写。本候选未应用、未写正式库/Git/index/旧锁、未上传。

唯一源码改动：`outputs = root_doc.get('outputs')` 后先检查list类型，再按原始数量>3返回NotApplicable，最后才运行原rows校验。其它规则和调用界面不变。非list不会因长度4而误入不适用；超限不检查内部坏row，不作局部通过或文学否定。

v2源码：`scripts/optimized_translation/check_role_draft.py`，15110B，SHA256 `8d09af6943c455d123c180f41cd0d1e97b082133b9aca51f6414589a082a785a`。v1是15027B，SHA256 `cccccb07d01e609690be31d0e5b193e39663c47193aaeb5072527f02bd77c658`。净差+83B，精确差分在delta.patch。若替换v1源码，原拟安装总量35353B成为35436B；无其它运行库增量。

## 受影响微测

`python3 -B -X pycache_prefix=[historical staging path omitted] probe_increment.py`

只import本候选单文件，三个微型合成形状、四次调用：
- outputs四项且一项bytes:true：check与main均只读根770B，applicable:false、issues为空；main参数解析/stdout/退出码在当前进程实测为2。
- 非list四key字典：只读根787B，applicable:true，报identity row list。
- 三项且一项bytes:true：只读根632B，applicable:true，报identity row types。

Path.open独立监测仅根rb打开，前后根字节不变，无子件文件或依赖读取。每次1件，累计4次/2959B；函数最长0.000428秒，含main参数解析的单次调用墙钟0.001013秒。没有重跑v1的27项，也没有真实reader/QA/native/cold、真实文学件检查或新进程CLI性能测试。它仍只查结构，不认证作者、不证明接收。

## 成本

本v2只留必要新源码、小差分、受影响probe、结果和本说明五件，共23504 B。该保留成本不等于运行库新增；源码相对v1净增仅83B。工具stdout仍不自动持久化，每次运行没有新增报告文件。所有新增写入仅在本v2候选目录。
