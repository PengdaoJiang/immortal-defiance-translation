# TP 后段锚点包装兼容修正

2026-10-04。技术生产任务为 `01a0b8cd-4168-7bb2-a7fd-afa33b150d85`。这是一处真实接收缺陷的最小修正，待另一任务独立技术复核；不批准文学结论，不改M0/M1归属，不接受M2。

## 缺陷与范围

现行固定427条TP中，前382条有`first_anchor`；TP-383—415共33条只有原序`explicit_su_anchors`；TP-416—427共12条在完整`body`直接列标准段落ID。原接收函数只读`first_anchor`，使后45条的census anchor为None，最终去向即使带有准确原文锚也无法满足验证。这不是原文或TP文学证据缺失。

本次新增`m2_external_tp_anchor`，依次读取已有首锚、原序显式列表首项、正文首个完整标准段落ID。不按章号排序，不搜索小说，不称该锚为文学上的全书首次。已有显式值若损坏则拒绝，不能用后备文本暗修。没有任何可用标准锚时仍拒绝。选出的锚照旧接受后续当前文本存在、hash及实际去向验证，不豁免这些检查。

没有改TP源稿、原JSON、固定输入锁、原段、中文名物字段、筛选裁定或审查范围。TP-393的1930主场景仍在前，后附14章旧语不因数字小被冒充主锚。TP-416沿正文先列2019P39；这些只是已有材料的包装顺序，不产生新释义或首见裁定。

## 确切文件

| 文件 | SHA256及处理 |
| --- | --- |
| 原`scripts/novel_pipeline.py` | `13AE7CC18E87EC71032CD7EA63A1E88F2C40DBD7B07A9E0ACF5D77E116778B3E`；原字节见`build/cli-construction/resume-m2-bounded-review-technical-20261004-a/job-02/candidate/scripts/novel_pipeline.py`。 |
| 本次`scripts/novel_pipeline.py` | `3BFD0F4FB437AE15C6852B574D1AA9272B8EE33C4B2C8F17F7BA3E9D54859310`；仅增加上述读取函数并替换census中一处调用。 |
| `tests/test_m2_tp_anchor_compatibility.py` | `21E3578FDCFBB77C9D28A5E44ED022BD2395D63AE5F4F9CABCA05BEB75B8BA06`；新增8个定向测试，含实际427条及382／33／12包装计数。 |
| `scripts/research/translation-preparation/project_tp_no_extra.py` | `4C926BF77636949BDA7A86AF69FCB0EB4D000915D1ECE85C32F89C1609333A4E`；机械摘录既裁224条TP无需额外研究的去向，调用同一标准函数，无新的文学选择或正式写入。 |
| 派生224条载荷 | `build/cli-construction/root-m2-tp-no-extra-projection-20261004-b/projection.json`，锁`0961AD64B10F85F2EF1A38C98B68FD4975A57273EA0FEB9141371388E64E869A`；前93的7个原语义组，后131沿既裁逐项理由为1组。不是PROJECT、收据或accepted。 |

固定TP JSON锁为`63F8DE753FA0C0A5712690B37E68D6F939BDC94499AC5735198A8FC1319C5805`；当前段清单锁为`86572BC3DFF9B2AE4E7BAECEB4906BBE2F93E4B9FA67DB209E07F6AD9DBB6FDB`。其余完整输入锁在机械脚本中逐一验证。224条主标签保留原C/A及其全部共享文化接口，不由“不另查”推断没有文化联系；实际旧审查范围不外推为条目负向池全量复核。

## 已运行检查与保留状态

新增8测试与现有external_route、external_foundation、bounded_review合计56项通过。首次以包名调用时，37项已通过，另两测试模块因既有测试夹具的导入路径未载入报错；显式加入tests路径后复跑上述四模块，56项全过。未称整库全绿。

224条机械投影首次因缺失`first_anchor`中止且未写输出；共用修正后的标准读取后成功。后续复核应确认其与锁定C的93＋131完全同集、427中的其余203没有被这片段误标完成。技术复核只审摘录忠实性与现有文学限界保留，不重筛TP。

复核时底本`0C71420FC041FAF60FF23CC4A1C10AB98A862BE243BC27D5F9CAB802F92012D3`、当前定本D758、patch`CCF4550029DC1DA158FC13C296035D728D94B4C7A119D321596EF99F6D19B5ED`、registry`878894B9C11FE09E1465E2268CD3252CA0560E20B49CD81A71FC543386852E3A`及正式items、origins、sources均未变。未改gate、manifest、M2正式去向或当前快照。技术修正已写工作区待独立复核，不等于正式文学接收。
