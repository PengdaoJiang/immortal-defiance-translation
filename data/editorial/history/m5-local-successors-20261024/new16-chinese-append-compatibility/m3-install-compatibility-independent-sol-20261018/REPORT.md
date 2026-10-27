# 16新增：标准M2纯中文尾部追加兼容（私有）

执行者 `/root/m3_install_compatibility_independent_sol`；GPT-6.1 Sol／xhigh／ordinary。无正式写、Git、文学判断／新ID／未来收据。当前基底raw `7BF5A368D0C0A5D560C8638D9A820217B3335F84E80CC4E8D011DF6D84E7118E`，候选LF `2E4BF17F2354DFDD23DB31C64989BA57F7DE28A15910DFF8ABC17D3EF18B1B3A`。

## 根因与最小改动

没有另一条现成安全入口：accepted-successor的两个现有reader要求items／NAME完全同成员；非accepted-successor又要求真实旧M2／M3关闭，不能借道。仅改 `_m2_successor_name_splice` 与 `_m2_successor_candidate_english`：旧ID完整唯一有序前缀不动，保全部旧M3-owned NAME三字段和items的owner/status。旧NAME→item不重定向。新增items仅空owner／中文状态；本轮新增NAME仅proposed、pinyin/strategy/receipt空，且必须挂本次新item，不挂旧／未知item。未将新16伪装旧项，也不硬编码文学ID。

NAME witness只接受旧前缀（实际M2安装）或完整candidate（原 `_m3_post_m2_successor_prestate` 写后重建的现有调用）；后一路也检查新增行纯中文，不能用candidate自身作witness保新英文。后续函数／assembler无修改。source历史-prefix、English字节、M3 DOS、manifest约束及真实新PROJECT P/C/A／完整signed successor bytes检查均保原样。结构许可不是新资格或未签扩大范围的接受。

## 有限真调用

实际旧M2 7631／7632／7633和其gate真正需要的M0 0001／0002／0003经现成selected receipt reader核真。最后完成运行中原permission函数含原gate/兼容检查真实执行一次，NAME witness由实际签定输入／输出锁真实读取一次，不用臆造True模拟责任。全程另有两次未冻结测试尝试：最初仅选M2三输出使M0覆盖不全而诚实false；补足六输出后permission/witness与正向均通过，但负例把一条已经superseded的DOS再设superseded，未产生变化，脚本因此拒绝冒报“反例已拒”。最终改测真实不同dossier_path后全过。故真实permission调用总计3次（2 true／1 false），不伪报全程仅一次。

每次运行内重复定点测试均在所有锁同值的状态复用该次真实permission/witness返回，并用原M2 chain reader对每份责任参数复验；该测试替身不进生产patch，不充完整阶段QA。没有另跑M0/M1阶段验收；只调用本reader本来需要的permission。

现有3375 items／1299 NAME与原准确16／8尾行在内存组成输入，不复制全表或候选树；candidate路径只提供未变英语两表／manifest的只读字节映射。真调两个reader，原旧路线、16／8追加splice、candidate English保护及原post-M2表达式重建均通过；现有旧NAME单测方法也通过，未执行其模拟事务setup／装配。

31个反例拒：删除／插入／重复／替换ID、旧NAME item重定向、新NAME挂旧／未知item、旧M3字段变动、新英文／owner／approved、full-candidate witness藏新英文、无真实当前M2 A、旧P不能授权未签新16 root、English两表和manifest漂移。每条错误见results。

## 仍需真实责任与未做项

本轮原16 items inventoried/owner空，8 NAME proposed/英语／receipt空完整保留；12拟supported仍等待原P确认，代码和测试未升级任何claim。新16完整标准候选／新PROJECT P/C/A尚不存在，**未运行完整安装或阶段QA**。root/P1仍唯一组合/编号和正式writer；需其真实完整签定载荷及不同技术者核验后才接入。已有source-registry及完整acceptance检查未弱化，函数机械正例不能替它们。

M3新包对changed-scope无条件要求旧accepted chain是另一个既有接口事实；包边界尚未定，本轮不修、不造包链。未运行guard、源/M1大前检、fullQA、standard assemble/capture；未读P1活稿或处理其它文学范围。所有正式及锁定输入末核同字节。
