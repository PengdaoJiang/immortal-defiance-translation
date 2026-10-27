# R1 homecoming-two：单句 amendment 独立复核

2026-09-19；counter-reviewer `/root/r1_v06_rework_producer`；producer `/root`；context_policy `full-context`。本次承接本人锁定的原反审，只审 R-HOME-01 差异，不扩审整 scope，不兼任裁定。

## 结论

单句更正准确，差异及全部声明锁均复算一致。**R-HOME-01 的反审要求已经落实，可将原生产稿、单句 amendment、原反审与本差异复核一并交第三真实 task 裁定。** 本稿不自行授予正式接受，也不使四 scope 的完整 N0 获得通过。

完整读 amendment 后，本轮重新展示并读 SU-000346-P0026、P0027、P0029、P0031、P0061。P26–27说明眼前人是曾牛／王林，P29说受命接他；P31区别了半月后观战的各国使者与在决战前受人道仙安顿的道友；P61安排曾牛住入师尊仙府房舍。新句正确保留安顿对象、宗门施事及时间关系，不扩大为白雪个人接待所有观战者。

唯一更正：

- 原字符串：`P0031负责安顿观战者`
- 替代字符串：`P0031说使者将来观战，先由人道仙安顿曾牛`
- 原字符串在原 MD 恰好出现 **1次**；新字符串原稿出现 **0次**。UTF-8 字节级替换后新字符串出现 **1次**；除这个替换外所有字节均继承原稿。
- 内存组合稿为 **6,164字节**，SHA-256 `70BA0BF791F31F3C9E8AB2ABEF655570F0835D30562E48B4E241EEB5B0F81D06`。未落盘覆盖原稿。

## 锁定链与不变载荷

- `data/nomenclature/discovery/r1-20260919-homecoming-two.md-amendment.producer.md`：2015字节；SHA-256 `FBFF74DE16CFDEF7A6BA727B344F6974D3BA1427E299EC3A7321F0B252C3EFC1`。
- `data/nomenclature/discovery/r1-20260919-homecoming-two.producer.md`：6134字节；SHA-256 `639032CF097E56083F25A1E1CF44DCBF6A39485757626CF0832F8E3E112D084A`。
- `data/nomenclature/discovery/r1-20260919-homecoming-two.producer.json`：12115字节；SHA-256 `2C69BBCED9479D5799243D213CF68D2F84983EEAAD5E22E6A5C4234F78E3C285`。
- `data/nomenclature/discovery/r1-20260919-homecoming-two.counter-review.md`：16433字节；SHA-256 `E0ED6C8E9B75E91C1FFB7B1715AE9D7BEF395A7CB63071BAF3EE7434DA4C34DF`。

原 JSON 精确字节不变；完整 `payload` 按仓库 `canonical_payload_sha256` 复算仍为 `A9713C88317C0FB233AF9D07FB96673AF3230EF700AAD3069B52DB496B6194C6`。其接待对象原已正确，未发生字段返工。

source 段依然取当前 `build/manifests/paragraphs.jsonl`，文件 SHA-256 `11C2D4AC49306A2A6BD43838D88DB741D9DFB4E6C5B6F540377870FC3090E75C`。本次重读锚的 critical text SHA-256：

- SU-000346-P0026：`028D655865679885783C44137411B5A6753B7B9B7CCF7492AEA0592008C508DA`。
- SU-000346-P0027：`98DA6DDAC5A0C283087A3F6D990FB9F42F96EEDEA377E3D0DA13B3F1AFAAA119`。
- SU-000346-P0029：`7EB97AC725E58E545B7D5EC91056C88F02422B4176300F01392C20EEC710B26A`。
- SU-000346-P0031：`90E69E739653CC58963F6A5A9B8B5394B1DDA1B7CBCB1BF329A2981C977ABB10`。
- SU-000346-P0061：`75E7DBB649C1C94BF062D7D7F80E86A599905D2F8C0C5741161AE63EE88162FC`。

原反审对两 N1、两有限 N0 归属 delta、一姓名 successor 与三 local claim 的意见不变；未闭的 SU346、SU872、SU873、SU874 完整 N0、宗名竞争表层及 M1 队列继续保留。没有覆写任何原稿、正式表、全局 ledger、receipt、gate、补丁或基线；没有检索英语资料或设计译名。本差异复核无新增返工。
