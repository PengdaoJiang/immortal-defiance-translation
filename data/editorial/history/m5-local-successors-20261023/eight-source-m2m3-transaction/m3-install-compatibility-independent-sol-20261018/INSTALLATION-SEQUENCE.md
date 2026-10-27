# 唯一出口/正式writer的最少顺序（准备说明，未执行）

1. P1在实际当前registry上只处理四旧M1链的生命周期并追加已分配真实7601—7612。旧链为1002/2002/3002、1005/2005/3005、1006/2006/3006、1007/2007/3007（均RCP-20261011前缀）；只能改准确status/notes，原行顺序/身份/输入输出不动。`assemble_task_receipts`/`_prepare_task_receipt_merge`只是append，不会关闭旧链；直接append后四包各有两个accepted A，标准M1 assembler会拒绝。技术助手不生成另一份registry。

2. 根先完整保住实际需替换目标的before字节及锁，再安装准确四账本/生成源目标和该唯一M1登记后态。不要用run_build顺便全量失效M2—M4，也不要冒称本准备已实现此事务。新源corpus用现成 `read_and_validate_baseline` → `apply_patches` → `segment_corpus`，必须为B180；仙逆.txt不写。

3. 新M2 snapshot尚不存在时，M1必须显式调用：

```python
assemble_m1_alignment_ledger(new_corpus, source_inputs=(witness_path, reviewed_append_path, immutable_old_critical_path))
```

三路径即P1 `source-bindings.json.source_inputs` 的精确引用，必须先按hash解锁。标准函数先完整核四M1链，未变scope/包由旧责任精确继承，不能把SU5/SU55/SU60的未决变approved。准确ledger及实际M1 gate锁按真实返回承接。

首段若由根复用现有 `_atomic_replace_file_set` 的rollback，callback会写的zh-review/gate必须从开始就纳入完整rollback目标，不能在事务外补写。该primitive保存所有payload目标before并在verify失败时回滚，不能把未列目标或额外文件写入当自动受保护。它不替根/P1生成最终M1目标，也不自动形成跨源文学接受。当前没有一个现成命令能仅append12行、自动精确关闭旧四链并完成上述所有写入；勿把append命令当该后继安装器。

4. 源/M1成功后的**实际**registry和控制才是M2新P签定的24项predecessor来源；4EC3只是未登记M1时观察，不能冻结作未来全量registry。未变旧材料直接引用准确不可变path+hash，不复制完整历史。P1准备physical M2 candidate-root、既有 `candidate_files`/output锁、119个现有治理字段的真实责任接续及真实新PROJECT P/C/A；三源引用放入既有input_manifest的accepted_successor。中文三字段/两用途已获局部A，但不是PROJECT输入或收据占位符。

5. M2事务在新snapshot落盘前，先由真正新PROJECT P/C/A及签定input取三引用，显式 `validate_chinese_alignment(new_corpus, source_inputs=three_paths)`。本目录第二部件给出这个责任/参数顺序；尚未接原事务调用。旧M2/M3/M4必须用对应D9 corpus/critical及完整签定控制验证；现有旧M3内部guard还会再取当前B180/M1，不能用仅替换外层参数或删除同源检查解决。下一准确patch须封闭这一实际调用点，未闭合不得执行安装。

6. 新M2真正accepted并capture后，普通无参M1验证才能从当前真实PROJECT签定三ref恢复；无需改四份已签M1 P或持续传隐含全局开关。M2/M3后继仍须严格24前态、真实两项中文/英语责任、用途/条件和未变成员继承，不补造全书新审签名。

7. M3两包的真实英语适用后继和PROJECT闭合依旧按现成m3-assemble/PROJECT路径；M4的D9全局绑定不得机械改B180或布尔true。49锚交集0只定位实际范围，不替代真实文学适用处分，不要求重译49锚/TP5。整个顺序只处理八源及两处实际消费，不合并16新增等旁线。
