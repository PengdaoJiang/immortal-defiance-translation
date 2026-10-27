# 中段两批裁定结果机械投影

日期：2026-10-04。状态：**未接受的机械投影**；不是正式表、收据、N1 package、PROJECT控制或M2接受。仅供主任务按m2-repair-assemble路径受控写入。

## 范围与审裁链

- 输入为middle-positive-three232共232项及middle-r02-r04共97项；交集0，合计329个唯一ID，没有扩到其他中段批。
- 共用P为01a10261-31d0-70c3-805f-77bd22f6572b，锁BAA673756F72F8FF7BE2D0DB0013EDC87CF66FA5F572D4DA66968FA78F5BF873。
- 232链：C 01a102e1-3569-7ee2-8143-47ad2375caef，锁C1C3F1072F4EA962F540F50969CB213892DFF870D1301C9DA2A6989C3A19FEB3；A 01a0b8cd-4168-7bb2-a7fd-afa33b150d85，锁6A81C7D032415C16EBE1637239EDE0CB51DD62B4B943A34E2AC96C7230C55353。127项限域保留，105项撤本轮共享挂接。
- 97链：C 01a102c7-f455-7971-8e89-73c0b0ffaf72，锁49F8A441E637EB7DCEE177DCE8A9F9913F41A565F57DFB85B3BDFAFF46AA5DE7；A 01a0b8cd-4168-7bb2-a7fd-afa33b150d85，锁422C8676C8FCCB70712CE30D72AD2B0B1EF24F890097F1BEC1D3D56EBF129541。R02五行26项限用；R04本源／因果71项中12项限用、59项撤泛挂。每条链的P/C/A均为三个不同真实task_id。
- R09的X/M仅继承realm-culture-five已裁资格和原访问日2026-10-03；旧链不自动批准这些新成员。

## 投影规则与边界

- 每个输入保留P的词形、kind、登记锚及本书用法，并附C的适用义和限制；A局部修正优先于C，再优先于P中不冲突的用法。
- 建议claim逐成员窄化。每条均为proposed、claim_id未分配、evidence_receipt_id为空；既有supported或旧ledger状态没有自动复活。
- R04因果分义只挂001239、001256、001261。001164、001614、001734、001962继续连接天人五衰、呼风唤雨、轮回、阴阳各自接口；本批不报这些背景完成。
- 001240按历史短称消费，保留批外依赖NOM-001062；不得恢复其active状态。名称、kind、owner、首锚、名字结构均未改。
- 002024采用878P1—4及940P10修正；638P53仅辅助。唯一明确列出的候选旧claim撤用为ZHOR-003879。撤掉筛选关联不等于证明不存在其他外源。

## 来源与负向范围

- 现有SRC-MOE-REVISED、SRC-LOCAL-CRITICAL和SRC-CTEXT-CLASSICS行只读。每个词条的URL、版本、访问日、资格和适用限制在JSON逐源保存。
- 洪范固定版为2026-09-27标示版本、oldid=10641192，访问日2026-10-04；它是未核书影的电子录文，不是校勘定本。作为未编号source-row建议，不分配SRC号。旧CTEXT入口403；ZHOR-003917里的“后世道书水神／属性辞书”不随本批继承。
- C2声明对原P负向池实际抽查0项。其59项为正向关联撤回，不是no-upstream-after-search。232批105项亦是撤回候选挂接，不声称穷尽搜索。

## 核计

- C集合逐项匹配：R03 94、R06 58、R09 80、R02 26、R04 71；交集0。
- source key均落到本JSON已有source row或未编号建议行，无悬空键；建议claim总数527，本地329，外部198。
- 独立research/schema.md文件未找到；已记录现行nomenclature schema v2、manifest和sources.tsv／claims.tsv实际表头。
- JSON SHA-256：D1D41E1325F5F18389BE1267F7AEF5EB5A14F55CE8094C61408EB4C89D892255
