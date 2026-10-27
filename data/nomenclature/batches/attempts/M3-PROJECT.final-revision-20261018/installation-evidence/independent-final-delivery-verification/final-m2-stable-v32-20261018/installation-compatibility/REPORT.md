# M3安装接口兼容候选（未安装）

实际身份：`/root/m3_final_delivery_verification_sol`，GPT-6.1 Sol/xhigh。范围是根2026-10-18第一次标准安装所见的两处现有接口；不是新文学P/C/A或全候选QA。私有候选可交另一独立Sol审核，尚不得据本报告直接宣称M3接受。

## 原因与实物范围

第一次标准assemble已越过M2前置，在候选完整QA、正式表替换之前失败。其完整report未保存，仅首16错误可见。因此本次不是“全QA只有两类错误”的证明。本次直接枚举18当前P的相关接口形状，得到：

- 47项`promotion_representation`（0079=1、ALLUSIONS=5、ARTIFACTS=1、CULTURE=24、OTHER=9、TECHNIQUES=7）均与各自直接`actual_prior_P`同item的完整声明相等，声明作者均为该准确前稿顶层实际P。旧helper把声明的原作者强制等同当前重新确认绑定的CLI P，产生47处身份错误；NOM138的同一未变`conditional_carrier`另产生1处身份错误。不存在采用任意祖先ID集合的需要。
- 0080另273项`proper-name-pinyin-route`没有`justification`字符串，但完整`source_applications`数组与直接锁定前稿相等，保留item/ENPR/source/英文形式/原P、来源实际属性、application/not_claimed/locator等。原代码仅承认字符串，拒绝已审数组。这些记录仍是中文正字法规则的分析应用，不是整名的英文专业正证。

`interface-census.json`逐项保存上述原错误、准确源指针、数组与当前C/A处分；其48条N4错误加273条N2不兼容只代表这两个已定位接口，不代表完整候选错误总数。未重读3355项原文、18包全部文学历史或重新决定译名。

对这些接口，局部回放核定当前P明确未变继承声明、准确前稿字节及实际历史P收据、item/selected REND、完整载体等值、实际现行表及源记录、当前P/C/A输出hash、逐项当前subject/采用处分/指针和真实三身份链。当前C/A承接的是准确当前P及其完整有效旧链；旧CULTURE/OTHER的isolated A仍保原边界，不被技术代码升级。本范围未发现需新文学选择的缺口。C/A理由按实际不同形状阅读核对；机械逐项相等不冒称全篇文学重审。

## 最小候选与拒绝边界

基底正式`novel_pipeline.py`：`E77B7927467D23DC379F0DA365018B20DD37E4DA3C010CD82DCB08D393C1444B`。
私有候选：`candidate/scripts/novel_pipeline.py`，SHA256 `564C2A2EA6C7C198521B5E6A69D4FDF2150497AE17B03B18A2C1DBB767B77094`。

只新增3个局部helper，并在既有`validate_m3_n2n4_batch_artifacts`接入；其余模块AST及4个支持模块字节不变。原N4结构/证据/附件/owner/TERMVAR/FORM校验、M2原hash与guard/reuse合同、现行subject及当前三方收据检查均保留。

旧作者仅在以下条件下可承入：当前实际P明确确认未变继承；同包直接`actual_prior_P`的真实字节hash可达；该前稿绑定实际注册的历史P收据且当前P保其准确不可变责任字段；当前item/REND、完整声明及条件载体等于该前稿。不是旧作者白名单，也不重署原作者。最终还必须通过准确当前P/C/A三身份、hash、subject和逐项明确处分，任一错误均不输出已接受接口映射。

结构化N2仅在上述准确继承基础上接入：每条数组必须真实绑定本item当前唯一approved REND及同英文的verified analytical ENPR、合格中文正字法source及其语言/类型/访问日期，保准确source集合，原P身份一致，并有明确用途、所不主张、定位及访问范围。空数组、任意非空文本数组、身份/ENPR/source移植或无应用说明不予放行。原字符串路径未改，专业英文与attested资格未放宽。

## 实际验证

- 真实执行原31项回归及新增10项协议测试，共41项，0失败、0错误、0跳过；`unit-tests.log/json`记录实际候选模块路径、hash和11.415秒结果。测试是合成小夹具，不是项目收据或M2 proof。
- 新增测试含未知/冒用旧作者、缺少当前继承确认、前稿字节/hash/责任证据/包/item/REND漂移、重算hash后的声明/条件载体更改、缺当前C/A或不采用/同身份、伪造调用者历史收据、空应用证据、source/ENPR/语言/日期/英文/作者移植及重复/标量数组等拒绝情形。
- 同一最终候选对真实47项N4及273项结构化N2作局部接口回放，320项均无接口错误，字段原样保留。实际注册历史3488行加未安装54行只在本目录构造检查夹具；逐链使用标准收据函数，不替正式登记。
- 没有调用真实项目public M2 guard，没有伪造或跨调用复用proof，没有运行真实全候选QA/assemble，也没有修改正式代码、P/C/A、registry、当前15表、M2或gate。

## 交根的边界

根已append的历史86行不得重复append。正式registry仍3488 / `C8EB5A5AD585C3C9D331E3851E5A832A65E5AF6C1838B31A5739202C0DF0B4A2`；54行尚未安装。正式代码仍E77，manifest仍`DCA6017B221DA507038CA48D9E5BF4604111A298CC90069DA62566A946A28B23`、M2仍`4D4DC08565F74F1E07C38214E16FADFD005F968DC0DD60CC5DE67DEEF9DD5418`，gate未变。

请先由另一路独立Sol审准确补丁及测试，只有根可正式合并。之后仍对原锁定54行和数据调用标准assemble，保存真实完整candidate report；若有其他真实错误须按实际报告另行定位。本报告不预签该未来调用、PROJECT或M3完成。

复现：依次执行本目录`run_tests.py`、`verify_actual_interfaces.py`、`freeze_compatibility.py`；前两者仅写本目录，最后一项核正式保护锁及代码改动边界并生成补丁和input/output locks。原始错误形状由`diagnose_interfaces.py`在E77基底下枚举。可复用既已冻的稳定报告与final-installation-delta报告，不重跑未变核验。
