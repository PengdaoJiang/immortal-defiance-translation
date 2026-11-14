from pathlib import Path
import json,hashlib
out=Path('[historical staging path omitted]')
m=json.loads((out/'producer-input-manifest.json').read_text()); inp=hashlib.sha256((out/'producer-input-manifest.json').read_bytes()).hexdigest().upper(); subject=m['project_subject_sha256']
s=(out/'project-producer-unfrozen.md').read_text()
s=s.replace('# M5 PROJECT 全稿生产论证：未冻结正文','# M5 PROJECT 全稿生产 dossier')
s=s.replace('真实 producer：`/root/prepare_full_draft_acceptance`。本件为该任务实际撰写的全书组合论证，尚待真实 M5 全稿快照及确定的 approval payload，当前不是可登记的锁稿，也没有 PROJECT accepted 结论。独立 C/A 尚须对最终准确工件实际工作。本文不改正式仓、正文、台账或已有作者记录。',f'''真实 producer：`/root/prepare_full_draft_acceptance`。Stage：M5；scope：PROJECT；context_policy：full-context，指完整有效 PROJECT 输入与其适用范围，不冒称重新对读全书。日期：2026-11-04 UTC。

formal_target: data/editorial/m5/project-20261104/producer-dossier.md

input_manifest: data/editorial/m5/project-20261104/producer-input-manifest.json

input_sha256: {inp}

subject_sha256: {subject}

本件是本人实际撰写、确认并锁定的全书组合生产成果，绑定正式冻结树及下述确定 approval payload。P 的生产工作已完成；PROJECT 独立 C/A 和最终阶段接收尚须分别完成，本 P 不宣称 accepted。本文不改正式仓、正文、台账或已有作者记录。''')
s=s.replace('当前实际 14 包均 produced。其选中收据、真实 task_id、输出路径和 SHA 由配套直接输入 manifest 列出；不另复制每个局部旧链，也不把卷级 producer 登记虚构成每卷已独立 approved。阶段快照应保存 2079 正文文件及 status、translation-issues、work-packages、metadata 四项，共 2083 个准确文件。快照树、上游 M4 接受身份与准入事实实际到达后，方能锁定本 PROJECT 对象。','当前实际 14 包均 produced。其选中收据、真实 task_id、输出路径和 SHA 由配套直接输入 manifest 列出；不另复制每个局部旧链，也不把卷级 producer 登记虚构成每卷已独立 approved。正式冻结快照确有 2079 正文文件及 status、translation-issues、work-packages、metadata 四项，共 2083 个准确文件。十四个卷／META 选中输出、本人已读三锚目标以及相关控制的身份均与冻结记录相符；既有文学实质输入没有因这次冻结改字。')
old='最终锁定还须由实际冻结记录给出：source critical、M4 upstream acceptance digest、2083 文件 target tree、archive 与 hash、真实 machine facts。PROJECT governed subject 取拟 `full-draft-approval.json` 中真实受控 payload，包括 source critical、translation snapshot 和确定 notes；不是 archive hash，也不是 approval 文件原始字节 hash。状态、receipt IDs、dossier path 与 updated_at 等治理字段按原生规则处理，不把待登记 ID 写进文学内容形成假循环。saved-unit QA 只作为既有检查事实继承，不能代替阶段 freeze、PROJECT 独立 C/A 及最终原生阶段验证。'
new='''本次新消费的正式冻结来自提交 `11102c1b358fbf94221615c00c547f7578313991`，`data/editorial/m5-full-draft-snapshot.json` 为 602430 B，raw SHA `3E224D1F94F4E2829D60A7E3B89B1B3378C8A6580F4C880BEEC79BC65B33A794`，实际 captured_at 为 `2026-11-04T14:09:01.080526+00:00`。其身份与边界如下：

- Source critical：`B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0`。
- Translation snapshot／target-tree digest：`DCA1CDC3B23A7434FEC4D29A2C733065041DECA2EE9046681C1D0BB65FEC7372`。本人调用原生 `_target_tree_digest` 对快照中准确 path/hash 清单计算，结果相符；不是重新逐章审稿。
- Archive：`data/editorial/history/M5-full-draft.zip`，12018046 B，SHA `CCDF7C70D7BD6D78DB9E618B87C622D868E444558FD9E64EF87E5EB3EDCBB241`。本人核得准确 archive 字节 SHA 和 2083 个成员路径与快照清单相符；不将中央目录核对冒称本人又做了一轮全树内容 QA。
- `translation_qa_valid`、`translation_issue_ledger_valid`、`all_source_units_have_complete_drafts`、`all_m5_work_packages_produced`、`metadata_draft_complete` 五项真实冻结 machine facts 均为 true。它们是准入的机械事实，不裁定文学质量，也不宣称所有源字疑问消失。
- Upstream acceptance digest：`F7D72C8E22D4840FD9AE60B0D06C27056F9563F57D3ECF6962F55708FDC6DFE7`。这是真实保留历史 M4 行的兼容身份，原行对应旧 source critical `D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A`，不是一份被找回的当前 B180 全构建报告。快照明确采用 `m5-current-bounded-inheritance-v1`：核现行已签 M4 输入和实际 pilot/style 独立链及受影响控制、与真实历史行兼容的当前 M4 事实，再执行实际 M5 准入和冻结；不伪称新做 M0–M3 全量验证。本人读了该解释及现行 freeze／governed subject／M4 边界处理的相关代码段，不冒称重审整个技术模块或 M4 文学链。

现行原生 freeze 在写 archive／snapshot 后执行实际 `validate_target_stage_snapshot`，并在成功后结束；本文继承这个已正式冻结结果，不把先前 saved-unit QA 冒作 freeze。快照中的逐文件清单和必要 watched-input 锁仍由该原生记录保存，manifest 不再镜像 2083 或 2182 条清单。

PROJECT governed subject 是配套 manifest 中 `governed_payload` 的原生 `governed_subject_sha256`，对应待正式登记的 `data/editorial/full-draft-approval.json`；不是 archive hash、快照 raw SHA 或该控制文件 raw SHA。确定的 payload 为 schema_version、source critical、translation snapshot 与下列整段 notes；其 native 计算值即页首 subject。状态、receipt IDs、dossier path 与 updated_at 等治理字段按原生规则排除，唯一正式写入者可据真实后续角色登记，但不能不经责任链改动 payload 或 notes。控制候选此刻为 in-review，P/C/A 引用留空等待真实登记，绝不以占位 ID 造链。'''
assert old in s;s=s.replace(old,new)
# Bind the exact immutable prose payload visibly, without creating another subject marker.
notes=m['governed_payload']['notes']
s=s.replace('## 六、当前结论与交接停止点','### 确定的 approval notes\n\n'+notes+'\n\n## 六、生产结论与准确交接')
oldend='''十四包的实际生产与必要有限后继已足以支持本 P 形成上述完整初稿组合论证。当前正文已写成，但在真实阶段快照、确定 approval payload 和正式目标绑定到达前仍未冻结，不填写虚构 subject，也不登记完成 receipt。

待准确输入就绪，本人只核实际新增的锁定身份、真实准入结果及其是否改变本文结论，补全必要直接输入 manifest，并亲自确认最终原件和正式目标。随后交真实不同 C，再由第三个真实 A 审完整有效链并处分。P 的工作完成不自称 accepted；root 结合独立接受、原生验证及实际锁定才能正式接收 M5。全过程止于 M5，不出版，不进入 M6/M7。'''
newend='''本人确认：针对页首准确 governed subject，十四包的有效完整初稿、真实独立的必要局部后继及已正式冻结的目标树，已经完成本 M5 PROJECT producer 的实际输入消费、全书组合论证和条件处分。本件及配套 canonical JSON 输入 manifest 的准确原件由本人确认并冻结给页首正式目标；root 可据本次确认一次性安放原件并登记实际 producer completed 收据。本人不分配收据 ID，不代正式写入或其他角色签字。字节和目标均不变时，无需安装后再造一层重复作者确认。

当前没有本 P 留下的新增文学返修项；三处中文字面仍未决、整注与完整段不可拆以及读者输出未获认证等限制均继续有效。没有把 draft 完整性、局部接收或机器五项 true 合并成 PROJECT accepted。下一步必须是不同真实 C 实读此锁定生产稿及其完整有效输入、处分其论证与适用处，再由第三个真实 A 实读完整有效 P/C 链并明确裁定；不重开未变原作者全章生产或已完成局部链。若发现真实新冲突，只返相应实际影响。

最终 M5 接受仍需 root 结合真实独立链、适用原生阶段验证及准确控制／delivery 锁完成；不靠本 P 自签放行。全过程止于 M5，不出版，不进入 M6/M7。'''
assert oldend in s;s=s.replace(oldend,newend)
(out/'producer-dossier.md').write_text(s)
print('dossier_bytes',len(s.encode()),'lines',len(s.splitlines()))
