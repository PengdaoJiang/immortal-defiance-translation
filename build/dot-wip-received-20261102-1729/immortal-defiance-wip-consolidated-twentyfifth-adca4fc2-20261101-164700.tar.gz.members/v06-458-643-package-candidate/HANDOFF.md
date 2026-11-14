# TR-V06 M5 · 机械输入准备交接（非文学P）

## 可用状态

root已明确全齐后，本工具读取**186正式draft／11434稳定源段**，调用现有`validate_translation_units(validation_only=True)`，V06范围零errors／warnings；全部文件／源hash／段序／非空／必需题名覆盖通过。源实际只有**185必需题名**：SU522的`title_zh`为空，不发明第186题。随后186稿与24最终notes身份逐项再次核同。无缺稿；V06 control仍not-started，未正式登记、分ID或写repo/index/Git。

- 候选manifest：`[historical staging path omitted]`
- bytes：116148；SHA256 **`F2530AB8A8A38D9D9FED5ACE29BCFA9FA5FE9BEA8FC449B93C9437CCB5ECAC55`**
- **M5 subject SHA256：`C0C2AC0E5A8C368EA22F90A7E33D29A2DC6D91264F0567DFDAD94816EF36415C`**
- subject由`novel_pipeline.translation_work_package_subject_sha256(milestone_id='M5', exact TR-V06 scope, 186 source-ordered actual documents)`计算，**不是manifest文件SHA**。
- 正式意向：`data/editorial/m5/local-20261029/v06-642-643/volume-input-manifest.json`；由root原字节安装，不在此写入。

## 真实责任（不冒全卷本人译／读）

root指定卷P：`/root/complete_su220_draft`。其原本职**58章／3587段**，继承其他真实作者**128章／7847段**。后继只按实际部分保原作者，不把局部根修正改成新作者重做整章。

| 真实原作者 | 单元 | 源段 | SU范围 |
|---|---:|---:|---|
| `/root/complete_su220_draft` | 58 | 3587 | 458–465, 498–513, 530–537, 554–561, 586–593, 610–617, 642–643 |
| `/root/draft_su270_277_scenes` | 56 | 3484 | 466–473, 490–497, 522–529, 546–553, 570–577, 602–609, 626–633 |
| `/root/complete_su219_221_drafts` | 56 | 3402 | 474–489, 514–521, 538–545, 562–569, 594–601, 634–641 |
| `/root/draft_su228_230_scenes` | 16 | 961 | 578–585, 618–625 |

manifest的`production_responsibility.production_notes_inputs`列24份正式notes准确path/fullSHA/bytes及原作者header行；每一稿都列保存的notes指针。P220对应8份本人已有批说明，其他3作者合16份。原完整源读、自核及真实局部消费由各原说明承担，不由技术转授为卷P本人已读。卷P应实际判断连续性、必要接缝／源载体和披露，诚实区分本次新读、本人既有读与继承；不强制重复未变全卷文学验收，也不以机器覆盖或抽样替未来M6。

## 末端hold／后继状态

- 631P27／633P75：`v06-626-633/local-issues/adjudication/art-herb-adjudication.md`，8384B，SHA`8EF8374360E9900A3FB91485578AD30711854FDEBA7447CB8BBB9E7A98D4349B`；仅相应完整载体。
- 631P52：同域`peak-adjudication.md`，5826B，SHA`B2443CC751B6DEF2A31448AC07A7960902674BA8D78D5103C2C3DC231ACF30DD`，完整P2正文＋完整P1必注。最终notes07 L168以后真实记录消费／冻交，旧prefix待裁句不是当前hold。
- 643P45：`v06-642-643/local-issues/adjudication/adjudication.md`，5519B，SHA`4262FB9BB01CC4DE6E2BA36E805189D4E12D80F97B0F2D9075621CD4E056498F`，P2正文＋P1必注；尾批notes-v2已正式消费／冻交。
- 634–641最终notes 20978B，SHA`9604FD3B4434312DD8CB06A9A90223B4657F64F76A9EACDE45F7322B0F84A68D`，含640／641与639 Dao-heart后继。当前639锁在manifest；旧639的明确Git`adf7955319cd74a47da1cac00064f23e94e51207`仅为可选保留出处，不是恢复旧树／新增运行门槛。
- 精确闭合选行在`local-closure-navigation.json`。V06 issue台账无本范围条目；这**不等于源义未知消失**。各实际正文必注、竞争表面、叙述声源／推测限制继续属于接受对象。技术未重新文学裁定。

当前剩余卷级工作只有真实P阅读／判断／dossier冻结及root唯一接收；不把候选齐全冒称produced。

## 最小真实P dossier

参考既有`data/editorial/m5/local-20261028/v05-455-457/volume-producer-dossier.md`的**结构与字段**，不要复制P228的第一人称阅读数／文学判断。新正式意向：`data/editorial/m5/local-20261029/v06-642-643/volume-producer-dossier.md`。

实际冻结时由真P写：`task_id=/root/complete_su220_draft`、`role=producer`、`stage=M5`、`scope_id=TR-V06`、`input_sha256=F2530AB8A8A38D9D9FED5ACE29BCFA9FA5FE9BEA8FC449B93C9437CCB5ECAC55`、`subject_sha256=C0C2AC0E5A8C368EA22F90A7E33D29A2DC6D91264F0567DFDAD94816EF36415C`、准确`formal_target`和**本人真实**`confirmed_at_utc`。正文须有真实连续性／声音／源疑和继承处分、阅读边界，不能由本技术稿代签或把上游已读证明冒为本人重读。此文件未替P生成任何dossier正文或冻结时间。

## 复用预览命令（只写外部候选）

```sh
python -B [historical staging path omitted] --repo . --output [historical staging path omitted]
python -B [historical staging path omitted] --repo . --prepare-manifest --producer-task-id /root/complete_su220_draft --output [historical staging path omitted]
```

第二命令只供**root要求刷新且P尚未锁输入**时使用，会重新写prepared时间从而改变manifest文件SHA；已冻结后不能悄改。当前无需重跑。helper SHA`E8BFA9C1B437351DE690001C5BFDA368ACA80218D6612C96E87F79F29A122780`。它复用V05的content准备与V01 Inputs／pipeline原语，只窄适配458–643、186／11434／185题及真实责任；不调用V05 main，不重验V01–V05。接口`content_candidate(root,temp,producer,domain)`返回形状与V05相同，供root后续窄接收适配导入。

本工具**没有--execute、receipt-ID或登记出口**。实际登记仍是root唯一registry＋control原子出口：未来窄适配仅TR-V06、保既有6produced和所有M6未起，不直接把硬锁V05的installer当V06执行，也不重新文学验收旧卷。root供应真实unused receipt、准确dossier/hash/UTC后才可登记；本准备未分配任何ID。

`technical-verification.json`记录实际新V06成功路径、屏蔽631时必须失败的机械负例和--execute拒绝；`preparation.json`列全部186稿及24notes引用，不复制正文或整工程。候选目录属现有WIP选择范围。
