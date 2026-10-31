# SU-001587 P55 坐化死亡：完整预言及原空注独立 C

- counter_reviewer_task_id: `/root/review_1470_1475_surfaces`
- producer_task_id: `/root/resume_1315_1322_drafts`
- formal_target: `data/editorial/m5/local-20261031/v10-1580-1587/local-culture-04/counter-review/1587-P55-seated-death-C.md`
- 实际阅读／成稿：2026-10-31 UTC。
- 窄 C 候选，根原字节放域后本人 cmp 冻结；不是 A，不签57段全章。

## 1. 独立处分

**支持原174 B完整英文＋原准确空串notes的联合对象。** pass away in seated meditation可在当前修士寿终的预言语境承担坐化死亡的文化姿态和死亡语义；它不是纯写“坐着死”的零增量译法。meditation将静坐修持关系写得比裸坐姿明确，pass away又把死亡的直白语气柔化；两项都须由实际词义、邻词专业英语和本地语境共同承担，而不能只因优美或词典有近似句就通过。

**die seated／die in a seated posture是强且可行的竞争，未被排除为不专业。** 它们少作修持状态的明确判断，却较弱地传递坐化区别于普通坐椅上去世的传统修行语感。本 C选择支持P案，保这个真实取舍；不认证人物是佛教徒、正在某一特定禅定、死亡必无痛或已经解脱。

整句的you仍保持you。王林看遁天背影、念天在场且日后临终记此言，是两个同时存在的源事实；任何一项都不使本 C有权把代词替成一个姓名。P41替起案另判，受益者结论不向这里的受话人迁移。

## 2. 有效锁与完整联合对象

本次完整实读并核同：

- `data/editorial/m5/local-20261031/v10-1580-1587/local-culture-04/producer/1587-P55-seated-death-P.md`，7292 B / `B2F55C6E42C8F92891CB5402D078B1451B075C9446F52F7792FD153475E4A0BE`。
- 同目录 `carriers.jsonl`，355 B / `E79A2D4E0895D4853A5B6A67FD24B76A739EAD272A49493E9F6893ADF479747F`。
- `data/research/m5/local-20261031/1587-seated-death-P-sources.md`，2177 B / `93AD206BDA0DC75BECA2C66ABA5D1711595B840E53AC9C07A76F610F5335CE1E`。

P本人正式域冻结由根确认，当前文件锁核同；内部候选／待放域写作状态原样保留，不倒称有效P尚未冻。研究原件实读之外，C亦实际打开下列两个来源页，不以P的访问声明代新实读。

### C01／SU-001587-P0055

source_line 97645；critical SHA256 `E7FA26B4DF1A897A4E27CC79E5BB99836459C4AEA4B4927F157C2F7D283F3380`；patch_ids=[]。

完整当前生成中文：

　　“炼魂宗，数百年后，在你坐化死亡的同一天，会有一个人来到这里，他，就是你炼魂宗的通天之路！”

完整英文，174 B / `D1F81742646E84AC45C12E8498BFF39880941A318BBF49DC52EB2F46B7B12CB4`：

“Soul-Refining School... Hundreds of years from now, on the very day you pass away in seated meditation, someone will come here. He will be your school's road to heaven!”

**原notes准确为JSON空字符串 `""`，0 B / `E3B0C44298FC1C149AFBF4C8996FB92427AE41E4649B934CA495991B7852B855`。不是JSON null，不填一条本文未交的文化注。**

字节按UTF-8字段内容计，不含JSON外围。C对空注的支持见第7节，不把“没有注”误记为“没有审注”。

## 3. 当前必要源和话语位置

只读通过 `scripts/novel_pipeline.py::_current_corpus_for_assembly()` 取得当前critical。SU-001587“第1597章 数百年前的一句话”，57段，unit critical SHA256 `9B86561C00B6460EF3C1424F2176BFC8AA3858A0B248B746449D5C9A79129689`。P55字面／hash及空patch均同P；不把坐化改成坐下、坐亡或单独死亡后再称源。

本案实际新读P49–P57连续九段，以及通天之路的明确近章接口P2、P26，共11段。与P41案合取时总共22个不同段落，不将这次机器生成全corpus或P的57段自核冒本C全章阅读。

- P2：为宗门寻找未来与通天之路直接并列。P26：问宗门可有通天之路，是持续百年之惑。这给P55的人即道路提供门派未来问题的本地语用背景；不只靠英语heaven猜宗教目的。
- P49–P51：新来中年男子问师兄王林是谁；念天叫他遁天，指当前与幡灵融合，应专心闭关。此处修行身份有正证，但修士并不自动等于佛教徒或临终已证道。
- P52–P53：遁天把王林当凡人、离去；王林似想起什么，望其背影而泪下。不是C凭后卷知识补旧事，也不能从泪推已清楚想起全部历史。
- P54白鸟鸣飞；P55这句未来预言；P56直接接“王林喃喃”，仍看遁天背影、更多泪。王林是发话者的近文说明明确，不把句子转给念天或白鸟。
- P57念天震动、拜谢而未全信，终身未向遁天提此事，数百年后大限将至、弥留时想起此言。它证明叙事确把话与临终联结，同时保听者认知不是立即全信；并没有在此给出整个预言如何应验的逐项场景。

持久源沿 `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`，80836528 B / `BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD`。该全书锁继承当前源绑定，此次实际读量和结论均限上述窗口。

## 4. P研究及实际来源的独立核对

### 4.1 教育部坐化：精确字头，证姿态／死亡及文化语域

C于2026-10-31约19:15 UTC实际打开[教育部《重編國語辭典修訂本》坐化](https://dict.revised.moe.edu.tw/dictView.jsp?ID=139642&q=1&word=44)，读标题、读音、L32完整释义及所附两段例句。不是只读搜索结果，也未声称读过所引两部旧小说全文。

词条标佛教用语，解释包括盘腿端坐的姿态与安然亡逝；这比仅“坐在任何椅子上死去”的无标记身体位置更具体。P研究用端坐概括了其中的跏趺因素，方向不反，但不能把简述当完整姿势细节。C不据此向小说添双腿如何交叠：正文seated保较宽坐姿，未写lotus posture。

这个来源支持把坐化作为一种有宗教修行语域的死亡称法，不证明小说人物的真实宗教归属、作者直接借了哪个故事、或此预言所说之人已经成佛。例句中的成佛措辞也不能反向升格小说的坐化为证果保证。

### 4.2 DILA邻词：专业英语可借，不能冒精确坐化等值

同次实际打开[DILA Glossaries亡字检索页](https://glossaries.dila.edu.tw/search?commit=Search&locale=en&term=%E4%BA%A1&utf8=%E2%9C%93)，完整核读L416–488四个相关条块：坐亡、坐亡入脫、坐脫立亡、坐脫入亡。网页对这四块标明Digital Dictionary of Buddhism；其坐亡基本释义为“to pass away while sitting in meditation”。其余邻块分别用坐中修持亡逝或坐／立而死的英语表达。

这是真实专业词汇环境中的英语构式证据，给pass away、sitting及meditation的组合以依据；不是C发明一个伪专业先例。与此同时，四个字头均非坐化，词群内部还有坐／立区别，故不能机械互换全部意义或宣称已命中坐化精确英文词条。C没有打开或登录DDB解释全文，也未将整1075行检索页登记为完整实读。

P所记教育百科与DILA精确坐化查询失败仍属P当次访问记录。C没有必要重试这些失败页来累积次数，也没有用它们作“没有其它专业解释”的负证。已成功的MOE精确中文词头与DILA有限英语邻词足够支持本次有界比较，不再泛查死亡制度。

### 4.3 研究的小说适用限度

P55把坐化与死亡明确联用；P57又给大限、弥留，故当前不是普通坐下变化、化身或暂时入定。前后是宗主／师弟、闭关修行及门派延续的问题，有采用修行死亡语域的实际生态，不仅是一个无语境字典词。

但P57没有描写临终坐姿、盘腿角度、心内观照内容或无痛感觉。C只能用源术语及适用语域支持所选表达，不能宣称已从后文独立目击了meditation每一层事实。真实来源与小说改用分开，正是该选择仍有解释增量的原因。

## 5. seated meditation与die seated的实质取舍

### 5.1 meditation不是没有语义的装饰词

in seated meditation通常会让读者理解为静坐修持状态中的死亡，而不只是随便坐着；C明确承认这一层。不能为了放行而把它事后改释成完全不含修持的中性坐姿。当前坐化的传统姿态／语域及修士寿终语境，使这种修持关联有据；DILA的近词英语证明此表达并非只在此稿被临时拼出。

这份支持不等于已证人物当时心内进行何种禅观、持续多久、主动选择何时死、有没有入定层次。正文也没有那些限定。词语可进入小说修行文化，而无需人物成为现实佛教徒；反过来，不能因为“并非佛教徒”就自动禁用全部相应文化英语、退回拼音。

姿态方面，seated保坐的区别；meditation又使它带修行姿态而非仅日常坐椅。较MOE跏趺的精细姿势，英文仍有压缩，不强行补足盘腿形式。这是有意保最低可用文化特征，不是宣称每一词义细节全保。

### 5.2 die seated／die in a seated posture：强而较保守的竞争

这两路直保死亡与坐姿，少明确修持状态，尤其适合不想在译文落实人物心内实践时使用。它们不是“现代病历腔所以不能用”，也不自动失去文学力度；短促的die seated甚至可加强预言的冷峻。

其代价是让坐化较特殊的修行死亡语域变薄，读者可理解为任何人因身体姿势而坐着死。当前中文已有坐化而非仅坐着死亡，旁近又有修行大限，C认为保持该语域的收益足以支持P选。但这不是唯一合理排序：若A优先姿态层确定性，可据这项差异另判，不能把本C说成已经拒绝所有die路线。

pass away while seated是另一强竞争，保委婉但更少meditation关联；它同样可能淡化传统修持方式。die in meditation则反而丢坐的姿态。几案各有取舍，不是“较短／较漂亮”决定胜负。

### 5.3 pass away与坐化死亡的重复压缩

pass away是清楚的死亡委婉语，不等于走开、离宗或修为转变；放在on the very day与数百年后，并不会把死亡改成普通迁居。它与坐化本身有委婉／修行色彩相合，也贴王林流泪喃喃的语气。

源又直写死亡，形成双重确认；英文将坐化的死亡层与死亡两字合成一个pass away，确实减了重复力度、比直接die柔。C不把这个重复说成源应删除的赘字，也不伪称已经逐字保两遍。当前一个标准死亡表达仍足以明确预言终点，再用seated meditation保方式，整体可支持。

pass away并不保证peacefully或painlessly。虽然MOE释义带安然，小说也不因此获准增加无痛、微笑、光明接引或自愿舍生等细节；P没添peacefully，C认可这个克制。不应让英语委婉本身替死亡事实涂成确证安乐。

### 5.4 明确不采用的扩义路线

enter nirvana、attain liberation会把死亡与成就／解脱结果绑定，而本句没有这样的保证。C不在此采它们，是因为具体结果增量未获源支持，不是宣称一切佛教对应均不得用于仙侠改写。

when you die只保死亡而删坐，不能仅为流畅抹掉特别写出的方式。zuohua保存称形但不自足，仍需解释死亡及姿态；拼音不是免审也不是更无解释的方案。当前已有较短专业语域方向，C支持现稿空注不是放弃文化审查。

## 6. 完整预言的指称、时间、声口与道路

### 6.1 谁在说，you不被名字解释掉

P56“王林喃喃”使发话者明确，P55英文不额外加said Niantian或the bird spoke。王林的眼泪、似想起什么属于本地认知和感受，不认证其此时完全知悉未来历史。

源在前后都写他看遁天背影；念天又是在场接话、终身记住的人，且P57叙述了念天将来弥留。两种线索都应保留。视线方向不必等于语法受话人，听见并记住也不必自动等于每个you都指他；C不以其中一条为彻底排除另一条的证据。

英语保you／your，不写Niantian、Duntian、your junior brother或your own death之类额外识别。这样不是什么都不判断：说话者、所谈宗门和未来死亡事件已明确；未明的受话人关系不被编辑姓名抢先解决。也不把School拟人成坐禅而死的施事。

### 6.2 开头省称、时间和某人

“Soul-Refining School...”保开头宗名作为话题／呼起，逗号换省略号增加停顿，符合P56喃喃及泪中言语，但比源单逗号更显迟缓。它不应被读成删了中间一段预言或不确定是否记得宗名；当前后文完整接句，没有省略事件。

“Hundreds of years from now”把数百年后落在说话者当时的未来，不造某个公历年份；from now不是从译者现在或后世旁白日期算起。“on the very day”正确保同一天的严格同日，非数天前后、临终附近或其后任意时间。

someone will come here保未名之人及来此地的未来事件。这里没有写那个人已经到场、一定是王林本人、转世、某宗后人或救世主。下一句He回承该一个人，原他亦有此承接，不从文化死亡语域新增性别／神职身份说明。

原话是肯定预言，will保其断言力量；P57念天未全信是听者状态，不需把本句擅改maybe来替听者怀疑发声。相反，人物说得肯定也不等于本C代全书认证预言已逐项应验。

### 6.3 road to heaven：回答宗门未来，不借死亡词改成固定死后世界

P2明把找宗门未来和通天之路连说，P26再问其是否存在。P55把一个人等同宗门的通天之路，是对这个问题的回答。英文“He will be your school's road to heaven”保人即道路的谓词关系，而不是只说他会提供一条路或送来一件工具。

road to heaven保上达／通天的方向意象，较只写future hope或way forward更有源的高举感。heaven在死亡句旁确可能引起死后世界联想，这是实际英语风险；当前明确your school's、人物为道路、前文宗门未来问题，让它仍可读为门派上达机缘，不需要解释成所有门人死后进入某一天堂。

小写road／heaven没有新立Road to Heaven功法、地图通道或实体天庭专名；C也不据此连接另一1586天庭文化案。源未把上达具体化为哪阶境界或去哪个宫廷，英语不填。若另译road to the heavens，可能更显层天／众天，但会另选数和世界结构；现稿不因没取这路就失去可用性。

your school's保受话人与宗门的归属／责任联系，不证明私人法律所有权，也不改成you个人的成仙路。源第二次宗名压成school，唯一先行组织清楚，但少了一次全名回声；C接受这个短称成本，不偷偷改成sect或another school。

句末感叹号保源强度；与P56喃喃可并存，感叹标点不必等于大声喊叫。He will be较就是略少当下断然确认的停顿／强调，但在将来预言中仍是明确等同，不变成possibility或普通比喻猜测。

## 7. 空注的独立处分

实际notes为空串，不是null；C支持这一精确状态。读者已从pass away、seated、meditation取得死亡、坐姿及修行关系，不需先认识zuohua这个音写词才理解句子。正文未写nirvana、Buddha或得道，故无必须靠注撤回的额外成就承诺。

补一条注可说明佛教词源／语域和非宗教身份限定，确有辨析收益；不能把所有文化注都说成无用。然而此处是泪中的短预言，插注会把同日、未名来人和谁被说到的悬念切向术语百科，也可能促使读者误认当前门派为现实佛教宗派。现稿没有作那种身份宣告，维持空注可保存话语的力度和连续性。

这不是以“不加注”解决meditation增量。若A认为静坐修持状态落实仍过强，应该实质判正文而非只加一句免责注；本C已在第4–5节判断该增量可由文化词及小说语境支持。源的重复和姿态细节压缩也不因空注而消失，均照存于裁定依据。

## 8. 真实准边及有限查询

本次对当前items/forms只作坐化、坐化死亡、通天之路精确表面查找，未命中直接项；这只是当前有限索引结果，不证明全历史从无准形、没有专业来源，亦不把三个普通构件一概免审。坐化的外源和小说适用、本整句的通天比喻已由本C实际处理，未另开一条无关名根研究。

Soul-Refining School是唯一在该英文出现的既控组织名。以accepted DOS-008196／NOM-000189及实际三receipt定位当前ORG.cultural-20261022的索引11；本次实际读reader项、current C/A项，并沿其指向读旧P `producer-inherited.md`的NOM-000189整行、`item-opinions.tsv`第13行、G09及旧A全文。

其准边是Soul-Refining School作为炼魂修行共同体／当地组织，允许清楚先行下短称the school；不建立灵魂得救、基督教净化或把元神与魂普遍同一。189旧宗与878后起同名组织不合并。本句沿眼前念天宗门谈未来，不因same English就迁入另组织历史；road to heaven也不能反向使组织获得救赎教义。

当前reader的original保旧P真实锁，不把readerhash冒原签名；source_git_commit为 `340d9c4e502b9ae3a60f0f9593f50b4d82941674`。必要锁列后。Niantian／Wang Lin／Duntian只在必要中文叙述中帮助辨声源，P55英语未用它们替you；不将P41某人称的支持或另根英名准形作为本句受话人裁决。

## 9. 有界交接

本案独立支持原174 B整预言＋0 B空串注，交不同A明确处理meditation的实践关联、die seated强竞争、死亡重复压缩、you未落实及整句通天语气。P41源面案不受此案支持／争议连坐；不签57段全章，不预签未交后继。

候选只写授权tmp，根按formal_target原字节放域后本人cmp、核大小／SHA再冻结。没有改中文、正式表、收据或Git，未派助手。所用外部证据仍为原P研究指向的两个成功官方页，独立实读及处分已完整记在第4节，无新增研究附件；不启动M6/M7。

### 本案必要源锚

- `SU-001587-P0002`，source_line 97592，`36900531E3370AB0CD3F87579BD9EA45647BA496D4F7914D90E4DBFF07CBF04C`；patch_ids=[]。
- `SU-001587-P0026`，source_line 97616，`BB49985DFF8B2A5CCED912C8AB5F64DCCB2649DE926193944082A2218D463A15`；patch_ids=[]。
- `SU-001587-P0049`，source_line 97639，`FC54D8E1F96FFC86E29F7F5920CE1CF5BC36388D307585532D425A40ABA7787B`；patch_ids=[]。
- `SU-001587-P0050`，source_line 97640，`0B641AEA6C3C034706988B42CB94D585A7D5C38C2E22857EEE5F4A2C0AD27954`；patch_ids=[]。
- `SU-001587-P0051`，source_line 97641，`A121B08CF018E27A2B1C7E9E38B58E10B57269CB08C64642E0AC5CB5531CDFFD`；patch_ids=[]。
- `SU-001587-P0052`，source_line 97642，`4F293DBF40D27D876648EEBDBC2794D0D7A1D75963989653100FDD5C2C0643FF`；patch_ids=[]。
- `SU-001587-P0053`，source_line 97643，`FB71B0689782E36DD14F3CA342151BEAEE1FEEBF3DBED0AF5836C150EEA3622D`；patch_ids=[]。
- `SU-001587-P0054`，source_line 97644，`A75CD79C5EA33C60F6CBAD15CF84375442C67BABD3D2ED1A6A673422B5032FBA`；patch_ids=[]。
- `SU-001587-P0055`，source_line 97645，`E7FA26B4DF1A897A4E27CC79E5BB99836459C4AEA4B4927F157C2F7D283F3380`；patch_ids=[]。
- `SU-001587-P0056`，source_line 97646，`D962CDCDBB203BD4E49600C9E21441AEAEE4AD3F26CB658BCF35E4ABFC95645B`；patch_ids=[]。
- `SU-001587-P0057`，source_line 97647，`106D0D41CA4B9DF8A1907782CACABDECBC69D7A24127A141021180D1E36CFFF0`；patch_ids=[]。

### 必要宗名当前链及所指旧根锁

- `data/nomenclature/batches/attempts/M3-N2N4-20261011-ORGANIZATIONS.cultural-20261022.producer.reading.json`，1864601 B / `088D433E8207FB4D9980D3C61DB4848F6E7F05EFEF355FBD90C972A44FA04C95`。
  wrapper original：`data/nomenclature/batches/attempts/M3-N2N4-20261011-ORGANIZATIONS.cultural-20261022.producer.json`，2899365 B / `52ECD26D18CC5DBA02764FC1B231CA454CB8F5E7BB9C75D1D11024B83E94EE16`。
- `data/nomenclature/batches/attempts/M3-N2N4-20261011-ORGANIZATIONS.cultural-20261022-counter/counter-review.json`，64753 B / `5D922AB7358312738BB71FDA5217B19576F453F3F2FDA88D129F30624373FCA1`。
- `data/nomenclature/batches/attempts/M3-N2N4-20261011-ORGANIZATIONS.cultural-20261022-adjudication/adjudication.json`，175551 B / `F493DE97C01BD7896F498EB209C224E9F8D8505AB2FF4783E591301F25B6354E`。
- `data/nomenclature/batches/attempts/M3-organizations-20261007-complete/producer-inherited.md`，103143 B / `9B3C3579AD8AE3705EFC3557B4469D5EFD66ABB9398F3FEAD26BDBAE4A239E23`。
- `data/nomenclature/batches/attempts/M3-organizations-20261007-complete/item-opinions.tsv`，68501 B / `91308E59E2C2DBB07FB2BE035ED378B487B4E11E7B717466242DE0F3DC30AAD6`。
- `data/nomenclature/batches/attempts/M3-organizations-20261007-complete/group-opinions.md`，16675 B / `2B1C5C4849F92DB31E8D59F1A59740BA6A51CBA5F06946DC08740F53EA6E8FF6`。
- `data/nomenclature/batches/attempts/M3-organizations-20261007-complete/adjudication.md`，8811 B / `FF44D2670607A5582682B89FA6960F55014E079D913DE404E13E158386CEAC16`。
