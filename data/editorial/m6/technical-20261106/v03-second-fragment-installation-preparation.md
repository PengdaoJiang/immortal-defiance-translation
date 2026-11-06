# V03 SU132–139：已裁第二片窄安装准备

技术辅助：`/root/m6_entry_support_sol`。2026-11-06，Asia/Shanghai。本片已单独先交根，不等待批次或整卷。V02上一片已由根报告安装成功；本件不回核其旧before，也不改任何前稿历史字节。仅新增本文，无writer、正式表/ID、Git/远端、派生、新脚本/代码或全库QA。

## 1. 最终组合不是七改

范围8unit/380段/8题/全部notes。精确组合是原 `read-132-139-20261106/job-01/changes.json` 的零基条目 `/0`—`/4`，加 `revision-SU139-P33-20261106/changes.json` 的 `/0` **替代原 `/5`**；最终6个变动段、374段不变，不追加成第7改，不安装被supersede的原 `/5/after`。

原P文件SHA `18E16DFD64414839AAF7D7859C32F82A948BE0F9210522E0C09CF1DCD866A3D8`；局部P文件SHA `2DB59DA7216FAFAFBAAC97774C25F2D2A9B2925A5134D041563B458C745B608E`，均核同A的明确引用。局部记录的 `before`＝原 `/5/before`，`prior_after`＝原 `/5/after`，target/source IDs完全一致；本次从formal基底只走一次before→after。局部after的前两句逐字保留prior_after，接受的明确观察/承受主体澄清只在第三句。所有位置唯一、无重叠，候选中的SU139T0033正是局部after而不是旧after。

实际写入仅SU134/135/137/138/139五unit，132/133/136不写。当前这八份assigned before均匹配原P基底；前片合法安装不影响此结论，不推导整书漂移。最终八候选与320等其他范围无混入：一次现有scoped QA只含8unit/380已有源段/8条当前draft状态，valid true，0 errors、0 warnings。完整notes/题/源锚/状态及所有非en字段值不变；prepare(None)只读预检通过，未调用writer。

## 2. 真实有效职责

- 原P：`01a1ae69-228b-7761-b831-2136b1a39834`
- 原C与局部C：同一真实任务 `/root/m6_v03_counter_next_astra`
- 局部后继P：`/root/m6_v01_counter_astra`
- 最终A：`/root/m6_metadata_adjudicator_astra`

原P→C→A三身份彼此不同；局部P→同一C→A也彼此不同。职责可继续由同一实际C执行，不伪造换名或额外身份；不是要求五个角色位置全部换成五个任务。本次native路径取实际canonical协作身份及冻件，不编造CLI UUID、request、运行或续起。

根已全文读最终A与reading-scope，接受6改、完整380段/8题notes，无剩余mandatory/hold。本文只核准确输出/引用和组合，不作第四次文学终裁。29个先前接受的unique完整载荷和适用限制依已核原P/当前A继承，不重复全链或重新签署。A排除旧Shangguan Mo死亡概述作为plot evidence；命名不重开、旧notes不改、无额外正文差分。

## 3. 新职责原件与必要输入差异

原P同版本机械接收复用 `next-v01-v03-producer-reception.md`；其output-locks为1874B、SHA `A136F05A583F798409D12C4DCA54200144BE3615E15C3AA19E9FA686C3E4B372`。直接读取 `files` 的真实数组；局部P `inputs` 是说明对象，未当generic引用数组或改锁。原P已核的2个明确Git242 actual-use blobs与edb8目标范围只按准确内容身份继承，无新全库hash查找、旧树恢复或重复blob展开。

本轮必要新增角色原件分别核其自锁及所列3输出的hash/bytes，再仅比较直接输入与已知版本的差异：

| 角色领域目录（前缀 data/editorial/m6/v03/） | self-lock bytes | self-lock SHA256 | 直接输入声明 / 新未知直接输入 |
|---|---:|---|---|
| counter-132-139-20261106 | 2634 | 85D38C5242997EC89B1B53951798124BEFCF6AB2C6EAED0EE508E81BB17E7DC2 | 51 / 0；三输出新核 |
| revision-SU139-P33-20261106 | 4504 | 562514CB6316497F64BBA11CAE13D9B664796E39896AE9FFA897349A6F560C87 | 16 / 0；三输出新核 |
| revision-SU139-P33-counter-20261106 | 4893 | C66443466362CCF68E5D325ECB4163CEEF65158E90B47D2DF4CB59C250C834E5 | 20 / 0；三输出新核 |

这里0指在依次核入必要新增角色原件后，没有另外未知的输入内容身份，不是没检查输出、不读必要新边或将清单当已读文学。上述3个自锁＋9输出均实际hash/bytes核过；原C的一处repair、局部P的精确替代、局部C的支持和后续A接受按原责任保留，不抹平版本。

新A output-locks：`data/editorial/m6/v03/adjudication-132-139-20261106/output-locks.json`，5024B，SHA `161F8203654028385A1723663CC50AD12464C49CF5D81A5D53D93B886F1C1BC1`，与根指定一致。A63项files在上述必要角色接收后全部为相同已核内容身份，故不再重哈希整63项或重放其附件；其明确pinned_revision字节只经既有reader语义消费，不拿新稿当前位置冒充旧版。

新A三输出由现有 `verify_handoff_files` 核合：

| 路径（前缀 data/editorial/m6/） | bytes | SHA256 |
|---|---:|---|
| v03/adjudication-132-139-20261106/adjudication.md | 24382 | F10D4FFA7332F93F2222FE2172F4CDF334CF2B6BD803E3F6328E265FD93FEB14 |
| v03/adjudication-132-139-20261106/reading-scope.md | 8724 | 2BF17C901BA6A2A7ACF4EFE7E36A7F6391F74736662F6B235856756448EC5DAA |
| v03/adjudication-132-139-20261106/input-locks.json | 33782 | ADB1723F140445FB1930B139902E21641B859B5D62E771B4065B85DF7F69D1A2 |

## 4. 实际5个payload

固定UTF-8 `json.dumps(candidate, ensure_ascii=False, indent=2)+'\n'`。下表是raw文件身份，区别于对象canonical hash。检查结束时当前文件仍为before；若根随后已经安装，以其postverify为准，不再对新稿要求旧before。

| 单元（translation/en/units/ID.json） | before bytes | before raw SHA256 | after bytes | after raw SHA256 |
|---|---:|---|---:|---|
| SU-000134 | 18035 | BCB47A85E7D9DE6BFD2BA3F25106D342A501364561D5C0646C3DB3AF2C47DE34 | 18041 | F73DB48FF5CEAC8716BB8A3535FB2B9620C6D5C54083C6BE6DCAB3F966AFE62A |
| SU-000135 | 17279 | EE51249BB76A5B86A3DB256AC00DD6EF53F938DB7E7FD7FDCD4B1CF2F1BDD3BE | 17272 | 435AECEF847FCA4B3DB7E1DA1C18A83DA6BDA3D764B5C19232D6D1F8B7727827 |
| SU-000137 | 18058 | 5DD72290CDE03B2B5D77DC3748F977B698CD78D1B8E1EB9AD9BB7A5FCACC6341 | 18060 | F8CA3D0C3B61C0DC86B0EE708CA81FF5B98F376C5683F4DFE7693C4BC1BC97DC |
| SU-000138 | 17107 | C039A3EC839E3D96E566BE2C19899CC500F1D7B3076E4BFC0F40D994D4C14C85 | 17103 | 83F413621E8285A75CDFBA41566219F11EAC6AA5F084DA79D1A8424429F56D05 |
| SU-000139 | 17717 | CF6059E9EE7394639CC3A1787BE88BCBA58E2F7EEAFEA55DEB63848BFB395622 | 17717 | D4AE383B362F4F2CD094B18A7D837968C7027F95722CB4EE6477B805B3D24167 |

一次最终QA的8个完整对象 canonical hash（不登记新fragment subject）：

| 单元 | canonical SHA256 |
|---|---|
| SU-000132 | 8BFCE90AA5F5C55A5A65DE277057DCA21C88AEFBEE5F4AA880B83C535C3B367F |
| SU-000133 | 460E1E430106371077B4A714BB7B244B86C6F2284647BA48DC20B9DAFD6A0488 |
| SU-000134 | 2F0EFA3C53EECCE3AC47BA2A7406B0E3ED0964F0FD31808F0EA1F56E3075FD65 |
| SU-000135 | 02CE9C9AE8CEF9536677B235D6EE8938041AD51AE6EE5AFDB477855DBF2CC93F |
| SU-000136 | ED6E9547C369C3CD0A5C11FEC106230C6A12CB45457EECD8F0B6B49B7A391B3F |
| SU-000137 | CD8DDC3968E0ABCB6BC096EAEB5FF5DBFE303D09B21BF8AB6A40304D4A0B3C1F |
| SU-000138 | BFD5CC52FA28106BA317FCD1C297446B103B78408707C6FD82EE09EE3B63E8EE |
| SU-000139 | 64F5865A97330C836D09C8E2476473D74F083839B0A1E175CA05A022A986615E |

## 5. QA与写入边界

只从既有source-units/paragraphs领域原件选这8unit/380段，status选当前header＋8draft行；内存范围适配使用原 `validate_translation_units(validation_only=True)` 一次，valid true、0errors/0warnings。没有重新生成源、wholechain文学阅读、全库QA、新脚本/候选镜像。状态报告不另授施工/文学权限；本机授权来自用户既有边界，A判断来自真实独立原件。

根可重放原0–4＋local0、核before与上述已过QA对象，沿现有atomic writer写5payload；postverify只核最终实际bytes/未改字段/保护文件，不重跑同态380QA。所有unit/status保持draft，TR-V03.m6仍not-started；不得因这片A升级整卷、增fragment receipts/subject或改M5/metadata/收据。所有具体限制及先前源未知保留在原领域论证。

该单片已先交根。本辅助至此停止，不安装/配ID/改表/Git/远端/派生；本文及之前完成的报告均保准确历史范围。
