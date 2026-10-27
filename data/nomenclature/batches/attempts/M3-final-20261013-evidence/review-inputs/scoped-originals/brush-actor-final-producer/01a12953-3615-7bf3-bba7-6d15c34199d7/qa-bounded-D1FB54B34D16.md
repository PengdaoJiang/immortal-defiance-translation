# NOM-001663 局部返修：有限只读QA

- 身份：本job stdout.jsonl 第1条为 thread.started，thread_id与本P一致；不使用owner或继承任务ID。
- 输入锁：根部分裁定、指定P handoff锁及载荷、指定C handoff锁及review、B571正式读本、items.tsv、段落清单及AGENTS哈希与已核字节一致。
- old_value：与当前只读 items.tsv 中唯一 NOM-001663.notes 字段逐字相等；new payload恰含一个对象、一个字段，没有claim或其它notes差分。
- 动作复核：23个直接段落从B571生成文本定位；各段文本和SHA-256与锁定paragraph manifest一致。608P50–51许立国随黑刀追笔，P52王林追老者；610P5许立国持笔返回、P6王林拿取。608P12后的问答定位到610P31–35，条件为P29天魔音。
- 继承边界：没有复制重裁其余四条notes/两个claim；ZHOR-005733旧行、日期和receipt未作为输出差分；无claim变化、正式表写入、源patch、收据、外源或英语候选。
- 状态：有限只读核对通过；仅表示本地P产物与指定范围一致，不是C/A、正式QA或接受。
