# SU2073 / SU2074 三锚保源：技术候选与实际验证

本目录在正式仓外。候选只含确定性校验和显式历史读取，不产生文学判断、收据、安装许可或正式写入。未启用 M6 / M7。

## 第一冻结候选

- 补丁：`source-preserved-delta.patch`，SHA-256 `1178C04877733608683DEFF48326BAA9B7FE94D68031151346DCD5977DBF263E`。
- 逐文件 SHA 见 `candidate-hashes.json`。本目录后续生成的计算报告/驱动脚本不改变这份补丁。
- 正式 `scripts/novel_pipeline.py` 未改，SHA 仍为 `67DC5192E24FA3C4DD36B78FC2E50A0B98BBB9F66805DF6A2D9D7E6014EA00C5`。
- `git apply --check` 已通过；没有实际 apply 或 commit。

## 已完成的技术边界

1. `_source_preserved_issue_delta` 只比较完整源字节、四表精确追加和行载荷，不授予接收。它仍是比较原语，不能单独当作可信责任、三锚集合或全书覆盖证明。
2. 严格历史八补丁 precheck 支持显式同根 `PinnedEditorialView` / `GitPinnedEditorialView`。仍要求真实四包、五单元、八补丁及真实 P/C/A，未把它改成通用豁免。
3. 历史源复算从已核锁定的 patch / issue 字节进入与正式 `apply_patches` 共用的原算法。未添加全局 Path.open hook、旧 build 别名或哈希搜索；并发和异常不会改变读取域。
4. 公有 `validate_m1_alignment_batch_artifacts` 仍自己读取物理 current manifest，不能传旧四表或任意 manifest。历史精确输入比较下沉到明确的私有比较函数，不返回当前接收证明。
5. 新只读 `scripts/source_preserved_successor.py` 的入口只接受历史显式证据视图和三项历史引用。它自行读取实际 current 注册表、新 P 冻结声明、六前态原件、规范源重建和分批，拒绝调用者提供 scope、receipt、source 或 reviewed 集合。
6. 新入口限定本次准确三锚/三个根分配 ID，检查全 2093 scope、182 旧批实际合同、新 12 行实际 P/C/A责任、旧三收据只改 superseded 和新三收据追加，最后复核全部当前/历史输出和源读集。它只报告 `verified_delta_only`，始终 `installation_authorized=false`，不发继承凭证且没有标准 CLI callsite。

## 已实际复跑

从工作根执行：

```sh
cd source-successor-tech/candidate
PYTHONDONTWRITEBYTECODE=1 python -m unittest \
  tests.test_source_preserved_issue_delta tests.test_source_successor_boundaries \
  tests.test_pipeline_governance_selected tests.test_project_paths -v
```

74 项通过，日志 `all-tests.log`。包括纯源算法并发交错/异常、精确 issue 输入、错误契约、伪造批内责任、1/4 锚、两边省 scope、注册表越界、public current 守卫和假 reconstructor 拒绝。

```sh
PYTHONDONTWRITEBYTECODE=1 python -u source-successor-tech/replay_predecessor_all_batches.py immortal-defiance-translation
PYTHONDONTWRITEBYTECODE=1 python source-successor-tech/reject_unregistered_current.py immortal-defiance-translation
git -C immortal-defiance-translation apply --check ../source-successor-tech/source-preserved-delta.patch
```

实际结果：25 个历史领域原件精确哈希、546 张现行 M1 实际收据、严格八补丁先驱及全部 182 批/2093 scope 标准 artifact 校验通过。M1-V13-07 原 P 输入 `04968B…` 可由现行 `4A4E53…` 精确重构。实际旧注册表进入三疑 preflight 会被拒绝：新 P 尚不存在冻结声明。日志分别为 `predecessor-all-batches.log`、`reject-old-registry.log`。

**以上不是新三疑接收成功测试。** 真实新 P/C/A 和候选注册表/治理行冻结后才可运行：

```sh
PYTHONDONTWRITEBYTECODE=1 python source-successor-tech/check_registered_successor.py /absolute/path/to/reviewable-candidate-root
```

候选根须具有实际同一项目 Git 历史，以及必要领域原件和真实冻结的角色输出。不得把旧/伪造收据塞入测试作为新实际身份。

## 精确历史源

显式固定提交 `d87ca7881adb59d9269a7d08a58112b113168153`，原领域文件：

- `data/source/history/critical-D9A4BA1E983D/zh-critical.txt`，SHA `D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A`。
- 同目录 `paragraphs.jsonl`，SHA `EBE43470FE1D43775AB76999A4E1C69BE93487AC96F20287F88C80C5C70C9204`。
- 同目录 `source-units.jsonl`，SHA `EA5035101542553EB03324434E023E7B57A21A11868B577740519E84A03FAB64`。

它们是实际历史 Git blob，不是补丁逆造。25 个精确绑定及读取步骤见 `historical_source_inputs.py` / `replay_historical_m1.py`；无旧地址复原、持久重定位表或全仓 hash 猜测。

## 真实 P 提案的纯计算

```sh
PYTHONDONTWRITEBYTECODE=1 python source-successor-tech/calculate_proposed_inputs.py immortal-defiance-translation m1-v13-07-successor-P
```

结果在 `calculated-proposal/`，从真实 P 的三份未冻结内容逐字计算，未改变其判断。P 已自行复核以其最终冻结字节为准：

- 新 issues：`5B8875AE27113A158E01CEF972BDA3359D23512DA29EF66DA397AFD79D6F067F`。
- 新 issue-scopes：`1066CAE18C1A6F5C256CBBE4409BE978C7E837C333C3F2ECCBCF91D3BCD24355`。
- 新 canonical manifest payload：`7838E13465545E397D8A45A83558365B59A78D45E2F34F69685BCEF35A0F6424`。不能与 manifest 文件字节 SHA 混用。
- 新批 subject：`6ADA04216CB6D4D0C9852B6E15D79BDAA1480897307824CDAD3F93526EDB4FF0`。
- SU2073 scope：`4D716F7604485571B865C71685E12D24F52ADB32985FDFF04DCA163DBE6121AB`。
- SU2074 scope：`9C419642ABDEE5DFC04B919A915AFAE56850D2EFFFDF180BB8C4258F5D48AE73`。

`source-preserved-successor.declaration.json` 是供实际 P 确认的准确字段对象：`schema_version=1`、`reviewed_delta`、`predecessor_files`。六前态全部逐字核等，实际领域引用见 `predecessor-files.verified.json`。`zh-review.subject-projection.tsv` 保留旧治理字段，只供 subject 计算，**不可安装**。

## 未变成果的继承边界

基线、critical、段/单元 ID 与全部源投影、patches、typo-candidates 均不变。本批仅 SU2073 / SU2074 的 review_status、issue_ids、notes 改变；另外 10 scope 治理载荷以及另外 181 批责任保原。既有 M2/M3 命名与未变英文不重开文学审读。三疑登记不代表它们的英语占位或读者说明已通过。

## 仍须完成，不能越过

1. 实际新 P/C/A 对准确领域版本冻结，候选新三收据真实记录，随后复跑新入口成功与对抗测试。
2. 标准 M1 继承凭证/装配入口仍未消费新证明。本版不得靠 OR、布尔标志或私有比较器代替密封 precheck。
3. `_m2_source_evidence_endpoint` 的同源 M1 历史等值检查会遇到本次新链，须经真实三疑证明精准接到其已验证前态；不可重签 M2/M3 或放宽所有旧链比较。其若干旧 build 引用亦须走显式领域/Git原件，不能复活旧树。
4. 现有全注册表输出校验仍有 126 条非 M1 旧件缺失/漂移；已成功的 546 张 selected M1 输出验证不能冒充全注册表修复。标准 assembler/QA 的实际消费范围应分别验证，不能删守卫求绿。
5. 只有其后标准 `python scripts/novel_pipeline.py m1-assemble`、`python scripts/novel_pipeline.py chinese-qa`、适用闸门锁与原子安装都成功，才可宣布源正式接收；任何失败保正式账。最终期望 60 unresolvable / 2031 approved / 2 repaired，不新增 repaired 绕路。
