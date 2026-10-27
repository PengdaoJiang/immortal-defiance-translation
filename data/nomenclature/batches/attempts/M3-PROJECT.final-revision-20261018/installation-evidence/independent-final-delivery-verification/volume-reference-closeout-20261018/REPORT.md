# 卷统计参考值窄核验

`/root/m3_final_delivery_verification_sol`，GPT-6.1 Sol/xhigh，2026-10-18。

实际调用既有`_current_corpus_for_assembly`和`validate_translation_volume_plan`：13行只有一错，第12行/TR-V11的`zh_characters_reference`应为544717，现为544715。全部13行真实期望见`RESULT.json`；其余单元、段落数、首末单元、边界、顺序及原文不变。

仅在内存把该单元格改为544717后，13行所有期望字段均匹配。既有`translation_volume_plan_contract_sha256`明确排除此派生统计字段；原表及内存后继的合同投影均为gate准确锁定的：

`6D01CA20A2742A407857972F539582F9440EC2804926C258D06963C401940838`

保持全部原字节和换行、只改该格的内存后继TSV预期SHA256：

`CE22FCE3EE308EC62FB358945832874B067641452746AC37E6AE99B84FC895F9`

当前表仍为430FE60C…，critical仍D9A4BA1E…，immutable baseline仍0C71420F…。registry3563行、M3快照7B2F5B84…、gate162264B8…及M3 true均原样；本轮仅核其字节/状态保全，不重复M3文学或完整QA。

未写正式或私有后继TSV，未新增脚本、收据、文学判断，未运行guard、完整命名QA、安装或run_build。根可只修上述统计单元格并保留03:26:34Z第一次构建失败记录，再按既有流程重跑最终构建。本核验不预称该未来构建成功，也不扩展到M4。
