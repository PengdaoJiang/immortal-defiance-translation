# M5｜SU1318P45 钟／种讥名：真实独立 C

## 结论先行

**完整 P45 carrier＋完整 required_source_note 建议可接，无必改。**

`have guts → Guts Dahong` 在英语正文中实际完成“抓住刚说过的勇气词、拿它改造对方名字”的恶意讥称动作，而不是让两次无调 Zhong 看起来完全一样。代价也真实：钟／种的近音异字机制变成英语词义复现，读者得到一个新增英语形容性讥名，不能称为原姓的字面英译。完整整注必须留在实际 P45 `segment.notes`。

Zhong Dahong 仍是现准人名；Guts Dahong 只是许立国内心提出的讥称，不是已实施改名、另一人物或可全局使用的别名。Liu Jinbiao 的处置比照不认证刘已死。上述为 C 建议，非 A 接受，也不批准 1317／1318 全章。

## 真实责任、锁定 P 与实际阅读

- task_id: `/root/review_ready_local_carriers`
- role: `counter-reviewer`
- stage: `M5`
- scope_id: `SU-001318-P0045`
- producer_task_id: `/root/complete_su219_221_drafts`
- context_policy: `isolated-context`。只获限定分件、锁 P、必要源与准边；不继承 P 会话推理，不借旧 C 身份，非盲审。

完整实际读过以下两原件，未只看 Guts 一词：

| 领域原件 | 字节／SHA-256 |
|---|---|
| `data/editorial/m5/local-20261030/v09-1315-1322/local-issues-02/producer/producer.md` | 2648 B；`839196B4114571A538C4661ACB4CC5F03D8307C4491AF4655F4F53DF2F3FFD1C` |
| `data/editorial/m5/local-20261030/v09-1315-1322/local-issues-02/producer/proposals.jsonl` | 2170 B；`23F837DD3970803EF5C6776FC7C085B9AE33E99305591C078D38AE8C5EC047E2` |

源原件：`data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`，整体锁 `BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD`（本人此前已实核整体字节）。本轮直接实际阅读 **SU1317P51–P55、SU1318P1–P7、P20–P46，共 39 整段**，覆盖 P 所列必要情景，但不全章／全史重读。

当前 P45 源 SHA-256：`C8497FB4376B0280E7E33E3699F99B5D6F69583819D000F6152EDF475864C76E`；原句与 P 中 source_zh 一致。另实际核过 P6 `D18E0EFCEB4B5E59372CABD391F2CB9A2A5921164347436524A64462D7AE0D3F`、P36 `A8BFE186042FC65B8D969F28B723101EB7EBBB5BE96331E693F16AC281297F40`、P44 `3F8C900156E279C6FE46C9F1F4DEA6A6C8270C8688915C1C79568FCD1E45A973` 与 P46 `99BEECAA03D3F2CBCEC8B48B66E69D3078C428F6EFD91073B51B3824A9C54F12`。未用 P 的引用代替原文读核。

## 准根及 D0229：承接有效肯定，不重裁未变选择

本轮只核本职接口：

1. 经 `read_judgment_view` 的完整对象等价校验读取 `data/nomenclature/batches/attempts/M3-N2N4-20261011-0080.next-locals-20261025.producer.reading.json` 所指原件 `…/M3-N2N4-20261011-0080.next-locals-20261025.producer.json`。原件 **9160934 B**、SHA-256 `D72F27F656EFB435A9371730016CECBD140B9347A391718214B20D3D5803F692`，该读取头明确指定 Git `340d9c4e502b9ae3a60f0f9593f50b4d82941674`，未改用别的 pin。实际本职读取 `/item_records/96` 的当前 item／selection、词形与使用边界：NOM-001098／ENT-0508／REND-002484，Zhong Dahong，姓钟＋名大洪；不将字义译成 bell／flood，不从名字断言亲缘或已发生功绩。
2. root 给定的准确 dot A：`data/nomenclature/batches/attempts/M3-N2N4-20261011-0080.next-locals-20261025/adjudication/dot-20261028/adjudication.json`，**365226 B**，SHA-256 `90C8F9E90978252ADD0820036D604B6EBCD63CC2308379A46CEB9D7F991BBEA4`，实际读 `/item_adjudications/96`。accepted 且明确完整继承未变有效文学判断及实际用法，不把旧阅读变成本轮新审。
3. 经 `read_evidence_selection` 实际读 Git `242df26b1efe6139c420bf3d34b7f1e602ccaccb` 中 `data/nomenclature/batches/attempts/M3-N2N4-20261011-0080.final-20261013/actual-use-current.jsonl` **第 368 行**；完整文件 SHA-256 `DA2E4D3D035B232EBCD906DA0D3374B0FBD05DB28902F70D6240ED57C2FD3E61`。该行确载 D0229、P6 锚、准确句面与 `Zhong as in Little Zhong, Hong as in Little Hong`，其角色是 comic tautological name explanation, not lexical etymology，且保留了既有 C 与 A 的实际处分边界。

故 P6 不是等待本 C 再批准的空缺。P36 将小换大并面对许立国，是同构的本职句内运用：可保 Big Zhong／Big Hong 的抬高姿态，对照在王林面前的小称；不能说旧 D0229 已经审过 P36 整段英文。当前提交也没有那整段的完整 English，故本件不签它的全句／全章质量。

本次新责任是 P45 的有种→种讥名移写。姓名既准不意味着任何新笑料都自动准；反之，审这个新笑料也不需要重开整个姓名包或恢复退役实体。未新建兼容表、未全史查无。

## 幽默动作为什么在英语中成立

### 不是单单称赞“勇敢”

P20–P33 是两名奉承者竞争王林注意与收益，P34–P37 互相观察、客套、抢先表现，P44 明说许立国因这新对手而内心恶毒。因而“小子有种”不是叙述者赞美钟大洪勇敢，而是“居然敢和我争”的威胁性反话。target 的 Damn you、You dare compete、boy 与后续杀人威胁围住 have guts，使英语也能听成嫉妒而凶狠的挖苦，不会自然滑成真诚授勋。

接着 `Not Zhong Dahong—Guts Dahong, more like!` 把刚说的 guts 直接塞到 canonical 名的首部，英语读者在同一句里听见“先挑出一个词、再拿它叫你”的动作。Not／more like 保住“你不应该叫……该叫……”的改称提议，而非作者在叙述中新报了正式名；Dahong 不动，又使被嘲者仍可连续识别。

### 得到的是功能，失去的是原机制

中文靠钟与种的近音及可见换字，同时接住有种的挑战语用；英语的 Guts 不与 Zhong 近音，新增了一个可直接理解为大胆／有胆的英语讥名。这不是无损复现。该变化让即时嘲讽在主文里有效，却牺牲读者直接欣赏原中文字形／声音小幅扭动的精巧。

完整 note 准确指出 Zhong 是钟大洪的姓、另一 zhong 是有种中的种，说明 Guts Dahong 所作搬移以及声字游戏丢失，再明确 mocking suggestion、not actual change。它没有谎称 Guts 是钟的字义或真实姓氏，也不把有种中的种释成一个新人物或术法。这个说明足以约束替换的身份风险，但不让本 C 把代价抹成零。

### 对替代路线的实际比较

- **两处都写 Zhong Dahong，依注呈现汉字差异：** 可最大限度保姓名声音连续，也保原中文对照；但无调拼写在主文完全相同，英语读者会先遇到“不是 X，而是 X”的假矛盾，许立国即兴恶讥的动作只能等注解释。它是一条合法偏注释路线，不是错译；本段急促怒骂的节奏下，我不优先选它。
- **Seed Dahong：** 保住种的一个可见字义，可以制造古怪侮称；但它与有种的英语勇气语用接不上，需再造种子联想，可能把本来显而易见的勇气挑衅变成另一种笑点。不是因为种绝不能译 seed，而是本句回接机制会发生更大的偏移。
- **另造更接近英语声音的笑料或只说一个普通侮称：** 可能更响亮，但若脱离 Zhong／Dahong 或不复用上一句，就更容易丢掉改称动作或增加原文没有的人格标签。当前 have guts／Guts 的复现虽不复制汉语音近，却最直接保存了“拿你刚表现出的胆量来改名”的局部连锁。

因此我赞成本 P 的平衡，不是只因它“好懂”，也不是把拼音或语义路线一概排除。该局部笑料不能变成后续任意改名许可。

## 完整 carrier 的真实声音、数量、威胁和刘金彪

P44 将恶意明确放入内心，P46 是外在阴笑；P45 的引号是许立国的内心怒骂，不是他当众说出来的对白。目标仍有引号，但未增加 said、shouted 或“所有人听见”等外放动作，整段按邻接继承 internal speech。接收完整章时必须保这层衔接，不能只截出引号另当场景对话。

Damn you 承担奶奶的的咒骂，而非确认祖母；your Grandpa Xu 是许的狂妄自称，维持第三人称自我抬高，不认证血缘或客观辈分。煞星是他对王林的怕恨称呼，fiend 留在他的口吻，不把王林认作一种新的物种或星名。

争宠对象与竞争关系明确；Just you wait 和 will remember you 组成英语威胁性的记仇承诺，不改成他尚不知道对方是谁。快两千年保持 nearly two thousand years，不变成精确两千年或旁白核实的年表。反问 rivals ever come to a good end 是他夸示老资格与狠手段的恫吓，完整 note 还明确称为他的 boast，不能登记成所有过去对手实际结局的全史事实。

has all the time in the world 保有的是时间的夸张；do you in 是带口语恶意的杀人威胁，未弱化成只捉弄或教育，也未增加具体酷刑。源中“记住”“弄死”的递进仍在，不只是保住笑话而丢掉威胁。

尤其末句，P20 说许一直替王林教训刘，P23 又说持续折磨；这些是本场景直接支持的处置语境。`I’ll do you in the same way I deal with that Liu Jinbiao` 把杀死钟的企图留为未来威胁，把刘一端留为 deal with，不写“I killed Liu”或“as I killed Liu”。它因此不把比较的一端偷补成已死亡事实。note 明言不是确认刘已被杀，正与这条本地证据一致；但也不额外替许保证自己只是无害玩笑。

完整 carrier 的上述内容无必改；其可接不只依赖 Guts 的巧妙或注释在场，而取决于这些完整情境、语气与动作界线同时成立。

## 联合消费与责任边界

1. 完整 target_en 与完整 required_source_note 精确取 `proposals.jsonl` 中唯一 proposal `V09-1318-ZHONG-GUTS-PUN`，不另改词；完整注进入实际 P45 `segment.notes`，不可只留本评审或缩成“姓名双关”。
2. canonical 保持 Zhong Dahong；Guts Dahong 只在本内心讥名用法存在，不建独立人、正式改名或全局 alias。
3. 爷爷保狂妄自称，奶奶的保骂语，煞星保人物称呼；不认证亲属、年龄、种族或作者评价。
4. 旧 D0229 的 Little 正面完整继承；Big 的同构本职使用不得伪称旧 A 已审其整句，亦不得把钟／洪改成 bell／flood 的词源解释。
5. 保 nearly two thousand、持续记仇与未来弄死的语气；刘金彪一端不被补成已死。这些都属于许的内心话／夸言，不升为旁白事实。
6. A 须读两份准确 P、适用准边及本 C，对这个真正新增的双关移写和完整 carrier 独立处分。本 C 无必改不等于 A 可跳过文学判断。
7. root 唯一正式入域、写账与提交。本交付为完成独立 C 的候选，准确领域原件放置后由本人确认冻结。不改中文、不正式写、不批准整章、不发子任务。
