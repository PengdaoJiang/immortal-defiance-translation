# V12 原 P 九段既准根恢复：最小后继确认

原作者：`/root/resume_1315_1322_drafts`。本件只承担已明确派工的九段与 1787 P12 现有数值注中的一个名称，属于原作者普通字段准根恢复，不是新的命名裁决或全章 accepted。仓库只读；下列六件完整 JSON 为仓外替换候选，净增覆盖 0。

## 实际消费与适用条件

2026-11-04 13:10–13:13 UTC 实读当前 TITLES.cultural-20261022 的 `/document/item_records/88` 完整记录与对应 current C `/item_reviews/88`、current A `/item_adjudications/88`。准确身份为 NOM-001269／TERM-0664／REND-005154，现行主形 **Nine Sects and Thirteen Schools**。当前 reading 中残留的 excluded “Nine Sects and Thirteen Orders” 不取代现行 selection。

读取准确 exact-P-scope-handoffs.jsonl 中 NOM-001269 全条，并直接核原 P `data/nomenclature/batches/attempts/M3-titles-20261007-local-issues/original-evidence/01a1148f-9ada-7e61-858b-cb220212e74a/producer.md:249`；原 C 同 local-issues 域 `original-evidence/01a115c3-0f74-7f70-af99-79e0ecbfbb49/item-review.tsv:90` 及 `counter-review.md` AH07 全节；原 A `M3-titles-20261011-delegated-final/item-adjudication.tsv:90` 与 `adjudication.md` AH07 完整适用处分。原完整 A 7BA062F77A19B9AF1892FC9B58EF44114F8A07A366E022F76A6AFA286811DAA6 的既有全读责任继承，不再冒称本轮全包重审。

原 P 明确涵盖 1787 的两处 21 与 1880 的八宗威胁构式。九宗十三门为同一仙族东洲机构集称；School 保传授共同体，不是现代学校，也不能从 Sect/School 推高低品阶。`the nine sects`／`the thirteen schools` 仅源分说时使用。这里不把独立机构名 Purple Sun School、Donglin School、Great Soul Order、Daomo School 或普通 school 统改。

实际从 `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl` 按九个 paragraph_id 定点读完整中文及段级 patch，再逐一核当前正式 EN 与注态；九段 patch 均为空，非由 unit 空数组推断。只核旧局部 A 的目标范围，九段均不触其已冻结英文 joint。未变段和旧已裁联合未文学重审。

## 九段责任与真实保留

- 1787 P12：机构全称恢复，原整注只同步引号内名称；仍并存 Nine Sects and Thirteen Schools 与 twenty-one，绝不算成 twenty-two。原生产说明第 35 行“9学校13宗”的转述与旧英主形错误由本后继纠明，旧说明字节保留。P13 同样保 twenty-one giants 与传闻语气。
- 1792 P7：两大机构占该东洲集称之二，不补第三机构、不另改 Celestial Bull Province 或体量比较。
- 1809 P2/P6：杜青的打听提议、弟子见闻和对东临宗的传闻层保持，不从已准集称补来源、确定性或地图；其他机构全称原样。
- 1880 P13：只恢复集称，原人物关于宗主／老祖不会昏头的推论不升级旁白规则。P52 保 might well 与 would 条件，名称后果准确为 **Eight Sects and Thirteen Schools**，不写已经灭门或已正式改名。
- 1900 P1：只恢复集称，原源两次呼应在英语中的完整旧结构与 late Emptiness-Ordeal 条件原样，不借本次改写准入战力说明。
- 1901 P29：保说话人的机构自称、威胁和修为判断；只改集称，不改 Heavenly Venerable Ancestor 等其他衔称。

## 候选、差分与旧史

六件完整候选保留原 schema、status=draft、source hash、章题、顶层 notes 指向、段序和其余所有字段。九个 EN 字段加一处现有 note 字段共十个字段改变。除完整字符串替换以外不重排 JSON；按这十处逆向替换可恢复每件当前旧正式的全部原字节。diff 中列实际旧／新整稿锁、完整字段与源锚；这只是本次最小后继的精确交付检查，不是重复全章 QA。

正式目标仍为各 `translation/en/units/SU-xxxxxx.json`。本补记是对六份原 production 文件的追加责任说明，不覆盖那些旧说明、旧候选或任何 P/C/A 退史；由 root 决定正式追加归档位置及唯一替换安装。未安装前不宣称已修复。

- SU-001787：`[historical staging path omitted]`
  - 旧 19378 B / `A982977C4084AD9FE85BE0381A8CAD43DC0FEC472160D2CE0CAF11F9F492C73E`；新 19375 B / `B50EE6E16EA956061F462F2FCA127B72C59E0A279090B8678B9BFC2753E808EC`。
  - 原记录：`data/editorial/m5/local-20261102/v12-1785-1792/production-SU-001787.md`。
- SU-001792：`[historical staging path omitted]`
  - 旧 20763 B / `8AE72366E650B66FAA7FE5E575F1700E40BE2144BCA14E5035138CE2E0DD9E05`；新 20762 B / `C1A590E88FA8171F2D3F4AEA09AB3373F75D0C73E8CAA5CF995F0A1032658378`。
  - 原记录：`data/editorial/m5/local-20261102/v12-1785-1792/production-SU-001792.md`。
- SU-001809：`[historical staging path omitted]`
  - 旧 21423 B / `E9A2BD3BF3EE9574A76E6F5B851B885CFF82CF9A5D916081BB1B4FC15EA12CC8`；新 21421 B / `60EA0B2172E57D546218DE2ABCC834B5C19435D72F9F9159A14B9E800C98D10B`。
  - 原记录：`data/editorial/m5/local-20261102/v12-1809-1816/production-SU-001809.md`。
- SU-001880：`[historical staging path omitted]`
  - 旧 20549 B / `555C0F885E160580C9110A160C28DE01029789E2B00EA56C0C47085950D79B47`；新 20546 B / `1C3C3EC1B06AF41265B6FE61F34E371995E1DB14135A10CDF96ABE22DF7A18F5`。
  - 原记录：`data/editorial/m5/local-20261102/v12-1873-1880/production-SU-001880.md`。
- SU-001900：`[historical staging path omitted]`
  - 旧 19634 B / `937897B9D5C2932B26BE04FDFC27B6B8CA32A772479B730699E761968951AB76`；新 19633 B / `5813080F7EDCFA860145F1DBE510666C3C79CE34275A9AD9FD7EFA693BFBBE2C`。
  - 原记录：`data/editorial/m5/local-20261102/v12-1897-1904/production-SU-001900.md`。
- SU-001901：`[historical staging path omitted]`
  - 旧 18729 B / `D20B63E5BBA89C3A650701655DEFE225B074604BEC110151B763B65072CD3C20`；新 18728 B / `8FA33060D954C8CE3BD2ABB0B04F676F37CEA6D46F62223C3D6A4B28A2CC811C`。
  - 原记录：`data/editorial/m5/local-20261102/v12-1897-1904/production-SU-001901.md`。

首次准确作者确认：以上九段文学适用条件与完整目标候选已确认；未变文学读责继承。本次只供 root 替换既有稿件，非全章 accepted，也未对其它生产者的六段出具确认。
