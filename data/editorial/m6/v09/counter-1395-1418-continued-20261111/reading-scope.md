# SU1395–1418：C 实际阅读范围

C：/root/continue_m6_correction/review_v09_1395_1418。
P：/root/continue_m6_correction/produce_v09_1395_1418。
范围是 V09 内24单元的滚动文学片段，不是整个 V09，也不是26章文学全读。固定 HEAD b0cc49bcb9da57800edc825d061975b696618e4e；正文 BASE c03382a71ccdbee39b2c491ef2de856a5b5a6305。

## 本人完整阅读

1. AGENTS.md、适用 translation-style-guide.md。完整受审 P 五件：output-locks.json、producer-reading.md、reading-scope.md、changes.json、input-locks.json，含全部36完整 before/after、中文、理由、元数据和读域限制。
2. 1487段中文 critical +1487段当前 BASE 英语、24双语题、24完整 unit.notes 字段、13完整现存段注和1474个缺键状态。双语正文轮自2026-11-11T17:46:21.545626+00:00至17:48:01.799519+00:00。不计只见片段的截断输出为完成；所有出现截断的展示已补读。
3. 独立的整片最终候选英语轮共1487段、24英语题。以P原36固定后的 before→after 候选读取，未写正文。依次1395–1397（17:51:08.548601）、1398–1400（17:51:12.458065）、1401–1403（17:51:16.445102）、1404–1406（17:51:24.476597）、1407–1409（17:51:28.343005）、1410–1412（17:51:32.667651）、1413–1415（17:51:37.231814）、1416–1418（17:51:41.513435），均2026-11-11 UTC。8次完整展示，没有以抽样、diff、计数或P阅读声明替代。另行完整复读36条 after 及三处必修前段。
4. 1394P25–42，共18完整双语段，2026-11-11T17:46:21.504728+00:00；1419P1–12，共12完整双语段，17:48:01.816460+00:00。两个接口双语题/完整unit.notes也读，30个段注键均缺席。接口余段没有文学全读，不纳入1487。

以上UTC时刻记录各文本块开始展示的真实工具时钟，不冒充读完每段的逐秒计时。

P 本人的英语轮先19案后增17案，并回读各完整新段；C 没有为 P 改造提前固定36的历史。C 当前整片英语轮仅覆盖原36候选，不预称读过未来三处窄补。

## 单元明细

每行依次为 SU、完整双语段数、现注数、缺键数；各行均另读全部候选英语、完整双语题与完整 unit.notes。
1395 62 / 0 / 62：If the Soul Grieves
1396 66 / 0 / 66：I Refuse!
1397 54 / 1 / 53：Karmic Fire Rises in the Soul!
1398 68 / 0 / 68：Cang Incense Burns, Its Smoke Like a War Beacon!
1399 65 / 1 / 64：A Shocking Turn
1400 72 / 1 / 71：The Fourth Awakening!
1401 61 / 2 / 59：Nine Colors Become One!
1402 63 / 2 / 61：The Heaven-Defiance Bead Transforms!
1403 63 / 0 / 63：The Name Dianluo!
1404 44 / 0 / 44：The Graveyard of the Ancients… Opens!
1405 65 / 0 / 65：The Treacherous Third Bird
1406 68 / 0 / 68：Cultivation Is Like a Hand
1407 55 / 0 / 55：I Can Too!
1408 62 / 1 / 61：Come!
1409 61 / 0 / 61：Battle!
1410 59 / 0 / 59：A Bow of Incense Worship!
1411 59 / 0 / 59：Sealing the Realm of Incense Worship!
1412 68 / 0 / 68：A Hero Among Men!
1413 58 / 3 / 55：Dreaming the Dao, Planting an Inner Devil
1414 74 / 0 / 74：Perhaps That Day Will Come...
1415 59 / 0 / 59：On the Eve of Departure
1416 59 / 2 / 57：An Unshakable Resolve!
1417 59 / 0 / 59：A Mad Idea!
1418 63 / 0 / 63：Draw the Moon from the Well!
合计1487 / 13 / 1474。现注均非空字符串；题注0改。

## 必要原件实读边界

- Zhou Family Village / water-moon herb 的旧局部 P、C、A 全文；1401源面A、1402P57 A 全文。前者保音译备选与草/药草界限，后者不继承未直接读过旧P/C的阅读责任。
- 1403 Lu Yun、1404–1406称名/神通接口、1408三代源面的三个完整当地 A。旧P/C仅从各A理解，不冒直接全文读。
- 1413–1414两名当前P2/C2/A2全文；1413道古当前P2/C2/A2全文。旧P1/C1仅按A所述继承。1416数词完整A，非旧P/C另读。
- 当前命名原件经 read_judgment_view 恢复并认证：0079 item_records/53、77、87，TITLES/333，CULTURE/9，ORGANIZATIONS/70，PLACES/128、136。上述各完整 substantive item record 的候选、投影、选择、N2/N3/N4、owner及有效链都读；各匹配当前C/A行完整读。不把 actual_uses 哈希矩阵、current_asset_overlays 或整包恢复的I/O算作文学全读。PLACES128是七彩界，不是界内/界外的权威。
- 0079旧P使用确认全文、旧P choices行78/88完整、旧A全文；古旧英文与当前文化后继相冲时不复活旧词。
- PLACES condition carriers解码第3记录current_content_utf8行20–28/63–70，第4记录180–186/326–333，第5记录182–194；旧places A行1–59（完整A01–04及A05开头），没有全文读整个carrier/旧A。
- TITLES item-adjudication行276，旧A89–99；CULTURE旧使用稿210–225、item index行11、旧A35–49；ORGANIZATIONS旧P305–318、C行72、旧A全文；MATERIALS P choices行116古神之血完整记录。各据准确使用条件，不把整包已接收等同本C逐项全审。
- 旧1411–1418 production-notes曾按七彩界英文/中文检索，未命中；这是检索动作，既不是全文读也不是不存在错误的证明。未直接全文阅读旧1403–1410 production-notes或8个旧单元生产文件。完整 unit.notes 路径字段与其指向文档的全文是两件事。
- 工具展示截断均补全后才计读，包括当地名称A末节、当前CULTURE/ORGANIZATIONS原件段、0079旧choices行88、places旧A起始行；完整P五件也按非截断块补齐。没有把读取文件或散列当文学阅读。

## 技术输入和操作限度

中文仅用当前 scripts/optimized_translation/scoped_source.py 的 read 与 mainline_bridge.Snapshot；外部固定索引 pinned-source-index-v2.json，539241 bytes，SHA-256 9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca。其相对定位为 checkout 的父目录，不新建副本。26个选中单元范围的不同源I/O合计1040484 bytes；接口按整单元运输但仅30段文学实读。范围字节不是累计重复I/O，也不是26全章读。

source容器身份沿已认证索引/guard继承，没有新全源hash、索引重建或冷启动。正文每单位读到的BASE raw均与P的target_bases身份一致。技术实读为Snapshot/源guard相关实现、scoped reader函数、完整judgment_references.py、当前combined_adjudication.py行1–200/352–417/665–705/776–813。nested base_target + source_patch_ids 的规范由当前R脚本核对，未用H的旧parser，未执行prepare/QA。

当前P36提案、1451保留，其中3处本C必修，1448其余保留。当前检查点无任何后继候选after；不能称最终39已经反审。三子件最终完整回读之后只写未冻根，最终首冻留待实际P后继与同一C差分审完。单出口父任务；不接续M7。
