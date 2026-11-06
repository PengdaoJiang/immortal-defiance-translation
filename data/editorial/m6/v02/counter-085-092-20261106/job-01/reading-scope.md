# SU85—92 独立C：实际阅读域与边界

本件作者及C task_id为 `01a1af76-24cd-7401-a40a-b26b2cd05289`；宿主首条thread.started为身份依据。P task_id为 `01a1af58-c01f-7991-960f-f2e20247dc6e`。宿主request请求gpt-6-astra／xhigh／default，本任务没有改派或降级。本件不填未来A身份，也不代他人署名。

以下是本C已完成的实际阅读，不是从P的自报自动继承。P域四件（producer-reading.md、changes.json、input-locks.json、output-locks.json）均全文读，派工给定bytes／SHA256全部匹配。准确78项身份表仅引用 `data/editorial/m6/v02/read-085-092-20261106/job-01/input-locks.json`，38033B／C74FF8170F52B1EF875DB326F672C3BAD5BB98C487937E5B24B06DB43CDCD618。下表的短ID均是该表的inputs.id，不另造地址或迁移表。所列明确Git对象由git show直接读单件，没有检出旧树或恢复旧地址。

**两轮完整正文阅读。** 第一轮逐段把源ID记录的完整zh_critical、patch_ids和候选完整en相对照，并读全部标题、unit.notes、现有segment.notes。第二轮在第一轮完成之后，按85→86→87→88→89→90→91→92顺序只读完整候选英语及其题注，另查语流、悬垂、近距回指与跨章连接。第二轮输出分85—86、87—88、89—90、91—92四段连续阅读，没有抽样。所有31项before／after还在changes原件中完整读过；第二轮读的是after，不把before当候选。

| 单元 | 全读段数 | changes段（P序数） | 保留正文完整补集 | C处置 |
|---|---:|---|---|---|
| SU85 | 40 | 6、9、31 | 1—5、7—8、10—30、32—40（37） | 3改支持；37保留支持 |
| SU86 | 52 | 15 | 1—14、16—52（51） | 1改支持；51保留支持 |
| SU87 | 57 | 2 | 1、3—57（56） | 1改支持；保留中55支持，P27第三句返修 |
| SU88 | 54 | 2、15 | 1、3—14、16—54（52） | 2改支持；52保留支持 |
| SU89 | 60 | 2、59、60 | 1、3—58（57） | 3改支持；57保留支持 |
| SU90 | 64 | 1、2、5、9、12、38 | 3—4、6—8、10—11、13—37、39—64（58） | 6改支持；58保留支持 |
| SU91 | 44 | 无 | 1—44（44） | 零改也全读；44保留支持 |
| SU92 | 46 | 3、5、8、9、10、13、14、20、22、24、25、26、27、44、45 | 1—2、4、6—7、11—12、15—19、21、23、28—43、46（31） | 15改支持；31保留支持 |
| 合计 | 417 | 31 | 386 | 31改＋385保留支持；1保留段局部返修 |

题注实际域是八个chapter_title_en、八个unit.notes，以及87P25、87P39、89P11、89P31四条完整segment.notes。89P31注内跨章四处的代际信息全部读取，未截取部分。有notes的段没有只读正文；没notes的段不新增键。反审对八题和四条完整注的理由见counter-review。

**源与基底读取。**

- baseline-85至baseline-92：Git `edb8cca217b424e02b647f79716cbddfaba9e7fc` 下八件同路径unit完整记录；各字节身份核原manifest。候选仅在内存按31项完整after组合并核before，不落地整章镜像。
- source-paragraphs：仅 `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl` 中上述417个ID，加84P40—44、93P1—3的8个ID，共425个记录的完整关键文本和patch／身份字段。扫描找到记录不等于阅读整库；source_line始终只是元数据。
- source-units：仅 `data/source/history/source-units-8E0A7047DCB2.jsonl` 中SU84至SU93的10条完整题名／元数据记录。实际授审范围仍是85至92。
- interface-84：当前unit的P40—44与题／unit.notes，完整中英接口5段。整体身份16332B／5033014B8299B61C8B71B8FE8EC5C0AD5A7D7A1BACCEA28DE4EDB5672ADB83D0。
- interface-93：当前unit的P1—3与题／unit.notes，完整中英接口3段。整体身份10418B／06DDEB8D0A54B1B7D5F2F9EE4F8C378F8A8B57C8C381DBA0C48221D4AE9E776D。
- 没有读完整84或93，没有把额外8段算进417。84的既有神识探入和93的Li Shan披露只用作接口判断。
- M5接受基线676cd0d2361d45efea7d6967ba5e46fd247fc569与上述候选base作用不同。继承其有效接受，不把它换成候选base，也不据此声称本次不用读386个保留段。

**责任与生产原件。** rules、production-contract、style、taste均全文读。AGENTS同版不重复全文，交稿前核字节未变。prior-production-85（v02d）全文；prior-production-86-92累计v1—v6全文；prior-production-91（v02f）全文。86—92 production作者实际覆盖86／87／88／89／90／92，不包括91。91稿中旧92丹田hold只按有效后继已闭理解。volume-responsibility仅L1—60：实际生产责任与本地连续性；其中提要没有替代正文或扩大为整卷阅读。

**必要局部P/C/A。**

| manifest ID | 实际完整读取的选定范围 |
|---|---|
| local-PC-A-P、local-PC-A-C、local-PC-A-A | 三件全文；87P25反事实源损、89P11城隍源损及其联合正文／注释处分。 |
| kumang-P | L2完整proposal，含三个载体及源窗。 |
| kumang-C | 本C实际读了完整报告，范围比P manifest所列Kumang B节略广；非Kumang条款只是读到的限定，不作本片新接受。 |
| kumang-A | 完整报告，包括v2载体处分及保留责任。 |
| kumang-name-supplement、kumang-v2 | 两件全文；补充稿实际是Lin Yi/Lu，v2含尸傀主体澄清，不虚构新Kumang审裁。 |
| apertures-P-reason | 全文。 |
| apertures-P | 三条英文proposal全部完整读，不把AP-01单一结论代三条。 |
| apertures-prior-uses | 完整L2（74P41）、L18（75P29）、L34（76P70），不是全部36用途。 |
| apertures-C、apertures-A | 两件全文；旧用途接受的范围及条件不自动延至92P8。 |

**命名有效reader及原判断。** P-view由现有 `scripts.judgment_references.read_judgment_view` 按manifest的original_binding解读，不直接误把紧凑视图当全旧稿。以下P-view所列item_records均完成阅读，含exact_current_projection的有效理由、继承链及候选／前例／promotion等其余字段；初次分块中过长输出被截断的部分已另读补足。下表C/A选择器皆为零起算完整条目，不能误作JSONL行号。旧状态、旧拒绝项及旧build路径保其历史用途，不要求其旧路径现在存在。

| manifest ID或组 | 已读选择器 |
|---|---|
| ABILITIES-P-view；ABILITIES-C／A | item_records、item_reviews、item_adjudications各index 5、7、129、130。 |
| MATERIALS-P-view；MATERIALS-C／A | 各index 83。 |
| ARTIFACTS-P-view；ARTIFACTS-C／A | 各index 10、17、153、155、245、246。 |
| TECHNIQUES-P-view；TECHNIQUES-C／A | 各index 13、369。 |
| OTHER-P-view；OTHER-C／A | 各index 1、2。 |
| 0079-C／A | 完整index 18、19、20、23、81。 |
| PLACES-C／A | 完整index 10、11、232、322。 |
| ORGANIZATIONS-C／A | 完整index 9、189。 |
| SPECIES-C／A | 完整index 6。 |
| ALLUSIONS-C／A | 完整index 9、10、11。 |
| 0080-C／A | 完整index 234、235、236、237。 |
| abilities-original-P | 完整L179—200、398、400、527、528。 |
| abilities-original-C | 完整L7—12、14、136、137。 |
| abilities-original-A | 全文。 |
| materials-original-P | 完整L92、168。 |
| materials-original-uses | 完整L21、32、43；L21旧排除连同有效R2处分读。 |
| materials-original-C | 完整L26的R2。 |
| materials-original-C-item | 完整L85。 |
| materials-original-A | 全文。 |
| artifacts-original-P1 | 完整L130、187、351。 |
| artifacts-original-P2 | 完整L64、378、380、405。 |
| 0079-original-P | 完整L19、20、21、24、82。 |
| organizations-original-P | 完整L163、181。 |
| species-original-decisions；species-original-P | 分别完整L17、L57。 |
| TECHNIQUES-original-use | 显式Git reader；L370、829的current_projection完整。 |
| 0080-original-P | 显式Git reader；L235—238的effective_sources.complete_selection_source_record完整，并完整读current_NAME_English_carriers、conditions、current_original_P_operations；Qiming旧完整姓名与本地短称限制同时保。 |
| PLACES-original-P | 显式Git reader；L11、12、233、323的proposed_main、full_inherited_P_line、condition_successors完整；L323的current_cultural_transfer_successor亦完整读。 |
| ALLUSIONS-original-use | 显式Git reader；L10、12、184、185、186的current_projection完整；旧Ji构件与有效Extreme根联合判断。 |

这里“完整”指所列整条选定记录／完整字段／全文，而非整命名包或所有全书actual uses。上游完整表只按本片必要选项读取；没有将item_reviews中的“inherited”标签当新全文证据。有效原判断、C意见、A处分及本次实际正文相互对照后的新增理由已经写在counter-review中，不要求下游再把这些旧稿复制进每一角色产物。

**窄技术核验与未读域。** 全78项原manifest输入按各自current-domain-original或显式Git地址核bytes／SHA256，全部相符；整源文件散列用于身份核验，不主张文学读遍全书。八基底共417段，31个pointer在各单元内唯一且before准确；组合后每个非en字段、题注及不存在的键与原基底相同。四条segment.notes的位置和段数实际计数已核。仅这些对象的检查，没有全库QA、tests、源重建或正式安装检查。

控制性阅读限于宿主首条thread.started、request的本任务／模型参数，以及现有reader接口所需实现；这些不是新增文学源，也不锁宿主。没有读取整continuation、别役待办或无具体依赖的历史。没有网络研究或现有英文版／平台目录。没有助手派生、互投、后台服务、收据写入或Git写入／提交／检出。

本C新增一项87P27英语句法返修，未决源疑仍在既准范围，未制造新hold等待用户劳动。最终三件C内容须先全文回读再首次冻结；后继A仍须完整读有效锁定P/C链并显式处置31项新改、386段保留及本项新增意见。C任务到92即止。

