# M2 global synthesis counter-review v2

## Locked basis and result

- Counter-review task: `/root/m2_curate_audit_b`
- Producer items: `EF01FD14354084C0E75E32CC7C3D02203749F1A3E6A2D6FAD69F58EAF04019BF` — 1497 records
- Producer scopes: `5956FE16E04CD8E6C34C10F44B0429C629F8F5F89E3F90A091B622564BAFBB9C` — 2093 records
- Producer report: `A313025381C6A9BEA1A505235B0CD08DE2C480A31406ACC09C0A7D0A4587AEE5`
- Resolution dossiers: {"data/nomenclature/discovery/m2-high-depth-source-resolution-literary-v1.jsonl": "AFE9D8F6786BAA8A452FC3B6AB7A53B4B57E72B1A3F8F34354FF3C1F532588C9", "data/nomenclature/discovery/m2-high-depth-source-resolution-v1.jsonl": "DDAFE0050C19219B39E971A7870A95DE7D7C6CA03175400349510036AEB4C5AD"}
- Result: **REWORK**. The global producer is not accepted as a final M2 artifact on this lock.
- Item dispositions: accept 1227; rework 270; merge 0; reject 0.
- Scope dispositions: accept 1976; rework 117.
- Machine-readable record coverage: 1497 item reviews + 2093 scope reviews = 3590 records.

The review is deliberately narrower than N1 source completion: it tests the global item's Chinese literary boundary, first attestation, unique ownership, kind, depth routing, name structure, source-status coherence and M1 interfaces. It does not translate anything and does not modify formal TSV data.

## Blocking findings

### First attestation and unique ownership

The actual scope order (including each volume heading in its physical position) exposes **188 items / 203 representative anchors** earlier than the producer's `first_anchor`: 100 item contradictions are within the same scope and 88 cross scope. Every affected item has a machine-consumable `anchor_verdict.action`:

- `152` move to the producer's own earlier semantic representative;
- `34` retain the first anchor but delete different-sense, substring or cross-token representatives;
- `1` both move the ancient 黄龙 anchor and split the identity conflation;
- `2` apply a finite-resolution anchor correction;
- `6` move to an earlier exact critical-text hit omitted from the representative chain.

Ownership moves make 117 scopes require explicit move-in/move-out updates. The JSONL supplies the projected `recommended_first_item_ids/forms` for every scope; it does not mutate the producer.

### Literary depth

The two finite-resolution dossiers cover all 131 routed high-depth gaps: 91 qualified and 40 downgrade dispositions. Qualified records were rejected if they lacked concrete source claims; none did. **71 items** still disagree with the now-bounded literary/source evidence and require depth changes. This includes the dossier recommendations plus five local C corrections (`平庸少年`, `修真血影`, `扬名修魔海`, `朱雀传承`, `联盟隐秘`): they matter structurally or ecologically, so D is too low, but making them A/B merely because they are names/titles would invent upstream obligations.

### Name structure and identity

**14 name records** contain a substantive field/sense contradiction. The most serious include the two formal-preflight defects: `李元封` must be surname 李 / given 元封, and `楚月萱` surname 楚 / given 月萱. The review also corrects 申公虎's compound surname, prevents 胡老's honorific from becoming a given name, and refuses unsupported Han surname splits for literary overall names and titles.

黄龙 is a separate identity defect: the current representative list combines the early 恒岳派 黄龙/黄龙真人 with the ancient founder introduced around SU-000509. The ancient founder can retain the current first anchor, but earlier/later 恒岳 anchors must move to a separate person item linked to the existing `黄龙真人` title item.

## V1 closure, additions and merge audit

- V1 input contract was re-read in full: 1025 accept, 466 rework and 3 merge item dispositions; all 2093 scope records were re-read.
- The six additions are present and individually reviewed: 次空涅箭, 枯符, 道果 (physical artifact sense), 无尽雷域, 杀戮剑 and 天尊 (cultivation-rank sense).
- The three merge removals remain correctly absent and mapped through the survivor chain: 界外→太古星辰, 蚊王→蚊兽王, 开天→开天斧.
- The producer did incorporate the first-round structure response, but v2 cannot mark the chain globally closed: the first-attestation audit and name-field audit above create concrete surviving/new rework records. Each JSONL item and scope carries its own `v1_objection_closure` status.

## Typed obligations, competing forms and M1 interfaces

- Typed seed assessments found in the locked items: **135**, matching the 135-obligation contract; kind/owner/depth routing remains accepted. In particular: 朱雀子=title, 朱雀印=technique, 修星之心=artifact; 水道子, 木冰眉, 吕子浩, 魔道子, 李元, 许木 and 清水 retain their distinct identity/sense boundaries.
- The seven competing-form clusters remain acceptable at the concept layer: 封仙印/碎仙印, 姚长东/姚长空, 魔丛道/魔从道, 寻栾宗/寻峦宗, 妙音道尊/妙音仙尊, 万古木灵/葬天木灵, 大荒上人/太荒上人. `clean` applies only to the stable main surface; `relation=other` does not resolve synonymy, typo direction or substitution.
- The three explicit unresolved source items remain correctly linked to M1: 黑色谭布长衫, 襦慕之情 and 森白苍芒.
- Duplicate chapter 717, untitled/duplicate-number interfaces 1373 and 1389, and the 1096/1097 cross-chapter quotation boundary stay physically distinct; no scope merge or invented prose is recommended.

## Highest-severity item reworks

- `M2G-ITEM-000464` 李元封：完整姓名是李元封；姓李、名元封，不能把given截为‘元’。
- `M2G-ITEM-001114` 楚月萱：完整姓名楚月萱，后文‘月萱’是省姓称呼；不能错判姓月、名萱。
- `M2G-ITEM-000554` 黄龙：The SU-000509 heading is the ancient founder's earliest semantic anchor. SU-000054 and SU-001603 instead name the distinct 恒岳派 黄龙/黄龙真人 and must move to a separate person item.
- `M2G-ITEM-000706` 申公虎：‘申公兄’及完整自称确认复姓申公、单名虎；现字段与sense/notes相反。
- `M2G-ITEM-000456` 胡老：Producer itself retains an earlier representative for the same item; the claimed semantic first anchor and unique first-scope owner must therefore move to that earlier attestation.；‘胡老’中的‘老’是敬称，不是given name；semantic_sense已经正确，结构字段未同步。
- `M2G-ITEM-000142` 藤化元：‘藤家’与‘我藤化元’共同确认姓藤、名化元；现字段与notes自相矛盾。
- `M2G-ITEM-000404` 红蝶：文本只确立整体称名‘红蝶’，没有姓红的关系证据；现字段与notes自相矛盾。
- `M2G-ITEM-000447` 凌天候：Producer itself retains an earlier representative for the same item; the claimed semantic first anchor and unique first-scope owner must therefore move to that earlier attestation.；‘剑尊凌天候’支持尊号／整体名读取，不能一面声明不可机械切分、一面填写姓凌名天候。
- `M2G-ITEM-000818` 极贤天：没有姓极的中文关系证据；现字段与sense/notes相反。
- `M2G-ITEM-000827` 罗尘：古神自称只确立整体名罗尘，不能按常见汉姓机械切分；现字段与sense/notes相反。
- `M2G-ITEM-001071` 依月：首见是‘依月帝妃’，无姓依、名月证据；现字段与sense/notes相反。
- `M2G-ITEM-001103` 周天子：sense与notes均界定为整体道号；surname/given字段不能反向宣告姓周名天子。

## Self-check

- JSONL UTF-8 round-trip: PASS; no BOM.
- Producer SHA locks: PASS.
- Item IDs: 1497 unique / 1497 covered.
- Scope IDs: 2093 unique / 2093 covered.
- Every projected scope form is regenerated from its item ID: PASS.
- Every cited evidence anchor exists in the accepted critical manifests: PASS.

JSONL SHA-256: `F191B4EDF3D35DB79CE759532A9E58BE21FAB6BE55866724E199518BBE7D6A56`.
