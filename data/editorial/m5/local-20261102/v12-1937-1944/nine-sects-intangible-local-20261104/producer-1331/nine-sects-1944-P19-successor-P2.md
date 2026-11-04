# 1944 P19 九宗十三门比较域后继 P2

producer_task_id: /root/resume_1331_1338_drafts
stage: M5
confirmed_at_utc: 2026-11-04T13:21:13Z
status: 原作者首次确认的 P2 候选，待独立链接收；不是正式落地或 accepted
formal_target: data/editorial/m5/local-20261102/v12-1937-1944/nine-sects-1944-P19-successor-P2.md

## 唯一范围与决定

接受独立 C 指出的本句比较域问题。只改 SU-001944-P0019.en 的尾部：`ranked first among the schools.` → `ranked first.`。已准完整集称、Purple Sun School 名称、区域、时态均保。其余五个原作者修复字段不动；不复审 C 所支持的其他十四段。

首件用普通小写 schools 解释为宽泛宗门，未充分处理它紧接专称 Thirteen Schools 时的真实回指风险。恢复集称后，读者确可能将此尾部理解为“十三门中第一”，甚至把 Purple Sun School 归入该子集。不能只靠说明保住预期读法。此 P2 撤回首件对此尾部无需修改的判断，原 P、首件 whole 与首件差分均保留历史。

新句以起首 `Of the Nine Sects and Thirteen Schools in the Eastern Region` 直接限定唯一比较域，末尾不再给出可能较窄的第二集合；Purple Sun School 是该整体中的第一宗。删除冗余子集短语是最小修复，不增添实力性质、额外排序制度或宗/门高低层级，不把标题根转为泛词规则，也不改其它已有专名。

## 实际源与完整候选联合

- source_paragraph_id: SU-001944-P0019
- target_segment_id: SU-001944-T0019
- source_line: 118640
- source_critical_sha256: FF6BC7A035E2C1501144018BCCC1C7B5D249AA6D1610E9B0F33621A347F3EE27
- 源：东洲，九宗十三门中的第一宗，紫阳宗。
- 段级 patch: 无。

旧集称恢复首件完整 EN：

Of the Nine Sects and Thirteen Schools in the Eastern Region, Purple Sun School ranked first among the schools.

P2 完整 EN：

Of the Nine Sects and Thirteen Schools in the Eastern Region, Purple Sun School ranked first.

P2 EN UTF-8 bytes: 93
P2 EN SHA256: 4995CE68A34D8AEC7FBAB656FB86ED77BC0C3BA453D6990BE14D86CAC863C044
notes: ABSENT_KEY（继续缺键；不是空字符串或删掉必注）

本段不属于旧 1944 A 的 P21/P25/P32 三载体，前次六字段核已确认该边界；本次仅消费 C 所指出的本句尾部及对应源，不重读全章或未变联合。

## 已读根的适用条件继承

沿首件真实读责继承 TITLES88 / NOM-001269 / TERM-0664 / REND-005154，当前 subject D3F5DD2A072BA652A852ECE27704250B56464C370B6E8BFF83A522249B37D42E，current selection、promotion 与有效 C/A 的整称均为 Nine Sects and Thirteen Schools。

直接原 P AH249 的完整集称条件已在首件实际消费：仅源分说才用 the nine sects / the thirteen schools；不得由宗/门造高低品阶，亦不以 9+13 校正源 21。原 P SHA 4511FF606C1F70447404C362745BE24123BAC49F63520D3991898E769EA39134，原完整 A SHA 7BA062F77A19B9AF1892FC9B58EF44114F8A07A366E022F76A6AFA286811DAA6。此处源明说“九宗十三门中的第一宗”，并未单列十三门，因此无需把它改成另一分类称名或添加解释注。

## 准确 whole 与差分交接

- 原正式 whole SHA256: 714721526CE59F1AD806B9C4FF6FDA91360597A72E62B6B32488B5B04E4842F0。
- 集称恢复首件：[historical staging path omitted]，19159 B，SHA256 C0BC5478427AED139574ABD6FB37070842A1C0FC6E77F55C78D95791B56886C7。
- 本次 P2 whole：[historical staging path omitted]，19141 B，SHA256 4C45A17F6CAD1F1116FB020E54D1AC477DC8B31E1BE20F553E55F5A9CBF032FD。
- 正式正文目标仍为 translation/en/units/SU-001944.json。
- 本次精确差分：[historical staging path omitted]，2375 B，SHA256 EE9CF70AC35458F8DD8376DE7DBA45FD0C2790A1B362C9653BD682FF9AE57E6C。

实际采用单个完整 EN JSON 字符串的 raw 替换。结构窄核确认相对首件仅 P19.en 改变；反向替换可精确恢复首件所有字节。相对原正式稿，P19 同一 EN 字段同时承载先前集称恢复及此尾部修复，其余字段全保。没有写正式仓、Git 或生产记录；净增覆盖为零。根恢复首件其余五字段及所有旧文件不覆写。本候选仅原 P 首次确认，不替独立 C/A 预准。
