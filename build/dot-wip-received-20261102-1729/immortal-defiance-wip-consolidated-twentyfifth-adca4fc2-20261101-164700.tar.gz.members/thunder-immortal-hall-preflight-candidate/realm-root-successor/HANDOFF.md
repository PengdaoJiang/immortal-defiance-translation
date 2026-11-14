# 第三窄守卫候选：雷之仙界已准英文根回退

仅root可正式写入工具；本候选在既有thunder-immortal-hall-preflight-candidate下独立后继子目录，不覆盖已冻父目录文件。未改正式installer、snapshot、源文或正文。

## 必须保留的2/5边界

仅同一正文segment引用的实际源段含**雷之仙界**，且其英语含完整**Thunder Immortal Realm**（英语词界、大小写不敏感、词间空白）时，抛ValueError退回原P。不自动替换、不扩普通immortal realm、不借另一segment或同unit其它源段。

五实际源锚已读：852P53、854P10含雷之仙界，第三守卫可挡；852P41、853P7、854P7实际是雷仙界，**刻意不加这一源形**，不据五处推成全书机械同义映射。这三处仍由原P本批实际语境r3处理。root已明确选择此边界，未为了覆盖率扩大。

## 已核有效根，不作新文学裁定

- 当前PLACES P：`data/nomenclature/batches/attempts/M3-N2N4-20261011-PLACES.m5-three-existing-20261022.producer.reading.json`，SHA C8F7D232A69BEBBAAEEB4FDFC2072E744BAB5ABA860C585DC509BA3A45A696D4，item_records/71明确引用原件C7CB673C39D4D91A5441E290A7F29361AD65BDAA70F1224D27D31A45FA4EAC6A。该精确原件已实际读取并核hash，NOM-000635/ENT-0245，主选the Immortal Realm of Thunder。
- 当前A：`M3-N2N4-20261011-PLACES.m5-three-existing-20261022-adjudication/adjudication.json`，SHA CB9D7C561C3D25F3550C6206BF458AF11DC57616C7CC90F1593B1FEB43F58E10，item_adjudications/71 accepted；RCP-20261022-7583。继承完整有效旧用法，并非本轮新文学阅读。
- 经现成`record_versions`读者核`data/nomenclature/history/record-versions/places-scope/bundle.json`的m5-existing版：原路径`data/nomenclature/batches/attempts/M5-local-naming-20261022/PLACES-exact-P-scope-handoffs.jsonl`，9969929 B，SHA 3582A67871ABF497F5AAF730749C4440E550B50D3DCA46BBC9E92E5CF1AEE48D；**L72/full_inherited_P_line**保原W producer L400，来源文件SHA B2512546D88AE5277E11EB1612C416BE17F8DEF43E0B1C15362B9D296455C6EE、该行SHA E3DA784C2539E1EA53D27A8ECB7BC004BF9296BB71B169CBF147C4780FF065AD，明准the Immortal Realm of Thunder／实际短称the Thunder Realm。只读这一显式NOM635入口，不全史扫查、不生成兼容表。

## 工具与验证

基线4870 B／SHA 0ccbd70973f6ce86544ecfe0f4dc6dc9b4e756e64798bf4f848ff59f164ab818；候选5853 B／SHA f234a4c58e12249040fb243ad1b4a322f28808076b8a6926325f459f161455c1。只加第三纯函数和新稿、替换两既有接收点各一调用；去掉这三处后完整AST等于4870B基线，原storage、Hall两守卫及冻结hash/schema/源覆盖/atomic逻辑保持。

57测试通过：原storage15＋Hall21（功能fixture保持，结构比较仅改为剥离第三新增后对4870B）＋新Realm21。真实五锚root-only fixtures为旧根拒2、源短形刻意放3，两个已准英文根在五锚均通过；这些fixture不是新段落译文或自动改译。实际当前字节检查另记录于real-five-anchor-verification.json，不以守卫通过冒称文学accepted。

patch：thunder-immortal-realm-preflight.patch；git apply --check对当前4870B工具通过。root应用前须再核基线hash，禁止盲覆盖。父目录已冻文件逐项核仍完全同字节；当前正式installer仍与4870B基线相同。

测试命令：`python -B -m unittest discover -v -s [historical staging path omitted] -p 'test_*preflight.py'`。
