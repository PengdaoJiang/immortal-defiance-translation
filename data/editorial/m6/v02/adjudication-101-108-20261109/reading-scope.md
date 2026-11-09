# SU101–108 最终A：实际读域与继承边界

实际作者`/root/integrate_optimized_mainline/adjudicate_v02_101_108`；固定Git `1d559a460421635bf8939136952bd6a92555b42b`。本任务独立启动，获得明确范围并见实际P/C锁稿；不是blind review，不冒认P/C的私有会话或他们的全部历史读域。此文件记录本人实际阅读，不把字节核验当文学读完。

## 当前P/C与唯一候选

完整读P producer-reading.md、changes.json、input-locks.json、output-locks.json四件；完整读C counter-review.md、reading-scope.md、input-locks.json、output-locks.json四件。长输出分段补读，P文化段说明亦单独再读；没有把曾被工具截断的显示当已读。P五个完整before／after逐条看过，C四处报告源标签纠正与全部正文／保留挑战均处理。

全部431段双语连续读完：101 P1–30；102 P1–62；103 P1–67；104 P1–55；105 P1–50；106 P1–57；107 P1–55；108 P1–55。中文由固定Snapshot＋scoped_source.read读generated critical，英语由同一Git八base在内存应用唯一五after。另轮按101/102、103/104、105/106、107/108顺序显示并连续读全部431段英语。独立英语轮没有混进旧before充数。

八个源题／源heading、八个目标title、完整非segments字段和完整unit.notes都读。全部431段notes状态核清：428缺键、3非空、0null、0空串。103P41／108P9／108P13的完整英语加完整段注另行显示回读，并核原P/P2联合载体，绝非仅看摘要。完整英文＋整注的不变hash载于input-locks。

真实两侧P/C接口为100P27–35（9段）及109P1–8（8段），本人完整双语读；接口两题、完整unit.notes、非segments元数据、读域内17段notes状态亦核。英语另见109顺接108后的8段及100的9段。100其余26段、109其余42段没有新文学阅读，不接受这两章全体。

源索引为仓库父目录pinned-source-index-v2.json，539241B，SHA256 `9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca`。接口读取API最小单位为unit，所以100–109共516个不同paragraph记录被技术取回；文学读域448＝431＋17，另外68不冒报实读。十unit的范围合计366496B，重复调用不新增独特读域。source_line是源位置而非JSONL物理行；NOM实际用例JSONL明确列的物理行则按物理记录选读。未读取全源blob、冷启动／重建源或扫全库。

## 必要原件：准确选择，不递归历史

input-locks的E编号沿C导航用于辨认同一原件，不沿用其阅读声明。以下均本人读到所列边界，除注明字段／行外不声称全文件。历史Git原件用其固定commit直接读，未恢复旧工作树。旧结论、条件、排除、未知及真实P/C/A责任继续有效，不改署为本A旧工作。

- E00–E05：AGENTS、style-guide、taste-profile、codex-governance、receipt schema、translation/en/README完整。README早期“未开始”说明当历史文档，不推翻当前M5/M6事实。额外完整读optimized-translation和combined-adjudication工作流；combined reader只读实现前230行作为结构说明，不由其决定文学接受。
- E06 scoped_source完整；E07 mainline_bridge开头至150行实际显示，包括Snapshot与旧prepare部分。E08 judgment_references未读也未调用，不列为本A必要已读证据。示例格式供参照，不是实际授权／acceptance。
- E09左侧安装说明完整；E10既有93–100 A第4、5节完整，开头至65行另见，不称整件通读或重裁93–100。
- E11 M5 v02-095-108 production-notes全文；E12/E13/E14/E15分别101/104/105/106生产说明全文。E11包含95/96等说明，读到说明不等于新增这些单元源／正文实读。
- E16 proposals.jsonl完整物理记录2、3、4；记录1未读。E17 P2全JSON。E18旧C、E19旧A全文。E20远章local-source-issues全JSON；没新取2073/2074源。
- E21原ABILITIES producer的/item_records/5完整，包括选择、历史备选与N2/N3/N4；E22 /item_reviews/5、E23 /item_adjudications/5完整。E24能力producer-inherited完整行179–200、367、398；E25 counter-item-review完整行7–14；E26能力A全文。
- E27 BZ producer完整行75–76；E28 BZ-use-decisions完整行367；E29 BL producer完整行206–229、275、339；E30 BL-use-decisions完整行156–164；E32 CU producer完整行34、38；E33文化A全文。E31 index未作本A独立原件阅读，不列。E34当前文化A完整items18/19/20/114/157。
- E35原CULTURE producer items18/19/20的n2_correspondence、n3_rendering_design、actual_uses、exact_current_projection/selection完整字段，不称三个整item全读。E36历史CULTURE actual-use-current完整物理记录26/27/28/232/233/234，支持106P18和108P37当地实际用途。
- E37 SPECIES decisions完整行15–20、59、104；E38 producer-inherited完整行89–93；E39当前A完整items5/7/43/83；E40历史actual-use-current完整物理记录756/760/793。实际用例的reading与n4_complete:false等原限定原样承接，不把抽取记录说成全范围旧原文通读。
- E41寂灭界producer-en、E42 english-proposals、E43旧A均全文。旧八段九称面在E42完整读，但这是证据所载八用例，不把它们计入本轮generated-source448；未读153/167–169全章，也未新访旧作者的专业网页。旧A没有提前批准108新space构式，本次当地承担。
- E44原PLACES producer item307仅完整n2_correspondence、n3_rendering_design、actual_uses、exact_current_projection/selection；E45当前A item307完整。E46 exact-P-scope-handoffs物理记录308的full_inherited_P_line、condition_successors、supplement_sources_and_exact_records完整字段；不冒称该大记录或整文件全读。Pilu的宗教回声／语义未知与原有效限制继承。P所列E47 items表未另读，不以表头作文学理由。

E21/E35/E44所用为确切历史原producer.json，不是仅承接reading.json显示；E36/E40历史actual-use亦由准确Git原件读指定记录。全文件hash核验会取回这些必要证据文件字节，但文学声明仅限所列项／行。没有从旧工件的完整依赖数组递归重验每个祖先，未访外部译本或平台目录。

## 自己完成的判断与检查

本人支持五条完整after及426保留，明确采纳四处P说明源标签纠正；对父母魂晶指代、第四／第五级、短追soon、张姓与other two、106竞争选择表达、108space of Tranquil Extinction、Pilu和两侧知识边界作当地判断。它们的可读理由在adjudication.md，不让哈希、段数或reader成功代替。

范围内机械检查仅证明：八base／两interface／P/C八件与指定Git身份；431顺序source-ID／TID对应；原五before与base相同、after及critical锚hash相同；内存只变五个en；其它字段／notes状态不变；三份完整英文加mandatory notes与原P/P2相同；认证源范围及源basis未漂移。当前HEAD在独立别项推进时可前行，本A始终读固定输入；选定直接字节另核与当时当前HEAD相同，不以此改写A固定输入或P/C历史基底。

只写本A四件。本人完整回读三件正文／读域／输入锁，随后首次生成输出根，并完整回读根。冻结前改稿不生成第二候选；冻结后不修改任何旧锁。没有运行全书QA、安装、Git写操作、正式表／收据／状态／continuation更新、外部上传、helper或旧任务通信。止于本片M6 A；不批准全卷，不启动M7。
