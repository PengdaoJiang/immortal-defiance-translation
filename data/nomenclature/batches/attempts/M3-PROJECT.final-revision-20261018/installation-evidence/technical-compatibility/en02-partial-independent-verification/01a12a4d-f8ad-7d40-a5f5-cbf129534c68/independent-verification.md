# EN02 部分英语表示：独立机械核验

**状态：机械核验完成；不是文学 C/A，也不是 M3 接受。** 本任务未补候选、未分配正式编号、未写收据。任务身份仅记录宿主 stdout 首条 thread.started 的 thread_id：01a12a4d-f8ad-7d40-a5f5-cbf129534c68，未用 owner 或继承环境 ID 代签。

## 锁、输入与隔离重放

- 输入交接 handoff.md SHA-256：2470052126E097494D766442E0A62394F7244D88707B18EC7EF899AF79FDFBF4；handoff-locks.json：0DED6DD9E9A74DFC524C43EC840BF9BB79419869B57E93313660D9803EDBB5BD；72 项 input-locks.json：E708D3008F7F0FE9DCB6FC954AA59092E2F4331952C6CD6D8203A81E4D216AEE。72 项逐一核了文件存在、字节数和 SHA-256，均相符。
- 原 materialize_stream.py 为 102,183 字节，SHA-256 8DF7A53BAEE7C1454CF60C0820AAF866CB35836FF7BC7913D3A81DEEEA2A8E6C。仅将同字节副本置于本 job 的 build/，由其自身路径将输出定位到本 job 的 build/candidate-delivery/；未运行原 job 写入器。源交付和本地重放各有 74 个锁定载荷（含 handoff 与 input-locks）及 1 个锁文件。74 个源文件均符合原锁，本地重放的 74 个载荷逐文件与原锁字节、哈希一致。
- 本地重放锁 SHA-256 为 7B7FF76EED753ED6602711C7F67E1566C806CDC8A91BD36DDAA3C4F066417C9A。它只因 reproducer.path 指向本 job 而与原锁不同；将该路径规范回原值后两份锁逐字段相同。隔离副本、重放载荷、核验脚本和本报告均在本 job 内。

## 核验结果

- 687 项主表示与锁定 ED 选择投影逐项对照，类别数为 species 106、abilities 171、artifacts 316、0079 94。唯一局部 A 后继差分是 NOM-001107：Thunder-Slaying Mirror → Mirror of Deadly Thunder，对应其锁定局部 A 行。
- 687 行中 548 个 REND 挂接缺口对应 548 个唯一局部引用：species 99、abilities 167、artifacts 282。4 个同形旧行（NOM-000025 / REND-000061、NOM-000078 / REND-000201、NOM-000170 / REND-000423、NOM-000731 / REND-001707）状态仍为 rejected，已包含在 548 内；其余 544 项没有精确旧行。未生成正式 REND ID。
- 170 个 FORM 投影与 9 个精确既有 FORM after-value 已对照各自锁定 P/A 输入。FORM-000530 保留 Ordeal of the Flesh，FORM-000531 保留 Ordeal of the Bones。
- 0079 保留 84 个既有 proposed REND 行、28 个 owner 映射、94 项及 9,666 条 actual-use 投影。9,666 条逐键与 ED 基底比较，所有 JSON 对象值完全相同，包括 reader-status 字段。
- 对 realms P/C/A 实际载荷独立重建并逐文件比较：32 项源操作（20 个 item 字段、8 个 route reason、4 个 R06 英语单位）、25 个镜像（21 个 JSON 地址及 4 个文本行地址）都落在指定本地副本；未发现旧值、选择器、地址、次序或 after-value 差异。81 条用途处分完整保留 P/A 记录，实际接合为 69 条 base 用法、4 条 R06 span overlay、8 条仅 reason 的继承路由；后 8 条的 route/ordinal 不变，也没有添造英语单位。
- R06-ORD-140/141、142、143 的单位分别保持五劫以下、五劫以上修士元神、以及“元神不足”的原裁表达；其 P 上下文仍分别记下九个、七个和因不足再取一个空劫初期元神，未合并数量、门槛或事件。
- 7 个 spirit-interface span 与 2 个 consciousness-spirit span 均核了 P 文件哈希、行哈希、UTF-8 字节界和 after 内容；9 span 落在 5 个互异载体副本。两个同名 artifact-naming.md 分别输出为带 5340299aba 与 e2f8873e0b 后缀的文件，没有覆盖。1478 保留 “a strand of spiritual consciousness formed from a wisp of her original spirit”；1628 保留 “his spiritual consciousness condensed into his original spirit”；封命环句保留 “had sealed his body, original spirit, and soul”，均只改锁定 span。
- NOM-000952 的 13 条逐用法处分均在输出中。0079 effective-item 视图没有单项 use_policy after-value，输入的旧 pending mask 原样保留；其他 P 载体里已有的旧 policy 文字没有被当作本次 A 新裁定。SU-000383-P0077 仍明确为有界未决：保留“结期”，不补丹、不用 Jie Stage。415 项无 ENPR 行、399 项无 owner 值，以及待补 rendering 最终字段，均仍是表示未完状态，本核验没有把它们转成新研究或新义未决。

## 版本与限度

交接中 “current ED source candidate is D9A4” 是旧模板措辞；本派单给定的现行状态为 D9A4 已正式安装、当前 M2 仍 stale。被核的旧英文 P/A 载荷仍明载 B571 正文与 D82B M2 见证（例如 realms A 锁稿及 consciousness-spirit A 锁稿）；其历史句“尚未安装 D9A4”不改写为当前状态，也不把原 P/A 锁重绑到新见证。M2 stale 仍是当前限制。

本核验覆盖锁定输入与输出的全字节哈希、687 项与 548 项完整表、32/25/81 条操作链、9 个 span、全部 9,666 条 actual-use 投影及所列边界实例；只核机械身份、链接、范围、精确载荷和可重放性，不裁文学结论、不补词、不作接受判断。重放器控制台中的 0079_actual_use_after_rows: 73 是 69 条 base 加 4 条 overlay 的受影响英语用法数；完整 9,666 行投影另行全量核对，二者口径不同。

复核脚本：verify_materialization.py（SHA-256 E5525AD729F92F4D3E3047BD42DFCAEE4DDC66C0A4126E700D292837B9DD0D71）。运行：python verify_materialization.py。
