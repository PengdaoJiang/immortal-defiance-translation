# SU-000162-P0057 C实读范围

作者：/root/integrate_optimized_mainline/review_v03_p57_culture。日期：2026-11-09。真实角色为中文counter-reviewer，不兼任P或A。

## 直接锁链及本地读取

完整阅读同域producer/chinese-proposal.md、source-evidence.json、input-locks.json和output-locks.json。四件逐一与父任务交付hash及固定d338578f2f5efbae251565599d49ce404cf8ec08的Git字节相同。P提案及保存的中文外证、失败访问说明、13段源摘录、六项结论和全部限域均在阅读范围内；不继承其未展开的历史读域。

先完整读本库AGENTS.md。查看scripts/optimized_translation/scoped_source.py全文以及mainline_bridge.py中Snapshot实际接口（L38–74；同次输出延伸L76–123，非本C文学输入）。实际调用read，不调用build、qa或全书准入。

独立使用scoped_source.read(Snapshot(root, d338578f2f5efbae251565599d49ce404cf8ec08), index, index_sha, [SU-000162])，索引为检出根同级pinned-source-index-v2.json，受信SHA256为9F66429F65707362A264A8958255D9AB15A64EE0939BA8EFC5A4701690B2A0CA。初读与冻结前核对使用两次相同选段读取，每次加载本单元102段、题头，每次读取源字节72496，索引539241字节。本人实际展开通读题头与P28–60，共33段；未声称全章102段文学实读。源行不是JSONL物理行号。没有重建索引、全源扫描或全史反查。

P57源行8222，critical SHA256为071415AE049553854BFFC67FEAB0284F2D86700D4F0D52491BE2C3B69DA7AFD0。P保存的13个源段逐字段核对独立read返回值，全部相同；C判断并非仅复述P的源摘录。输入锁列出选段字节范围及33段实读身份。

定点本地依赖：

1. data/editorial/m5/local-20261024/v03i/original-evidence/m3-final-four-repairs-c-20261018/production-notes-SU162.md全文。仅以其中P57 hold、声源边界和非扩散说明为本次判断依据。顺带可见的旧英文称形不用于设计候选。
2. 同目录input-locks-SU162.json仅展开/author_task_id、/source_unit、/local_source_evidence/1；同目录output-locks-SU162.json全文。读取准确领域原件，不复活锁内旧build地址，不重签原作者。
3. data/editorial/m5/local-20261028/v03-153-162/production-notes.md仅展开L58–68当前SU162说明；全文件字节锁定不等于全文文学阅读。
4. translation/en/units/SU-000162.json仅展开/notes元数据指针；英文正文不是本C输入判断材料，没有进行英文审读或候选设计。

输入锁同时记录上述准确文件在d338的字节身份。P仍以自己的34d6原基为历史来源；本C验证直接消费的旧hold原件、当前说明及源范围内容未变，而不将P改签成d338作者。

## 独立外部核查

为核对原诗引用、词义分项及P对教学解释的摘要，本C于2026-11-09直接用web open重开以下三项已明确URL，未作扩大搜索：

- E1：https://cd.edb.gov.hk/chi/resource/ncs/download/js_list/JS_shuxiang.pdf 。实际读1页PDF抽取文本L0–L5，含版本自限、题署及全诗。P的/governed_payload/external_evidence/0引文一致，特别是尾联上句。未把官方提供的参考本称作校勘定本。
- E2：https://dict.concised.moe.edu.tw/dictView.jsp?ID=32528&la=0&powerMode=0 。实际核词头与L43–44两条释义及例句；第一义出兵下引杜甫《蜀相》，第二义为学徒艺成。P保存的/governed_payload/external_evidence/1短引准确，第二义不能置换此诗例。
- E3：https://stkw.pep.com.cn/xzzq/ckda/gyxxrwdy/202309/P020250822429338327062.pdf 。实际阅读零基PDF页面7的L145–177《蜀相》内容把握及手法鉴赏，以及页面8开头L179–180；以L147、L162–166及L173–174核对P的三短引和摘要。正文确实将蜀相指为诸葛亮，将目标句释为出兵伐魏未胜而病死军中，并论未竟惋惜。没有把它写成关于小说作者动机的材料。

web open一并返回E3邻页其他教学内容；这不是本C新研究范围，没有消费为结论，也未保存整份教辅。必要原字短引已准确保存在P的source-evidence.json；本C通过该文件字节身份及JSON指针绑定，不另造完整原件副本。远端PDF／HTML本体没有下载，故不声称取得其原文件SHA或bytes。输入锁中的外证引文hash仅为保存字符串身份。

本C另请求E3零基页面7截图，工具只返回ImageDisplayed文本标记，未返回可检查图像载荷。故不宣称视觉核验，也不裁定其印刷页码。成功打开的PDF抽取正文和明确段落定位足以完成本次语义核查。

未重试P失败的澳门及智慧教育平台地址，未独立访问P未采用的识典古籍／中文精读页；对这些条目只读取P已保存的访问说明。未读英文诗译、既有《仙逆》英译或平台目录。

## 写入与冻结边界

只新增本目录counter-review.md、reading-scope.md、input-locks.json、output-locks.json。没有写正式资产、旧hold、原P、源文、译文、台账、status、continuation、Git或Drive；没有派生helper或分配正式ID。

前三件全文回读后才首次生成输出锁，输出锁再全文回读并复验。文件身份检查负责说明读到哪一件，不替代上份counter-review.md的独立文学判断。所有结论限P57中文文化范围，A与实际英文处理均未完成。
