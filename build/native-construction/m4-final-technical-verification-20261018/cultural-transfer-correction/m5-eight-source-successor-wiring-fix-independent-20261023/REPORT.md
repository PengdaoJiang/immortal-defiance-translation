# 八源/M1回调绑定：独立增量复核

核验者：`/root/m3_final_delivery_verification_sol`，GPT‑6.1 Sol / xhigh / ordinary。

结论：前轮唯一必修已闭合，本次准确修复可接入原已核M1最少接线范围。无本增量剩余必修；不是正式源安装、完整M1装配或M2/M3跨源接受证明。

## 准确版本与读域

- 正式基底raw `1FE6718045DB56B89AFBC4A75BAE386A8780EC3CC2C035CB2FB68EF20375F94C`；旧私有候选LF `4829CD4CA250BE8671A3B90D36990BE37F759B618A7911CD0F33DA56F85573C4`；修复LF `5A26EC2E61986C60452BB27ACF7388790322DA8483692FD801E5393853C6E70B`。
- 完整patch `9E2599D2BE9131302447CC6A037512BBE7ECEBFA0BA767CDA097DA634BD959C9`；小差分 `5BBCD521466FAB11CA46A03A5F626AC965B74EFB25D56599950E3F2A318854DC`。从准确基底/旧候选重建，两份差分逐字节相等；作者13输出逐件同锁。
- 完整读修复REPORT、小差分、issuer、loader及本次相关测试；不重跑既有9方法、29物化或61部件检查。前轮报告`D89B3FBB4B000A4B0E2D85C6BD823E25C8A0DCE409FDAFE51032FDEBC8EA703E`及原证据保留，主体已核结果继承。
- 相对4829，仅两个既有定义AST变化：前检返回和artifact消费；新增封闭issuer。其他既有函数/类AST相同。完整前检仍先执行再登记闭包/对应凭据，消费同时核精确身份与凭据；公开通用token和可供任意登记的工厂名称均不存在。

## 独立实际结果

1. 用真实旧V01-02三方/完整scope及实际四账本后值，在旧4829重现原漏洞：普通调用两项input drift，旧token＋任意callback返回`[]`并调用callback一次。修复后同一反例被拒绝，callback调用零次，该反例未执行真实前检。
2. 取得真正完整前检签发的pair后，五个有限变体全部拒绝，替代callback均未执行：偷凭据配任意callback；相同hash/等值但非同一callback；真callback配错凭据；裸callback；不可weakref的callable配真凭据。正品pair随后仍通过完整artifact校验。
3. 旧no-delta实际三方路径仍`errors=[]`。
4. 独立原夹具只更换候选加载目标和本次结果目录，真实完整前检执行一次。使用唯一出口7601–7612十二行及27条选中输出，既有收据读者验证全部通过；四真实M1链、完整scope/subject/canonical、四账本输入、八行/五scope及标准新旧源重算通过。critical仍`B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0`。真实未变V01-02完整artifact验证通过，四变化包分别尝试旧输入重构仍全部拒绝。

本次仅内存测试fixture关闭对应旧12行status并加入真实新12行；四逻辑账本只读映射到原冻结后值，其余路径读原件，未替换任何validator/hash/manifest结论。实际读取正式registry为3635行、`4EC3FA60925C7C06F7607B86AF2A1879728A72C1AE98D8FD765153F0AE39B2B1`，测试起止一致；这是主任务真实PROJECT后继后的观察，不要求退回前轮3632/8F40。正式脚本和四账本未由本核验改写。

## 复现与限制

运行本目录`review_checks.py`，结果为`review-results.json`和`real-chain-results.json`。首次检查器误把相邻件数13粘进SHA字面值，在加载候选前失败；仅私有检查器已纠正，事实保存在`initial-checker-note.json`，无输入漂移。

本次只验证正常私有API调用完整性，不做Python任意monkeypatch、反射或源码改写防御。未运行完整QA、guard、build、assembly、Git或正式安装；未分新号或签文学收据。未审八修文学选择；原SU5 L264、SU55题头、SU60P25等未决/hold直接继承。M2/M3同源保护、24前代、全182包装配及最终安装事务仍不因本局部通过获得额外结论。完成安全停止。
