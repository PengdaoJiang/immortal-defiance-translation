# SU60：中文来源与实际读域

实际作者：`/root/m4_bilingual_counter_astra`。2026-10-22。与 producer-zh／精确提案共同组成实际P；不新造接受层或读域平台。

## 中文外证（实际访问）

1. 教育部《成语典》2020进阶版〈班門弄斧〉，https://dict.idioms.moe.edu.tw/idiomView.jsp?ID=-5&la=0&webMd=2 ，访问2026-10-22。暂停前及恢复后均成功实读正文：音读释义、典源节引与注解、参考资料、典故说明、书证、用法、辨识和参考词语。采用鲁班典故、技艺高下的比喻及可带贬意的用法；它所转引的柳宗元／梅之焕文字仅按词典所载层级记录，没有独立访问《全唐文》或诗集原版。小说直接借用、最早出处不在结论内。
2. 教育部《国语辞典简编本》2021〈班門弄斧〉，https://dict.concised.moe.edu.tw/dictView.jsp?ID=896&la=0&powerMode=0 ，访问2026-10-22。完整实读词条释义与例句；补充常见自谦用法与典故释义。具体小说不是自谦，须由60P2—4的声源决定，不能以词典常见功能改写现场。

仅此两页，未用既有英文小说、平台目录、粉丝译表。网页是实际URL访问证据，不伪称保存了本地原版或给远端页面生成不可复现hash；本地锁定的是本报告的具体采用范围。无英语候选。

## 源版本及完整段读域

`build/manifests/paragraphs.jsonl` SHA256 `EBE43470FE1D43775AB76999A4E1C69BE93487AC96F20287F88C80C5C70C9204`；`build/zh-critical.txt` `D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A`；baseline `0C71420FC041FAF60FF23CC4A1C10AB98A862BE243BC27D5F9CAB802F92012D3`。

暂停前已经真实完整读：
- SU59 P1—37，SU60 P1—35，SU61 P1—38，共110段；
- SU19 P13—19共7段，SU63 P1—12共12段；
- 有限词串定位返回SU357P49、358P19、359P35，各完整一段。

合132个不同完整段，保存于原WIP而非本次新读132段。源文本不另复制，完整正文由上述原manifest的精确path＋hash／stable anchor保留。后3段只是排查记录，不作本次同人或新增补丁证据。

恢复后完整复读SU60的35段，以及原域SU61P8—10、SU19P17、SU63P9这5段，共40个不同段，全部已在原132内，新增源域0。一次含重复字段的宽输出被工具截断，随后用仅zh_critical完整显示补足，未把截断当全文读。没有重读整本或新增67—70。

关键准确锚（全文见同manifest）：
- SU-000019-P0017，line747，critical SHA256 `BDE05AB09DA2BC09FC59FECCD755EA0472FB338B9F8BD31AD200FA245AA37949`。
- SU-000060-P0003，line2263，critical SHA256 `D87036472139CDB1C1EA98F98793E8F32944E85198E3093E249366354960038D`。
- SU-000060-P0020，line2280，critical SHA256 `F490EA8C01987CD7A9FE936108C7457EF939F2E2F7CBC8418C8A36F76D08B5DD`。
- SU-000060-P0021，line2281，critical SHA256 `F8BA51069B69E37E29689BF6BC25F5624AB1D689C24176206583B2707C176AB4`。
- SU-000060-P0025，line2285，critical SHA256 `F85938CA56D5D82E6B0BFD470B6A0CAD282E5F732E27621F3EB90C7B7CF59EE9`。
- SU-000060-P0028，line2288，critical SHA256 `E4A9D4997564B852B406488FB5649543074C8EBC008793B2398F13FC30F33B62`。
- SU-000061-P0010，line2308，critical SHA256 `B15A4442768D8D04B77A28B4FB73C40EF74917D8FBAE732479A3B93E924C2534`。
- SU-000063-P0009，line2389，critical SHA256 `2F56A288056696A9BC2DDF23178D8D677612713EE5AD2DAAC1D782B229CD4A3D`。

baseline仅实际核2280／2281／2285／2288四整行，均等于manifest相应diplomatic和critical；作为补丁断言，不拿baseline代替critical阅读。四行patch_ids为空；新候选未生成入critical。

## 现有责任与有限定位

暂停前已对现行 nomenclature／research／TP 做班门／班門／弄斧及锚的有界定位；没有定位到专门成语研究，不宣称全池无源。原相面研究引用该段仍不等于成语已研究。当前NOM121 items整行、dossiers所有本item行已读，accepted M2 DOS-006756仍指同一m2-repair三文件。完整相关P item_record已读；本次补足完整C item_review与A item_adjudication。只承接相面义界，不重新审该批其他item、NOM122或2069，也不把历史内嵌receipt/subject包装差异当新文学冲突。

patches读取政策／兼容结构并定位目标；typo-candidates暂停前已完整读52编号项及两个KNOWN记录；issues、issue-scopes、translation-issues按目标stable anchors、行号和词串核。无匹配是有限检查结果，不把原M1未决清零。旧五源patch候选只作格式参照，未作已安装源。

本地16件直接引用详列input-locks；不递归复制全部历史叶值。未改WIP、任何旧冻结链、正式表、基线或现生成源。
