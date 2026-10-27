# 实际访问与时刻

输入消费开始计时 UTC：`2026-10-18T04:37:21.6561543Z`。这是读取根规则及共同说明后、展开准备包前的首个实测时刻，不冒充更早的 CLI 启动时刻；请求启动与总时长由宿主日志保存。

最终冻结 UTC：`2026-10-18T04:45:41.1588938Z`（本次冻结声明的实测时刻；三个产物统一绑定于 output-locks.json）。

仅本 job 自有文件通过 `apply_patch` 写入。未修改输入、他人稿、正式表、原小说或宿主管理文件；未调用助手、联系其他任务、建立服务或协调任务。

## 已执行的阅读与核验

1. 完整读取根 `./AGENTS.md` 与 `data/cli-construction/m4-tp5-20261018/common-consumer.md` 各一次。使用用户已给的当前执行入口，不另读接续整页或调度历史。
2. 完整读取共同包的 `paired-input-locks.json`、`naming-paired.md`、`common-style.md`；读取 `source-paired.md` 三个完整源单位。第一次合批输出发生显示截断，随后对 PILOT-005／006 完整重读，最终完整中文阅读范围为 SU-000268-P0001—P0071、SU-000799-P0001—P0052、SU-000237-P0001—P0042，共 165 个不重复段（含授权正文 21 段）。源包 165 段另与当前 `paragraphs.jsonl` 的 `zh_critical` 逐段比较，一致；没有把 hash 读取当作全文阅读。
3. 对 paired 锁列出的全部 5 个包文件及 34 个 source_dependencies 做原字节 SHA256／字节数校验，全部相符。其中包括历史示例所在风格原件的原字节 hash，但没有打开其正文；所读风格正文仅为去示例的共同摘录。当前 `zh-critical.txt` hash 为 `D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A`。
4. 读取 `data/nomenclature/manifest.json`；定位并核验当前 `data/editorial/m3-english-naming-snapshot.json`，hash 为 `7B2F5B84A5A0041F13EDBBB6D93DF170180FD63E6FC3E20D3E82333572B24CE8`。一次 `rg --files` 在 data 内列过快照与 M3 文件名，未打开列出的历史快照、其他阶段快照或 pilot 文件。
5. `paired-naming-locators.json` 用于定位 item／owner、accepted DOS、approved REND、P pointer、selection、当前继承与 actual_uses。按 JSON 字段提取相关条款，未声称完整文学阅读该文件所有嵌入载荷；若整段输出被截断，后续仅补取任务有关字段。空 source-key 列表没有被解释成无用法。
6. 对 `items.tsv`／`rendering-candidates.tsv` 做正文中文表层的程序扫描并阅读命中结果；`dossiers.tsv` 定点查三项摘录缺口。正文新增读取的现行对象为 NOM-001987、NOM-002054、NOM-002162。不是重新盘点、重审 M2 或外推所有字符串命中为命名。正式表首行另用于确认字段。
7. 直接打开当前八包 P JSON，定点读 notes.md 所列 15 项的选名、系统接口及相关实际用法字段；同样定点读当前八包 C/A 的这 15 项处分、理由与指针。WANGLIN／MEASURES 用 20261018 promotion 后继，其他六包用 20261015 final-m2 后继。当前文件的 hash 已在共同锁中核验。没有宣称重读这八包全文或重新行使终裁。
8. 普通 M2 依赖：完整读 `data/nomenclature/batches/M2-N1-0109.m2-repair-20260828.producer.json` 中 NOM-002162 的单项记录，包括小说义、构形、反例、不确定性及外证处分。使用其中已接受结论；没有重访辞典或《西游记》，不把继承的访问日期写成本次访问日期。

## 实际补读的受控用法

以下均因当前 M3 P 直接继承的明确依赖而访问，不是访问 TP 材料池或历史 pilot。

- `data/nomenclature/batches/attempts/M3-N2N4-20261011-CULTURE.final-20261013/actual-use-current.jsonl`：定点展开轮回、元神、仙力、凡人、肉身、无根水的 current projection／P 选择与限制。完整可见的选择载荷为行 223、239、265、322、335、344；定位时同时读到首锚行 17、59、116、129、138，以及元神首个跨项实际用法的部分载荷（702 章身体毁坏与元神化龙界面）。后者仅用于确认层次，不写入本片段。该大载荷显示截断，未计为完整阅读。
- `.../M3-N2N4-20261011-OTHER.final-20261013/actual-use-current.jsonl`：行 13、188，完整读封纹的源锚与主选／复数／绘入构式，未采用被舍弃的 Seal Rune。
- `.../M3-N2N4-20261011-MEASURES.final-m2-20261015/actual-use-current.jsonl`：定位当前用法结构，读取首个寸／丈载荷时看到了 1265P20 穿入总深及 377P30 非计量成语，二者不用于本段。按 SU-000799 检索该层无命中后，沿实际 `inherited_maps` 找到有效六张 map；全部六文件核锁，仅把与 P0045／P0047／P0049 相关的三行作为本段用法阅读全文。
- 六张 map 为 `build/cli-construction/m3-measures-uses-resume-20261007-c/job-01/02/use-map.jsonl` 与 `build/cli-construction/m3-lengths-four-way-resume-20261007-k/job-01/02/03/04/use-map.jsonl`。真正读出的目标行仅后一组 job-02 的 299—301；其余文件是字节核验与程序筛选，不是逐行文学阅读。
- MEASURES 当前 P 的 source-bindings 定位时同时读到 1567P29／1969P3 的当前源记录及局部未决边界；它们不是本段问题，不迁移译法或重开未决。`current-source-bindings-and-limits.json` 仅读结构键。
- `build/cli-construction/m3-wanglin-measures-complete-producer-20261007-aa/job-02/producer.md`：1—42 行，量名表、单复数和连字符、继承优先级及所带原责任说明；其旧源版本不替换当前中文。
- `build/cli-construction/m3-techniques-cultural-producers-20261007-bl/job-02/use-decisions.md`：128—136 行，读取无根水所处的受控分类及邻近限制。邻行其他词族未带入本稿。
- `build/cli-construction/m3-three-natural-packages-producer-20261007-w/job-03/artifact-naming.md`：390—400 行，封仙印主选、与碎仙印表层并存的边界及邻项接口。
- `build/cli-construction/m3-resume-natural-producers-20261007-ay/job-03/artifact-naming.md`：308—321 行，蛟龙木雕的形态、指称及邻项。没有用邻项拼装本稿英语。
- `data/nomenclature/batches/attempts/M3-abilities-20261007-complete/counter-item-review.md`：1—11 行，神通总本领／一次显能及紧邻术语区分。当前选名处分由当前 P/C/A 承接，旧 C 的建议本身未被当作本次接受。

这些输出含若干与本次无关的邻项或来源说明；均只按依赖访问的实际范围记录，没有把它们算成全书连续新读。准备包三个单位之外没有主动扩大中文场景；中文首锚与上述少量源记录属于命名依赖阅读。正式翻译仍只以当前 manifest 的 21 段为源。

## 条件、外部资料与计量口径

未额外检索或读取 TP1—TP4 材料池、准备摘要、消费答案、比较结论或实验档案；当前 M2/M3 中既已融入的结论正常继承，没有剥离。未读本轮其他消费者／检查者／集合生产者输出。未打开历史 pilot 英文、旧 style/taste 示例、pilot-approval.json、pilots 目录或 m4-before-restart 历史目录。

普通外部网站访问次数为 0。本次没有需要另立的外部文化结论；沿用当前已接受的研究边界与小说连续语境，未用既有英文版、小说站、平台目录或粉丝词表。

命令常一次读取多文件或提取多字段；调用数不能代表资料份数或完整阅读次数。本记录使用“完整连续中文段／定点条款／程序核验”三种实际范围，不估分案 token、净节省或材料因果收益。显示截断和重读亦如上列明。宿主独立保存总 usage 与时长，不能将总耗时直接归因于有无材料。

## 自校与冻结

完成三组中文—英文逐段并排自校；本轮自有未冻结稿修订了 P0044 时间关系、P0045 temple 指代、P0048 封纹所在物的指代。随后检查 JSON 精确字段、21 段预期覆盖、唯一目标 ID、无范围外源段、非空英文和相关 canonical 拼写。检查只约束本地草稿，不替代项目 pipeline、正式 QA 或独立 C/A；未运行会写正式产物的全项目构建。

最终内容与 SHA256 由同目录 `output-locks.json` 绑定。冻结后不再改写三份产物；本任务无未结上游阻断，不声称已获批准。
