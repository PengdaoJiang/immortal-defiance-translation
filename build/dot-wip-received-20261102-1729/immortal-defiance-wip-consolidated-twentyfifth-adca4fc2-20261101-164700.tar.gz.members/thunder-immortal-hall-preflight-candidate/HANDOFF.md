# 雷仙殿已准根回退窄守卫候选

仅root可正式安装；本候选未改`[historical staging path omitted]`、正文、源文、repo或共享权限。

## 唯一新增范围

在既有新稿/替换接收点、既有schema/源hash/完整source_paragraph_ids检查之后、atomic写入之前：只有同一正文segment实际引用的源段含“雷仙殿”，且该segment英语含完整旧词组`Thunder Immortal Hall`，才抛ValueError并退回原P。英语词界、大小写不敏感、词间空白识别；不跨segment/不借同unit另一段/不扫全表、不对普通hall设禁词。标题和notes不在正文守卫范围。不自动换译，不授文学accepted。

批准依据是现成明确根，不是本技术新增判断：当前`data/nomenclature/batches/attempts/M3-N2N4-20261011-ORGANIZATIONS.cultural-20261022.producer.reading.json` SHA088D433E8207FB4D9980D3C61DB4848F6E7F05EFEF355FBD90C972A44FA04C95，`/document/item_records/36`的NOM-000662明确主选`Hall of the Thunder Immortals`、REND-004760；原选择定位`M3-organizations-20261007-complete/item-opinions.tsv:38`。现行ORGANIZATIONS accepted链7525/7526/7527。TITLES `M3-titles-20261011-delegated-final/adjudication.md:65`（SHA7BA062F77A19B9AF1892FC9B58EF44114F8A07A366E022F76A6AFA286811DAA6）明确完整机构限定接IF07，不恢复已经舍弃的Thunder Immortal Hall。

## 文件与测试

- `install_frozen_m5_batch.before.py`：原3957B，SHA52f24e28f66abd593ddf1b1f04c61554b4d2571c1f2bd9c3b1dbe2ade1a72ace。
- `install_frozen_m5_batch.py`：候选4870B，SHA0ccbd70973f6ce86544ecfe0f4dc6dc9b4e756e64798bf4f848ff59f164ab818。
- `thunder-immortal-hall-preflight.patch`：仅一个纯函数、两个既有循环hook。
- 原storage测试逐byte复用15项，新根测试21项，共36项通过。
- 移除新增函数和两调用后完整AST与原工具相同；storage守卫、冻结输入hash/替换原字节校验和atomic逻辑不变。
- `real-852-855-verification.json`仅用AST取出的纯函数核852—855当前字节和真实源锚；额外root-only两值fixture不是新文学段落候选，未执行installer或改正文。

验证：`python -B -m unittest discover -v -s [historical staging path omitted] -p 'test_*preflight.py'`。

root应用前须再次核现工具仍为上述3957B基线；若已变化，勿盲覆盖。旧英文薄后继及Git保全由原P/root负责，本候选不改任何已存稿。
