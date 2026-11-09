# SU43—50 counter-review 实际读域

实际 C：`/root/integrate_optimized_mainline/review_v01_043_050`。固定Git为668d0ccf2660741c69670b9ba58b1f467dbd445e；P为另一身份 /root/integrate_optimized_mainline/produce_v01_043_050，P文学基底5c2ce6a692762d9532bbc56718d93596e4151d0d。此为本人独立阅读记录，不是A、安装或QA报告。

## 全文读取

先完整读AGENTS，不读全continuation。P output-locks.json、producer-reading.md、changes.json、input-locks.json四件全文均实读，核实准确大小和SHA。初次大输出截断时，对input-locks漏显的中段按精确行补读，并读末尾全部reader原件／历史载体／reading-account／limitations；未把截断当成全读。

八单元全部current critical、当前英语、唯一三改候选都逐段双语读到结尾；源标题与完整源unit元数据、当前target非segments字段同时读。分章实数与标题：
- SU43，39段：故友 / An Old Friend。
- SU44，14段：李山 / Li Shan。
- SU45，19段：下贱 / Low-Down。
- SU46，35段：老怪 / An Old Monster。
- SU47，36段：交流（1） / The Exchange (1)。
- SU48，32段：交流（2） / The Exchange (2)。
- SU49，41段：交流（3） / The Exchange (3)。
- SU50，39段：交流（4） / The Exchange (4)。

合计255对。另轮候选英文按43/44、45/46、47/48、49/50连续完整阅读，使用固定八基底加P全部三条after，未用片段替代。三提修分别46P2、50P24、50P27，其余252段推荐原样。

八个unit notes均为实际非空字符串，已全文读取；原值逐项保在input-locks的reading_and_checks/titles_and_complete_notes_read中。43/44/46/50为原M5作者长说明，45/47/48为有效后继production-notes路径，49为历史SU049说明路径。它们的draft/not approved及旧build文字保留历史原值，不假装本轮批准，也不倒退现在的M5接受事实。全部255个segment的notes均**缺键**，不是null、空串或被本轮删除；逐段显示并另技术核了255个缺键，候选不改。

## 接口与源读取

42P33—36完整双语读：两兽被毒化血、回吸、王林退后、幼时读书“大则毒强”，与43巨蜈蚣取毒／父病推想相接。51P1—4完整双语读：中年男子上台、自报名周鹏、群情与欧阳定十息条件，核50末匿名插话不会提前姓名。两邻接单元标题、完整unit元数据与unit notes也已读；不称读完42／51正文或给它们新接受。

源接口实际是scripts/optimized_translation/scoped_source.read(Snapshot(repo,668d,admission_path,admission_sha),index,index_sha,unit_ids)。已读Snapshot和reader真实实现，参数从准入索引取；索引539241B／9F66429F65707362A264A8958255D9AB15A64EE0939BA8EFC5A4701690B2A0CA。首次取42—51范围的units/paragraphs共232264B，实际文学范围为255+8段。source_line是源元数据，不拿它当JSONL物理行。全源文件身份由准入index与Git blob继承核合，逐范围bytes/SHA再验证，未重读82MB或重建全源。

## 必要原件的实际选区

input-locks逐件记完整path、bytes、SHA、明确Git身份及实际读选区；它不是把P全部历史依赖复制成新的必读树。

- 全读当前style guide、taste、gate、M5 approval、M3 snapshot、manifest、style-freeze；TR-V01 package定点读；M3/M4实际责任和M5 **20261104** 真实receipt完整行定点读。没有重审其全书或全包文学。
- 读原M5本片生产说明与45/47/48、49真实后继，旧hold只作历史。v01-eight首次合并输出的71—86行曾截断，另把65—90完整补读。29—42安装说明、最终A输出锁完整读，A正文77—89明确排除段读。
- 完整读本片patches/205、206、434、435，核四个现行修补，不复活旧敝派、捡起或不渝。
- 命名按明确现行A的item_adjudications选区读，承接原责任和用途限度，不以搜索命中、空数组或词头表当准件。ARTIFACTS/TECHNIQUES/0079现行P的三个必要完整record通过准确judgment-view／原path和SHA读取；0080六人只读锁中明确字段，非六个全记录或所有历史源用法。
- 原W／AY器物、MATERIALS、BL／BZ文化、BA境阶的相关完整行实读，具体行范围逐件记；其中原BL的purgatory一概排除理由按当前CULTURE A119限定，不复活旧禁止文化转用。BZ旧cause and consequence为工作稿，最终producer的cause and effect／049反讽分流优先。
- ALLUSIONS原item／usage／group A的身份及本片U081/U084/U085/U086/U128、G21/G22准确选区读；U128明确50P24和1048P10。读U128两用法的决定不等于重审1048正文。
- Situ Nan现行P姓名／选择字段与实际A0；Zhangkuang NEW16的完整P13、C13、A13及49P38准确载体读。其它六名的N2源资格、N3/N4、NAME与实际选择字段读，不把规范拼音来源说成虚构人物全名的外部实证。
- PLACES准确Git242df26b1efe6139c420bf3d34b7f1e602ccaccb的同址exact-P-scope-handoffs.jsonl，物理行4/5/6/7/8/15/229/254/255中/full_inherited_P_line完整读；只取九条必要W原行，不复活旧树。四个使用的reading view对应原Git340d9c4e502b9ae3a60f0f9593f50b4d82941674的原path/bytes/SHA另核一致。本轮这些指定历史原件可得，未使用不可达fallback、全局hash搜寻、alias表或整包镜像。

## 检查与限制

技术核八target和两邻接target等于P基底、三条pointer／target ID／source IDs／before／base bytes和SHA、源critical全文／锚／行号及before-after UTF8 SHA；全部一致。实际导入的三个reader脚本与固定668d一致。未跑全库QA、重建、阶段接受或正式安装；这些技术检查不产生文学接受。

本C纠正P的M5 receipt日期误记，不改P冻结原件。完整论证与逐章保留理由在counter-review.md；3条after均支持、0新增正文必修、0新增事实hold。全部旧有效结论、原责任、三源疑和强制notes照原有限范围继承。未查既有英文版／平台目录，未写正式正文或治理文件，交父后止。
