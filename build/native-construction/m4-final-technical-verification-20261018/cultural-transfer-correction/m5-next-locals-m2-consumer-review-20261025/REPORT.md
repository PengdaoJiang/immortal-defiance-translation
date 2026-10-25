# 三处M2消费者：独立限定技术复核

`/root/m3_final_delivery_verification_sol` · GPT-6.1 Sol / xhigh / ordinary · 2026-10-25。仅技术，不代文学P/C/A。

结论：**未发现功能必修，可接入精确三块补丁。** 仅有一处非阻塞的过时邻注建议（下述）。真实标准事务仍须原写前／写后完整校验；本报告不是其预签或阶段接受。

## 版本与实测范围

基底raw `45570D78B3BCAFADBC0532CFB8F4D1B0A795745710EFA99C34D98F60B56E24B4`；candidate LF `7D428028D3646EAED441D9566F56A4451E0BDA86B0D45609607203F304FC5254`；patch `DA5350A5D292E82BB4DAB17E282004EADFA31BAE359A0811918F5AC8239B1714`。全文读报告、精确补丁、测试／结果、原函数及调用读域、原组合作者澄清 `84C665F7…87D1` 与真实失败留证。100输入／8输出逐字节核同；完整AST仅 `_validate_m2_external_inherited_chain` 改变。

当前governance `02E9D7FDF5AE60B1FB090219F3CA8939879BD50AEEE991210E9DAC3B18F3E853` 按根已声明后继使用并保持，未覆盖；旧诊断89输入中的旧gov仅保历史，不报当前89零漂移。

私域独立复跑作者43条记录全过，并补15项检查，全过。八个真实inherited groups返回准确成员；003416没有chain，未假调该helper。100引用只作准确定位／hash和局部接口读取，不冒100篇文学全文重读或全池复查。原24正式文件、pipeline和当前gov均未改；旧七份诊断输出未改。

## 三块独立判断

1. **AP可达性**：仍须原attachment键形、实际文件hash、evidence声明、父件存在及父文本直接锁hash成立。只有已经在P/C scope内、producer identity准确的JSON `outputs` 唯一精确path＋hash条目才可补通该已声明A附件；没有任意hash搜索或A泛化。原实际C→5101539→EBDF及A→EBDF双路径不改。独立补核null／array／坏outputs、同path不同hash重复、误用files布局均不能升为scope；作者原错作者／path／hash／不可达反例也实复跑。
2. **CJK导航**：仅`original_member_token`含所支持CJK字符时允许精确连续字面包含，仍校原artifact／片段hash／行范围、实际新增item一对一映射和原链。ASCII E27在E270、连字符延续、中文相邻处仍用原Unicode键边界拒绝。无繁简／归一化／模糊补全。短“寂灭”在真实行可被字面找到，但改变group后当前真C和A的record hash均拒；helper字面定位不是词界或同一性判断，外层当前record guard未改。本复核未重新裁TP022／E27／名称关系。
3. **NAME关系**：原reviewed／approved必需集合不能少；extra必须同item现有proposed、排序唯一，原必需与extra的并集准确。只从当次真实正式snapshot／registry选择三份PROJECT输出，再读现成accepted NAME witness；除M3三字段外全部列（含review责任号／中文／限制／notes）相等，旧superseded不许复活。独立补核literal_elements／disclosure_constraint、必需NAME遗漏、旧见证superseded都拒绝。未把proposed升级或新建NAME文学批准。

没有新递归路径：NAME witness只读真实链、已签manifest／输出锁／表，不调用完整validator／guard；AP只遍历当前声明P/C scope中的有限已读文本，不扫描外证树；当前八组正常正向仅199需要extra-NAME分支。作者记录的五次selection含负例调用，不误说单次正常验证必需五次全套。

## 写后读域的必要独立验证

没有执行真正安装。以不可变真实P8A79／C／A7731—7733及实际候选registry，用原 `m2_nomenclature_snapshot_document` 纯函数生成私有内存拟后态，重算subject等于实际P；原source／表／signature不改。原标准NAME splice先保留正式M3三格，再由原accepted NAME view恢复真实新M2视图。

只在该只读视图中核当前helper：它准确选择新7731—7733三输出，NAME996中文／责任列仍同新P已签witness，199关系通过。新snapshot配旧registry因缺新三行失败；反向旧snapshot配candidate已关闭7684—86也失败。后者registry可结构valid，但原NAME witness的accepted-chain检查仍拒绝，**未恢复旧行有效状态**。这证明必要消费者能沿新formal链读取，不是完整写后QA或事务成功；映射退出即恢复，未写snapshot、registry或其它正式字节。

## 最小修注建议与真实限制

旧邻注“Unicode boundaries also reject a short Chinese substring embedded in another member's longer name”与新CJK导航已不一致。建议仅改为：`ASCII/proposal keys retain Unicode boundaries; CJK below uses exact literal navigation, not segmentation or referent identity.` 不改本补丁语义，不为注释重建文学链／关系表或全审；本次未代根修改。

作者首稿`ids`遮蔽输入变量的真实失败、随后Windows路径记录比较失败都保持在原锁，修后43项已独立复跑；本次独立有限复跑一次完成，未改作者测试／候选。尚未执行完整validator、source/M1、guard、QA、build、assemble或capture；没Git、正式或文学写入、没助手。私有拟后态不替根原标准事务承担其它未测边界。

准确独立读域110件及实际结果见 `input-locks.json`／`independent-results.json`。安全冻结后停止；根唯一正式接入。
