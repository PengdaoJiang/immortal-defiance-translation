# M7 最终 QA P：准确母版与章末查注后继

producer_task_id: /root/prepare_final_qa_p
stage: M7
scope_id: MASTER
role: producer
context_policy: full-context
subject_sha256: F974FE575851EC1262FA91894DB0B8274ADFC11AA3CFCEC73C3C32EC86DE2258
input_manifest: data/editorial/m7/final-qa/producer/final-input-manifest.json
input_sha256: E28E58E7B2D65B61C311D70820D93A2EAA66098F77BD0C37078D9158FB48C706

**我完成此准确候选的最终 QA 生产，提出六项通过，交独立 C、A。** 当前没有本 P 未闭合的必修项。此件不是接受收据，不是本人替 C/A 作判断，更不是 MASTER 或 M7 全链接受。实际身份为本次 collaboration 的 canonical task name；不借用宿主、父任务或旧文学作者的 UUID。

唯一受审控制为同域 `final-qa-candidate.json`，目前 `status: in-review`，三个 receipt 字段为空。其 governed subject 如上，沿当前管线的既有治理字段排除规则计算。独立 C/A 后，唯一正式出口可按真实收据填写既有治理字段及状态；不得在此过程中改六项 evidence、source/current snapshot 或此控制的其他有效正文。没有生成、分配或写入收据。另一个 MASTER 链必须有自己的产物及 subject。

## 1. 准确对象与两次实际检查

正式 selection 是 `data/editorial/m7/reader-notes.json`，734356 B，SHA `BE78B08112F0E8FCBE095765F452F1B530BF780412AEB3799F2F6217307DCEA5`。checksum 是 `data/editorial/local-master-checksums.json`，970 B，SHA `E44CD74E8870FF657C3A1C64A471DF0DDD878891A81852ECED18DF686AF9B5C1`。正式生成结果 `canonical-render-result.json` 的 SHA 为 `3758152D38F48FCA14EC77798D6934A416FEC84D1B1364ED098825D1F7C7D49F`，其真实 render request、授权入口及原代码记录均原样保留。

第一次实际当前检查在 HEAD `45283d4c3076616081630604db9a80fc73621c46` 下完成。底层验证与重建通过，却发现章末注原锚不可主动查询，故我没有首次冻结或宣布 QA 完成。初次 `machine-evidence.json`、`input-manifest.json` 和 `chapter-end-blocker-evidence.json` 保留，不把其中未检查的章末查询冒写成通过。

唯一正式出口随后安装了 reader-only 后继 `df60baa488e7eeb328b00044765e9be228cdcdb1`。我实读该精确 diff：在章末注原锚输出不带注身的中性链接和明确剧透提示，并让显式 lookup 读取该原锚的完整章末注；无原注绑定时不能把普通注当 original 返回。实际 `scripts/read_master_chapter.py` SHA 为 `9864C66A4411D1657D46DBA48743EA96E5DFB0477F6686168DB7E904FA19B865`。父任务的后继记录 SHA `785C735E941DF4E5DD7BFE7FB8D383224F2F3419A0C00140CBC2B645BEE3B2C2` 是输入证据，不代替本人的补验。

第二次我用真实新代码重新运行原 current validator、完整 canonical 重建和全书 reader。当前源、正文、选择及三件 canonical 的身份与第一次相同。对初次清单的全部直接输入再比对，唯一变化确为 reader 脚本，不由“只改代码”口头概括推定。第二次从头至尾 HEAD/input guards 通过，实跑结果在 `reader-successor/machine-evidence.json`；477 个章末原锚的额外检查在同目录 `chapter-end-supplement.json`。最终 P 的 canonical input manifest 是本件头部指定的 `final-input-manifest.json`，不是两份机器运行的历史输入清单。

## 2. 六项具体判断

| 既有 check_id | 本 P 的结果和依据 |
| --- | --- |
| source-critical-identity | 通过。原 `load_corpus` 读四份准确 retained JSONL，并核 source basis、单元/段/卷及 metadata projection。critical 为 `B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0`。未编辑中文，未推补三处源疑，未重新 admission 或 replay 历史。 |
| translation-snapshot-identity | 通过。当前 M7 ordered-byte snapshot 为 `9140D45C3BAE345CA67331DBB1DCAA0E275A011364C59B9E675ED9E5DB01A809`。包含 issue ledger 的当前 target-tree 是 `E0866A03C0C2A0D05F356B9941333A765D87A7F5189E8684DA1DA3DB7CF024A5`，固定 M6 tree 仍为 `CDE20DE6CADB2283C6C0F0F3B9BDDCB7A6596353AB6301F4D88BB0094A1C05D6`。三者不是可互换的算法；selection/checksum/issues 另以实际字节锁入最终输入。 |
| unit-and-metadata-coverage | 通过。实际验证2079单元、120697正文源段及23 metadata，无空英语、漏段或范围替代。另独立遍历真实 canonical JSONL，取得23 metadata、2079 chapter-heading、120697 paragraph，共122799条，target IDs 唯一。并非用待填数量或 whole-book 字符串代替覆盖。 |
| bilingual-approval | 通过。当前实际有效基底是完整已接收 M6 package 责任，加两个真实注册的 M7 局部 P/C/A。第一组为920T33与1761T49，第二组为1740T34；原管线验证各自 subject、三锁、源锚、before/after、真实独立收据，并证明其他字段和全部未变正文沿原 M6。没有把当前两卷 producer-subject 原报错隐去或误称为新全卷 M6 接受。七组选注 A 的准确组合另已读其限制并逐项机械重构核等。 |
| no-high-severity-target-blockers | 通过。实际 translation issue ledger 有效，unresolved high-severity target blockers 为零。第一次发现的阅读器功能阻断不因台账零项而被忽略；在本 P 完成前已用真实后继及477项全检查关闭，详见下节。不存在以父任务声明或工具布尔量替代该处处分。 |
| rebuild-verification | 通过。通过原 renderer 在内存中重新生成准确三件；每件 actual bytes 与 fresh bytes 全等，递归文件集合与checksum清单完全相等。原 canonical validator valid、errors空。它此时complete=false、QA status=not-started、receipt_chain_accepted=false是真实未接收状态，绝不重标为最终通过。新 reader 的功能检查及有界视觉见证补足了此前机器重建本身未发现的原锚功能条件。 |

重建对象准确为英文TXT `E9B51A902A715F2CA5876AD289FDD8B055BF10159A62347868E085DE32A4A575`、双语JSONL `0D0CD35EABE17980792C2AB13037E5431423479A6A5239EB2B0371E755710263`、manifest `02DD03734C9DC46981492FBE3343F6EC26DC910AEFD96E9B178F2E9F10112726`。无其他 master 文件，没有原地重生成或覆盖正式母版。reader 后继不改变上述三件，旧 render 结果因此保历史而不伪造新的旧代码证言。

## 3. 七组 A 的继承怎样落实到成品

本人完整阅读 V01–V05、V06–V08、V09 job-02、V10、V11、V12、V13 的最终可读 A，及必要的文学总校 P/C/A、1740 P/C/A。V09 旧 job-01 草稿不是本输入。准备阶段认证七 A 与两组 en 的直接根/产物，共121个去重引用相符；本次再由实际请求、准确根及现行reader source读法核等。没有复签各位 A，也没有声称本人重读全书每个无注正文或全套旧外证。

将现有七组 mechanical reader functions 在内存中按真实原件重新组合，恰与正式 selection 对象完全相等：625个段注配对、1054个 placements，无 hold。仅改变 coverage 标签不足以通过此比较。实际默认外注显示1640次；它不是1679个逻辑选择锚机械相加，因为有明确获准的共享释放。V10 assembly 还保一条仅用于避免重复刊出的carrier行，不能把其物理处理行数再当新注。

- 开首56原锚保完整原注、438唯一后继与369→374、436→1908等准确披露。360/365两原锚的共文沿一个释放注身，不丢任一回查；META23项仍无新注。405注的成对强调符在实际HTML成为strong，而非把所有正文当Markdown。
- V06–V08最终283 placement按真实A全表；有序parts保持各自字节与次序，译读者文不冒充中文完整原注。九个静默原锚逐一核合，不出现额外原处标记或自动注身，仍在真实1122T68后保完整读者说明；原件按选中的original关系可主动查。
- V09两条远期注只在2056T30、2055T31后释放，不退到2079或笼统book:end。1339T12/T24保双入口而在T25后共显一次。one-name后继只在获准锚代换完整注，不回写M6 notes或跨名称合并。
- V10的1494、1561、1563共享方案按准确所有者及释放端执行，非以同文字节全局去重。V11的232随段加6章末沿A；1740正文的新die来自自己的另一链，不从读者注A偷渡；三en之外无新改文。
- V12的427 placement包括两个整注后继、两题注、三项adjacent及1948T54→1949T23，原章不能提前展开跨章注。V13实际撤去1997错误字数注及其标记，2065T22新注在原处显现，四项完整后值替代旧显示；源文本仍未变。
- 2073T29/T34与2074T1三处嵌入源疑完整en与正式段逐字相同，未另生reader_note等第二注身。犯人仅为潜能、未定短语不变地域、第二比较不补字，这些既有边界仍在读者实际串中。

我实际让现有离线reader处理全部2079章和全部23项metadata。所有377个deferred原锚/释放端都以实际canonical行、完整stream次序和双向摘要作显式lookup；26个original查询返回完整原始UTF-8，逐项核准确SHA。不是只抽一个“代表项”就宣布全表可用。九个静默锚、五个特别跨卷/跨章接口、四个italic spans及三嵌入源疑另有明确断言，失败会停止检查。

## 4. 已发生的失败与后继闭合

旧reader在 `_notes` 中仅把 chapter_end_reader_notes 放入章末区并生成返锚链接，原段无中性入口；`_lookup` 又只认 deferred refs。实际 SU1681T51、SU1927-H、SU1927T38 的主动命令都报 `no matching deferred note on this origin`。完整注和章末返锚仍在，所以不是丢注、错译或提早披露。该差额违反V11 A所要求的原段注号/回查，以及V12 A的原锚可查，故底层六项机器事实当时不足以使本P交出“可用”结论。

新reader的窄修与本范围合适：中性链接只说章末有注，明确早查涉及后文；没有正文预览、tooltip隐藏注或原锚自动展开。每个链接锚ID含真实原锚与注摘要。主动lookup仍须认确切原锚和（若提供）摘要，返的是完整注；wrong hash不择别的注兜底。缺original绑定继续拒绝original查询，不虚造完整原件。

我逐项补查全部477个chapter-end原锚/477注身：477中性链接与命令存在，477原处及章末区之前均无注身，477章末准确ID只出现一次，477显式查询逐字对应完整值。另对原来失败的三锚分别测wrong hash和unbound original，共六个负例全部拒绝。先前377deferred、26original、九静默及整书reader亦在新代码下重新通过。由此关闭我本人提出的这一功能阻断，不是父任务安装后自动视为解决。

## 5. 视觉、独立责任和准确限度

从真实chapter HTML抽取216T38/T43两段作有界图像见证，已亲看本机Chrome截图：三种书名及第三名复现共四个斜体，句外引号/标点、议价与叙述仍为正体。新SU1927整章首页截图亦亲看，中性链接和显式剧透查询提示可见，题义注身不在首页提前展开。此处没有改canonical文字。两次headless fragment定位截图只得到空白画面，未作为章末视觉证据，也不声称已经在浏览器里点击测试所有锚；章末正文位置、id/href和显式查询的通过依据是上述全部实际HTML及reader函数检查。没有将工具的空白截图算作成品通过，也不据此捏造母版缺字。

全书覆盖、源/译锚和现行批准用了项目原验证器；选文及声口、源疑、称名、披露条件沿真实上游A。此P的新责任是确定交付的准确字节、实际投放/查询、覆盖、重建与未闭合阻断。旧M6全卷文学审读、中文外证的访问、未变领域解释不是我这次的新读。我没有跑native admission、run_build、历史全树重演或全书重新命名，未接触既有英译。

本P的允许写入仅在本域产物；未改正式控制、正文、source、selection、checksum、原锁、收据或Git。此次首冻明确保存初次失败和准确后继，而不改旧报告假装从未出错。个人判断完成，可交独立C检查此准确锁定P与实际成品；独立A再处分完整链。最终QA接收及随后独立MASTER接收仍由唯一正式出口按原合同办理。