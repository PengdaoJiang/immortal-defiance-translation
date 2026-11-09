# C实际阅读范围与方法

真实身份：`/root/integrate_optimized_mainline/review_v04_209_216`，日期2026-11-09。
固定Git基线：`e49ae1726c2e924531c2e592ad5726c57a075361`。P真实身份为`/root/integrate_optimized_mainline/produce_v04_209_216`，P固定基底`ae578869d86c16257ef1e148367c841d44bc300a`。不是继承P的“已读”计数充作C阅读。

## 唯一候选与认证入口

先核P四件准确bytes/SHA，读完整producer-reading.md、changes.json、input-locks.json、output-locks.json。受审候选为固定基线8个完整unit，加P changes.json全部12处完整en after，保留其余691段；C-R1建议不混入这次候选。12before、source绑定、critical文本／SHA和after自身SHA另有界核验。8目标及2接口在P/C基底和实读工作树的相同文件字节均一致。

源入口：H/pinned-source-index-v2.json，539241B，SHA256 9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca；H为repo父目录。实际使用Snapshot(R,固定commit,index_path,index_sha)，再scoped_source.read(snapshot,index_path,index_sha,unit_ids)。源guard Git blobs及各selected range原始bytes/SHA通过入口核实。没有读取完整82MB paragraphs文件，不把source_line当JSONL行号。机器为接口认证整unit chunk，不把未展示的接口其他段算作文学阅读。

## 本片全量逐段与标题

| unit | 段数 | 完整逐段范围 | source_line及题 | 中／英题名 |
| --- | ---: | --- | --- | --- |
| SU-000209 | 103 | SU-000209-P0001–SU-000209-P0103 | 12382–12484；题12381 | 结婴 / Forming a Primordial Infant |
| SU-000210 | 100 | SU-000210-P0001–SU-000210-P0100 | 12488–12587；题12487 | 拿去炼丹 / Take It to Refine Pills |
| SU-000211 | 134 | SU-000211-P0001–SU-000211-P0134 | 12591–12724；题12590 | 离开楚国 / Leaving Chu |
| SU-000212 | 68 | SU-000212-P0001–SU-000212-P0068 | 12728–12795；题12727 | 再遇故人 / Meeting an Old Acquaintance Again |
| SU-000213 | 52 | SU-000213-P0001–SU-000213-P0052 | 12799–12850；题12798 | 收宠 / Taking a Pet |
| SU-000214 | 32 | SU-000214-P0001–SU-000214-P0032 | 12854–12885；题12853 | 蚊兽 / The Mosquito Beast |
| SU-000215 | 103 | SU-000215-P0001–SU-000215-P0103 | 12889–12991；题12888 | 杀人取令 / Killing for a Token |
| SU-000216 | 111 | SU-000216-P0001–SU-000216-P0111 | 12995–13105；题12994 | 赵国所在 / Where Zhao Lies |

合计703段、8题。首轮逐段读完整critical和同位置唯一候选英语，每次同时显示段注presence与完整unit顶层字段，未以命中词、抽样、schema检查或P摘要替代阅读。顺序调用分片：209的1–55、56–103；210的1–28、29–100；211的1–65、66–134；212的1–68；213的1–52；214的1–32；215的1–55、56–103；216的1–38、39–111。相邻片无缺口；先前工具输出如有截断，P材料和notes缺段另行恢复，未把截断当完成。

随后另轮只呈完整候选英语，依209、210、211、212、213、214、215、216顺序连续读完703段。此轮检查对白节奏、视角递进、空间动作主体及揭示先后，不以首轮已见代替。213P49–52、214P1–4和216P67–70还回源复核具体主体／宣武大陆用法；重复阅读不累计新段数。C没有另造读者版全书。

## 接口23段

- SU208P98–107，source_line12369–12378：10段完整critical／当前英语。继承已安装201–208的有效地位，读对应安装说明，但未重开其整片P/C/A。
- SU217P1–13，source_line13109–13121：13段完整critical／当前英语。只判断216结尾接口，不签217整章阅读或通过。
- 新鲜独立源段总数为726，不把两轮703相加当1406个不同段。

## notes与必要直接准件

8个unit.notes均为非空字符串，全部完整阅读；703个segment.notes均missing，逐段显示并核验，无null、空串或其它present。209–211共同notes原件读1–10、53–136行全部本片说明；212原notes与storage-pouch后继完整；213、214、215、216对应原notes完整。原字段历史路径原样保留，不以迁移路径当正文修订。

读AGENTS、当前M6文学生产契约、style-guide、taste-profile完整，以及优化入口契约；Snapshot API、scoped_source与schema只读核对。优化入口文件在P/C之间仅已安装数量／运行进度变动，实读差异，不以它要求重做无变文学资产。

必要命名／文化材料实际读了：SU209有效本地A；SU215本地中文A及完整英语成语A；species/materials/persons的相关原选择、用法和有效A；techniques相关dispositions及A局部；current20261022的selected records与adjudication记录；三书题U088、U141、G14及当前继承；半神、灭遁诛杀阵原行；Darkearth/Lianmo与宣武名干的当前记录。逐文件准确位置在input-locks.json，每条只标我实际显示阅读的范围。当前记录中的actual_uses与use-digest等大数组未重新全文读；原记录里链接到更早稿的指针不等本C递归重读。它们的旧责任和未决按有效A继承。

本C没有重读全部旧SU209／215上游P/C，也不宣称重访它们引用的词典、论文或古籍；未用现成英文小说、平台目录或外部搜索。对于未变旧A不复开评判；本片实际新英文施用仍经703段阅读。inputs未镜像整条历史责任链。

## 回读、输出与未完成

C-R1为213P51一处动作主体澄清；C-P1为216P38/P43四次全书题的斜体未落实。两者不同：前者要求精确局部英语后继，后者需要明确呈现实施处分，不能用pending豁免或直接指定M7。12处P after均获C支持，690个其它保留段无新语义修补要求；这不等于对两处书题的呈现签通过。

本人交付前完整回读counter-review.md、reading-scope.md、input-locks.json，再首次生成output-locks.json并核回输出身份和摘要。只保存此C目录四件，不写正式units、notes、source、状态、receipts、continuation、Git或Drive。没有helper、全书QA、cold、重建或M7。结论只属C，不签A／安装／整卷／M6。
