# v2受影响边界增量复核

结论：PASS，可由父唯一出口应用v2源码，配合v1工作流patch及原测试。该PASS仅为已查技术候选，不是任何文学件冻结、接收或安装批准。

与v1逐字差分确认：唯一源码变化是outputs先取原值、校list类型、按len>3分流，再执行原rows校验；其余规则/接口未变。新增83B。最终源码15110B，SHA256 8d09af6943c455d123c180f41cd0d1e97b082133b9aca51f6414589a082a785a，运行前后身份一致。原独立报告的唯一待修问题已解决，其余结论及未测边界继承，不重开检查范围。

## 独立实测

命令：python3 -B -X pycache_prefix=[historical staging path omitted] ../role-contract-independent-20261110/probe-v2.py

三个合成形状、四次调用，均仅打开根rb一次，子件故意不存在；实际读字节独立包装核对，根字节前后相同。
- 四项outputs且一项bytes:true：读696B，applicable:false、issues为空。
- 同一形状调用main：读696B，stdout结果同上，实际main返回2。
- 非list四key字典：读716B，applicable:true、identity row list。
- 三项outputs含bytes:true：读559B，applicable:true、identity row types。

共四次/2667B；保留acceptance_checked:false及author_statements_verified:false。没有重跑原14项或作者27项。没有新进程CLI性能测试，也未调用reader/QA/native/cold、打开文学/源/正文或执行Git命令。main在当前进程真实参数解析/stdout/返回码验证，不冒称独立新进程性能。

## 成本与不变事实

正式拟增量由35353B变为35436B，仅源码+83B；工具仍无自动持久存证。v2候选五件实际23504B，是额外保留成本，不冒称只有83B磁盘增长；v1候选46818B继续原样。

本次独立新增probe-v2.py为3154B，SHA256 7e5d3cdba6c79470e9c5ee65899089267586fa582f22f81b219b66e87c189087；result-v2.json为1072B，SHA256 3f12a6134c9c115be9a1ff36bc68d9b676c49ff1581805a8b1b3d32dcecd2e89。加本报告的最终三件成本随交付给出；旧独立三件17671B及SHA保持不变。合成输入已清理。

当前combined_adjudication.py仍61502B，SHA256 90e46073f6108b5926245fe8a03cca72b81b5713c624423a260df9376c6dc157。候选、正式库、Git、文学与旧冻结件均未修改。接收器兼容性仍属前次静态复核，真实文学端到端/身份认证/外部依赖与指针边界/并发TOCTOU等未测；不增加任何新门槛。
