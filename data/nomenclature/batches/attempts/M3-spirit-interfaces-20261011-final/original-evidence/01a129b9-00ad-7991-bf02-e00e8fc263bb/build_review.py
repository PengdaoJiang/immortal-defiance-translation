"""Serialize this C's authored opinions and exact read/dependency inventory.

All paths written are under this job. This is packaging, not literary adjudication,
source processing, standard table assembly, or future receipt creation.
"""
import json
import pathlib
from verify_review import ROOT, JOB, P, CID, PID, sha, obj, write_json

assert not (JOB/'handoff-locks.json').exists(), 'Do not overwrite frozen C outputs'
payload=obj(P/'precise-deltas.json')
reasons={
 'S1':'702先肉身崩、再元神显龙并带物遁走。展开的名词结构保主体／形态两层，primordial仍修饰雷龙；神识勾冠和耗神限制不动。',
 'S2':'753明确非人形、754肉身留地、755两人元神争斗和散雷重聚，排除新兽、第二元神或已死；now限当地已变状态，展开复合能听清关系。',
 'F1':'756感受主体是身体及元神、P8实际融合者却是元力；775凝成老者元神操控王林肉身，778两元神各有动作。只换AY29确定的名词槽，保初次成功／再次未成、未全掌握和788撞壁。',
 'H1':'1457尸队、头顶绿火与尸油融合元神连续明示，their及复数回指诸尸，mingled with保精神与脂油共同成火；不变活人自燃或纯魂火。',
 'H2':'这是P后继的状态说明：母根既裁不等于此完整句既裁。历史待审字节可保，不能给C/A接受状态或正式表字段赋值。',
 'R1':'1620P11—12金环直接从天劫裂缝出现；P22—26封王林；1620P47—48及1621P17/33/36/39—40逐渐夺控。旧仙妃来历没有此场源证，新句修正来处、受事和时间次序，当前中文首见notes已正确。',
 'R2':'1620箍额、封元神、封魂的同一受事均为王林，her会转给未在此动作中的女性；his修正实义。保身神魂三层和回顾试句had sealed，但sealed不增全身不能动或已死。',
}
inheritance_reasons=[
 '族类主名的primordial指太古，不能因元神根协调被误换；保原类别而不把各式雷龙都并入。',
 '器物复合名及单复数沿原字节；四、五、余二为当地数量，投影、剑气和实剑不能混计。',
 '623明说眼前为投影，624投影随阵崩不证真剑销毁；only/his/projections均留，his=凌天候。',
 '晶体名字可承original-spirit构件，初未知仍用黄菱晶／the crystal；物与入晶分神不合成同一人格。',
 '胡娟转述的三线索保持短句与声源，不能认证足以开阵或救醒；此处不另裁人物／地点总根。',
 'Life-Sealing Ring器名沿用；仅R1/R2修本行错误，三层封印不变成命运更改、三实体环或即时死亡。',
 'human lamps保尸体器化的朴素名称；单数、复数和当地green flames可沿用，不成活人灯或灯罩器。',
 '1460是脑内画面，In the vision限制时间层；burned on不认证现实已耗相同年月或永久不灭。',
 '774识名归白发怪人且未全掌握；普通融天地不自动登记为2293，形如融道于体等不合并。',
 '只继承天地／身体前缀，末名词槽须由F1覆盖；不得保回旧primal spirit或整句改成world。',
]
out={
 'counter_reviewer_task_id':CID,'producer_task_id':PID,'stage':'M3',
 'context_policy':'isolated-context','status':'completed-counter-review-recommendations-only',
 'reviewed_producer_sha256':sha(P/'producer.md'),'reviewed_payload_sha256':sha(P/'precise-deltas.json'),
 'recommendation':'support-seven-exact-operations-and-ten-bounded-inheritances',
 'operations':[{'op_id':x['op_id'],'reviewed_operation':x,'C_recommendation':'recommend-adoption-with-stated-use-limits','C_reason':reasons[x['op_id']],'readable_reasoning':'review.md; use-review.md'} for x in payload['operations']],
 'inheritance':[{'id':x['id'],'reviewed_record':x,'C_recommendation':'retain-exact-bytes-with-bounded-scope','C_reason':reason} for x,reason in zip(payload['same_byte_or_structural_inheritance'],inheritance_reasons)],
 'new_operations':[],'blocking_literary_findings':[],
 'known_input_change':'Only AGENTS dispatch allocation changed; old exact bytes recovered and current authorization separately locked.',
 'limits':'C recommendations only. No formal acceptance, receipt IDs, subject projection or future payload approval. No whole-spirit replacement.'}
write_json('operation-dispositions.json',out)

scopes={
 'agents':'当前规则全文实读；旧P版本按其日志item_1恢复精确字节，仅为核实调度变更事件；两版本不互覆盖。',
 'receipt_contract':'全文实读，身份与三任务链、收据和subject合同；本C不生成正式收据。',
 'critical':'完整文件哈希核验；正文阅读由同锁段表642窗承担，非全书新读。',
 'paragraphs':'完整文件哈希＋642所选记录独立核对、提取和全文实读；其它段不记文学阅读。',
 'items':'仅1246完整行实读；首见notes正确，不因其不含后续史而修正。',
 'm2':'只核版本，按已裁M2继承，不宣称重审快照及M2。',
 'cultural_A':'全文实读；实质消费21—33元神U4与气力边界及53—67责任／锁。其余未重审。',
 'BZ_P':'1—15、31—57实读；33—53魂神肉身及具体跨包提案为直接依据。',
 'BZ_uses':'定向完整读21、114、122、124、129、131、135、144、159、177、183及相邻已显示判断；其它命中仅导航，不冒431行全文。',
 'BZ_sources':'1—15实读；NEW-YUAN、NEW-SEP-REL和未取全文限度继承；无新外访。',
 'CU_inputs':'机械读取其绑定并核BZ三件归档哈希；不是全文文学阅读。',
 'DD_uses':'1—67实读；35—49的U4／气力界线直接消费。',
 'DD_sources':'1—27实读；E2直接消费，不把旧访问转署C。',
 'DD_lock':'只核字节绑定，直接身份／范围从文化A和DD有效段读取；不称全锁文学阅读。',
 'species_AC':'177/185的完整旧行在精确载荷中读毕，并对原文件字节、行和span复核；相关其它段只导航。',
 'species_AY':'1—20、57—59、108—113实读；相关检索仅定位，59确认未另替两元神槽。',
 'species_choices':'1—15、60—85实读；明确主选和消费优先，相关检索仅导航。',
 'species_base_choices':'30—37实读，631完整行及与雷兽的局部区别。',
 'species_C':'29—35实读，631完整意见为本案对象依据。',
 'species_C_main':'1—31、47—74实读；完整包范围及未变责任按原A继承。',
 'species_C_forms':'有限关键词导航与字节锁；没有本案新FORM操作，不称全稿重读。',
 'abilities_AY':'1—32实读，29直接载体。',
 'abilities_AF':'250—259、455—463、675—690实读；257/460/680/686/688直接相关。',
 'abilities_C':'全文81行实读；仅承本案意识、用法及前件责任，不作171项重审。',
 'abilities_C_uses':'1—48实读，意识组及ayL901—1080为直接相关判断。',
 'abilities_C_items':'74完整2293逐项意见实读；48神识相关导航，不称全171行阅读。',
 'abilities_C_forms':'有限关键词导航与字节锁；不称全46形式重读。',
 'artifacts_W':'619、623、632完整实读（632亦由载荷核对），其余相关命中仅定位；不消费废弃第十一批。',
 'artifacts_AY':'87、105—109、136、179、304、334完整实读，及其完整组合；其余匹配仅定位。',
 'artifacts_C':'1—7、54、66、69—79、82、102、114、122完整实读；U1及四器相关组意见直接消费。',
 'artifacts_C_sources':'1—7、29—34实读；32元神来源限度直接消费。',
 'artifacts_C_forms':'有限关键词导航与字节锁；没有本案额外表形，不称85形式重读。',
}
full_A=['species_A','species_local_A','species_zh_A','ji_A','abilities_A','abilities_local_A','artifacts_A','artifacts_local_A','counterwalker_A','artifacts_zh_partial_A','artifacts_zh_remaining_A','brush_A']
for key in full_A: scopes[key]='全文实读；用于本有限范围的有效顺序／边界确认，不重裁其不变内容或消费在途稿。'
entries=[]
for row in obj(P/'input-locks.json')['inputs']:
    path=ROOT/row['path']
    entries.append({'key':row['key'],'path':row['path'],'sha256':sha(path),'bytes':path.stat().st_size,'P_recorded_sha256':row['sha256'],'same_as_P':sha(path)==row['sha256'],'C_actual_access_scope':scopes.get(row['key'],'仅核已引用P/C的交接字节；文学身份／优先级依据对应已读A，不冒整份锁的文学审读。')})
for name in ['handoff-locks.json']+[pathlib.PurePosixPath(x['path']).name for x in obj(P/'handoff-locks.json')['outputs']]:
    path=P/name
    scope='全文实读' if name in ['producer.md','use-decisions.md','precise-deltas.json','effective-previews.md','reading-scope.md','qa.json'] else ('642源段全文实读，元数据另逐段核对' if name=='source-windows.jsonl' else '字节／引用机械核验；不借脚本或清单声称文学阅读')
    entries.append({'key':'direct_P:'+name,'path':path.relative_to(ROOT).as_posix(),'sha256':sha(path),'bytes':path.stat().st_size,'C_actual_access_scope':scope})
extras=[('governance','docs/editorial/codex-governance.md','全文实读'),('CU_root_P','data/nomenclature/batches/attempts/M3-cultural-20261011-complete/P-CU-producer.md','1—13完整实读；30、50等明确元神／气力最终行及组合责任定向读；完整206仍按母根A继承')]
for key,rel,scope in extras:
    path=ROOT/rel
    entries.append({'key':key,'path':rel,'sha256':sha(path),'bytes':path.stat().st_size,'C_actual_access_scope':scope})
write_json('input-locks.json',{
 'counter_reviewer_task_id':CID,'producer_task_id':PID,'stage':'M3','context_policy':'isolated-context',
 'identity_source':{'path':(JOB/'stdout.jsonl').relative_to(ROOT).as_posix(),'event':{'type':'thread.started','thread_id':CID},'full_log_hash_locked':False},
 'immediate_review_input_sha256':sha(P/'producer.md'),'governed_P_payload_sha256':sha(P/'precise-deltas.json'),
 'current_entry_source':'User/host provided current section; continuation page/history not reread.',
 'inputs':entries,
 'known_input_differences':[{'key':'agents','P_sha256':sha(JOB/'agents-at-producer.md'),'current_sha256':sha(ROOT/'AGENTS.md'),'evidence_event':'P stdout.jsonl item.completed item_1, command Get-Content -Raw AGENTS.md','disposition':'Current user-provided dispatch authorization; no change to literary inputs or bounded C authority. Preserve old lock.'}],
 'literary_inheritance':'All unchanged upstream reading/external-access/acceptance responsibility remains at the exact original P/C/A. Full file hash does not claim full rereading.'})

windows=[json.loads(x) for x in (JOB/'source-windows.jsonl').read_text(encoding='utf-8').splitlines()]
grouped={}
for row in windows: grouped.setdefault(row['source_unit_id'],[]).append(row['ordinal'])
parts=['# 本 C 实读、继承与证据范围\n',f'C `{CID}`，2026-10-11。本地来源 SRC-LOCAL-CRITICAL；正文B571、段表4D6960按input-locks完整哈希。\n',
 '直接 P 主稿、用法、七操作、十继承、所有组合全文实读；以下642不同源段在本轮重新显示并亲读。先前P阅读不转署为C。本C副本由当前段表提取并逐字段比对P证据。\n',
 '首次合并显示的774中段截断，后单独完整补读774P10—21。文学前件的宽关键词输出中被截断部分只作导航；实用依据已分别窄读，以input-locks的C_actual_access_scope为准，不计整包重读。\n']
for su, nums in grouped.items():
    runs=[]; start=prev=nums[0]
    for n in nums[1:]:
        if n!=prev+1: runs.append((start,prev)); start=n
        prev=n
    runs.append((start,prev))
    parts.append('- '+su+': '+', '.join(f'P{a:04d}—P{b:04d}' for a,b in runs))
parts.extend(['\n元神剑／晶／灯／环及族类、力量全部本案组合的独立处分见use-review.md。756—788其它未变滋养、分缕、吞噬等使用原已锁P/C责任；本次不声称完整重读该区间所有段。',
 '本轮仅为核AGENTS具体版本事件读取P stdout item_1；本人和P身份仅核各自首thread.started。不消费其它任务日志中的未交审稿或DP/DQ在途稿。',
 '没有外访，没有新增英语小说来源；历史URL、页段、访问日及未取全文限度仍归原任务。单个词界排除不冒充全书排除池复查。\n'])
(JOB/'reading-scope.md').write_text('\n'.join(parts),encoding='utf-8',newline='\n')
print('Prepared exact C dispositions, input locks and truthful reading scope in this job only.')
