# 夜／叶无忧 M1 主动修复新稿：第三任务裁定

2026-09-19。adjudicator：`/root/r1_n0_530_541_counter`；context_policy：`full-context`。真实新链为 producer `/root` → counter `/root/r1_v06_rework_producer` → 本任务，三个 task_id 互异。我有旧 813 源疑反审和上一轮保留方案第三裁的背景；不是隔离或盲审，也不把自己的旧裁定当成新主动修复稿已被接受。

**disposition：accepted，严格限本次新 `proposal` 中的四完整行七字连续性修复提案及其未实施边界。** 采纳新 counter 的 ready 建议。新主动生产已实质回应旧返工要求，没有新的 rework-required 字段。**实际实施仍为 0／4 行、0／7 字**；本件不创建 issue／patch，不改基线、critical、正式／候选表、receipt、registry 或 gate，不是 SU899 全 scope 或 M1 全书 approved。

## 一、实际受审链与阅读

完整读新 producer MD、全部 JSON、新 counter MD，回读上一轮本任务裁定。重新核读 source-policy、full-text-alignment；AGENTS、治理、路线在紧前本任务已完整读且锁未变。旧四件保留链和 night-and-two-lords 源疑链的文学历史沿其冻结身份继承，不冒认整份旧 438 段为本次新阅读。

路径均在 `data/nomenclature/discovery/`：

| 文件 | bytes | SHA256 |
| --- | ---: | --- |
| r1-20260919-yewuyou-m1-repair.producer.md | 7426 | 8DADDCFABFE449F19261188B1CF0BDB59A172F2275CE951CE3C13E282330298A |
| r1-20260919-yewuyou-m1-repair.producer.json | 25795 | 7A7032BE471B863840DE5C1D9B42AC0C8DFBD0DFE126ED86ED550A5FBA8B2449 |
| r1-20260919-yewuyou-m1-repair.counter-review.md | 11533 | E332C0E07A3433E7950685C205AEF59D13AFB4FB18FF746F34594046EA4EC6FF |
| r1-20260919-yewuyou-m1.adjudication.md | 15119 | 0C487BA3F62A520EAB8D2AB903A86648DFBC727655790BE566E09A8AE5E188A2 |

本次实际显示并阅读 **142 个唯一 critical 正文段**：409P35–55、424P13–35、447P57–64、448P30–39、449P5–24、899P1–54（完整正文）、452P54–55、655P34–35、1391P42–43。按 manifest 源序取 `[{paragraph_id,critical_sha256}]` 的 canonical SHA 为 `403892049371F43FC0697F6566B544BEFDE0F232A86F74083AE970D0605E59FF`。没有再读 447 题头，本次对此仅继承上一轮实读；142 段也不与此前 269、producer 84、counter 99 或上游 438 相加宣称新增覆盖。899 全正文用于确定记忆主体与语气，并不因读完它就签完整 scope。

来源仅 SRC-LOCAL-CRITICAL，访问 2026-09-19。无外部见证、英语版本、平台目录或桌面回灌。新 JSON 的 29 项 input_locks 已全部逐文件核字节数和 SHA，相合；嵌入旧 reading_object 与原冻结 JSON 完全相同；三条历史 SU899 完整记录已逐条读回并核 canonical 锁。实际源读和以下裁断支撑文学结论，hash／计数只限定受审版本。

## 二、争点裁断：为什么本版可以接受

### 正面定名与同指关系：接受，不按频数裁字

409P44 的声音借王林身体发出，P35–43 已用狂态和周围反应明确区别，不能借这句话把通常王林当亲历证人。但 P48–49 随后有旁白解释姓名，449P5–14 又有晶石引出的画面与领取朱雀印诀者自报“朱雀国叶无忧”；当前王林动作与画面内人物不能混同。这两种定名证据不依赖“叶较多／叶较早／叶是常见姓”。

424P15、17–21、29–35 给救司徒、共同发展朱雀国、获朱雀星、与仙遗族战争、叶牺牲及司徒继二代的独特关系。899P39–43 恰是朱雀星领袖、身边司徒、仙遗族战争与巨魔族受赠土地报恩。只凭“朱雀子”可传承，不能拆成另一个夜姓领袖；反而须凭空添加一个同样关联司徒与开国战争的人。447P61、448P35–39 的遗体称名延续叶形；452P54 的复生猜测被 P55 直接否定，不能用来制造另一条在世身份。

因此 `same-person-by-relations`、`positive-target` 的主张可接受。高置信限定在本例内部同指与校字目标，不扩成所有同音异字都可统一。

### 反方最强理由——回忆视角——没有被修复抹去

我重新读了整个899正文，确认雨景中先是大头往事，P35 转入雷吉，P49 再回王林。P36–43 的流亡、偏爱、领地安全与报恩，确实不是中性史传；P41／43 的“自己”也须保留。新四行逐字只换名字首字，未改这些情绪、知识距离或事件。它没有把雷吉的回忆改成全知旁白。

P40 的“那个人，他记得似乎是叫司徒南”直接指向随后那个人；不反向修饰前句领袖姓名。P44 神智模糊真实存在，但同时与 P45 的深心机、选择坐骑及报仇希望相连，并没有具体展现把叶姓记成夜姓的行为。保留这些状态和修复姓名并不矛盾：前者不能自动证明夜形另有别称／失记的文学功能，后者也不需要宣布雷吉一切回忆都可靠。

因此旧 R-YW-M1-01／02 的返工已闭合：新 `focalization-preserved`、`limited-modality` 和 exact_changes 相容，没有以“闭合”为由删除真正的回忆声音。

### 可修复目标与不可知成因：接受这一明确区分

连续七个夜形值得警惕，不能轻描淡写成一个孤立印误；但它们处于同一回忆块同人复称，不能计作七个独立见证。当前没有不同主体、另名公布、书写辨字、隐姓或改名时点的正面内证，叶却有旁白、自报和连续传记约束。保留夜为终局不可校、改全部早文叶为夜、只改首夜留后六次，都没有比本案七字修复更强的本文根据。

本项目允许单一底本内部连续性校勘，不要求正文自己附上勘误。反过来，内部目标可证不等于作者失记、输入选字或传抄机制可证。新 `cause-not-target` 不再把成因不明当作目标必不明，回应旧 R-YW-M1-03；其“唯一”限当前文本内可竞争解释比较，并非对作者历史心理的证明。

### 知名范围张力仍在：接受保留边界，不宣告消除

409P48“外人绝不会知道”与899雷吉知名仍有张力。新稿明确把“绝对化叙述”降回未证解释，也没有补造“叶是秘密真名、夜是公开假名”。我接受这一处理：姓名首字修复既不解决该知识范围问题，也不需要靠臆造解释把它消掉。`remaining-tension`、issue notes 与 assembly_limits 一致，不校409、不声称所有连续性均已解决。

655P34–35 为分支及传闻，1391P42–43 是朱雀圣族祖系，均不能替899添造第二人物。接受这些本例排异，不重签完整世系、其他 scope 或相关名物 N1。

## 三、逐完整行 disposition 与载荷锁

以下四项 **各自 accepted-as-bounded-proposal**。受审的 old_line／new_line 全文是本次新 JSON `proposal.exact_changes` 的四个对象，不是旧稿的 `alternative_not_authorized`。四目标和理由现在由新 producer 明确承担；即便假设结果字符与旧 alternative 相同，也不倒补旧 alternative 的授权。

| 新局部 proposal_patch_key／段 | 基线行 | 夜→叶字符数 | exact_changes 单对象 canonical SHA256 |
| --- | ---: | ---: | --- |
| YW-899-0039／SU-000899-P0039 | 56849 | 2 | 9E583296F25955F1FCF512FC4117D4A318660E246B8BE21C7E3081A7E04768E4 |
| YW-899-0040／SU-000899-P0040 | 56850 | 1 | 3EDA8B9FC0EDDDE524E1BA1A16D8EF83E54BD76B39AA2B82E4A4D52D1B00BDA4 |
| YW-899-0041／SU-000899-P0041 | 56851 | 3 | 68464428A6756F46B23C2DE79F2CD412178F575AB7E8C36D0A25ED9B6483D9BA |
| YW-899-0043／SU-000899-P0043 | 56853 | 1 | DC275A0F56311FAEA70EA4214D485A26DFBFFA85F5BA0F7DB4D33C39AFDFDB50 |

逐项独立验证：old_line 与指定基线行、diplomatic、当前 critical 完全相同；source_line 对应、patch_ids 均空，原行与新行 hash 各自符合 JSON。new_line 只在完整行内作预期 2／1／3／1 次“夜无忧”→“叶无忧”；Unicode 零基差异位置依次为 35／40，33，27／42／52，37，七处均夜→叶，长度、两个段首全角空格、其他文字及标点不变。P39“原著居民”未顺改；P40 司徒名与“似乎”不动；P42／44／45 不是目标。没有第五行或全书替换规则。

本次接受的 proposed_new_line_sha256 依次为：

- P39：`DEDB84AED10C07199B694AF1E4B159DF51EEE9F260494DC7AD1B5E7180789392`。
- P40：`3B6606699BA59F73B348EC2251536555B8D46F4E1EF4A65D50AAA85DCF329EDF`。
- P41：`C18DB025EF71288D2962FF1D2F3A9FD3519A1858A56D668FC1B7D1E5D89EFF2B`。
- P43：`7B752BA6AC6D87FBB66F9A253D8D36FBDE4BC857B6CB22AD7EFC03989329C752`。

`issue_fields_proposed` 的 continuity／detected、high confidence、scope_link 的 review-context 可作为本次尚未登记的提案接受；它们不等于正式 issue 已创建或状态已 repaired。发现键 NTL3-813-M1 保留，稳定 issue 为 null、formal_subject 为 null、四个 apply_now 均 false 的事实不因本 MD accepted 自动改变。

## 四、复算锁与后继责任

新 JSON 的 canonical 锁经现有 pipeline 算法独立复算：

| 对象 | SHA256 |
| --- | --- |
| proposal | 18665BA1EFD4FA359C65C7919F32381738E32FC1027B6929DD88FC2729D89035 |
| proposal.exact_changes | 7EABCFAC7DAA7A803D563D7BB7281C399B6BDCDB8BC5A1C5066925DF2BD13221 |
| proposal.reasoning_claims | F2AA1B69EDAA08C91238373B4CDF1CF164C3D348CE916FF691C615689BFC9A42 |
| proposal.issue_fields_proposed | CA1725DEA62ABCBDF78A323164B65EE71968743C51EC0E92884F5E36D969A13A |
| input_locks | E514065FC3D316F7A2A9E2A9C8A2B4753061682DCCBF988A20A27FF5E92FB840 |
| reading | FB6EF042D50C098CEB917B85131D63F99274562326F5BD2F0BA699FD829FFA71 |
| historical_scope_records | 836611F7616C4B031AD71457873E400946B73D6B6E076A76F9054E41770971C2 |

29 项完整路径、bytes 和 hash 由锁定新 JSON 的 input_locks 枚举，本次全部重核，errors=[]；不复制全清单制造更多镜像。基线仍为 `0C71420FC041FAF60FF23CC4A1C10AB98A862BE243BC27D5F9CAB802F92012D3`，critical `AF04770D092587E455FE8B4D0A1D286EBC73A8B9312AC3E03337B3EB11FA9A46`，paragraphs `11C2D4AC49306A2A6BD43838D88DB741D9DFB4E6C5B6F540377870FC3090E75C`。现行全文字面计数仍是夜4段7次、叶31段38次；仅验证尚未实施，不作多数票。

读回的旧 M1 SU899 三完整记录 canonical 锁分别为 `D62FCC140E97A071987B8FB81B8DBCAF8551CD10CD2384068C523F51B036E7D0`、`2818A32EC54BF0AEAC13EFC5AC8B9021CE7B12FBA73534FBF969173545367D53`、`4BA7405F3F95C3DEC608E5C2B54E8C6EEE9E4E77323765DFFEAEA8FC7E747938`。它们仍是 /root/m1_prod_b、/root/m1_review_b、/root/m1_adjud_b 对应 1080→2080→3080 历史记录，均未专论夜／叶；不重署、不让一般 approved 抹去新源疑，也不以本局部裁定代替整批后继。

未来若实施，由受控后继负责：

1. 保存此新三任务链和旧源疑／保留链，建立真实稳定 issue、精确行 patch、问题—scope 关系；不要直接导入局部键当正式 ID，不将空 issue 外键豁免。
2. 只经标准 pipeline 生成 critical，基线绝不改；验证四行七字及其他字符不变，重新核源段、scope 和实际依赖的内容锁。
3. 显式处理 M1-V08-03、相邻连续性、四全局问题／补丁台账以及受影响 M2 依赖的迁移，保留旧 manifest 与 receipts，记录新旧对应，不能原地更新旧 hash 伪装同版。未运行 build 或 m1-assemble，本件不是迁移测试报告。
4. NOM-000813／000514 的 N1、姓名、forms、claims、owner 和源状态另走有界后继。本案姓名同指校勘不自动接受 owner 合并、完整514研究或813可正式导入，亦不批准 N2／英语命名。

本专项唯一新增本 adjudication MD。上一轮“必须新生产”的要求已由这条新 producer→counter→adjudicator 链在**提案层**闭合；旧 alternative 仍未授权，实际中文实施和依赖迁移仍未发生。错误成因未定、409 知名范围张力未定，这两项余疑均不能被本 accepted 字样隐去。
