# SU201—208 完整 A：实际读域与边界

实际 A：`/root/integrate_optimized_mainline/adjudicate_v04_201_208`。固定文学 Snapshot：`e663ec39e005d4ee3a1c79122e0c86a0d5df68e4`。本件不是借用 P/C 的阅读签名。

## 两轮正文

第一轮逐段读取认证 generated critical 与唯一组合英语：SU201 P1—52、202 P1—31、203 P1—69、204 P1—67、205 P1—47、206 P1—51、207 P1—100、208 P1—107，共524段。八个中文题头与英文题名、八 unit notes 完整字符串、每段全部 notes 键存在性均读取。524个 segment.notes 均缺失。组合只在内存施用原16与局部1；不另存完整候选。

初次201/202联合输出有截断，201P34—49完整窄取补读，不把不可见文本计作实读。203—206各章完整输出；207分P1—56与P57—100，208分P1—54与P55—107完整输出。随后第二轮不显示中文，按201/202、203/204、205/206、207、208顺序另行完整英语连续读524段，无缺段。另在核心局部比较202P11与201尸体段、202P12—19，未修改候选。

两端仅200P99—101及209P1—5的完整中文与当前英语，共8段。200/209题名、unit元数据用于定位，不称两章全读或全章接受。认证 reader 按十个单元范围读取索引定域字节，其中接口单元虽返回完整数据，文学阅读只展开上述8段；机器访问未展开的记录不等于实读。总文学源段为532个不同段，完整新任务正文仍只524。

源路径为 `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl` 与 `data/source/history/source-units-8E0A7047DCB2.jsonl`；源索引 `data/editorial/m6/technical-20261106/disaster-runtime-assets-20261111/pinned-source-index-v2.json`，539241 B，SHA256 `9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca`。使用 `scoped_source.read` 和显式上述 Snapshot。source_line 是稳定源字段，不是 JSONL 物理行。完整 source 文件 SHA 与 guard/blob 身份沿认证索引；本人未重哈整源或重建 critical。持久定位使用真正项目 source history 路径及段ID，不以临时 build/manifests 代源。

## 四组16件

以下每组四件全文读完，根锁及其所锁内容核同。不是只看结论或选句：

- original P：`data/editorial/m6/v04/read-201-208-20261106/job-01/` 的 producer-reading.md、changes.json、input-locks.json、output-locks.json。
- whole C：`data/editorial/m6/v04/counter-201-208-20261109/` 的 counter-review.md、reading-scope.md、input-locks.json、output-locks.json。
- local P：`data/editorial/m6/v04/revision-SU202-P11-20261109/` 的 producer-revision.md、changes.json、input-locks.json、output-locks.json。
- local C：`data/editorial/m6/v04/counter-SU202-P11-20261109/` 的 counter-review.md、reading-scope.md、input-locks.json、output-locks.json。

初次原 P changes 末三条及 input-locks 前15项的宽输出不全，分别窄取补读，最后全部16条及54个输入记录和尾部限制完整消费。C与后继输出没有未补的截断。局部 C 的范围明确只是30段双语及20段英语，未把它升级为原16或全片 C。

## 必要规则、生产说明和局部链

全文：现行 AGENTS、translation-production、translation-style-guide、taste-profile、optimized-translation、combined-adjudication 及两个占位示例。示例只是格式，不是证据、接受或签名。读软件工程 skill 以遵守环境/写入边界；本任务不由工程工具判文学。

原 P input-locks.json 的 `/inputs/1`—`/inputs/53` 提供准确原件路径/bytes/SHA与selectors。本轮逐一核同这些现存依赖，实际选择范围如下；历史 reader 原件身份是来源声明，不冒作直接读到已缺旧版。

- `/16`：201 production notes 全文；`/17`：196—204 production notes L1—100、L246—306、L329—387，含本片适用完整说明、r2及声眼后继；`/18`：voice-gaze-repair 全文。L1—100中顺带显示的前章文字不构成新接受，不继续他线 backlog。
- `/19`—`/20`：quasi 英语完整 proposal 与真正 A 全文。
- `/21`—`/25`：Gongsun Tong/Lü Song/apes 的 P1、P2、P3、C、A 全文；`/26`—`/29`：Cheng Ling/Cloud Bells P1、P2、C、A 全文。
- `/30`—`/34`：205说明、206恢复说明、206P35 producer-en、完整英文 proposal、真正 A，全部全文。旧206P35 C临时件未读取，不重建旧树；它的有效处分按实际原 A 继承，未把不可用说成访问权限拒绝。
- `/35`：207—211 production notes L1—54、L134—136；只将207/208适用部分与职责后继用于本片。`/36`—`/38`：三组局部 P/C/A 全文，包括 Cloud Token、Demon-Blood Pill 两载体、Luolin Pill 与全部限制。
- `/39`：items.tsv NOM-000203行；`/40`：rendering-candidates.tsv REND-004471行。平表只定位，不代完整文学理由。
- `/41`：SPECIES retained reading JSON 的 original、source_git_commit、current_producer_confirmation，以及 item_records/9 的完整语义、选择、实际-use范围和定位、有效继承、N2/N3/N4；不展开庞大 source_key_sha256s 数组。`/42`：匹配 A 的 scope、exact_confirmed_producer、item_adjudications/9。真实 reader original SHA 为 ABF97841…，不说新读旧原件。
- `/43` decisions-inherited L20；`/44` species producer-inherited L91、L93、L98—120，特别L115魂能原句和L117后续资格限制；`/45` item-review L18；`/46` species A全文。
- `/47` artifact-naming L228—233、L240、L264、L274—277、L287完整相关行节；`/48` artifacts A L1—23；`/49` ARTIFACTS retained reader 的 original、source_git_commit、current confirmation、item_records/35、37、38、180完整语义/选择/继承/实际-use范围/N4，不展开巨大源键；`/50`匹配 A scope、exact P和相同四项。actual original为875C17D1…，非历史6F8B…。
- `/51` persons inherited-producer L61；`/52`文化 P-BL-producer L123；`/53`P-BL-use-decisions L128—136。这些原段涉及别处的顺带举例不变成新章节读域。

未变文化/命名有效结论、原外访、原作者和未决照原链继承；不是递归重开整M2/M3，也未把当前空索引当无实际用法。完整有效四组P/C与上述必要原件直接读到，本人完成当处实际使用审判。没有读取整页 continuation、其他待办、现成英译或平台目录，也无外部网页访问。

## 身份核验及并行变化

原 P 冻结锁写旧 edb 基线，本人没有以那个不可依赖旧 Git object 作 reader；只读明确现存路径并核其 bytes/SHA，源和目标另由固定 e663 证明。原 P 的旧 AGENTS 6D2C…不等于当前E782…；实际以现行21510 B版为准，并在新输入锁单列，不改旧锁。

四组P/C共16件全部身份核验；8正文及200/209两个接口文件与旧 P 既锁值、固定e663和当前工作树逐字同一。旧 P 其余当前必要输入除明示AGENTS后继外相合。source只验证认证索引绑定和所选字节窗，无整源扫描。组装时17个 before、target、sourceIDs和source_anchors均匹配；非en字段、missing keys、507保留段均不变。

首次预冻核验观察HEAD为5c2ce6a692762d9532bbc56718d93596e4151d0d；并行技术提交不改变本片固定基线，后续不追HEAD重审。技术reader代码版本可推进，其机械适配不是新文学授权；本人没有运行安装prepare或全库QA。当前合同所记V04限制不转嫁为让P伪改格式/锁。

本任务仅新写 adjudication.md、reading-scope.md、input-locks.json、output-locks.json。前三件全文回读、窄核后首次freeze。未写正文、源、旧件、收据、状态、Git、上传或下一阶段；最终根锁只记本人已经完成的实际判断。
