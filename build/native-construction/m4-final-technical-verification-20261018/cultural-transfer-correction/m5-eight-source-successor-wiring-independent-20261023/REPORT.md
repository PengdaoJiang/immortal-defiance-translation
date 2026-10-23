# 八源/M1最少接线：独立有界核验

核验者：`/root/m3_final_delivery_verification_sol`，GPT‑6.1 Sol / xhigh / ordinary。技术核验，不作文学裁定。

结论：真实四条新M1链的正向已补证，主体接线路径成立；但仍有一项调用完整性必修，当前准确候选不应直接接入。未运行完整QA、guard、build或装配安装，未写正式文件或分配ID。

## 准确版本与实际范围

- 正式基底raw `1FE6718045DB56B89AFBC4A75BAE386A8780EC3CC2C035CB2FB68EF20375F94C`；候选LF `4829CD4CA250BE8671A3B90D36990BE37F759B618A7911CD0F33DA56F85573C4`；作者patch `487E288C5B3C51FC71195E242EAA7D402B019D1C60A6ECC26DF3BB1E54534B8F`。作者16输出锁逐件核同。
- 完整读既有REPORT、patch、loader、helper、局部测试及必要M1/收据接口；未重做既有29件物化或61部件检查、未审文学选择。先前独立八源报告按原范围继承。
- 独立复跑作者9个局部测试方法：0失败、0错误。涵盖普通无delta实际旧P/C/A、拒绝坏路径/旧链冒新链、四账本与段/邻域/范围漂移、变化包不得重构、三TSV前缀及追加、仅三个既有M1定义变化和M2/M3相关AST/24前代集合不变。

## 真实新链私有正向

使用唯一出口实际7601–7612十二行，输出字节由既有`validate_selected_task_receipts`校验；27条精确选中输出（新12、对应旧12、未变V01-02旧3）全部通过。正式registry原件仍为`8F40D7A68D78C7110D48D6DBFF0321A53251EA44F8117BB771092CFC8E3F3446`。

仅在内存测试fixture中关闭旧四链12行status并加入真实新12行；四个逻辑账本的只读`read_bytes/open`映射到已冻候选字节。其他路径读原件，未替换任何manifest/hash/validator结果，未产生第二施工候选或正式登记。

实际执行完整`_m1_source_successor_reconstructor`：四份真实新P/C/A、完整scope、subject/canonical、原P与旧输入、四账本签署绑定、八行追加/五scope、基线及标准新旧源文重算均通过。新critical为`B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0`。真实前检发出的重构器用于未变V01-02，完整artifact校验`errors=[]`；四变化包分别尝试旧输入重构均拒绝。正式registry和四账本前后原字节未变。

首轮夹具只映射`read_bytes`，标准补丁校验通过`open`仍读旧issues而报未知issue；此夹具失败保存在`fixture-first-attempt.json`，随后补同四路径只读映射后正向通过，不掩作产品失败或首轮成功。完整结果见`real-chain-results.json`。

## 一项必修：公开token仍允许任意callback

位置：作者`m1_source_helper.py:1,158`及`candidate_loader.py:40–47`（patch约304–311行）。模块全局`_M1_SOURCE_RECONSTRUCTOR_CAPABILITY`配任意callable即可满足参数检查，没有绑定“该callable确由当前真实前检发出”。

独立实反例使用真实旧V01-02三方原件及完整scope/subject；仅把当前manifest四个全局账本锁换成真实八源后值。普通调用准确报两条input drift；传入`(lambda返回旧P的input hash, p._M1_SOURCE_RECONSTRUCTOR_CAPABILITY)`后，完整artifact函数返回`[]`，且真实source/M1前检未执行。旧hash为`A02292A5BA40DC4C34BFC81C59D8317AD68D7785CAC7472AE96A65F8CD232E9D`，模拟当前hash为`E62A0EADFB8F28E4E16751C9295A120A693316DD9335D84264F0DCB0259F380A`。详见`bounded-results.json`。

最小修复要求：保留现有完整前检和未变包精确重构条件，但不能以“任意callable＋可取出的全局object”作为前检证明；校验入口须只消费本调用真实前检发出的、与当前证据/重构器绑定的内部凭据。补上述实际token反例，保持普通路线与真实12行正向。无需新文学收据、全池关系表或新接受层。

此反例限于新增私有参数的直接调用完整性；未证明CLI/标准上层入口已绕过，也不是对Python进程任意改写能力的安全审计。

## 复现与边界

运行本目录`review_checks.py`可复跑9方法并重现反例；`real_chain_check.py`可重做精确数据视图下的真实链正向。两者只写本目录生成结果。输入锁区分所读/校验的准确字节，不代表完整文学附件重审。

不评价八修词句；原SU5 L264、SU55题头、SU60P25等未决/hold按已核原件继承。未验证尚未提供的完整源安装事务、M2/M3跨源继承、全182包安装、M3 PROJECT后继或最终gate。上述正向不是正式源安装或文学接受证明。修复仅需针对本项接口复核，不必重跑既有29/61结果或扩审其它阶段。
