本 job 已完成两处窄技术兼容的隔离候选，供主任务独立核验后决定正式安装。真实执行身份为 `01a133f8-2d48-7311-a384-1fe45566d5c0`，取本 job `stdout.jsonl` 第一条 `thread.started.thread_id`；派单为 GPT-6.1 Sol/xhigh。本稿不是文学 P/C/A、最终数据合成出口、真实治理收据或接受。M3 未接受；未开展 M4／试译／全文翻译。

完整候选为 `candidate/scripts/novel_pipeline.py`，SHA-256 `A624DA59694E413300EC606F66C2CC2D5C27CDBBF84DE4D78D41621786FD9F77`。配套隔离政策说明为 `candidate/docs/editorial/termbase-policy.md`。本 job 未改正式 scripts/docs/data、输入、他人稿、冻结稿或宿主维护文件，也未触碰另一个 M2 历史视图 job，未派生辅助或互发消息。

可审差分有两个明确基底：

- `pipeline-from-upstream.patch` 与 `termbase-policy-from-upstream.patch` 相对前候选 F1772427…；pipeline 增146行、删7行，仅修改原表示 helper、`validate_m3_n2n4_batch_artifacts`、`validate_nomenclature`，新增一个中文机构参考元数据资格 helper。
- `pipeline-from-baseline.patch` 与 `termbase-policy-from-baseline.patch` 相对仍正式的 C1C084B7…；包括前候选的受控链检查和本次兼容，pipeline 增289行、删4行。仅修改正式基底的两函数、新增两 helper。207个其他顶层定义原始字节未变，见 `unchanged-code-locks.json`。四个支持模块也与正式基底逐字节相同。

两个补丁组合均已在本 job 内临时独立 git 目录执行 `git apply --check --verbose`，并真正 apply 后核 pipeline 与政策文件均与完整候选逐字节相等，见 `patch-check.json`。检查使用单条命令的 `-c core.autocrlf=false` 保留原换行，未修改项目或全局配置。主任务安装时可采用完整候选原字节；若用 patch，也应保持这个命令级换行设置。

N4 兼容保留原 P 的实际两套表达，不改45条 culture 或2条 species 提案。owner 英文／中文分别兼容 `owner_english_preferred`／`canonical_owner_english_form` 和 `owner_zh_form`／`canonical_owner_zh`；关系、文学判断及限制分别兼容 `relation`／`relation_type`、`literary_reason`／`literary_disposition`、`conditions_and_limits`／`applicability`。同义字段同时出现必须严格一致，冲突会报错，报告仍返回原声明，不规范化或覆盖原值。item、REND、owner、双方中英文、approved状态与实际 producer task 身份仍作精确校验。

53沿其实际 TERMVAR 行绑定 item／owner／中文表面／relation_type／已获准状态及准确锚。138沿其实际 FORM 行绑定 item／owner 中文／关系／锚，核 `conditional_carrier_key`，核 actual_uses 内的主选英语、producer、形式英语与 owner 英语及条件。实际 producer 的 `conditional-forms-and-local-limits.jsonl` 附件必须通过原有路径／哈希检查，且该 item 的唯一完整行与内嵌载体相等。FORM154仍是炸丹，green core／explosive core 的方向、原声源及排除条件完整保留；未造绿丹 ALIAS、未改中文或 M2。没有全局 casefold、词形推断、对象/词头 allowlist、关系质量评分或新文学分类枚举。

N2兼容使用已有 `n2_correspondence.disposition`、`source_ids`、`justification`，未造273份新必填声明。只在 `proper-name-pinyin-route` 逐 item 指定当前 verified analytical-equivalent ENPR 的准确 source 绑定且 justification 明确时，收集中文机构正字法参考支持。元数据资格为真实中文语言、institutional-reference、institutional authority，以及现有 authoritative-reference／institutional-terminology tier；不靠当前源ID、标题关键词或英文名称猜测用途。具体适用性仍由真实 P/C/A 决定。

N4声明与N2中文参考路由都须过本次调用完整标准 P/C/A artifact 检查，才可返回或在 validate_nomenclature 本次接受分支中使用。现有 registry 实行绑定、真实三独立任务、current subject、P输入manifest、C→P与A→C的精确版本、每个输出当前哈希、accepted A与逐item处分均继续检查。调用方旧字典、草稿、未接受、错subject、错链、改字节以及跨item/source借用不会授权。没有新增 caller override，返回信息不能倒灌为接受依据。

中文正字法支持只解 verified ENPR 的该项路由资格冲突，不增加 qualified professional English 或 attested 计数。原英语／multilingual 专业来源的 language、tier、kind、authority 判定与两类计数保持原逻辑；普通 analytical-equivalent、attested 及 attested-professional-correspondence 不能借中文拼音路由放宽。GB真实language=zh、source_kind、原 locator／access dates／限制与273条 ENPR原值均未改；也不证明小说个体读音、身份、典故或专业英语完整名称的外部出现。

实际验证见 `qa.json`、`test-results.txt`：31项针对性调用路径测试和4项原有回归全部通过。原候选16项在本次修改前已复跑通过，其16个 test method AST在最终候选中不变；测试fixture仅扩充 metadata／attachment传递。新增15个测试方法内含双格式、相等/冲突同义字段、错实值、TERMVAR／FORM错绑定、缺条件/附件与附件字节漂移、未接受/旧链；N2包括中文路由正例且两计数为零、attested/普通analytical负例、无/旧/错链与重算hash后的错误C/A正文、真正已接受第一item下第二已知item/未绑定source不能借路由、英语原资格及计数不变、直接调用者旧registry字典不能授权。

这些调用路径测试是明确的 synthetic schema-1 M2与test-only P/C/A registry，临时目录全部在本 job。只重定向路径，真正运行 registry、链、subject、P/C/A正文及晋升函数；外围fixture刻意缺M2/N0，whole-project valid／English complete仍为false。另有schema-2缺接受的负例真实执行正式原guard并拒绝。未mock正式M2 guard、未伪造reuse proof，也不宣称本job对真实正式M2进行了完整通过检查。

实际接口样本另作只读核对：v5当前表与v7标准稿中的45 culture＋53/138全部47条原P声明、原证据及138内嵌/附载体精确相同，绑定检查零错。273条 names P来源应用逐项核现行ENPR、中文源元数据、evidence_type、status与实际访问日期零差异。`source-application-read-map.json` 是273条的无损分组：112与161两组仅因原 retain_source_ids 顺序不同分开，所有个别item／ENPR／英文值保留；未把有区别的限制截掉。这些实际项目样本只验证载体接口，没有为其制造接受链或提升状态。

`nomenclature_item_subject_sha256`、`m3_item_promotion_projection`、`m3_n2n4_batch_subject_sha256`、`m3_n2n4_batch_input_manifest_sha256`、`require_m2_external_acceptance_for_m3` 原始函数字节，以及治理、M2 recall/recovery与reuse支持模块，全部保留。未改主体hash、M2契约、历史视图、原字面证据路径或新旧文学编号。

已锁104份有效直接/引用输入；还按实际清单核前候选22件、culture输入8/输出4件、names输入24/输出9件字节锁无差异。哈希附件的范围不冒充重审其全文文学内容。完整有效输入锁在 `input-locks.json`，最终输出锁在 `output-locks.json`。

当前支持范围就是本派单的准确表达。未知结构表关系ID、缺失/漂移FORM条件或准确锁附件会拒绝；没有既有准确N2路由、source绑定或明示justification的格式不会取得中文来源授权。其余格式不得由机器推测文学用途。原scope限制、文学结论与原P/C/A的决定权仍在；最终真实包确认、独立审裁、端到端交付核验与正式安装由既有通道接续。

独立核验可直接执行 `python -B -X utf8 -m unittest discover -s candidate/tests -p test_*.py -v`。若需要重现全部样本、原回归与补丁应用，可在保持仓库相对深度且保留原identity输入的隔离副本执行 `run_checks.py`；它会生成该副本QA/测试日志/patches/输入锁，不应在本冻结job运行写稿器。`verify_patches.py`也只供隔离副本重做字节应用检查。原冻结旧job写稿器从未运行。
