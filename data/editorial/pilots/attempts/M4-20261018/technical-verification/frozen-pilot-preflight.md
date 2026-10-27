# 冻结完整 P 的早期技术检查

核验者 `/root/m3_final_delivery_verification_sol`，GPT-6.1 Sol／xhigh。仅本次固定P，不是最终P/C/A＋style组合验收或文学判断。

准确候选：`data/editorial/pilots/attempts/M4-20261018/pilot-candidate.json`，SHA256 `F7FEB0D16F64F54AC13D74072FD9E115F6F1F308E91392B34E289B131D0C4C72`。

## 实际结果

- 已调用现有 `_current_corpus_for_assembly` 与 `validate_pilot_approval`；entry=True继承已接受M3，不重跑M3／nomenclature。标准完整报告为valid=true，7样本、49 target segments，errors=[]。候选为in-progress，七样本全draft；complete=false，approved_categories=[]，P/C/A引用均未登记在候选中，receipt_chain_accepted=false。
- 七类声明、各源段及target顺序、49段精确一次覆盖另行核同；标准函数核七单位源hash，当前生成定本为D9A4BA1E…31F005A，49个段hash也均匹配冻结QA清单。没有评价英文意义或效果。
- 标准重算subject为`5C9CAACE96C9D36DAA8A3FC000682302233F762FD7E1F68C00F60A622FE5AAB8`，与P dossier、input manifest和QA记录一致。
- 12件从原build到本次归档目录均原字节、hash及大小一致；envelope原名`output-locks.json`与归档名`producer-output-locks.json`亦一致。45项P输入及其中13份既有归档全部匹配，无漏件或差异。正式docs中的guide／taste／TP5目标不被误当作已安装。
- 暂存RCP-20261018-7301的真实canonical task_id、producer／M4／PROJECT-M4-PILOT／full-context／completed、冻结时刻均与锁定P一致。input_sha256准确指向E5BB67CB…F00AF的manifest，output_sha256准确指向E41C9258…5BF9E的dossier，并由现有函数链接同一subject。
- 正式registry仍3563行未改；仅在本目录生成3564行临时合并稿。其标准收据校验、producer引用校验、内存P-only元数据绑定均零错误；metadata绑定前后subject不变，C/A与接受链仍为false。没有改冻结候选的null收据字段，也没有正式append。

## 指南及 TP5 绑定

控制的style hash准确绑定新guide候选`65207270…95F81C`；taste候选`0C788529…20F01A`亦由P输入锁及dossier绑定。正式guide仍为旧`0FF930DA…D48B1B`，正式taste仍为旧`A06D7D3C…80F2BD`，未替换。

标准函数对in-progress不执行approved-only的“正式guide当前hash”比较；本次另核了候选guide准确字节。因此此次valid不是指南已安装或style已接受的证明，最终实际组合仍须验证其精确安装与独立链。

TP5 outcome的CAFB43ED…F348B、comparison的B610B780…182045及其locks的C3007668…79BBE均准确存在、锁同，并与控制notes中的hash／路径及P manifest绑定。只核引用与字节，不裁定TP5文学结论。

完整标准报告、额外检查、全部错误列表（本次为空）及实际边界保存在`frozen-pilot-preflight.json`；82项实际输入另锁。未运行全build／nomenclature／install／publicguard，未声称另跑完整JSON Schema引擎，未写新脚本、正式文件或任何输入，未派生助手或向其他助手投递。本目录先前撤回预检／35＋2归档结果保持原样。
