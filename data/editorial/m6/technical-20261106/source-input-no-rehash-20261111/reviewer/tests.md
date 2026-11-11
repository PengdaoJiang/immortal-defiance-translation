# C 实际命令与结果

从项目根执行。自写反例脚本在获准 checkout 同级临时目录；只复用当前 R 的 TinyFixture 数据生成器，不复用 P 的断言或将 P 全绿作独立结论。脚本大小／SHA 记录于 input-locks；它们不构成项目运行依赖。

## 1. 独立 8 项

```sh
set -o pipefail
test ! -e [historical staging path omitted] && PYTHONPATH=scripts/optimized_translation python -B -X pycache_prefix=[historical staging path omitted] ../source-input-no-rehash-fix-20261111/reviewer/independent_cases.py 2>&1 | tee data/editorial/m6/technical-20261106/source-input-no-rehash-20261111/reviewer/test-results.txt
test ! -e [historical staging path omitted]
```

退出 0；Ran 8 tests in 0.976s，OK。原始结果在 test-results.txt。

1. 三种冷导入顺序：bridge→source→entry，source→bridge→entry，entry→source→bridge，均实际 R 路径断言；每个子 Python 同样 -B，独立预先不存在的 `[historical staging path omitted]{0,1,2}` 均未产生。
2. KNOWN_BASIS 四成员各错一项，build 在读取前拒绝，read_bytes=0、输出不存在。
3. None/False/0/1/string/list/dict/object 都不能伪作 literal True source admission；明确 True 对 tiny 首次源可用。
4. 非标准但 admitted 路径的默认 read/doc 与已有认证下的 True 在缓存存在时也拒绝；verify/evidence 仍只用认证元数据。
5. 源 row 缺 bytes/SHA、bytes float/string、SHA bytes、git_blob 大写不相等、非法／非str路径均拒绝，不走普通 read。
6. 缺索引或错 digest，在任何 Git 访问前失败。
7. 明确首次源准入将 blob 缓存后，同 blob 普通别名仍执行普通 SHA；错 bytes/SHA 拒绝，缓存不变更身份类别。
8. 两容器各将 SU2 的有效范围及其正确范围 SHA 绑定到 SU1，既有 scoped reader 均拒绝 unit 身份。

## 2. 继承边界 probe

```sh
set -o pipefail
test ! -e [historical staging path omitted] && PYTHONPATH=scripts/optimized_translation python -B -X pycache_prefix=[historical staging path omitted] ../source-input-no-rehash-fix-20261111/reviewer/partial_guard_probe.py | tee data/editorial/m6/technical-20261106/source-input-no-rehash-20261111/reviewer/boundary-probe.txt
test ! -e [historical staging path omitted]
```

退出 0。部分缺 guard 索引由调用者提供新匹配摘要时，Snapshot.verify 接受同 blob 的既有边界可观察；scoped read 在 KNOWN_BASIS 拒绝改变的 synthetic guard，未读取源，read_bytes=0。不能将这个 probe 的通过解释成“部分缺guard一律拒绝”。

## 3. 实际候选与 P 证据身份

只读取显式列出的三个小代码／测试文件、P 四件输出及锁／patch。对每个 P output-lock 输出比较实际 len/SHA；对每个 candidate_code 比较实际 R 与 P 外置候选逐字相等，再核原 input-lock 的 len/SHA。全部一致。没有源文件位于该 allowlist。

本 C 未重跑 P 已锁定的 17 项、任何全测试、真实源准入、真实 prepare 或 QA；仅上述 8 新微型测试与一次有界 synthetic probe。Git fixture 的创建／提交全部在临时目录并在退出后清理，没有项目 Git 写入。
