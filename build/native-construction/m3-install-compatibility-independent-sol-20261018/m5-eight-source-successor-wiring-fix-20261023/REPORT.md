# 八源/M1接线：调用完整性最小修复后继

作者：`/root/m3_install_compatibility_independent_sol`，GPT-6.1 Sol / xhigh / ordinary。技术准备，不作文学裁定或正式安装。

结论：已修复独立报告 D89B3F…703E 指出的唯一调用完整性缺口。真实旧 V01-02 的公开 token＋任意 callback 反例先在原候选复现，再由本后继在执行 callback 前拒绝；真实四包十二行/27件选中输出和完整源前检正向仍通过。可交原独立者只核此增量；不是正式源安装或 M2/M3 跨源接受证明。

## 准确差分

- 正式 raw 基底：`1FE6718045DB56B89AFBC4A75BAE386A8780EC3CC2C035CB2FB68EF20375F94C`；LF：`F02E5BBC8C9220C90A73B5067CA598633F99DE08ACB1AC66CBEA25819AE084E5`。未写正式脚本。
- 原私有候选 LF：`4829CD4CA250BE8671A3B90D36990BE37F759B618A7911CD0F33DA56F85573C4`；其16个冻结输出逐件同锁，未覆盖。
- 本候选 LF：`5A26EC2E61986C60452BB27ACF7388790322DA8483692FD801E5393853C6E70B`。
- `candidate.patch` 是正式1FE基底上的完整可交差分，SHA256 `9E2599D2BE9131302447CC6A037512BBE7ECEBFA0BA767CDA097DA634BD959C9`。
- `binding-only.patch` 是相对原4829候选的唯一小增量，SHA256 `5BBCD521466FAB11CA46A03A5F626AC965B74EFB25D56599950E3F2A318854DC`。

完整源/M1前检仍先全部执行，成功后才由封闭包装器登记它实际返回的重构闭包及该次凭据。消费端同时核登记身份、闭包精确身份与对应凭据。移除公开通用 token；包装器工厂在初始化后删除，不提供任意 callback 登记接口。弱键只保留在用闭包的登记，不复制证据树。此处仅保证新增私有参数的正常调用完整性，不试图防御 Python 进程任意 monkeypatch、闭包内省或源码改写。

相对4829，现有定义仅改变 `_m1_source_successor_reconstructor` 的最终返回与 `validate_m1_alignment_batch_artifacts` 的消费位置；新增封闭包装器，其他原候选函数/类 AST 全同。主体、scope/subject、四账本精确差分、真实P/C/A、变化包禁止旧输入回退均未放松；M2/M3同源保护、24前代严格集合及旧normal path不动。

## 本次实际复验

`fix-results.json` 与 `real-chain-results.json` 记录直接结果：

- 原漏洞：真实 V01-02 旧三方链/完整scope，仅将四账本锁换成八源后值，普通调用报两条input drift；旧token＋任意callback返回 `[]`，callback实际执行1次。
- 修复后相同反例拒绝，callback执行0次，且该反例未运行任何真实前检。
- 从真正完整前检取得凭据后，换任意lambda、相等但非同一的callable、错误凭据或裸callable均拒绝，替代callback执行0次。不是仅隐藏token名称。
- 旧无delta实际P/C/A路径仍为 `errors=[]`。
- 复用独立者原 `real_chain_check.py`，只将结果目录与候选加载目标指向本目录；原fixture文件/锁未改。使用唯一出口真实7601—7612十二行，27件精确选中输出校验通过；仅内存关闭对应旧12行并接真实新12行，四账本逻辑路径只读映射到原冻结后值。未编造ID、收据、P/C/A或第二registry候选。
- 真正完整 `_m1_source_successor_reconstructor` 执行1次，四包新链、签定输入、八行/五scope及标准新旧源重算通过；after critical为 `B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0`。其发出的原对用于 V01-02 完整artifact校验 `errors=[]`，四变化包逐一旧输入回退仍拒绝。

最少复现（在仓库根运行；只生成本私有目录的patch/结果）：

```powershell
python build/native-construction/m3-install-compatibility-independent-sol-20261018/m5-eight-source-successor-wiring-fix-20261023/candidate_loader.py
python build/native-construction/m3-install-compatibility-independent-sol-20261018/m5-eight-source-successor-wiring-fix-20261023/fix_checks.py
```

没有重跑29/61部件或原9方法；其既有独立通过结论按原准确范围继承。本次不声称覆盖完整182包装配、源安装事务或尚待真实文学处置的 NOM103/FORM266、NOM2029。原SU5 L264、SU55题头、SU60P25未决/hold及全部文学载荷未动。

## 保护及锁语义

正式基线、四账本、zh-review、critical与脚本保持准确旧字节；未运行build、guard、全QA、assemble或Git。未改变接受状态、正式表/控制/registry，未复制完整源码或历史树。`protection-checks.json` 给出窄保护检查。

真实测试读取registry时为3632行、`8F40D7A68D78C7110D48D6DBFF0321A53251EA44F8117BB771092CFC8E3F3446`，测试起止字节一致。这只是本次观察，不要求未来PROJECT的真实+3后继退回该全局hash。输入锁记录实际读取版本，不是未来全registry安装后态或永久前提；后续独立者可按当前真实登记增量复验，不覆盖任何新链。

本后继只写本目录。原冻结报告/测试/锁均保留，输出锁只列本次必要工件，不递归复制载荷。
