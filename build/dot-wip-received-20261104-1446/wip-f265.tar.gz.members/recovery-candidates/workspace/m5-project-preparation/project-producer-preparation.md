# M5 PROJECT producer 准备清单

本件只供 root 接续工作，尚未冻结，也不是文学 P 交付、receipt、阶段快照或接受结论。准备任务 `/root/prepare_full_draft_acceptance` 只在仓外写作；root 仍为唯一正式写者和 ID 出口。

## 已核清的入口和边界

- 按现有 `docs/workflow/translation-production.md`，M5 为完整英文初稿。13卷＋TR-META 各一份真实 P；全书另有真实独立 PROJECT P→C→A。M6/M7 未授权。
- 当前观察 HEAD `94681fe423e7c66f474771453b3b0d95eeafd163` 有2079完整draft、120697源段、23 metadata。12/14 package为produced；V12/V13尚未正式登记。现行approval与snapshot均not-started。本文未独立重跑saved-unit或全书QA。
- 执行入口的1915数目已过时，只继承其操作边界，不作本次准确阶段事实。等待真实V12/V13后冻结，不以本工作索引代替原生快照。
- 原生归档实际位置是 `data/editorial/history/M5-full-draft.zip`。合同／milestones旧build路径不用于另建归档。原生树是2079正文＋status.tsv、translation-issues.tsv、translation-work-packages.json、metadata.json，共2083文件。
- 用户不承担校对或签核；真实任务身份、原生产者和局部独立责任不得伪造或改署。工具通过只证明结构与身份，不能替代文学判断。

## 当前真正待到输入

1. V12原P对同一九宗十三门15处与既准 `Nine Sects and Thirteen Schools` 的实际窄修及有效卷P。当前是未闭合问题，不预写已修。
2. V13准确全卷P、两卷正式producer receipts及控制成为14/14 produced。
3. root使用现行管线的实际M5 freeze结果：M4 accepted、全部full-draft-v1事实、准确源critical、上游M4 evidence digest、2083树及归档身份、原生replay验证结果。
4. 全书拟approval的准确payload和领域目标。`notes`是payload，必须在P锁前定好，不得交C后再改措辞。

## 最短冻结顺序

1. root完成实际V12窄修、两卷原P确认和正式package接收；未改旧卷的有效文学及QA直接继承。
2. root执行现行 `freeze-stage M5`，保其真实输出和确定性领域归档。不能手填machine_facts，也不能预设未来archive/tree hash。
3. PROJECT P实际消费这份冻结输入及14个有效卷／metadata producer论证，分清旧完整生产、自读、局部C/A和本次新综合判断。不重新核读全书，不递归复制每个旧job或冻结链。
4. 确定拟 `full-draft-approval.json`：schema/source critical/translation snapshot/notes为实际治理payload；状态、receipt IDs、dossier、updated_at只是治理字段。用现成 `governed_subject_sha256` 计算唯一subject，不能用archive raw SHA或snapshot文件SHA替代。
5. 准确P dossier及必要manifest先由root接入既有M5领域，P首次确认准确目标和字节，再交不同真实C及A。字节和目标未变不另设搬移后cmp或重复签认。
6. C读取锁P及有效必要链；A读取锁P/C，实质处理所有本次争点。root最后据真实链及阶段QA设置approval、delivery锁和M5接受。P本人、计数、保存单元QA均不能自签accepted。
7. 完成M5后停止，不开M6/M7，不发布、共享或GitHub推送。

## 可继承的结论与不能扩大的范围

- 有效M1–M4、TP、当前命名／风格及源原件按准确版本继承；只因真实内容或依赖冲突再窄核。
- V01的参考数后继、V03/V04的登记接口、V11六稿19EN字段后继分别连同原实质dossier消费；薄件不是全部文学内容，也不意味着所有旧稿需再审。
- 原卷P直接生产与继承章数保持原身份。PROJECT P可依有效卷P完整生产论证综合全书初稿形成事实，但不把读取卷P说明冒称逐段新读120697源段。
- 已有局部P/C/A的准入仅及其准确对象、完整正文与整注及适用条件；不得扩成全章、全卷或全书M6已审。
- 源疑、源数量／时序张力、暂不唯一恢复的文字及对应信息损失不能因M5完整而消失。完整draft可同时保有经真实独立处置的未决源义；目标处置完成不等于中文修复。

## 2073／2074不可丢失的现行事实

实际持久记录为 `data/editorial/m5/local-20261102/v13-2072-2079/recovery-SU2073-2074/local-source-issues.json`，与同域receipt及真实源／译文原件一同消费。它是现行逐锚局部台账，无需追加TGT或全局M1两表。未安装4101–4103候选不是本次依据或必需前置。

- 2073 P29保“犯人”；凡人是强猜测非获准改字。英文潜能句不说囚犯确实在场或死去，`prisoners[1]`和完整Source note 1不可拆。
- 2073 P34保“一切未知”；位置是强猜测非校定。正文的 `[wording unclear in the source][2]` 与完整Source note 2保住词义缺口，不认证新未知领域。
- 2074 P1保“如鬼哭似凄后”；后→吼仍未唯一证成，后hòu与吼hǒu不是同声调。正文只消费可定声效和有限凄意，完整第二比较未恢复。¹、Source note标题、完整源注随en保留，管理notes或侧载文件不能替代其实际可见性。
- 2073现行P4 `68DFECF2A7407D11DA412280804A9CF7232841A3ED163276E52377BFC01617BF`；2074现行P5 `C12A351E998C40EE3A6565ADFA0D62DD97FB795F3E3E2B9F297DB9D9C52859A8`。这些metadata后继不改已审正文与整注。
- 源A2073程序补充 `8E68A4A073674D6714F18383BB37A0A4F46E6579F7BFF0032F01FBFCD22942FB`、源A2074补充 `C9C0989E54EF401FC843E72C3BEE7EE641BE2ED4C9824E9BBDE30435A79FE8F8`均撤回全局M1后继唯一前置，保留所有文学限制；英文原A适用补充明确继承准确正文及可见注处分。
- 源身份：`/root/resolve_source_2073_p`、`/root/resolve_source_2073_c`、`/root/adjudicate_source_2073`；2074对应`/root/resolve_source_2074_p`、`/root/resolve_source_2074_c`、`/root/adjudicate_source_2074`。译文身份分别为`/root/draft_unit_2073`、`/root/review_unit_2073`、`/root/adjudicate_unit_2073`及2074同名后缀任务。
- 既有C/A已检完整呈现及受影响连续场景，现有输出携注实证沿其准确原件继承。不因阶段组合再跑未变输出测试或重审其余61／53段。未来若实质删注、改正文或改输出路线，再按真实差分处理。

## 本次尚需真实覆盖的PROJECT工作

- 全部14份有效producer主论证与必要薄后继，尤其原生产责任、卷内／跨卷连续性、命名接口、源疑／整注限制及收口处置。准备期已查看有效登记、部分主论证和上述三锚有效接收链；尚不声称已完整消费全部14份。
- 对新增V12修订与V13卷P采取实际差分消费，不重签旧13卷已闭部分或自裁既有独立判断。
- 从已有实际卷P证据建立全书初稿的叙事、人物声音、披露次序及副文本的有据综合；如确见一个跨包冲突，回到它的准确原段和必要邻景，范围由该冲突决定，不按固定抽样配额或全书第二遍审稿。
- 给PROJECT C/A留下准确继承／新判断边界与未决，不只交数值清单。独立C/A应反证M5形成事实、版本及重要条件，不把本链命名为M6全卷双语复审。
