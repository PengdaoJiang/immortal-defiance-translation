# SU-000162-P0057 中文A实读范围

真实裁定者：/root/integrate_optimized_mainline/adjudicate_v03_p57_culture。日期：2026-11-09。固定输入commit：277d0e7223d4a2823f71506c2142ca5037b8e329。本人为本处最终中文adjudicator，不兼P/C；运行上下文与collaboration.list_agents返回同一canonical task_id。

## 完整冻结链

完整阅读同域producer/chinese-proposal.md、source-evidence.json、input-locks.json、output-locks.json，以及counter/counter-review.md、reading-scope.md、input-locks.json、output-locks.json。所读包括P所有外证、13段源摘录、检索失败／不采用记录、六项结论、旧hold说明，以及C全部逐项支持、限定和实际核查记录。八件逐一与指定bytes／SHA256、固定277d Git原件及本地字节核对，原P/C均未修改。

本A绑定准确原件，而非复制完整历史链。P的34d6、C的d338各自来源保留。输入锁全文件读取不表示其列举的所有历史材料都被本A重新打开；本A实际打开的本地依赖仅如下。

## 当地源与必要本地依赖

先全文读取AGENTS.md，后全文读data/governance/schema.md以确认现有责任契约，不写receipt。完整读scripts/optimized_translation/scoped_source.py及mainline_bridge.py的L1–125，确认Snapshot和read实际API；超出Snapshot的接口说明不是文学证据。没有读整份continuation，也没有全史hash查找、重建源或调用全书准入。

使用scoped_source.read(Snapshot(root,277d), index,index_sha,[SU-000162])。受信索引为检出根同级pinned-source-index-v2.json，SHA256为9F66429F65707362A264A8958255D9AB15A64EE0939BA8EFC5A4701690B2A0CA。加载本单元102段及题头，读取源范围72496字节，索引539241字节。本人实际展开连续通读题头与P28–60共33段，不声称全章102段文学实读。source_line不是JSONL物理行号。冻结前再次调用相同有限read，仅做锚点和范围复验，不扩大文学读域。

P57源行8222、critical SHA256为071415AE049553854BFFC67FEAB0284F2D86700D4F0D52491BE2C3B69DA7AFD0。独立展开源文后，P保存的13段逐字段与read返回值核对；C的33段身份亦与本A所读身份一致。选段字节范围、源基guard和实际读段身份见input-locks.json，未保存源文件整包副本。

定点历史依赖：

1. data/editorial/m5/local-20261024/v03i/original-evidence/m3-final-four-repairs-c-20261018/production-notes-SU162.md全文。只据其P57 hold、声源区分和非扩散说明；旁及旧英语称形未用于新英文设计。
2. 同目录input-locks-SU162.json只展开/author_task_id、/source_unit、/local_source_evidence/1；output-locks-SU162.json全文。读取留存领域原件，不追入失效build地址，也不重签旧作者。
3. data/editorial/m5/local-20261028/v03-153-162/production-notes.md只展开L58–68，含P57声源说明及有效未决继承。
4. translation/en/units/SU-000162.json只展开/notes元数据。没有读或审现有英文正文，未打开P43旧A原件；当前notes对P43的陈述仅用于限定它与P57不同范围。

上列完整文件hash用于输入身份，不冒充超出上述行段的文学阅读。独立当地推理载于adjudication.md，不以P/C相同结论或文件核验代替。

## 中文外证实际读法

本A完整实读P source-evidence.json的/governed_payload/external_evidence三项，以及C input-locks.json的/external_evidence_checks和/external_access_log，并对照C反审全文。采用准确保存的外证和C定点重开核对记录，没有为形式再开URL，不声称本A独立访问远端或视觉核验。

- E1，香港教育局《蜀相》参考本，URL https://cd.edb.gov.hk/chi/resource/ncs/download/js_list/JS_shuxiang.pdf 。读P保留的全诗与参考本限制；C记录核读零基页面0、L0–L5。用于诗句文字、作者篇名及尾联语境。
- E2，教育部《國語辭典簡編本》2021“出師”，URL https://dict.concised.moe.edu.tw/dictView.jsp?ID=32528&la=0&powerMode=0 。读P保存的出兵义及杜甫《蜀相》引例，结合C对L43–44两义项的核查记录；不把学徒艺成义移入该诗例。
- E3，人教《高中语文学习任务导引·选择性必修下册·参考答案》，URL https://stkw.pep.com.cn/xzzq/ckda/gyxxrwdy/202309/P020250822429338327062.pdf 。实读所存“蜀相指的是诸葛亮”“功业未竟”“感伤与叹惋”三短引、任务相关摘要及C重开零基页面7、L145–177／页面8开头L179–180的核对记录。以零基页、标题、正文定位，不认证印刷页6。

P/C上述来源访问日期均为2026-11-09；本A读取这些留存证据的日期亦为2026-11-09。本A未下载远端本体，只有准确保存字符串的bytes／hash，不虚构远端PDF或HTML文件身份。P/C截图均未取得可检查图像，不声称视觉核验。失败访问与额外不采用页面只读其保存记录，不作为事实依据。没有查阅英文诗译、《仙逆》既有英译或平台目录。

## 写入、复验及首次冻结

仅写本adjudication目录的adjudication.md、reading-scope.md、input-locks.json、output-locks.json。前三件先全文回读，之后才首次生成输出根锁；根锁再全文回读并复核三件输出、P/C根和必要源／输入边。本人亲自确认精确字节，没有为未判断的英文、其他623段或整项M6发批准。旧hold保持历史原貌，新中文A足以解决本处缺可继承背景处分的依赖，正式接收仍由父任务唯一出口负责。
