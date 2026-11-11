# 本次新C实际阅读范围

作者：`/root/continue_m6_correction/review_v07_clan_correction`；固定提交`076fc534eb9f735cf0073dd0cb3c6fc44ec2ddb0`。以下是本人本轮实读，不是旧C或P计数的转署。

## 个人文学阅读

完整双语212个不重复段：V07 158段，V08接口54段。具体ID如下，范围均含首尾：

- SU789：P1–18、30、40。
- SU790：P3、10–16、28、33、40；另中英题。
- SU791：P14、27、38、46、50。
- SU792：P31、39。
- SU793：P10–22、57、61。
- SU794：P47、50；SU795：P2、11、18。
- SU796：P4、16、26、34–44。
- SU797：P5；SU798：P4、6。
- SU800：P29、40、45；SU801：P12、27、35、45、73。
- SU805：P50；SU806：P53、58、64、68、78。
- SU807：P11、25；SU811：P62；SU823：P5；SU829：P22；SU836：P40。
- SU873：P50–55。
- SU874：P1–57完整；中英题、完整unit.notes整值及全部57个segment.notes缺键亲见。
- SU875：P1–10；SU878：P14–20；SU880：P8–16；SU890：P1–28。

61族名字段的60段全部在以上范围内，另一个字段是790题。本C独立亲对每一字段后支持P列明的59留／2改，而不是把P的检索统计当实读。确定两after后，另轮完整连续读874最终英语57段及题／unit.notes，无其后候选变更。

另读P input-locks `/finite_detection/ordinary_hit_ids`明确列出的32完整英语命中字段，确认普通chosen/forsaken/godforsaken不是族名。874P31已包含在双语范围，余31段仅英语分类阅读，不声称双语接受新范围。

## 锁定原件与必要历史

- 本次P完整四件：output-locks.json全文，producer-reading.md全文，changes.json所有完整操作，input-locks.json连续1–290、291–650、651–920、921–1115行全部。根和三个子件逐一核exact bytes/hash。
- SPECIES当前producer.reading.json `/document/item_records/18`、`/28`全部实质字段，当前C `/item_reviews/18`、`/28`及A `/item_adjudications/18`、`/28`，两者身份／版本／继承范围头。实际用途哈希长数组不当全文来源阅读。
- P锁指定Git340d9c4e502b9ae3a60f0f9593f50b4d82941674原SPECIES producer.json的`/item_records/18`、`/28`全部实质字段，含完整item、候选、selection和继承判断，除source_key_sha256s长数组不逐项文学阅读。不是把reader视图认作原完整item的同字节副本。
- M3-species-20261007-complete/adjudication.md全文；decisions-inherited.md第29与39完整行；producer-inherited.md第199完整行。
- M5 v07-868-874/production-notes.md第110–153行，含误接SPECIES28的第120行、场景边界和874P45完整中文／英文／代价。其余生产注原文未本轮全文重读，完整有效条件沿原A继承。
- M6 adjudication-868-874-continuation-20261111/adjudication.md全文；volume-adjudication-resumed-20261111/adjudication.md全文；volume-adjudication-canonical-resumed-20261111/adjudication.md全文；installation-volume-20261111.md全文。
- 原whole-volume canonical P/C/A三根全部非scope枚举metadata；231 source_unit_ids连续644–874由精确枚举比较核同，列表另在接收manifest显示。原根对子件、实际作者、subject、26操作、保留条件和阅读责任的绑定完整继承，不递归声称旧全子件均已新读。
- 旧接收new-three-receipts.tsv、PARENT_RECEPTION.json、APPLY_RESULT.json、selected-receipt-check.json、selected-artifact-check.json全文；final-approved-qa.json的全部头、valid/errors/warnings/status_counts及完整874行；manifest.json的subject、scope、receipt_ids、counts、source_index、contexts、qa_calls和qa_report_sha256等顶层身份，未重读全部payload/prestate列表。

上述所有直接必要原件已按P manifest明确行核hash；当前原件与固定提交一致，历史SPECIES原件由指定Git读。旧未冻C的input metadata只用于导航，曾显示的旧whole-volume C报告片段不算完整阅读、不作为新权威。本C报告和判断由本轮原件及实际载体独立形成。

## 认证读取与非文学检查

源使用H/scoped_source.py:read与H/mainline_bridge.py:Snapshot，认证索引SHA256 `9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca`。五次限定调用依次加载873/874/875、874/875、789–793、所列794–836的14单元、878/880/890。独特单元25；独特认证范围976217字节；第二次重复874/875范围82677字节，总所选源范围读取1058894字节。整单元加载是认证粒度，不把未显示余段计入文学阅读。未读全源容器、未新算整源hash、未新admission。

目标范围检索、231基底Git对象与工作树字节比较、两处完整before/TID/source IDs核对、内存反向还原及既有pipeline包subject计算均为版本/候选身份核对。它们不等于prepare、QA或13152段文学阅读。未复制源、目标或整条旧链。

输出仅本目录counter-review.md、reading-scope.md、input-locks.json与首冻output-locks.json。三份最终子件需本人全文回读后才冻结，根全文回读后交接。已读receiver结构只为准确字段表示，不运行接收流程；任何实际表示阻碍由正式出口处理。无正式修改、收据、Git或远端动作；M6后停、M7不启。
