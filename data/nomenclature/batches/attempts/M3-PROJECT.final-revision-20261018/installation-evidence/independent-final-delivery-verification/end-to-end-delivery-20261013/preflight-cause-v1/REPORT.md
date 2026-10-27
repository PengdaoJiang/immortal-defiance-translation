# all-scopes-v4 候选预检的M2继承接口：独立原因核验

2026-10-13。真实核验身份 `/root/m3_final_delivery_verification_sol`，GPT-6.1 Sol/xhigh。此为端到端交付工作中的只读技术分段，不是修复、M2重新签署、文学P/C/A或3355项最终传递通过。原5645错误完整保存在受审报告，没有删除或回填收据。

## 已证实的具体因果

受审预检锁 `5A4AD624C343790D34390F604434A8D7B24406539644B9B966B55BB129F90227`；候选all-scopes-v4锁 `A9B782508496AB0419136C4CE56C0CD56E8387369DBFD7146B8D59FABA64838C`；现行pipeline锁 `C1C084B790F4A75990EFA5B9AAC39B3918BD85D989605A63E6317FBB35F87750`。从实际正式/候选表和原screening member反算，不以合成者解释作结论。

- 106处projection drift：现行 `_m2_external_inherited_member_projection` 将NAME全schema（仅排review_receipt_id）纳入旧M2指纹。106个原正式projection均精确等于原accepted member hash；候选不等。仅在内存恢复NAME的pinyin_form/recommended_strategy/status三列，全部恢复原指纹；每个projection的claims、sources、中文解释、notes和其余非NAME子投影均无差。全NAME差异772行，仅上述三列：270拼音、378策略、772状态。
- 另103处membership differs不是上述106的重复：member原锁NAME IDs为空，正式表当前reviewed/approved IDs亦为空；候选把各项proposed NAME变为approved，使状态筛选新增成员。103个完整原/现NAME行在检查附件保留。这个成员状态过滤同样是M3字段进入旧M2继承路径的接口。
- 两类合计209组/209项在当前函数因errors返回空membership（代码7237附近），把required 1277项的有效继承从1277降至1068。按现行7952—7975的实际required/reference选择逻辑反算，候选N1-required为209项，隔离恢复这209组时为0；候选relevant旧M2批107个，诊断恢复时为0。原107个unknown receipt错误的批ID与这107个扩入批完全相等，差集为空；不是新丢107份档。直接引用分类亦按现行分组attachment减法核算，本件没有额外reference批扩张。DOS-000021正式/候选全列相同。
- 15个“Chinese source资格”错误全部原claim/source行与正式表相同：lineage=uncertain，来源实际tier=authoritative-reference、authority=institutional、language=zh，本身满足代码的source资格三项。当前错误由209项继承失效使这些claim退出inherited_claim_ids，触发9156附近的uncertain且未继承分支，虽错误文字称source资格。15个claim均落在已复现失效组；未将uncertain改成正结论。

代表NOM-001632 / NAME-000886（M2-SCREEN-M391-0027）：正式与候选唯二差为pinyin空→Li Guang、reviewed→approved；中文/notes等全同。原指纹及内存控制值均 `448CDCEBAB8F556CA195996A82C1720B24B5EDFA20BA12B3F23ECA5A3F522A25`，候选为 `344381A26A7AEE984ABB02A67BE7D3779CB38C22219D9C5482930C71BC9D95D6`。103类代表NOM-000481 / NAME-001040：原锁成员[]，proposed→approved后候选成员[NAME-001040]。

## 保持不变与未声称

3355个实际active item的公开M2 subject逐项正式/候选相等；chinese-origins全表相同；正式822条source逐行相同，候选另增15条M3 source不是原行漂移。本轮没有重跑完整M2 guard，正式guard已通过沿主任务实际证据继承，不能把本内存隔离试验当guard复用proof。

原错误按16个准确类别计数见mechanical-cause-checks.json。上述复现解释209个screening错误、107批回流及15个uncertain资格报错的原因，不宣称解释/消除全部5645。394 NAME策略空/81拼音空、273 English source资格及真实P/C/A待签等仍各按有效责任处理，不能改source language、伪造旧receipt或放松中文/notes/claim/source/limit校验。原DOS-008004已知notes差分与英文变体可表示性不在此次原因分段内。

技术修正候选由主任务另派通道准备，本通道未写或改正式pipeline。后续需保持原M2 hash合同和严格中文变化检测，受控历史M2视图须安装后仍可定位；此报告不预批未交来的实现。

## 复现与阅读边界

执行 `python -X utf8 build/native-construction/m3-final-delivery-verification-sol-20261013/end-to-end-delivery-20261013/preflight-cause-v1/verify_preflight_cause.py`。读取精确锁下的结构化报告、正式/候选相关表、原member和现行实际函数；大报告由结构化解析聚类，没有声称逐字阅读17MB错误报告或重读全部旧文学链。所有106/103的字段级证据及15个claim源记录可重现。输入锁记录此次准确依赖，输出冻结后重跑只断言相同。没有改底本、中文补丁、正式表、历史原件或收据。

18包/全实际用法与20退役完整有效传递核验仍在进行。本分段不替代ABILITIES及其余包的源→当前内层核验；组织1011旧R1与AO后继整类漏传另按真实有效链处理。M1/M2已通过，M3未通过，M4不授权。
