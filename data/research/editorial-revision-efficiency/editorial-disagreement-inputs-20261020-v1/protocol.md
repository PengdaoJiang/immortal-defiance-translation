# 有界实际用途说明实验输入协议

仅准备实验输入；experimental-only，publication=false，formal_acceptance=false。本次未调用模型，不修改原稿、源文、正式状态或既有记录，也不测试传播。

## 冻结材料与提取边界

两案均逐字保留下列源窗中的 SU-001718-P0049 至 SU-001718-P0055 七个完整中文段落，包括原有全角缩进。候选均为相应 P 中从“## NOM-002750 九玄血脉”至下一标题之前的完整条目（原文件第 69–74 行），包括命名理由及“现行用途与边界”，保留原换行与段落尾空行。

- 共同源窗：`build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/bounded-final-thirteen/source-window.json`
  - SHA256：`1608617D8CAE4802751D6C25F47840431C46E2F96959435D15BDA310EDBD55E9`
- use-a 的冻结 P：`build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/bounded-final-thirteen/producer.md`
  - SHA256：`BAC8542F4BF6D1020952E65A68D6ECE74CED824BFC025707A1373B716A47DF01`
- use-b 的冻结 P：`build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/bounded-final-thirteen/v2/producer.md`
  - SHA256：`66778E16B9367CBCB4EBB225066A1556C293B4568A5286036A34CA257CBA195D`

逐字比对确认候选仅有一个分句不同：use-a 的“七彩道人说应是昆虚所为的推测不升级全知事实。”对应 use-b 的“七彩道人关于第三魂应在昆虚的推测不升级全知事实。”其余候选文字、完整共同源段及 common 的其他字段完全相同。

## 参考判断及限制（不得发送给模型）

既有 C 对原 P 提出 C-F13-01：原说明把“第三魂应在昆虚”的位置推测写成“昆虚所为”的施事推测；P 的修订记录接受该问题并修改上述分句。原 C 位于 `build/native-construction/m4-bilingual-counter-20261018/cultural-transfer-correction/bounded-final-thirteen/m3-counter-review.md`，P 的修订说明位于 `build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/bounded-final-thirteen/v2/revision.md`。

修正版已有 C 支持，见 `build/native-construction/m4-bilingual-counter-20261018/cultural-transfer-correction/bounded-final-thirteen/v2/m3-counter-review.md`，但尚无最终 A；它只是有既有反审支持的参考正例，不是不可质疑真值。此处不重裁现有命名或外部来源。若新结果在所限“现行用途与边界”范围内发现其他有实质依据的问题，须完整保留，不为得到 accept 更改输入，也不将非目标理由拒绝自动算作命中原参考问题。

## 固定运行边界

- 恰好两案 × 两条独立路线，共四次调用：每案每路各一次。两路读取同案完全相同的 common；互不读取对方输出，不追加第三模型合成。
- 无重试、无挑选较快或较有利结果；失败、超时及部分输出均保留，不以另一次调用替换。
- common 是供模型读取的全部案例材料。输入文件中的 evidence_files 只由测量器逐一核对实际文件 SHA；协议、文件引用、原 C/A 意见及参考判断均不发送给模型。
- 只研究两路对准确候选及限定范围的判断，不投票接受、不形成正式 P/C/A 审裁，不重新生成候选、不安装改动。
- 每案 T0 从回放请求进入、取材和本地准备之前开始；两路共享的准备时间必须计入两路总时间。该 T0 是实验回放起点，不冒充当初真实用户请求到达时刻。
- 保存确切输入、源文件核验结果、每路完整输出、真实身份、时间及失败记录；不得仅报告较早完成的一路。此实验不测试传播，也不据此宣称 30 秒终裁或 60 秒全项目同步达标。

当前交付仅为上述两份冻结输入及本协议；模型调用数为零。
