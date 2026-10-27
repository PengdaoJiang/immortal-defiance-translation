# R1 夜／叶无忧 M1：主动四行修复稿独立反审

2026-09-19。counter-reviewer task_id：`/root/r1_v06_rework_producer`；实际 context_policy：`full-context`。新 producer 为 `/root`，后续第三任务为 `/root/r1_n0_530_541_counter`。本人曾反对 root 旧终局保留稿，现审 root 新主动修复稿；不是新建隔离上下文，也不把旧反审的修复方向当作新载荷已获接受。

**建议：ready-for-adjudication。** 新 `proposal.exact_changes` 四个完整行、七处夜→叶及其本轮论证可以交第三任务接受；未发现必须再次返工的字段。这里只建议接受本次有限修复提案，不是接受899整scope，更不是已执行补丁。本人不是本稿producer，不兼任第三裁；formal写入为0。

## 一、受审版本与真实阅读

完整读新 producer MD和全部JSON、退回旧稿的第三裁、本人旧 counter，并重新完整读source-policy、full-text-alignment；AGENTS、治理及路线在本任务刚完成的前项反审已完整重读，版本未变。旧M1保留稿和NTL3-813-M1源疑链的实读与本人的旧争点论证明确继承，不假称把其余814／815或整批又审一遍。

| data/nomenclature/discovery/下文件 | bytes | SHA256 |
| --- | ---: | --- |
| r1-20260919-yewuyou-m1-repair.producer.md | 7426 | 8DADDCFABFE449F19261188B1CF0BDB59A172F2275CE951CE3C13E282330298A |
| r1-20260919-yewuyou-m1-repair.producer.json | 25795 | 7A7032BE471B863840DE5C1D9B42AC0C8DFBD0DFE126ED86ED550A5FBA8B2449 |
| r1-20260919-yewuyou-m1.adjudication.md | 15119 | 0C487BA3F62A520EAB8D2AB903A86648DFBC727655790BE566E09A8AE5E188A2 |
| r1-20260919-yewuyou-m1.counter-review.md | 15858 | A726C26008AFDCA0551A405BC2B3CCEC6A20FDF6448A9B1CA1F5E81BD8D6A48E |

本轮亲自显示逐段阅读 **99个唯一正文段**：409 P35–55；424 P13–35；447 P57–64；448 P30–39；449 P5–24；899 P30–46。端点均含，按manifest源序取 `[{paragraph_id,critical_sha256}]` 的C为 `8D5920D9D2D7FC20E033C3FA21C5F6DC95CB81F9802E8B5FBCF38E7FEA4068F6`。这99段均在本人旧反审实际读过的438段之内，不相加成537段，更不将producer本次84段冒算成本人新读。源仅SRC-LOCAL-CRITICAL，访问2026-09-19；没有外部中文见证、英语版或平台。

本人旧反审438段及447题头的阅读声明与中文排异，原样锁在上表旧 counter。旧438段投影C `21CDBB1FBA33A5450AD024C3A9964C60FA23BCA1D1AF8936DABBB6135865F32B`；本轮对452复生猜测、655分支、1391圣族代序的排异只继承旧实读，不称再次通读。producer也将其自己的438段标为继承、新84段另列，阅读责任没有错借。

## 二、论证改变是否真的解决旧异议

### 1. 改判建立在具体定名与关系，不是服从我的旧意见

重新读409-P0035–0055可见：发话身体虽为王林，周围人物已识出异于通常王林的狂态；不能把P0044当成王林亲历证言。可是P0048–0049另有旁白直称姓名与一代朱雀。449-P0005–0024又明确区分修星之晶引入的画面与王林当前行动，画面内领印者P0014自报“朱雀国叶无忧”。这不是只依据447初见遗体时的猜认。

424-P0015、0017–0021、0029–0035把救司徒、共同发展朱雀国、获星、仙遗族战争、叶牺牲与司徒继二代构成独特的连续人物组合；447-P0061及448-P0035–0039继续指同一遗体。899-P0039–0043的领袖、司徒、仙遗族战争和赠地报恩落在此链中。新稿由此选择叶，足以区别“叶较常见／较早／较多”的机械优先规则。

我再次尝试反向读为两个朱雀子或有意外名：朱雀子本可传承，名字也可能变化，但本例没有第二主体的具体经历桥梁，没有另名公布、命名分工或改名时点。不能仅因这种安排在其他小说中可想象就要求保留本例的夜字。反过来改所有早文叶为夜，会削弱旁白和自报的正面定名而无新增夜形证据；只改首个夜而留六次则在同一回忆块人为制造无据交替。新稿的四个 rejected alternatives 比较有据，不靠旧裁定的权威替代文本。

### 2. 回忆声音确实保住了，修复没有把雷吉改成全知者

本轮特意从899-P0030读起：大头的往事与暖意先收束，P0035“雷吉，同样……”明确转入他的经验。P0040反感司徒，P0041更喜欢领袖，P0042记赠地安全，P0043用“自己”报恩，都属于雷吉这一块。新四行原样保留这些语气、态度和经历；没有把第一人称化距离改成无焦点史传。

P0040的“那个人，他记得似乎是叫司徒南”修饰随后这个让他不喜欢的人，不跨回前一句姓名。拟改P0040只换此前“夜无忧”的夜，不删“似乎”。P0044久囚后神智模糊仍在，P0045深心机与谋求复仇也仍在；新稿没有反向宣称他每件回忆都绝对可靠。它只是承认这些真实视角和人物状态尚不足以证明夜这个差字具有独立命名功能。此处推论比旧稿准确。

### 3. 修复目标与错误成因分开，仍未包办409另一处张力

新MD及 `positive-target`、`cause-not-target` 的高置信指向当前内部校勘目标，不指向作者失记、输入选字或传抄成因。七夜位于同一回忆块，不能当七份独立见证；也不能因没有第二见证本或作者自附勘误，就取消现有同指和定名证据。这一“唯一有据”仍是本例竞争解释比较的结论，并非全书自动正字许可。

409-P0048“外人绝不会知道”与899雷吉知名的张力真实保留。新稿撤回了将“绝对化叙述”直接当事实的处理，也没有改造出“叶是真名、夜是公开假名”。七字修复既不消除这处知识范围问题，也不授权改409。此限制在MD、`remaining-tension`、issue notes及assembly_limits中一致，旧R-YW-M1-01／02／03与知识范围异议均有实质回应，没有只改状态标签。

## 三、主动载荷逐行核验

四个 `old_line` 已与不可变基线指定行、manifest diplomatic和当前critical逐字符比对相等；source_line、baseline／current行hash、空patch_ids全部相合。每个 `new_line` 等于在该完整old_line内按预期次数替换夜无忧→叶无忧；长度、段首两个全角空格、标点及其余字符均相同。下表为本反审独立复算，不是照抄producer报告：

| 目标／基线行 | 次数 | 原行SHA256 | 拟新行SHA256 |
| --- | ---: | --- | --- |
| SU-000899-P0039／56849 | 2 | 1EBC3BD8797D288C155CF72318D8A804C40B883C8F447648A6381CE274624EFE | DEDB84AED10C07199B694AF1E4B159DF51EEE9F260494DC7AD1B5E7180789392 |
| SU-000899-P0040／56850 | 1 | D913F79EBAB3489AAE94C3B1E16D9C594083F30C03A7DD45FFA3A7763F29DB2C | 3B6606699BA59F73B348EC2251536555B8D46F4E1EF4A65D50AAA85DCF329EDF |
| SU-000899-P0041／56851 | 3 | 98B21E93365E0BD35EBCE666CA9C10AC0B5BAECD4DC3F0B3729F93913F11A784 | C18DB025EF71288D2962FF1D2F3A9FD3519A1858A56D668FC1B7D1E5D89EFF2B |
| SU-000899-P0043／56853 | 1 | 555BA402F6E5222FB06382774EA2A16795C9FE3DBBF93DA95C71B652DC9ED584 | 7B752BA6AC6D87FBB66F9A253D8D36FBDE4BC857B6CB22AD7EFC03989329C752 |

补充定位：以完整行Unicode字符零基序号计，四行差异位置分别35／40、33、27／42／52、37，全部仅夜→叶。P0039“原著居民”没有顺手改字；P0040司徒名及“似乎”不动；P0042、P0044及P0045不在改行集合，神智与报恩距离均原样。没有全书替换规则，也没有第五个目标行。

四个 `proposal_patch_key` 是局部键，stable_issue_id为null，四项apply_now均false，formal_subject_sha256为null、formal_writes为0。本受审对象是新 `exact_changes`，不是把旧 `alternative_not_authorized` 改签成已接受补丁。即使结果行字节相同，其治理角色与主动生产责任也是这份新稿，不继承旧alternative的不存在的授权。

issue字段为continuity／detected的提案，高置信如上限于同指和修复目标；SU899的review-context也未冒写repair-applied。保留NTL3-813-M1发现键、等待真实issue／patch登记而不造稳定ID，符合尚未实施的状态。不可把未来的replace_line实施类型误读为已经可直接导入正式patch账的完整记录。

## 四、锁、继承及装配边界

对新JSON的29个input_locks全部复算文件字节数和SHA，无漂移；清单以新JSON完整路径为准，不复制29份镜像。基线仍为 `0C71420FC041FAF60FF23CC4A1C10AB98A862BE243BC27D5F9CAB802F92012D3`，critical仍为 `AF04770D092587E455FE8B4D0A1D286EBC73A8B9312AC3E03337B3EB11FA9A46`，paragraphs仍为 `11C2D4AC49306A2A6BD43838D88DB741D9DFB4E6C5B6F540377870FC3090E75C`。当前全文索引仍是夜4段7次、叶31段38次、无忧40段50次；这也验证修复尚未写入当前critical，不作文学多数表决。

独立复算C（UTF-8、ensure_ascii=False、sort_keys=True、紧凑JSON分隔、无尾换行）：

| 新JSON对象 | C |
| --- | --- |
| proposal | 18665BA1EFD4FA359C65C7919F32381738E32FC1027B6929DD88FC2729D89035 |
| proposal.exact_changes | 7EABCFAC7DAA7A803D563D7BB7281C399B6BDCDB8BC5A1C5066925DF2BD13221 |
| proposal.reasoning_claims | F2AA1B69EDAA08C91238373B4CDF1CF164C3D348CE916FF691C615689BFC9A42 |
| proposal.issue_fields_proposed | CA1725DEA62ABCBDF78A323164B65EE71968743C51EC0E92884F5E36D969A13A |
| input_locks | E514065FC3D316F7A2A9E2A9C8A2B4753061682DCCBF988A20A27FF5E92FB840 |
| reading | FB6EF042D50C098CEB917B85131D63F99274562326F5BD2F0BA699FD829FFA71 |
| historical_scope_records | 836611F7616C4B031AD71457873E400946B73D6B6E076A76F9054E41770971C2 |

producer的new_reading84段源投影复算为其所载 `D0073945C904B44D320292DE2897339C802FAFEF3CE096F349549918B057649D`；嵌入的继承reading_object与冻结旧JSON的reading完全相等。三条historical_scope_records各自与原M1文件中的完整SU899对象C吻合，分别为 `D62FCC140E97A071987B8FB81B8DBCAF8551CD10CD2384068C523F51B036E7D0`、`2818A32EC54BF0AEAC13EFC5AC8B9021CE7B12FBA73534FBF969173545367D53`、`4BA7405F3F95C3DEC608E5C2B54E8C6EEE9E4E77323765DFFEAEA8FC7E747938`。旧1080→2080→3080收据和旧生产责任不被重署。

本轮继承此前对issues／issue-scopes／typo／patch有界查重及旧M1三scope正文含义的检查，因为29项锁证明这些输入未变；不声称又做了一次全台账文学核读。未来真实写入会触发四全局台账、SU899、相邻与M2依赖的显式后继工作，本稿未测试整批重建或m1-assemble，不可把局部errors=[]当全流水线放行。

新稿没有批准813／514整条N1、姓名、form或owner合并，没有免除空issue外键，也没有将新counter意见标为完整SU899／M1全书接受。真正实施仍须第三任务对本新主动载荷明确裁定，并由受控后继登记、标准pipeline生成及依赖验证完成；禁止改写基线或原锁来伪造同版继承。

## 五、交付

本次建议限四个明确完整行的七字continuity修复、相应理由和“不立即执行”边界可接受；没有新增文学返工项。409知名范围问题仍开放，错误发生机制仍不声称已明，旧源疑研究稿与原alternative保持原身份。第三任务仍可挑战本判断，并不因我曾提出修复方向而预签。

本轮唯一新增文件为本counter MD。未改任一producer／adjudication旧稿、正文、build、issues／patches、名物表、receipt、registry或gate；未运行生成／装配命令。补丁实施仍为0行、0字。

