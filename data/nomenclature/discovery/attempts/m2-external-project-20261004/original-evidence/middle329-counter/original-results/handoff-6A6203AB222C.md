# 中329独立C交接主锁

2026-10-04；C真实任务 `01a10519-e6ab-7860-b45e-a1a5bac2816f`，身份来自本job `thread.started`；request声明 `gpt-6-astra`／`xhigh`。受审P `01a104cb-7188-7410-8ba0-6635e71b6673`，completed runtime及输入锁已核。本稿绑定下列完整替换，不回写P、不代签owner，不是自动accepted。

结论为**修正采用建议，交独立A**。可读全文在[counter-review.md](counter-review.md)。只核本批当前采用层及必要锁定C/A；160项只保最小去向，不重做负向复筛、TP/N0或外查。原329分母不是329份正文义务。

## 替换内容

- 168 reuse、160 no-additional-external、1 historical-exit→NOM-001062；329 input IDs及组号保留。
- 201条claim，原范围ZHOR-014252—014453内删去本局部稿的014441，空号不复用；其余编号不变，13条仅修notes，所有claim主命题、locator、date、status及空receipt均未另改。
- 3条来源SRC-M2-M329-001—003完全保P字节；无新增004后source或14454后claim。SRC-MOE-REVISED继续复用锁定登记行。
- 落实2024证据位置、1101／1229／1236／1599／1855称名限制、四接口完整C限度、三条真人实际第四版说明。1240独立claim退出而不转挂1062。160项缩为既有去向定位，当前中文条目保持；没有新增负向文学判断。
- 根合入实际names时须重算member投影并交真正PROJECT，本次只验空names。1200／1362／1150／1363身份差分沿既有独立C/A，不在本审重签；1240只沿既裁退出关系。

## 完整产物锁

| 文件 | SHA256 |
|---|---|
| [counter-review.md](counter-review.md) | 38843AB1F9D204EC447D76BB345BAB7964B91E0818635893CC8CC5605E8DE13A |
| [payload/chinese-origins.tsv](payload/chinese-origins.tsv) | 886BC1128D5AB7F76B6C07FC2DAE00966CAAEFB458916C864AB9157E46488816 |
| [payload/sources.tsv](payload/sources.tsv) | BB7B3DBCD889F8E59289AE16A78B08A2121414A71E041DC6FBCEFAB1AD5E60D0 |
| [payload/input-dispositions.fragment.json](payload/input-dispositions.fragment.json) | C53F751522611AEABFA341F0E9F7DC7001E9506C776F0300385627E088118815 |
| [exact-diff.md](exact-diff.md) | BE14785E75C9F86CC10AC1C513F5BCE8C9EFC836FF5BE3A5620444A02BD0C1B4 |
| [reproduce.py](reproduce.py) | 559BB7EB542F04B91EC28CD845831347DF63E7C09CFFA1496263646DCCFDAD1E |
| [validation.json](validation.json) | 1EFE18304596D13CAB8D9A448B2FA508D6AC010C8AC5568D891760D9BAC3DEF2 |
| validation.sources.tsv（仅标准验证用的完整来源输入） | 829E16D6014E6A60F01F51719DDF1F8D795CFB66066E03A182CCBDF90734D100 |

P的handoff AA0886799059D88AEC235987DB07860EE9A60FF0B68E949DF66464200C18B8D2、generator 2E356F3ACB04DBB6A1ED18F1C558B4AC646DDDF9CE28B1BE6741BAA5C40FCC30及原三稿锁见反审正文和复现脚本。所有旧锁不变。

## 实际验证及未闭合边界

`python -B reproduce.py --write`已生成本job输出（通过apply_patch），`python -B reproduce.py`已独立重算并逐字节一致，退出码0。管线保现行31DF739E561D6E9020823F5BB3420B4BC43AA6475F787B2FB797CB5015480294，未改任何判断或正式文件。

局部只限定329 census／330 owners（原329加真实退出目标1062）。329项全部被处理，168 inherited_group_ids无链错误；实际valid=false、complete=false，唯一错误为`M2 screening omits actual formal additions/active attachments`：1062有活动身份但不在本329输入中单列自己的组。根使用其既有1062组装配后闭合；不由本C扩第330输入、将1062虚标deprecated或豁免检查。

全3765输入的标准调用同样保留原判断：disposed_inputs=329，缺3436，valid=false、complete=false。五个identity_review_group_ids为M2-SCREEN-M329-0007、0031、0263、0269、0278；external_satisfied_inputs=0、receipts=None，不把继承链结构通过冒记已正式接受。

本次实质反审为168项当前保留的201条所选claim，加1240退出包装核对；另160只核既有最小去向。实际13段中文短窗、所读C/A对应段、偶然显示而未计审的内容及未读边界详见正文。没有新网页访问；五衰旧访问历史未倒署，本轮《释氏六帖》只保汉文编纂文本／数字载体的限资格。

本job交稿冻结，完成即停。不写receipt，不报M2接受，不进入M3、英语命名或翻译。
