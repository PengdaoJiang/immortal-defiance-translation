# SU883—890 C 实际阅读范围

2026-11-06；C `01a1af62-e36f-7390-9379-c24d2b64bb44`。本文件记录本次实际阅读，不沿用P的“本人已读”作C证明。根规则及任务现行边界已完整遵守；没有读整页continuation、其他角色backlog或把历史全库当先决条件。

## 两轮正文及接口

第一轮逐段双语阅读以 `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl` 的 paragraph_id 取 zh_critical、patch_ids及锚，并读 `source-units-8E0A7047DCB2.jsonl` 的对应完整unit记录和题头。源载体整文件hash用于版本身份，不是全书实读声明。source_line只作锚字段，不作JSONL物理行号。

候选每章直接取显式Git `edb8cca217b424e02b647f79716cbddfaba9e7fc:translation/en/units/SU-000xxx.json`，内存中只替885的 /segments/17/en 为P锁定完整after。第二轮在第一轮及必要命名链阅读后，按883→890连续英语再读；未只读差分或关键词。没有生成全章镜像。

|unit|完整第一轮双语|第二轮连续英语|题／unit notes|
|---|---|---|---|
|SU-000883|P0001—P0052，52|T0001—T0052，52|完整|
|SU-000884|P0001—P0051，51|T0001—T0051，51|完整|
|SU-000885|P0001—P0050，50；P0018采用after|T0001—T0050，50；含after|完整|
|SU-000886|P0001—P0051，51|T0001—T0051，51|完整|
|SU-000887|P0001—P0057，57|T0001—T0057，57|完整|
|SU-000888|P0001—P0055，55|T0001—T0055，55|完整|
|SU-000889|P0001—P0041，41|T0001—T0041，41|完整|
|SU-000890|P0001—P0055，55|T0001—T0055，55|完整|
|合计|412|412|八题、八个notes引用|

segment.notes键实际为0。八unit notes所指 `data/editorial/m5/local-20261029/v08-883-890/production-notes.md` 的全部199行／50,481 B已读，包含最初883限定和后续直到890的所有追加。首次工具合并输出截断的中段后来单独补读75—129、159—198零基行域；不是只读开头或搜索命中。完整既有说明保留，C独立排除其中887-P18“woman's misery”错指，详见counter-review。

接口另计：882-P0035—P0053共19段；891-P0001—P0004共4段，均双语及题／unit元数据读取。882使用派单指定当前M6已裁字节，19,083 B／22055987E08AB285A35BF6ED80BC63944380C0935162D0B0538CA2432F719136，不退回历史。891载体19,845 B／4BABB4F9687C67DA6D26A80C41B8066C9138117BFCE6813A6F23902AA362D210；仅首景承接所需四段，未读其完整注域，不接受891全章。接口合计23不并入412；第二轮完整阅读声明只签883—890。

## 全文与完整条链阅读

全文：根AGENTS、docs/workflow/translation-production.md、docs/editorial/translation-style-guide.md、docs/editorial/taste-profile.md。本C首次完整读取；当前bytes/hash见已核P input /files/0—3。style/taste在合并输出后另行完整读取以排除截断。

全文：`data/editorial/m6/v08/read-883-890-20261106/` 的producer-reading.md、changes.json、input-locks.json、output-locks.json。输入manifest初次显示未全展开的entries13—35和36起余部后续逐项打印补齐，未凭文件解析冒充阅读。四个准确身份在本C input-locks中直接锁定。

全文：云雀子领域 `data/editorial/m5/local-20261028/v04-374-381/local-issues/` 下producer/yunque-tiger.md、producer/yunque-tiger-02.md、counter-review/yunque-tiger.md、adjudication/yunque-tiger.md。对应P input /files/15—18；P/P2/C/A全部理由、使用范围、文化竞争、改后条件和原身份都已读，当前890另做实句反审。

完整WANGLIN当前条链：P input /files/41的 /item_records/6，42的 /item_reviews/6，43的 /item_adjudications/6，包含各完整记录内的有效继承内容。必要旧理：/files/56的 `M3-wanglin-20261007-complete/adjudication.md`全文；/files/57的显式Git `242df26b1efe6139c420bf3d34b7f1e602ccaccb`，同路径 `M3-N2N4-20261011-WANGLIN.final-20261013/exact-P-scope-handoffs.jsonl` 第7行内 /full_inherited_P_line 全文（旧choices第13行）。未声称读全JSONL或该JSON记录其他字段。

TITLES当前220/221另按完整P条及完整匹配A条阅读，并完整读AH旧producer221—222、最终item-adjudication81—82及对应AH06。没有从裸英语列独断正／副雷仙。

## 所选命名根的确切阅读

P input /selected_current_judgment_reading 是本次实际选取索引的准确定位原件，SHA256 61B6308A9EAD767BFA43869C47C744F3A8E2F636FDE34483164E9CC8196CB0A2。以下63个索引均读它列出的P字段：exact_current_projection内item、selection、name_analysis，以及存在的n2_correspondence、n3_rendering_design、n4_system_review、effective_current_original_P_rework；每个匹配 /item_adjudications/i完整读。不能把null字段说成额外研究全文，也不称整包所有条记录或全书用途新读。

|根包|零基索引|
|---|---|
|0079|1,2|
|ORGANIZATIONS|4,7,12,46|
|PERSONS|35,100,111,118|
|PLACES|16,17,52,72,102,103,251,286,334|
|ARTIFACTS|63,66,67,69,153,176|
|SPECIES|0,18,28,62,86,87|
|CULTURE|22,26,76,143,159|
|TITLES|21,34,55,62,176,220,221,225,226,227|
|0080|1,8,23,30,35,122,125,206,228|
|TECHNIQUES|23,55,65,226,257|
|OTHER|96|
|ABILITIES|17,22|

首次选条输出中被截的ORGANIZATIONS46匹配A、PERSONS35已另完整补读。上述阅读使用现有 `scripts/judgment_references.py:read_judgment_view`，按已锁reading view、original的path/bytes/SHA及source_git_commit读取并验证显式Git原件等价。原件Git版本为 `340d9c4e502b9ae3a60f0f9593f50b4d82941674`（准确各条仍以P input直接项及reading view元数据为准）。未恢复旧树、全局按hash寻址、复制大链或新建迁移表。辅助解析代码均内存只读，并以python -B运行。

必要旧原理按P input /files的准确scope逐一完整读取以下物理行选择器；所有路径、版本、bytes/SHA就在该锁定manifest的对应索引，未另复制完整表：

- /files/44—55：组织主P及use-review、文化BZ、地名W原P/use-review及最终use索引、人物及种族原P、AY/W器物、功法最终dispositions、炎灵火尸旧理；每个scope列出的整行已读。
- /files/58—61：称谓AH/AY原P、最终item-adjudication及能力原P；每个scope整行已读。
- /files/64：0080指定原件jsonl第35、118、121、202、224行完整记录。
- /files/65：称谓最终A的1—28、49—62、67—74、79—100、127至EOF；/files/66：地名最终A的1—77、129至EOF。原scope末行144/152分别是末尾LF分割后的空字符串；实际正文143/151行均读到结尾。第一次索引读取因此报越界，随后明确检查末尾LF及空行；不存在缺读的正文。
- /files/69—73：组织逐项C及共享组、文化CU项索引、BL星魂主P及完整使用段，所有指定整行已读。

所选条的未变有效判断、旧P/C/A身份、原声源／条件／披露及已裁局部的责任按原件继承；只对本次412段的实际使用新增独立C判断。不把以上历史原件所描述的全书读域冒成本C实读范围。未新增外部访问、文化源流结论或英语版本比较；来源URL、原访问日和证据限度沿原证据，不改成今日已访。

## 检查与交接边界

74个P直接输入按各自current-file或显式git-show reader核对bytes/SHA一致；必要reading-view原件身份另由现有reader验证。八个当前unit与同路径显式Git基底实际逐字节相同。窄检查验证412个顺序source/target ID、对应源段文本hash和unit源hash、一改before／after／指针及全部余字段／段界不变。仅内存构造候选，未写unit、改源、修改原注、分配正式ID或写收据；未执行全库QA/tests、源重建、安装或Git更动。技术事实不负责文学判断。

本C只在本job首次写counter-review.md、reading-scope.md、input-locks.json，亲自全文回读三件后才首次写output-locks.json锁其准确字节。manifest不锁自身、不锁宿主日志；实际身份取thread.started，配置只作所见启动证据。根另接不同真实A，主任务保唯一正式出口；任务止890，无自行接891、M7或远端行为。

