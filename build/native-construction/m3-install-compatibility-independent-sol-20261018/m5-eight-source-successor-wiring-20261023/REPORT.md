# 八源修：源见证与 M1 最少接线私有候选

责任 `/root/m3_install_compatibility_independent_sol`，GPT-6.1 Sol／xhigh／ordinary。已交可独立代码复核的私有差分；**不是完整源安装器，不是八源修已安装，也未接通 M2/M3 跨源接受。** 正式代码／源／账本／收据／控制／Git均未写。

## 准确基底与复用

正式raw基底1FE6718045DB56B89AFBC4A75BAE386A8780EC3CC2C035CB2FB68EF20375F94C，LF F02E5BBC8C9220C90A73B5067CA598633F99DE08ACB1AC66CBEA25819AE084E5。candidate_loader.py仅从该准确基底和原两部件重建内存源码，未再复制完整源码。候选LF **4829CD4CA250BE8671A3B90D36990BE37F759B618A7911CD0F33DA56F85573C4**；candidate.patch **487E288C5B3C51FC71195E242EAA7D402B019D1C60A6ECC26DF3BB1E54534B8F**。

复用实际八源物化C035FE0C…79AE、新critical B180D646…DD8C0及此前独立技术E0B92C33…5558，不改任何旧冻件。旧critical D9A4…005A已有不可变原件：`build/cli-construction/m3-frozen-delivery-and-source-20261011-do/job-02/candidate/candidate-build/zh-critical.txt`，本次实际核hash相符，不新复制源树。

## 本次实际接线

只新增原两纯部件及一个源/M1预检函数，原有定义仅改现成 `validate_m1_alignment_batch_artifacts`、`validate_chinese_alignment`、`assemble_m1_alignment_ledger` 三处。现有M3原件绑定/current_view/未变跳写、刚接入的41载体兼容及所有M2/M3/M4定义均同AST。

现成M1校验／装配函数新增可选 `source_inputs=(materialization_results_path, reviewed_append_path, immutable_prior_critical_path)`，是三条现有工件的运行时定位，不是新dossier字段或接受布尔。默认None保持原路。三路径必须存在且在本checkout内；现CLI `m1-assemble` 未增加参数，不能宣称裸CLI已能直接安装此源后继。

预检逐一要求四包当前真实、互异P/C/A及其完整subject、canonical input、实际P身份/context、全部scope/issue/处分；不能用旧已接受四链顶替新主体。准确前代P必须真实登记、锁定旧input。四包对四账本前后hash必须一致；433旧patch／全头不改，三个TSV原字节前缀不动，各准确加八行并对位八issue／五scope／八typo源行。仅允许已裁八条单行替换。

真正链成立后，候选才调用现有纯 `read_and_validate_baseline`、`apply_patches`（仅配置其已有patches_path）、`segment_corpus` 复算准确前后源：基线不变、旧新critical字节相合、当前corpus完全相同、分包不变、scope差分仅五单元。没有run_build或新源处理引擎。此完整正向预检当前尚未运行，见下项真实缺链边界。

预检生成一次调用域内的重构能力，普通artifact校验不接受任意函数／布尔作为回退。未变包仅把四新ledger锁恢复为准确旧锁，仍须命中真实旧P/receipt input及原已接受链，scope／邻域／段hash／patch ID不许漂移；四变化包禁止走此回退，必须通过其真实新链。装配末尾仍按现成M1 validator重验，没有新协调服务或事务框架。

## 实测及当前实际缺口

9个局部测试方法通过，0失败／错误，详见tests.log。实际测试范围：四真实P与原prepared的46scope／四canonical主体同值；真实旧V01-02无delta普通artifact校验通过；四锁重构代数分支命中该原链；邻域／段／scope／账本／变化包拒绝；三个真实TSV前缀和八追加行通过，错旧字节／缺行／错issue／错scope拒绝；任意回调／错路径拒绝；旧已接受四链不能冒新源责任。实际当前registry未登记四包新接受链时，两个现成M1入口均在源处理及写前拒绝。

两个开发期问题在冻结前修正并重跑：TSV负例的AST夹具初取空区间；已改正确边界。随后“旧链不得冒新链”用例暴露旧API仅返回A号，不含P/C号；候选已沿真实A→C→P边解析，不再假定返回字段。未把这些失败写成已通过的旧冻件。

根在本轮末通知四份真实M1 A已冻结；本人完整读其可读A（8FBDBAED…B6132）与输出锁BDCCF7AD…4E29A。A明确保SU5／55／60未决、41未变责任及NOM103/FORM266/2029后续消费边界。但四A号／正式归档／候选registry尚未到件，未自编任何号或把它模拟为已注册。故上述实际缺链负例仍正确；不是说文学A尚未完成。**真实四新链的正向完整预检及其新源/拓扑重现仍待准确登记候选后做短后继补验，不能用当前分支单测宣称它通过。**此前真实全源机械物化结果直接引用，不重复全源扫描或全文学阅读。

## M2/M3 边界与下一实际输入

`_m2_signed_successor_inputs`、`_m2_accepted_successor_evidence`、`_m3_inherited_m2_input_sha256`、`_m3_verify_unchanged_m2_dependencies`及M2事务整个定义未改；严格24 predecessor仍24。没有删除同源条件或添加跨源accept开关，没有把源/M1工件塞进24集合。

接下来的真正新M2 P仍用现成input_manifest／candidate_output_locks，通过已有锁文件引用带旧新critical、四账本及四包真实新链/未变原链、原M2 snapshot与本次两处当地处分。24前态要由P1在实际稳定窗口锁定，不复用本轮并行M3安装前的registry/gate冒作未来前态。具体当地理由及准确旧链/源段见LITERARY-HANDOFF.md和literary-interfaces.json；不是3355项重审要求。M2/M3跨源接线与M4源继承不在本候选中假闭合。

源任务保护的baseline、四正式账本、zh-review、formal critical与正式脚本在交接前仍准确旧字节，见source-state.json。并行三既有安装是根的真实变动：本轮后段读取到ART7584—86／registry3632；不把该合法变化冒称技术写入或原全局状态零漂移。输入锁记录真实观察，不将其当八源未来安装的永久前态。

复现：`python <本目录>/candidate_loader.py`与`python <本目录>/targeted_checks.py`；只写本目录diff／日志。没有guard、全QA、assemble、正式build、源写入或Git。冻结后交根／不同技术者复核，安全停止，不等待或伪造剩余实际链。
