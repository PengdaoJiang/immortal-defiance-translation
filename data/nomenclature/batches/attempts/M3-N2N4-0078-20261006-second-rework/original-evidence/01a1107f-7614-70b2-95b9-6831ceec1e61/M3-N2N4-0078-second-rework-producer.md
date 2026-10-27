# M3-N2N4-0078 第二次有界文学返修 P

- 真实 task_id：`01a1107f-7614-70b2-95b9-6831ceec1e61`，取自本 job 宿主 `stdout.jsonl` 首条 `thread.started`。
- 模型：GPT-6 Luna/max。
- 状态：生产者返修提案，待独立双语 C 与根 A；未 accepted、未写 receipt、未晋升正式 M3。
- 范围：只处理根裁定要求的 R1–R4，并确认 R5 的实际短语消费与重叠。不扩新包。

## 输入版本与审阅边界

先完整读取根裁定，再核对当前冻结 P 与独立 C 的 handoff 锁；本稿所用直接 P/C 文件均与其锁相符。实际散列见同目录 `handoff-locks.json`。

当前 P 位于 `build/cli-construction/m3-literary-rework-and-persons-20261006-o/job-01`。完整主稿、18 项 choices、393 条实际英语 overlay 均逐字节节核并完整阅读。独立 C 位于 `build/cli-construction/m3-0078-rework-literary-counter-20261006-u/job-01`；完整读取 `counter-review.md`、`review-evidence.json`、`reading-scope.json`、`source-scope.json`。C 本次没有新增来源访问，本 P 也没有新外部访问。

本次没有重读1990条继承正文正向记录或115条排除；不把有限查漏说成全库无遗漏。Bender 的已核位置、访问日期与证据限度沿 C 锁定 source-scope 继承：页码更正为**印刷页50／PDF零基页49**，并将同一更正带到 ENPR-001724 与 SRC-M3-BENDER-EIGHT-EXTREMES source notes。没有重跑来源。

## R1：司徒列表保留所有明列成员和顺序

| 原段 | 精确中文范围 | 本 P 英语 | 用法边界 |
|---|---|---|---|
| SU-001626-P0007 | `与司徒和清水等人不同` | `differs from those of Situ, Qingshui, and the others` | 整个对比短语一次消费 Situ、Qingshui，再以一个 `the others` 对应 `等人`。 |
| SU-001822-P0047 | `司徒、清水、李倩梅等人的下落` | `the whereabouts of Situ, Qingshui, Li Qianmei, and the others` | 整个有序名单一次消费；不缩成 `Situ and the others`。 |

Qingshui（NOM-000744）与 Li Qianmei（NOM-000969）在这里仅作条件跨包接口，不能声称对应包已接受，也不把两名与司徒合并。Li Qianmei 的当前普通姓名 P 行仍是提案。Qingshui 保持独立称名接口；本 P 不把它与青霖、普通清水或清水国混同。旧 overlay #76/#77/#97/#98 的 `Situ and the others` 各自只覆盖一组 `司徒等人`；#100/#101 是同段两处独立列表，每处均按 `清水、司徒、等人` 顺序消费。精确跨度见 use-delta。

## R2：三处实际英语句段

| 锁定段 | 本 P 精确英语 | 明确保留的关系 |
|---|---|---|
| SU-000773-P0049 | `Tang Yanfeng also abandoned his personal feud with Shengong Hu at that moment` | 唐言枫是放弃私人恩怨的一方；恩怨双方是唐言枫与申公虎。 |
| SU-000783-P0002 | `but, out of consideration for Shengong Hu, he did not mention it` | 延续展空烈为主语；原因是顾及申公虎，不写成申公虎自己的原因。 |
| SU-001413-P0046 | `I, Sima Mo, will never lead such an ordinary life` | 少年自报“我司马墨”，保留第一人称与 `绝不会`；不再使用第三人称属格模板。 |

以上取代 #269、#272、#337 对应的姓名裸属格候选。其余已裁192条条件属格沿原局部头词、句界和归属条件继承，不由统一模板代选。

## R3：锁定的41处“向家老祖”精确称号类

严格使用 C 锁定的41个字面跨度；范围由 SU-000852、SU-000861、SU-000871、SU-000903、SU-001469、SU-001471、SU-001472、SU-001473、SU-001475、SU-001476、SU-001477、SU-001757 的具体命中构成。不搜索或合并其他“东临”字样。

- **新增27处**：SU-001475六处、SU-001476十四处缺项、SU-001477七处。逐处英语、原文零基跨度、段落 SHA、语法关系见 use-delta 的27条 `R3-new-title-use`。
- **保留2处**：SU-001476-P0002 的 `the Xiang Family Ancestor` 与 P0019 的 `this Xiang Family Ancestor` 沿当前冻结 P 原样继承，不重复加行。
- **继承同一事件的7处回叙**：SU-001469两处、SU-001471一处、SU-001472一处、SU-001473三处，叙述的是1475–1477复仇链中同一次欺骗、夺取生机与棺中目标，沿既有全书正向路线归 NOM-001646；仍用称号，不在自我披露前写出 Donglin Tai。
- **不并入0078的5处**：SU-000852-P0052、SU-000861-P0020、SU-000871-P0021、SU-000903-P0038、SU-001757-P0049。前四处只有通称，后一处“东临向家老祖”虽可能相关，当前有界证据仍不足以确定同指；每处都明确留作跨包/未决，不分配 NOM-001646。

1475–1477的新增英语保留称号、指示词、语法关系和说话声源。唯一自报 `东临泰` 仍在 SU-001476-P0018；不把姓名前移，也不因后文已知姓名就把后续称号改成名字。天人第五衰、三丈等相邻内容不被称号映射吞并。

## R4：散修身份不暗示游历生活

SU-000136-P0034 `散修魔君上官墨` 的英语改为：`the unaffiliated cultivator and Demon Lord Shangguan Mo`。`unaffiliated` 表示身份不隶属，不增加 wandering/旅居生活方式。保留 Demon Lord 与上官墨；披露顺序仍为 P0032 仅称号、P0034 首次全名、P0037 称号加姓名。

按根 A，SU-000138-P0004 `上官老魔` 仅保留当地报告/评价称呼 `Old Demon Shangguan`。撤销稳定别名/FORM 请求，不加新 FORM，不改正式中文行。

## R5：实际短语消费与重叠优先

以下沿冻结 overlay 与 C 定向审阅继承，不重新选择18项英语：

- #17、#53/#54/#56/#57 的 `Senior Situ` 各自一次消费 `前辈`；#58/#71 的 `Fellow Daoist Situ` 各自一次消费 `道友`；#79/#116 的兄长/兄弟称呼只消费一次，不外推生物学关系；#80/#81 的 `Little Situ` 各自一次消费 `小娃`；#84/#88 的 `Senior Brother Sima` 各自一次消费 `师兄`。
- #76/#77/#97/#98 各自只译一组 `司徒等人`。#100/#101 是同段两次独立用法，每次保留 `清水、司徒` 的顺序，并只带一个 `the others`。#100 的外侧 `不一样`由 `unlike` 一次承接；#101 不新增第三个用例。
- #342 保留并列 `青霖、清水、司马墨` 的源序及三名各自身份；司马墨 overlay 不吞掉 Qinglin 或 Qingshui。
- #334 保留 `当年` 与 `几人之一`：完整局部英语是 `one of the men who had pursued Situ Nan back then`。R2 P0046 的 `will never` 也保留原句否定。
- #367/#378 是同一亲密请求及一条声源说明；#140/#379 是同一犹疑的第三人称问题 `Who is Situ?`，并非直呼；#7/#374 是同一 `Brother Shangguan`；#373 的 Black-Clad Demon Lord 与 Shangguan Mo 同位语只组合一次；#372/#375/#376/#377 的场景说明和说话人框架不另造正向用例。

这些明确范围足以让机械后继投影英语，不代判人物关系。192条条件属格、147条短称修复和其余已裁结论按锁定选择继承；本 P 只提出上述英语差分。

## 正式接收与产物

FORM-000201首锚修正、Black-Clad Demon Lord title-surface 两项仍待受控安装；本 P 沿条件继承，没有写源文、patch 或正式 registry。其余13项文学选择、18项拼音方向、八个题名、既有声源/披露边界及其他已接受的局部裁定不重审。没有正式 subject/编号装配或项目级接受声明。

- `M3-N2N4-0078-second-rework-producer.md`：本可读裁定。
- `M3-N2N4-0078-second-rework-choices.json`：完整18项继承/变化选择。
- `M3-N2N4-0078-second-rework-use-delta.jsonl`：逐处英语、源跨度、41处称号去向与 R5 实际短语范围。
- `handoff-locks.json`：真实 task 身份、直接输入和产物散列。
