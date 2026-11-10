# SU586–601：C 的实际阅读范围

真实 C：`/root/advance_translation_m6/review_v06_586_601`。固定阅读 HEAD 为 `822e8805760c95c946f2f70f73400925862bf353`；P 基底为 `d86472d5b841eaaded5873e3ced5df9f5f096d2c`。输入校验及首冻时实际 HEAD 另记于锁，不把无关推进当成内容失效。

## 完整文学阅读

先亲读 P 的 output-locks.json、producer-reading.md、changes.json、input-locks.json 全部内容，截断处补齐；再按章节顺序逐段读生成 critical 中文、基底英语及完整新英语／整注，最后另轮从586到601连续顺读全部候选英语。各单元实际段数依次为：586=69，587=72，588=64，589=63，590=60，591=71，592=72，593=68，594=42，595=52，596=59，597=60，598=57，599=61，600=55，601=54，总计979。两轮都包含16题、完整 unit.notes 和4条完整段注；双语轮逐段查 notes 键，缺失975、空/null为0。首轮不只读37个变化；另轮也不只读变化句。

实际两端接口是585P45–56、602P1–12，共24完整中英段，连同两题与完整 unit.notes；其余90个邻章段只在单元取段时通过认证，未显示为文学阅读、不作邻章批准。18个单元源范围共认证1093段、726500 B；979+24=1003段实际双语阅读。源整文件身份沿已准索引，未读或重哈希整部源库。当前 critical 基础为 `B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0`。

既有段注为588P9（问鼎之后的阴虚界限）、589P43（十三万／十万）、592P48（一万／一亿）、592P62（风云／风雨）。589P43原注与完整替换注均亲读；其末句、原数量和保留矛盾的说明未漏。其余三注原字保留。四条都是非空既有键；本次不插入新 notes，也不把缺键归一成空值。

## 必要有效原件

AGENTS.md、optimized-translation.md、治理schema完整阅读。完整读570–585最终 A 根及installation，只继承前1030段结论及实际限制。完整读本批两份M5 production-notes；完整读586–593 local-issues的proposals、C、A三件；完整读594–601 local-issues-01与local-issues-02各自producer.md、proposals、C、A四件，共11件有效局部链原件。其旧生成源版本与外部访问是历史责任，不冒充本轮访问；本轮全部实际小说载体以当前critical为准。

称名／文化必要阅读列于 input-locks.json 的41个 direct_dependencies。除上述完整件外：554–561生产注L36–43；地名原P L74/179/338与最终A L1–85；PLACES reader记录17指针、其真实C7CB原件完整记录17/40，当前A的prior_adjudication、adjudication_scope及完整17/40。人物current-decisions L20/37/106/119与完整旧A；PERSONS reader完整10、真实final P的10之完整rendering_candidates/name_analysis、当前A头部继承范围及10。器物原P L151/191/437/447/463/475/489、旧A L1–48；ARTIFACTS reader完整2/280、真实final P记录2的候选1/2、当前A头部继承范围及2/280。功法dispositions L14/503、原selections L14、forms L58、旧A L1–55；TECHNIQUES reader完整12、真实final P完整12、当前A头部继承范围及12。ABILITIES原P L148–152、638–644。所有引用指针均按必要字段展开实读；未读整个命名库、实际用途资产或递归重审旧链。

技术上完整读 scoped_source.py，读 mainline_bridge.py L1–270；只使用 Snapshot 身份、受限取段和纯内存完整值替换，未调用其prepare/安装功能。V09成功C的根完整阅读、输入锁L1–100仅供canonical结构参考，不继承任何文学阅读声明。生成的临时顺读视图不进入正式证据依赖。所有Python均以-B及新的/tmp pycache前缀运行；未删除已有缓存。

## 自己的判断与冻结

counter-review.md给出37项及全部979段保留的独立文学结论；支持不等A、安装或M6整体通过。input-locks.json记录实际依赖和范围，不复制整份上游候选。三个最终子件必须由本人完整读回后才首次写output-locks.json；输出根只锁三子件，不自含哈希。冻结后不重写这些文件。HEAD后来推进只核实际依赖未漂移，不运行全库QA或冷启，不加新门槛。
