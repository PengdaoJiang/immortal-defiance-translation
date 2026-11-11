# 源身份不回退全文读取：独立技术 C

- 真实独立任务：`/root/resume_m6_and_backup/review_source_identity_guard`；P 为另一真实任务 `/root/resume_m6_and_backup/repair_source_identity_guard`。
- 结论：**支持当前精确候选，零必修**。审查范围是既有可信外部锁定索引与 `KNOWN_BASIS` 支持的 Snapshot/source 路线；不授予文学批准，不代替唯一正式 writer 的接收／提交。
- 已读当前 AGENTS、continuation 有效边界、技术入口、P 的完整锁定报告／补丁／结果，以及实际 R 的受改模块和 entry。P 输出锁的四件输出大小／SHA 全部实核一致；实际 R 三个目标与 P 外置候选逐字一致。完整输入身份见本目录 `input-locks.json`。

## 独立判断与处分

1. **默认入口无静默全文源读取回退。** `read` 在 ref/cache/cat-file 之前检查路径，已知两容器及已有 admitted 路径均拒绝；`doc` 也经过它。非字面 True 不能 opt-in；已有 admission 或 guards 时显式 True 仍拒绝。缓存不能绕过。按路径识别，普通同 blob 路径仍普通，既有 Git 内容身份和 bytes/SHA 检查保留。
2. **源身份并未放宽。** `verify/evidence` 对源要求已有 admission 和非空 guards，匹配 pinned Git blob；源 row 精确 bytes、SHA 及存在时的 git_blob 仍须相符，bytes 不接受 bool/float/string。源 SHA 大小写兼容及旧 path/bytes/SHA-only row 兼容不变。普通证据没有被删除全文字节身份检查。
3. **初次准入仍明确受控。** build 的唯一改动为显式关键字。原 check_basis 先行，四个实际支持 basis 成员任何一项不符，均在首次源 read 之前拒绝，不产生输出。仓内正式调用点仍是 entry 的显式 admit-source；正常 read/prepare 不新增 build 调用。不能把这个 opt-in 宣称跨进程的一次性令牌。
4. **无循环导入故障。** 延迟导入 SOURCE_FILES 使用既有路径表；导入时没有互相执行读取。实际 R 三种冷启动顺序均成功，包括 entry 先导入；不是仅在测试进程已缓存模块后作推断。
5. **选区仍严格。** 未改 scoped reader 的范围 hash、行数／unit 绑定、段落 critical/diplomatic hash 或 path safety。独立反例令范围 hash 完全正确却把另一单元范围冒作当前单元，两种容器均在 selected source identities 拒绝；无全文回退。P 已锁的选区实际字节损坏与 index/blob/guard 失配结果，在相同精确候选上继承，不为报告重跑。
6. **原事故必须由现有入口纪律补齐。** 原一次性内联 `Path.read_bytes/SHA` 循环不受 Snapshot patch 拦截。后续 selected-edge 必须用同一个已认证 Snapshot 的 verify/evidence；源容器只复用既有索引、源 guard/Git blob 并按必要选区读取，普通证据继续精确 bytes/SHA/Git 校验。该处应由唯一 writer 在既有 continuation 更正条目补记，不能声称已拦住所有 OS/Git 直接访问。

## 精确的继承信任边界

**部分 guards 集合完整性不是本补丁新增保证。** Snapshot 构造器仍认证外部预期 index digest，并核列出的每个 guard；它不验证 guards 键集合必须完整。独立 tiny probe 证明：调用者自行给部分缺 guard 索引提供匹配新 digest、且所遗漏 guard 在后继 synthetic commit 改变时，Snapshot.verify 可以接受同一源 blob；随后既有 scoped_source.read 的完整 KNOWN_BASIS 检查仍在源读取前拒绝，Snapshot read_bytes 为 0。

这是未变构造器／既有认证来源的边界，不是本补丁放宽，不要求此次引入新认证体系。当前支持范围只复用既有可信、完整、外部锁定的准确 index；真实既有 index 被删改、其外部预期 digest 不变时会拒绝。缺 index、错误 digest、空 guards、缺所选 admitted 文件、已列 guard 不符、source blob 不符均保持拒绝。不得将“知道如何对任意索引重新算 SHA”当成新的可信 admission 来源，也不得概括为任意自行认证的畸形索引都已拒绝。

## 实际独立结果与范围

- 新写 8 项有针对性 tiny-fixture 测试，实际导入当前 R，全部通过：`Ran 8 tests in 0.976s; OK`。
- 另运行一次上述部分 guard 信任边界 probe，观察与静态判断一致；它不是失败测试或本次新增保证。
- P 的原 9 新测与 8 个精确既有测试结果按同代码同候选继承，没有重复运行那 17 项。独立判断来自本 C 的读码、8 新反例与边界 probe。
- 未读／hash 真实源容器或小说基线，未运行真实 prepare/QA/安装、全测试、全库 QA、cold/native，未拷贝工程，未改受控代码、正文、Git 或远端。测试 Git 写入仅限自动清理的 tiny 临时 fixture。Python 使用 -B 和外置未存在 pycache_prefix，实测未生成那些 pycache 目录。

## 审查的精确目标

- `mainline_bridge.py`：21601B，SHA256 `489833e544ae5143483bdac172a63bf13f72195efb321676c1d36d20e3a0daf6`。
- `scoped_source.py`：9608B，SHA256 `ebfe9069e0a9eedd309d93942462d77721d5f266d97190ad4f4a3b8ec46e2f56`。
- `test_source_identity_guard.py`：13570B，SHA256 `9ed6aeae14c36e942c827aa4ad7e36ec995fad39cbc254b9579b652741c9013d`。
- P patch：17748B，SHA256 `e96b57546babcc37745634a26618be34ab339d4c7349ba5225393ee10df3d3f1`。

本 C 确认上述范围、独立结论及结果，不扩大到任意源版本、未运行路径、全 OS 访问或文学验收。
