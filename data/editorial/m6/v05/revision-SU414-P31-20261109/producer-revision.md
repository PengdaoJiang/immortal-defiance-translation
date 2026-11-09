# M6 TR-V05：414P31 独立局部 P 返修

真实 producer task_id：`/root/integrate_optimized_mainline/revise_v05_414_p31`。本职为新独立局部生产者，非原 P `01a1af5e-8bc8-7172-809f-6f6d86dada3c`，不冒用旧 CLI 身份。现行唯一正式安装出口是 `/root/integrate_optimized_mainline`；原角色停止的派工事实已继承，没有联络或唤醒它。

仅提交 `translation/en/units/SU-000414.json#/segments/30/en`，源 `SU-000414-P0031`、目标 `SU-000414-T0031`。这是一条未接受、未安装的局部后继。原六改和520段候选的其余责任仍属原 P/C，须与本后继经独立新 C、整片 A 处理；C支持六改及513段保留不等于整片已接受。

## 依据、范围与版本

先全文读现行2026-11-09版 AGENTS 及原 P 锁指定的 translation-production、style-guide、taste-profile。后三件与原锁同字节；AGENTS是21510 bytes / E78235DC258605D853C6C0E6C9FA4F289B791F0875D4FDDF561693028A2826F9 的新授权版，绝不冒称原P的17784字节旧版。

全文读原 P producer-reading、六条changes，原 C counter-review、reading-scope及C锁件；原P输入表按 input-locks 所列具体选域消费，不宣称它的全部读域都由我重做。当前SU414整段en、notes字段、题名和必要元数据实际读取；生成中文只从两份既存history JSONL经稳定ID及有界reader取得。先双语读414P27—45共19段，再独立连续顺读这19段的候选英文。源range实际加载66段是技术粒度，不算66段文学覆盖。

起点是明确Git `2dc14fd65a4ffaef07b53bbef02ccd6a115ec058`。旧P所锁 `edb8cca217b424e02b647f79716cbddfaba9e7fc` 对象本机缺失，git cat-file返回缺对象。本次实际读取同领域路径保留原件，并核与旧锁完全同值：20230 bytes / 62D81DBCD217BD7197F3CE93DF81E4A13201695644F1DE77E2B7324A793A36F2；同时核同当前明确Git blob。未声称实际读到缺失旧对象，没有搜旧树或按hash全局找文件。

当前unit notes准确为 `data/editorial/m5/local-20261028/v05-407-414/production-notes.md`；该说明已读，目标segment无notes键。本次不增删notes，也不解除任何其他段的注释。具体文件、bytes、SHA、Git身份、指针和真实读域均在本目录input-locks.json。

## 独立判断与完整后继

生成中文：

> 大地之上，三级以下修真国，绝大部分已经沦陷，要么灭国，要么成为仙遗族附庸。

源critical SHA256：`20ACEFA4CE20432C2A48EB20E0E0DFED63698016D8BD3E6B8B6205C95E15DFED`，patch_ids为空。

完整 before：

> On the ground below, the great majority of cultivation countries below the third rank had already fallen. They had either been destroyed or become vassals of the Immortal-Forsaken Clan.

完整 after：

> On the ground below, the great majority of cultivation countries of the third rank or lower had already fallen. They had either been destroyed or become vassals of the Immortal-Forsaken Clan.

我采用C提出的包含式修法，依据是本段与相邻战争推进，而非C的身份或票数。“三级以下”在这里把三级置于所述范围的上界，包含三级；原 `below the third rank` 则排除三级。P33继续写不论何级都遭进攻并有大量四级国沦陷，P39再写每个五级国自成战场。这一推进使三级的范围边界有意义，不能模糊成“低级国家”，也不能只写第三级。

唯一变动是 `below the third rank` → `of the third rank or lower`。`at or below the third rank` 也准确，但接在开头 `On the ground below` 后重复below，现选句顺畅且最小改动。`third-rank and lower cultivation countries` 可理解，却不如后置范围明确。比较不将所有其他句法判成错义。

大地上的空间落点仍接王林飞行与黑雾；`the great majority`保绝大部分而非全部；`had already fallen`保已经沦陷；第二句保灭国和成为附庸两种结局，没有把亡国加写为每个居民被杀，也没有把附庸弱成自愿同盟。仙遗族专名、施受对象、时间与语气不变。此段是战争叙述，不被移入P42才开始的逃难修士消息框架，也不添王林推测声源。19段连续候选英文读过后，三级及以下→四级→五级的节奏和P42的声源转接仍成立。

## 国家等级词根及不扩大范围

实际读 TITLES 当前准确原件的 `/item_records/10` NOM-000092（三级修真国）和 `/item_records/17` NOM-000161（修真国）完整记录、各自当前C/A完整记录；通过原表指定judgment_view读取并核原件身份。另读原titles P的49—58行、原A AH01完整段与generic/third/fifth三条item处分。country/rank表示国家及其修真势力分级，不是个人境界、数量或出现顺序。保country，不复活有个人状态歧义的cultivation state，也不因此撤销具体国名中State的许可。

本地407—414旧P/P2 country载体与对应C/A国家段亦按锁中选域实读，保通类与专名分层及414P42报道条件。那些旧载体仍由其真实旧链负责，不由本次阈值修复重新签名。本次不把“以下”的处置泛化到其他叶级、境界或全书阶序，也没有新增命名或源修hold。

## 继承而非新审

原P六条after仅由原件引用，未复制整表、改字或转署。原C对415P24明确保留旧过去反事实为可成立竞争，新句是语境优选；我保留该处分，不采原P较强的绝对排除说法，也不将P27过去反事实同改。

417P58完整mandatory source note、finger作者说明及carrier的source_note/limits，继续依原P输入锁的 `/inputs/5`、`/inputs/14–17` 联合有效。不得回退index finger、猜具体指类或中文校源；本段概括不替代原完整注。416P56须保有效P2的the others（原锁 `/inputs/12–13`）；419P50/P52/P55继续restriction而非ward及其原有限度。上述源段及指向旧链本职未重新逐件文学阅读，只经已读原P/C的完整处分继承，不能写成新审通过。其他源疑、声音和披露限度亦保原责任。

## 成本、限制与交付

源的每次有界调用读取SU414两文件合41764字节，外部认证索引539241字节；索引只作可再生成读取辅助，持久依赖仍是领域源原件及其内容身份，不保存本机索引绝对地址作为依赖。只读必要选域与有界原件，没有全语料冷准入、重建中文、全库QA或520段重读。身份hash和指针核验不替代上述文学判断。

仅写本目录四件，未改正式稿、源、旧锁、receipt、状态、continuation或Git index/ref；未commit/push/上传、未派生或互投。GitHub数小时量级汇总与Drive原频率交父任务统一处理，本职不创建额外同步。

本文、changes.json、input-locks.json将在首次冻结前由本人完整回读，output-locks.json只在回读后确认准确三件。后续独立C/A身份留空待父任务真实派工，不预填接受、安装或最终QA。
