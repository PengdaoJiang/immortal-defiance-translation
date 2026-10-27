# R1 苏道单分句返工：独立反审

2026-09-19；counter-reviewer `/root`；`full-context`。新 producer 为 `/root/r1_n1_seven_counter`，不是旧文学账作者。本任务曾反审旧17项，本次读取新锁定MD、完整JSON及原文后，对这次有限新载荷负责，不复写旧作者或自称隔离。

## 结论

**ready-for-adjudication，仅限本次单分句修订及其明确边界。** 从无据的“刻像受拜”改为“他的存在，使得苏城近年来成为赵国文墨之都”，符合原文；新稿没有在删除一项无据断言后又添加另一条推测因果。不批准M2批包或整个N1，不裁定同项terminal广义重写与本最小稿的最终装配选择。

## 锁定对象及复算

路径前缀 `data/nomenclature/discovery/r1-20260919-sudao-minimal-rework.producer`：MD字节SHA `4C90AFB70F2010DCF58D8DB97F571A5BD2BAE12E180090F740EA7FD727B5CB49`，JSON字节SHA `92876058A96C66A0A2DB97C1243B6647CB76A5331018324890FA34FF18B88F64`。

按标准 `canonical_payload_sha256` 独立复算：原完整文学行 `C93934218E63FF6F1E862A4FA402750B6F307EC6934732EB40DBC9845822D419`，新完整行 `3C99C11EC4B63584CFED7F22188745C5FCB5F7C9A9B29E17CF62E363BDF5B11F`；整个payload `3CA403BB29183E7B8D6D0AA3B50734777121DBCCDAEC85E2E71C9F0C36709FFB`，input_manifest `F5206AA33CD69B2EEA257BEB63DBBFA5611457A929744AC0E8C65B28835F715D`。九个文件输入锁、长度均一致。以原值断言、一次substring替换在内存回放，新对象逐字段相等；唯一变更字段为 `novel_sense`，没有原地写旧账。

旧返工裁定为 `r1-20260919-legacy-twelve.adjudication.md`，SHA `E55B684EF08761548D94D91B5F01DAFA9401129E16097272824D2D47D7B3D56E`，本任务已完整读。它对无锚像类断言的否定不能被本次新稿回溯消掉。

## 本次实际对源挑战

我独立显示并读完 SU1585-P0001—P0004、SU1588-P0030—P0059的34个完整中文段，与新producer本轮窗口相同但实际再读。来源为当前 `build/manifests/paragraphs.jsonl`（SHA `11C2D4AC49306A2A6BD43838D88DB741D9DFB4E6C5B6F540377870FC3090E75C`），SRC-LOCAL-CRITICAL，访问2026-09-19。此次没有声称重新通读苏道全线或全书所有雕像词。

1. **因果有无被偷换？** 1585-P0002直接以“他的存在”说明苏城近年来成为赵国文墨之都。新分句依该处积极证据，既不凭“未找到像”推出替代理论，也不把“城市因他得名”等同于“城市以他的姓命名”来扩大姓界结论。
2. **范围是否变得过强？** 新稿保留“近年来”“赵国”，没有改成自古以来、唯一中心或全世界之都。1588-P0035才子聚集、P0038苏道喜桂花酒及名声带动酒名，提供城中文化场景；它们不证明立像受拜，所以不能把雕像换成庙宇、礼拜或官方尊祀。
3. **是不是只靠删句回避实际人物关系？** 本次仅修城市因果，旧行其余阶段分层及姓界余疑保持原样；没有以34段近读充当全部身份论证。前段“第三魂所历人生阶段”仍按原链有限论证接续，后期更完整因果由另案terminal提案处理，不把两种载荷说成同一份。
4. **实际作者与快照元数据是否冲突？** 新JSON内保留旧 `producer_task_id` 和status只是证明其余字段不变的历史差异快照；MD及外层均明确新句由当前真实producer承担。这个限定必要且可接受，正式装配时不能把内部旧作者字段复制成新责任行，亦不能拿新稿的proposal `subject_sha256` 冒充标准阶段subject。

## 装配与剩余工作

terminal案对同一 `n1.novel_sense` 有不同重写，新JSON已锁定 `/item_corrections/8`（canonical `59ED4CE08E46344ED23951249E3736D3795F315EF02537D3E3692126C0B5582F`），两稿不能以应用先后隐式互盖。此反审认可最小修订本身的证据充分性，不选择最终版本；须第三任务裁定后，在正式包中显式映射或形成兼容新载荷。

未改旧稿、基线、补丁、正式表、registry或gate；没有英语候选与外部来源主张。下一位adjudicator须与本次新producer及root互异。
