# M1-V13-07 有限后继P：域内字节核验与冻结确认

确认人是本件实际生产任务 `/root/resolve_source_2073_p`。确认时间：2026-11-04T09:23:58Z。拟P收据ID：`RCP-20261104-4101`。

本人已在正式仓逐字节读取并与本人临时定稿原件比较以下五件，全部完全相同。不是只核文件名或转述技术方结论。

领域根路径：`data/alignment/batches/attempts/m1-v13-07-recovery-source-issues-20261104/`。

- `M1-V13-07.production.json`：20,815 bytes；SHA256 `47C5D2D4E8AA249E5D5E8E1B56EF1799A1CF8CCD899B32D7A96B531629DE0CF6`。
- `producer-addendum.md`：12,019 bytes；SHA256 `3277980DA07178033038B34880FEB6D2E266C55AB2DB80D2C0EB7D9C31056CFA`。
- `canonical-input-manifest.json`：241,305 bytes；文件SHA256 `EA07CBF9F3C3C79074F9571BC71436E9B79A5BE464FDFEFBB52FC92A69213557`。
- `producer-receipt.proposed.tsv`：678 bytes；SHA256 `C587EC219DFE75B61CB34F702A77E2E3429D457B776E136922C730D5928C794B`。
- `producer-self-check.json`：1,628 bytes；SHA256 `89E87B20784C4DAE65CA42731FB23A16B0160C5017C57696D46F59533AA78590`。

## 准确引用和输入边界

机器P中21个直接 `{path, sha256}` 引用全部存在且hash一致，包括必要附录、六个领域前态、十一项源P/C/A及追加、旧批三件。另核其manifest路径与文件hash相符。附录列出的24项明确文件引用全部存在且hash一致，包括四件中文源原件。未递归将旧锁定历史中已经缺失的地址变为本次新依赖，也没有假称该历史地址存在。

canonical manifest的规范化payload SHA为 `7838E13465545E397D8A45A83558365B59A78D45E2F34F69685BCEF35A0F6424`，与P和拟收据input_sha256一致；不能与上述文件字节SHA混用。拟收据指向本领域机器P，身份、scope、input/output路径与hash均一致。

manifest内四个locked_inputs是目标逻辑槽。patches和typo-candidates的正式当前字节与目标hash、前态hash均相同。issues及issue-scopes的正式当前字节仍为前态，未谎称已安装后继。本人仅用域内准确前态和机器P内锁定reviewed_delta重建目标字节，分别得到 `5B8875AE27113A158E01CEF972BDA3359D23512DA29EF66DA397AFD79D6F067F` 和 `1066CAE18C1A6F5C256CBBE4409BE978C7E837C333C3F2ECCBCF91D3BCD24355`，与manifest完全一致。该核验无临时技术计算目录的运行时依赖。

精确核验结果供同域保存为 `producer-domain-byte-check.json`，SHA256 `1BF960B7F1CE3006B4B732A8D93B42B05044C436341F9AEFCDDFBBC35A011B8E`。它记录此次字节检查，不替代源文学论证或独立C/A。

## 本人责任与冻结

本人确认上述领域内准确版本完整承载本人已定稿的真实有限后继P意图、论证、全部限制与责任。我现在冻结该准确P及必要附录/manifest，供独立C/A消费，不需修订任何原件。五件原文中关于“root落位并由本人确认后冻结”的条件，已由本次实际落位核验和本人确认满足；保留原文，不回写其历史状态文字。

本P承担12scope有限后继的准确生产：仅SU2073/2074三锚源保持治理表示改变，其余10scope完整继承；全部source_critical_sha256保持。核验亦确认机器P的源保持声明恰含指定三键。本人不冒认SU2074原源P或旧批全文审读责任，不改署原P/C/A，不重审旧文学判断。

本确认不替独立C/A、不宣布accepted、标准QA或正式装配通过、不登记收据、不解除source或英文hold。本人未修改正式仓、五件原件或正式台账。root可按上述准确字节接收本确认及检查凭据，交独立后继C/A。
