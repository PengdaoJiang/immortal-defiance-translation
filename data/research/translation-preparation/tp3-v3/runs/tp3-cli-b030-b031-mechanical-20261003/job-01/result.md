B030、B031机械接稿已完成，未写外部 canonical 文件。两批固定范围都完整显示并与 scope 段数、字符数吻合；候选数分别为 9、7。接稿没有文学复审或正式接受结论。

| 产物 | SHA256 |
| --- | --- |
| [B030覆盖审计](/./build/translation-preparation/tp3-cli-b030-b031-mechanical-20261003/job-01/b030-initial-coverage-audit.json) | `08A379F4030646B526D6A4BB345E3C0F8823E2758D56F02956EECBF6645E9B7B` |
| [B030接稿清单](/./build/translation-preparation/tp3-cli-b030-b031-mechanical-20261003/job-01/b030-cli-ingestion.json) | `06F337BD22D4770487B8B06D8372189E11DEC193CCB6CB8E4198E8E733AD158D` |
| [B031覆盖审计](/./build/translation-preparation/tp3-cli-b030-b031-mechanical-20261003/job-01/b031-initial-coverage-audit.json) | `0B1A652474531BA69C9A0E0C1B5AB11046FA17DB8905C5141E42E65153B3A32D` |
| [B031接稿清单](/./build/translation-preparation/tp3-cli-b030-b031-mechanical-20261003/job-01/b031-cli-ingestion.json) | `8D80EF21376D04A3B76EDEA647CAEFA0023DD85A56BCBB614475975D7884F6BD` |
| [机械接稿说明](/./build/translation-preparation/tp3-cli-b030-b031-mechanical-20261003/job-01/mechanical-intake.md) | `72F3B6E9E58255CAC6D8A3DC5990C86057E6296C180E3B23377A4BBB7BAD005D` |

两份真实生产者身份、终态、请求档位和声明输入哈希均已核对。说明中保留了 B030 审计器误计的一条非读取命令、两批范围外查读，以及 B030 生产记录所称宽查询截断与公开聚合输出未显示可识别截断标记之间的差异；这些查询不用于覆盖或缺失判断。建议的 raw-to-canonical 映射已列出，由主任务另行整理。

另作一项披露：诊断时有一条过宽的命令筛选意外将 command_execution 字段内嵌的生产文本显示在工具输出中。我未据此作文学判断或在交付物中引用；接稿结论仍限于机械核对。