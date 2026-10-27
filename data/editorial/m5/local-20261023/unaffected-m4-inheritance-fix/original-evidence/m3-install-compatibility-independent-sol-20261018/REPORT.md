# M4 继承接线：三个技术缺口的私有后继

生产者 `/root/m3_install_compatibility_independent_sol`，GPT-6.1 Sol／xhigh／ordinary。仅修独立报告 DB172541…F18B10 的三个技术缺口；本件不是自己的独立验收、文学判断或生产安装。旧冻结候选及独立失败证据全部保留。

基底正式脚本仍为 `48367CC45EF2C0ED2BEE80F7941EFE227FEE3E3414433AD82245657FB903B546`。本次完整 `candidate.patch` 为 `8B618F3E17482AD235DBA03781CA3E8F3A67500425C5771F002D317F5ADEAB30`；只相对旧 BD2E 候选的 `three-fixes.patch` 为 `4C7C5CD729C32D60444BBC550C6266F51B52469381B706964884F96B1F0FEF55`。内存完整 LF 源码 SHA `A526A100273B233ED842F8E7727B88C40A6C89C6619328E7F9251FD9DA5DD6DA`；未保存第二份完整源码。`repair_candidate.py` 引用旧构造器重现，不回写旧目录。

## 仅三处修复

1. 直接保留现有 `item_records.actual_uses.additional_source_key_sha256s` 的逐项新增键，在读取每条新增记录时核其实际 linked 集合恰等声明该键的 item 集合；顶层与原 association 的 key／linked IDs 必须同值、无重复。不新增关系文件；仅改挂到另一个同在三项中的对象也拒绝。
2. `actual_uses` 除新增 additional keys／asset、实际 handoff 指针、必要 conditional carrier 外，其他键和值逐一保持原 P。既有 conditional carrier 只准两个主表达镜像随新增用途的主名改变，原条件／来源／限制须完全同；新加入载体须锁定其现有 raw_source JSONL 整行，item／owner／REND／主名及每个实际用途的准确指针／完整条件相符。这是对已有表示的精确绑定，不让程序重判文学，也不粗暴禁止实际2792／45的合法变化。
3. 原提交 callback 对保留 M4 时的 `successor_originals` 与 observed `successor_inputs` 重新核字节。本事务真正更新的目标取新 payload，其余取未变载荷或原值；失配抛错，沿原 `_atomic_replace_file_set` 回滚自己的写入。没有新事务机制。原件绑定／current_view、scope 写前拒绝、未变跳写、M3 PROJECT 必关及无声明默认失效均保留。

## 实际验证

`test-results.log`：73 tests，0 failure/error。旧54项复用，合成 fixture 仅补现实中本来已有的 association 包装；独立报告前三个 helper 反例方法原样执行。第四个反例继续抽取真实新 callback，在其新增 payloads 闭包存在时改变保留 pilot，确认拒绝。另核顶层/association同时错挂也拒、其它用途域/重复键/载体条件漂移拒绝、两种合法载体通过、observed说明漂移拒绝、新事务目标按新值通过而错值拒绝、原事务在 M4 漂移时回滚自身 registry fixture 写入。所有身份和写入都是明确的临时合成样例，不是生产收据。

`actual-carrier-results.json`：只抽取并执行准确候选中的逐项用途差分、新增记录关联、conditional carrier 三块；输入是 P1 的已冻两份附件小后继和已归档准确 additional 原件。实际新增键为2791一条、2792一条、45四条，顶层/association及逐项集合相符；其他 actual_uses 域全同；2792与45两个真实载体都通过。45完整载体逐值等既有 hash 锁定源行，四个原实际用途指针与完整条件相符。未另查全书或重新文学审裁；源段 hash／49锚交集及其余候选接口直接引用另一技术者已冻 `actual-bounded-checks.json`，不冒称此次重新完成。

实际块检查的首次辅助运行缺少 AST 注解的 `Any` 环境名，已只补测试环境后重跑成功；这不是生产代码故障。正式基底和旧冻结输入／输出在冻结时均核未变。

## 交接边界

请另一技术者核此次准确差分及拒绝结果。还没有两包真实新 C/A／完整后继 registry，故未运行整个 helper 的生产接受分支或标准 assemble，不称完整实装。附件元数据9E9D及原 P 说明 EB2 不改，不要求任何新文学稿或重签未变内容。父任务唯一正式写入；本次没有正式代码、表、源、控制、gate、收据、M5状态或 Git 操作，没有 guard／全QA／M2事务，没有处理八源修或16新增，也没有复制旧树或互派助手。完成后安全停止。
