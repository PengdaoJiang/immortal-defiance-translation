# 实际读域：M6 TR-V02 SU85—92最终A

实际阅读与裁定任务：`/root/integrate_optimized_mainline/adjudicate_v02_085_092`。2026-11-09 UTC。此页区分本人新读、继承原责任和机械身份验证；不把哈希覆盖当文学阅读。

## 完整有效角色链

全文读取下列四目录各四件，共16件。原P为producer-reading、changes、input-locks、output-locks；原C为counter-review、reading-scope、input-locks、output-locks；局部P为producer-revision、changes、input-locks、output-locks；局部C为counter-review、reading-scope、input-locks、output-locks。准确bytes/SHA见本件input-locks的role_originals，不复制原载荷。

- `data/editorial/m6/v02/read-085-092-20261106/job-01/`
- `data/editorial/m6/v02/counter-085-092-20261106/job-01/`
- `data/editorial/m6/v02/revision-SU087-P27-20261109/`
- `data/editorial/m6/v02/counter-SU087-P27-20261109/`

原P/C八件从当前同路径保留原件实读，并与显式2dc Snapshot字节核同；原旧edb8cca对象不存在，未谎称读取旧Git。局部P/C八件直接读取当前同域首次冻结原字节，未提交，不冒称在2dc。原旧锁、身份和读取声明原封不动；本页只声明我实际所读。

## 双语轮与独立英语轮

第一轮按85、86、87、88、89、90、91、92顺序逐段展示并阅读全文。每个目标segment均看完整generated zh_critical、paragraph_id、critical SHA与patch_ids，完整组合en和notes存在／缺键状态；同时完整读8个source-unit元数据记录及8个target-unit非segments字段。

实际覆盖：85P1—40，86P1—52，87P1—57，88P1—54，89P1—60，90P1—64，91P1—44，92P1—46，共417段。当前八基底加原31delta加局部1delta，两个来源没有重叠。按单元改动数3、1、2、2、3、6、0、15；保留数37、51、55、52、57、58、44、31。不存在91第53段，也没有零改章免读。

第二轮去掉中文后，分85—86、87—88、89—90、91—92四批另行完整英语顺读，仍含全部题、unit.notes和segment.notes。此轮不是只扫改动句或用首轮摘要代读。最终候选总数417，完整改变32，完全保留385。

完整segment.notes只有87P25、87P39、89P11、89P31，四条均阅读全文并随实际英文判断，其余413段notes缺键态明确检查，不补空串／空数组。八条unit.notes全部完整读，不忽略其中旧生产责任或历史未审表述。

额外实际双语接口：84P40—44五段、93P1—3三段，共8段；完整读两接口的题、unit notes及source-unit元数据。scoped reader按单元读取所需源记录，84其它39段及93其它正文未向本人展示，不能据读器加载量声称文学读完两章。只裁接口连续，不批准84或93。

## 源读取与身份

`scripts/optimized_translation/scoped_source.read` 配合 `mainline_bridge.Snapshot`，显式commit为 `2dc14fd65a4ffaef07b53bbef02ccd6a115ec058`。已认证临时 `pinned-source-index-v2.json` SHA256为 `9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca`，只作为定位助手，持久输入仍为下列真实项目路径：

- `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`：80836528 bytes，SHA256 `BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD`，Git blob `8cd1269448fddc7eb07cd40cf13cd9e3a488d08c`。选择417正文段及上述8接口段。
- `data/source/history/source-units-8E0A7047DCB2.jsonl`：1370066 bytes，SHA256 `8E0A7047DCB2B6A968360736C9C8F6B8F2CE8A27A87B0ECB0BE37D7A449E6141`，Git blob `7f758782301b3b461025d0588a3020750e0bb96a`。选择SU84—93十条unit记录。

source_line没有作为JSONL行号使用。未编辑仙逆.txt、中文history或patch，未创建整候选／整链镜像，未作源重建。旧changes没有逐段critical hash的字段保持旧样，不补写旧P；当前源ID对authenticated source rows的绑定由本次窄核完成。新87P27的明确critical hash与当前记录一致。

## 本人另读的必要继承材料

1. 当前AGENTS、`docs/workflow/translation-production.md`、`docs/editorial/translation-style-guide.md`、`docs/editorial/taste-profile.md`全文。检查本仓库及相关上层没有适用的`.agents/skills`目录，未臆造技能。没有读取整页continuation或无关他线backlog。
2. 三件production全文：85的v02d原件；86—92累计v1—v6（该作者不生产91）；91的v02f原件。卷producer dossier仅指定L1—60。具体路径及SHA见selected_inherited_inputs；91原生产材料里过时的92待决须读实际后继，不能重新激活。
3. 86—92 local-issues两条P完整JSONL、完整C、完整A。本人实际回看87P1—28及89相邻段已包含在417双语轮，因而不是只读旧A对源句的转述。
4. Kumang局部P的proposals.jsonl只读完整L2（含三载体及引用源窗）；完整counter-review、完整adjudication、完整name-supplement和repair-proposals-v2。姓名补充实际为Lin Yi/Lu。C/A其余局部条款在全文中读到，但本轮未据此重新裁其它旧七段，也未另外独立回源78—83。
5. 三窍英语完整producer-en、全部三条english-proposals、完整C/A。aperture-uses-en仅实际L2、L18、L34，即74P41、75P29、76P70三条完整旧双语用途与限制。没有重读或重签其余33处，也没有访问外部专业网页；旧外证访问层级保原作者责任。
6. 通过既有 `scripts.judgment_references.read_judgment_view` 成功读取并证明精确展开等于其声明的Git `340d9c4e502b9ae3a60f0f9593f50b4d82941674` 原对象：ABILITIES的item_records 5、7、129、130以及MATERIALS的83。本人文学读域为这些条目的完整item、selection、现行／继承责任和实际conditional carrier/N3/N4限制；没有把巨量source-key数组或未选旧候选当全用途阅读。首次长输出中间截断后，对5、7、129的这些实际选定字段另次完整展示补读。130与MATERIALS83及全部所选C/A条目完整展示。读取表示不是原P同字节，original_binding原样保留于引用资料，不另签历史原件。
7. ABILITIES原P selected L179—200、398、400、527、528；原C L7—14、136—137；原A全文。MATERIALS原P choices L92、168；usage L21、32、43；原C R2的L26及item TSV L85；原A全文。旧珠源排除随实际R2后继理解，未把旧行当现行禁止。
8. `local-source-issues.json`三条全书源疑元数据全文，位置2073P29、2073P34、2074P1；未读它们的远章正文或开展新裁定。

其余名根、源研究、M1—M5/TP判断在完整有效M6 P/C中以其原责任、用途边界和未决继承，不声称本轮把原P78项全部再作文学阅读。未变合法旧裁不因新A身份需要重造。必要当前直接输入逐行来自相应角色的准确input-lock；旧C指向原P input-lock的直接边不递归把其每一个历史路径升级为本A新运行依赖。

## 窄核、终稿与不做之事

实际核四个output根所列12输出及四根本身；原八件还与2dc Snapshot相符。选定旧P46个当前identity输入核原锁零差（包括基底、源、接口及本轮必要材料，不包括已有后继的AGENTS）；新P/C所有直接inputs、candidate_bases、source_inputs核其实际锁零差。仅核identity不等于新增文学read scope。正式8base和两接口与旧P锁一致；32个独立en路径的before、segment ID、source ID全部命中；417唯一paragraph映射、八题、notes、其它字段及缺键状态保持。

裁定正文已逐项接受原C31改、385保留及标题／注／接口主张；原87P27异议成立并被真实局部P/C闭合。新C仅签局部，不越权作全片支持。本A独立完成全片，而不是在格式工具里预填通过。

仅写本新域四件；三件全文回读之后才第一次冻结output-locks。未改正式units、旧锁、收据、ID、status或continuation；未Git写入、上传、联系旧CLI、派生助手或互投指令；未运行全库QA/cold/source重建。父任务是唯一正式出口。当前接受不擦除源疑、完整必须注、未叙数量步骤、合法竞争译法或全卷未完成状态。
