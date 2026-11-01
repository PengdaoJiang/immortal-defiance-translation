# SU-001717 P12「掌灭为果」后继：独立文学 A2

实际 A/A2：`/root/adjudicate_1717_palm_extinction`；2026-11-01 UTC。实际 P/P2：`/root/resume_1331_1338_drafts`；实际 C/C2：`/root/review_1717_palm_extinction`。仍由三个相异的真实任务承担 P/C/A。本次只裁 P2 提交的新完整 299 B 英文＋完整 183 B 必注，不复审全章，不重开既准 Cause-and-Effect 相关根，不把原 A 曾讨论的方向当成对新字节的预先批准。

本文件为候选；root 是唯一正式写入与 Git 出口，须 root 置正式域后由本人 cmp 确认冻结。

## 最终裁决：接受本次确切的有注完整联合

**接受新 299 B 英文与新 183 B 必注的原字节联合；不要求继续返修。** 我独立采纳 C2 的接受建议。当前公式 `The palm's opening is cause; its extinction is effect` 把明写的灭重新留在人物自己的话里；紧接的右手开而握拳、聚源入体叙述仍完整，未增加毁手、再生或形态转换机制。两层能一起成立，原拒绝点已实质修复，而非由注替正文补损。

这一选择不无代价：palm 与 extinction 的搭配抽象、严厉，读者可能先想到身体毁灭；新注也会引入编辑声音，且其否定式仍可能唤起毁手／再生画面。无注版确实更紧、更利于叙事连贯，我不把它说成不可理解。然而，本次短注只交代异常用字有源文根据并限制译文没有另添的事件，不规定灭唯一等于闭合或形态消失。它在这一特异公式上的透明性收益足以承担有限的阅读介入；当前完整有注对象是一项成立的文学选择。

本 A2 **只接受所列字段身份**。183 B 注是此次接受对象不可分割的部分，不得在安装时删掉、换回旧注或改写；若另选无注，那是未被本裁决批准的新注态。旧 293 B＋237 B 联合仍维持拒绝，不能由后继通过追认旧版。

## 新输入身份与实际核验

本人已完整阅读 P2、C2、新载体与 exact-joint，不只读取结论或公式片段，并实际重算：

- `data/editorial/m5/local-20261101/v11-1716-1723/local-issues/producer-successor/1717-palm-extinction-P2.md`：9135 B；SHA-256 `95366C228787130385C1F2E4D24BA4A82AD1B98C858B59548883E268C0248C29`。
- `data/editorial/m5/local-20261101/v11-1716-1723/local-issues/counter-review/1717-palm-extinction-C2.md`：12649 B；SHA-256 `0F4DC34D38882F1EBB3196EFD3D539920B01BFC199646DEA5C7DA4B041C15D25`。
- `data/editorial/m5/local-20261101/v11-1716-1723/technical/1717-palm-extinction-P2-carrier.json`：1197 B；SHA-256 `64F4A05F560F31F9D8E48C074D03C3FF764CF0920BEC3592DCCEF2575D72A00A`。
- `data/editorial/m5/local-20261101/v11-1716-1723/technical/1717-palm-extinction-P2-exact-joint.json`：1781 B；SHA-256 `DD9D2C6F7133D805E6D83C40335477A77986F39B8021A200913356788EAD7E9E`。
- 完整新 `en`：299 B；SHA-256 `E76FDC64CDD60D2E53DE77B90CEDA3110B4CAFBA64D2945F9CE219A0DC66A4F6`。
- 完整新 `notes`：183 B；SHA-256 `D71921173F4A45DAF0E62F5FBA078F0BB1EC064EC5247B04BF386D1AD118A16D`。

本人的既有正式 A 是 `data/editorial/m5/local-20261101/v11-1716-1723/local-issues/adjudication/1717-palm-extinction-A.md`，11721 B／`D8CBDC3792D1AEC8F1478BCC5ABDEE560A7CD58FEB04FAA985AE6EB3E5080193`。该 A 已完整消费旧 P11948／`FEDC054FF0DC8D13D0147565BDACDE6FFC84496174E53AAAE2187FCB946C171D`、旧 C10684／`414351828343BE9A84DFB86335F54E40FD540A7986AD1A85C11398DEEF3ACA23` 和旧源绑载体1245／`49DDB6C1DE0BDE88BEF5181170795EAD8DC1FCD63DAA2CCBB4140763C7C8B23B`；相应正式路径与完整旧处分保留在该 A，不复制整链。此次重算旧 P/C/A 均仍为原身份，且实际读取旧载体参与正逆校验；有效既有阅读继承，不伪称重做旧全链或全章。

实际正向／逆向比较证实：英文仅一次把 `Opening the palm is cause; closing it is effect` 换成 `The palm's opening is cause; its extinction is effect`；注整字段替换。按声明跨度还原可精确得到旧英文字节，两条注也可整字段互还。两载体的 source_unit_id、source_paragraph_id、source_line、source_critical_sha256、patch_ids、zh_critical 逐项相同。技术可逆性只界定改动范围，不是文学接受的替代依据；exact-joint 的 `whole_chapter_not_modified` 布尔值没有被我当作全 61 段核查结论。

本次再次使用 `scripts.novel_pipeline._current_corpus_for_assembly()`，从 native `Paragraph.paragraph_id`／`zh_critical` 实读 P11–P13。当前 totalcritical 仍为 `B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0`。P12 仍是 `SU-001717-P0012`，source_line 105239，critical `4806BBE5EFB361073F3B4EB1AFF31762E663E3673F6774D25060593D09CC464E`，该段 `patch_ids=[]`；新载体完整中文与 native 逐字相同。原 A 已实读 P9–P16 和不改写主源 `仙逆.txt` 105236–105243 行，此次继承其源证。没有新增中文补丁或失传异文假说。

## 新公式：不是因为出现 extinction 就自动通过

### 名词结构、回指与力度

`The palm's opening is cause` 与 `its extinction is effect` 的两半以名词事件相对，两个 is 保留「为因／为果」的断言关系。较旧动名词式略显格言化，但角色正在以简短公式召回本源，这种语气适合当前位置。它没有把「掌」本身误写成造成一切的实体原因，也没有倒置因果方向。

its 在该并列式中以同一 palm 为自然回指。英语的所属结构当然可能让个别读者短暂停在 opening 上，但整句对同一手掌的开与灭、紧接右手动作，已足够支撑主要指向。这里不需要为了消除一切瞬时可能而再重复 palm's 或加入 form；那会用额外说明替角色固定读法。C2 对这点的有限认可成立，而不是保证不存在任何阅读迟疑。

extinction 不是日常手势名称，确比 closing 生硬、强烈，也可唤起绝灭而不只是收拢。这个成本不能用「字面忠实」四字抹去。不过本处源文恰将灭与普通握拳分开写：保留这一不寻常的终灭语气，才使人物公式有超过动作说明的张力。后句随即呈现拳头与手心，能够限定实际叙述发生了什么，而不必宣布公式只有一个比喻解释。当前的可读性由正文自己建立，不靠注救回不通的叙事。

### 真实替代与本次取舍

支持 P2/C2 将 `Opening the palm is cause; its extinction is effect` 视为可用而非错误的混合结构。它和新句的文学差异较小：旧前半偏动作，新后半偏所属事件；当前两个名词端点使短公式更平衡。这是足够支持当前措辞的风格理由，不是说别的结构不合语法。

`The palm opens as cause; its extinction is effect` 也成立；但前半 as 和后半 is 的关系稍不整齐。当前两次 is 更直接承接源文两次为。两条比较路线没有被本 A2 一起批准，接受对象仍是载体的唯一完整句。

`extinguishing it` 更突显一个实施湮灭的动作，可能让施事机制比源文更明确；当前名词不另设执行者，但仍允许毁灭意象存在。closing／clenching 若再次单独取代灭，会回到原来的损失。双词插入自释会在角色话里新增等同关系。P2/C2 对这些风险的判断可采纳，但不扩大为所有文境下的词汇禁用表。

原 A 的原则保持：不是存在任何竞争读法就否决取舍，也不是把一个字直译回来就保证优秀。本次权衡的是实际公式的力度、两半节奏、代词可读性和紧邻动作能否承接；这些一起支持当前完整选择。

## 完整段落及其局部连续性

本次并未仅检新公式，其余英文在新联合中完整连读：

- `The third intangible Origin is cause and effect...` 保留第三道的序位、既准虚之本源类别和因果关系；没有变成全体仅有三道、Origin of Void 或道德报应。该用法继续成立，不重签其名称根。
- `As Wang Lin opened his right hand and clenched it into a fist` 与源文「右手伸开握拳的同时」相合，右手、开而握拳和本源出现的同时性都在。P11 已缓缓开掌、P12 又述开掌，是源文重复，不因当前名词式更整齐便删掉。
- `the Origin of Cause and Effect emerged unseen from the stars` 及其后 `It gathered within his closed hand and merged into his body` 连续保留本源无形而出、聚于握住手心、融入身体。from the stars 的星空环境文学用法仍沿原 A 有限判断接受，不把它升级为从某些恒星内部发源的新设定。
- closed hand 在叙述层恰对应握住，和引语的 extinction 同时存在正是修复后的层次；不因旧 closing 被拒而全局删除这一自然用词。It 指向本源，拆句未另造主体。

P12 以入体收束，P13 转到其他本源的凝聚；新公式没有迫使读者等待一个在下一段永远不来的毁手／再生节点。必要局部连读成立。P2 关于其他 60 段及先前全章核读进度的记录仍属于其已有工作，不成为我本次新增的阅读或全章认证。

## 183 B 必注与无注竞争的独立权衡

新注第一句把源文 palm's 'extinction' 与随后握拳的叙述并置。这里 then 指叙述顺序，未把 As 的同时关系改为「手毁完过了一段时间才握拳」。它既披露字面，也保留动作解释，没说 extinction 就是 closing。

第二句 `The image is retained here without adding a separate destruction or regeneration of the hand` 说的是本译文保留意象而未另叙事件。**separate** 使范围落在新增独立事件上，而不是宣称灭绝无毁灭性。没有作者唯一意图、宗教机制或「只能是展开形态消失」的断言。源文也未叙手的再生，英文没有添，所以这项说明有文本依据。

我不忽视它的反作用：读者本可自然顺着拳头理解，注却会主动提到 destruction／regeneration；即使是否定句，也会让那些原未想到肉掌毁灭的读者看见这个画面。注还把角色的短公式引向编辑讨论。不能因为注较短，或因为 P2称它必注，就自动认定这些成本可以忽略。

无注版的优势因此真实而显著：正文现已自足，话语与动作的并置足够完成基本理解，读者不必离开叙述。没有这条注不等于正文恢复错误，更不能把原 A 对旧 closing 注无法补损的批评反过来解释为「新版本必须靠注才能成立」。

但我最终仍接受当前有注联合。理由是 palm's extinction 在英语中特别醒目，可能被误认成译者额外创造的身体变故或不慎搭配。注把这份不寻常性归还实际源字，同时明确译文没有扩成一个另外的破坏／再生过程。它没有重复开／合的唯一解，也未用长篇理论覆盖原来的悬置，因此其额外收益在此处超过其有限打断。此为本处裁量，不是一切生硬字面都应注释的规则，不保证无注永远较差。

C2 既支持注又保留无注竞争，立场成立；我接受的是这一整项选择，而非把 C2 的「支持」当作许可来源。P2 没有提交另一个无注载体，当前也无需为一个已经成立的有注对象强制造出第三版。原 237 B closing-defense 注已经整体被替换，不应追加回来；它有关未保留力度的说明不再适用于当前恢复了灭的正文。

## P2/C2 主张、继承及安装边界

1. P2 接受旧实质拒绝，但不把旧动作正证也推翻：支持。旧 closing 有依据而取舍不足，与新版本通过并不矛盾。
2. P2 把灭放回人物公式，不把形态消失确定为唯一机制：支持；实际新句没有 form、shape、metaphor 等追加解释。
3. P2 仅改一个公式跨度及完整注，源字段与其余叙述继承：已实际核验，支持；技术声明不代替文学判断，不扩大为全章检查。
4. P2/C2 对新名词式、代词及其陌生力度的正反分析：支持上述有限结论；不把 extinction 当作无代价或唯一英译。
5. P2/C2 对新注的接受与无注竞争的保留：支持，代价和限定保留；本 A2 明确裁有注当前联合原样接受，不另派无必要返修。
6. 既准 Origin of Cause and Effect、intangible Origin 和 Cause-and-Effect Seal 的适用界限：原样继承。本段不改成施放另一个明名 Seal，不重开旧根，不新增宗教因果、报应或外部来源结论。
7. 旧 P/C/A 与旧载体：全部保留原字节、原责任和原拒绝；本 A2 不是旧字节的补签，也不批准未来别的表述。
8. 正式域 cmp 后，root 可依既有安装流程使用上述 exact 299 B＋183 B 字段解除本处「掌灭」局部依赖。若任一字段改变、注被省略或源锚改变，本 A2 不覆盖。其他 hold 与全章状态仍由其已有证据和授权流程办理，不由本 A2概括释放。

没有待返修项，也没有权限或技术阻塞。本次只写交付候选，未写正式域、未操作 Git、未派助手、未唤醒本机、未改变共享权限；未查现成英译，未启动 M6/M7。
