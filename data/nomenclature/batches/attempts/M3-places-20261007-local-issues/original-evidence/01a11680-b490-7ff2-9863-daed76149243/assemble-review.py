"""Serialize this C's completed literary judgments and reading record.

The manually authored judgments below are not inferred from hashes or QA.
Only this job is writable; this script refuses a frozen job.
"""
from pathlib import Path
import json, hashlib, csv, collections

ROOT=Path(r'.')
JOB=Path(__file__).resolve().parent
P=ROOT/'build/cli-construction/m3-techniques-places-titles-local-20261007-cr/job-02'
C_ID='01a11680-b490-7ff2-9863-daed76149243'
P_ID='01a1166a-4659-7120-8321-cb54a2c61412'
assert not (JOB/'handoff-locks.json').exists(), 'Frozen: stop'
def obj(p): return json.loads(p.read_text(encoding='utf-8'))
def sha(b): return hashlib.sha256(b).hexdigest().upper()
def write(n,d): (JOB/n).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def rel(p): return p.relative_to(ROOT).as_posix()
h=obj(P/'handoff-locks.json');d=obj(P/'precise-delta.json');u=obj(P/'use-bindings.json')['records']
scene_groups=[
 (0,23,'U01','1912–1918：条件招揽、传述进入方法、王林怀疑与实际神识入场分开；处所式不移动肉身。'),
 (24,62,'U02','1919–1943：闯／通过／失败／未继续及计划有别；十九层、所到宫殿、旁人猜测和金光外围全保。'),
 (63,73,'U03','1944：水／冰／叶／幕／镜为远观；其内图景不等于观看者肉身同处，招揽条件不省。'),
 (74,94,'U04','1945–1946：后九层释名保长者声源；当前没字不修。神识往返、分影认可、失败创伤及当处披露保留。'),
 (95,118,'U05','1947–1950：他人预断与实际通关不混；传承声音只王林可闻；武封无论过否、冥道欲去等条件不改。'),
 (119,134,'U06','1951–1952：离开意图／阻拦／后人禁斗及反事实伤害分清；仙皇、众人、海子各有声音。'),
 (135,149,'U07','1953–1956：同层各自试炼、冥道失败与王林过关、未闯18、元神精气和洞府肉身保留。'),
 (150,161,'U08','1957–1968：回忆、重逢、传闻、招揽和皇帝册封依原时序，九门仪式不并十九层。'),
 (162,172,'U09','1972–2073：冷笑、回认、比较、记忆、未闯和认得旧面孔分别依当地声源，不把后见知识倒灌。'),
 (173,174,'U10','仅称名题头；1912之试炼之地外层保，1918裸称保，原显示章号不变，不产章译。')]
special={
 0:'道一说若过九层还来，是承诺条件，不是已过关或已招揽。',
 1:'赤发老者同段首次提出共同名称，三次同名不得因重复合为一条。',
 2:'同段第二次命名在听者不知晓的说明中，保问答声源。',
 3:'同段第三次定义仙祖创造的奇异地方；属格不把创制者换成某位天尊。',
 6:'模仿太古神境为老者所听道一之言，不提早升级成叙述者直接历史。',
 8:'进入方法的仙族范围、安全闭关、元神离窍与六十息均在名称之外，不能被完整span消去。',
 9:'王林仍疑进入方法真假；之地外层不认证这时已经到场。',
 16:'已验证方法但从未去，不能将去过当作完成时。',
 17:'神识从盘坐肉身散出；同段两个处所称名各消费一次。',
 18:'同段方法回指仍是神识，肉身未转移。',
 19:'印诀隐藏神识波动，保条件和保护作用，不让grounds主名吞掉印诀。',
 21:'法宝所化由王林说传闻；不因命名将其变成无条件旁白。',
 24:'第二层天尊涅宫殿：裸名只供名头，层与宫殿保外围。',
 25:'前三层要求一次同时毁去星辰；第一次连续轰开算失败。',
 49:'此前已过者再闯可以跃过；不能扩成所有人均能跳层。',
 52:'同段整天尊涅的金光范围属空间转喻；不另造实体或场所根。',
 74:'年长者解释1–9、10分界及11以上理解明悟；不将第10层计作后九层。',
 75:'释Nie只指后九层；后句现行没字保持未校，不能由此认证Nirvana。',
 86:'仙祖分影永存是围观者据说，不由新名头升级成完整历史知识。',
 87:'同段再次提分影融地，仍保据说与分影／仙祖本体的区分。',
 90:'本处才披露防混入目的；不能写进初次介绍的译名。',
 91:'分影认可与皇帝册封分开；名称不取代具体资格叙述。',
 94:'十层以上失败会创伤且需谨慎；不把神识进入理解为不会受伤。',
 98:'雪雨心中判断王林不会成功；实际过关不可提前混入该断言。',
 100:'传承声音说留感悟，只有王林能感知；两个裸称各保其指向。',
 101:'第二裸称仍在传承声音，机会／得传承的条件不得省去。',
 102:'王林由所得产生新认识，利益不倒灌第一次称名。',
 108:'武封许诺不以过十二层为前提；不译成过关才给承诺。',
 111:'金光似从幻影散出并笼罩皇宫，保似然与两处空间，不硬化为远观者在试炼内。',
 112:'冥道向仙皇说欲去闯十六层，尚非完成事件。',
 126:'禁斗规定是当前描述，须连下段后人制定的限制。',
 127:'后人规定不触发天尊涅变化／抹杀；不要由trial译名虚构自动惩罚。',
 128:'武封说未避开将神识受损，为反事实，不写成王林已经受伤。',
 131:'海子反驳中比较魂铠认可与试炼难度，保说者声音，不代裁实力。',
 137:'两人同时进同层也不会相遇，各自试炼；不改成面对面争斗。',
 141:'十七层倒卷出的是冥道尊；保与王林稍后成功不同。',
 142:'道一认为即便不过也足显存在，若过则久帝或来，是条件推演。',
 144:'所谓鲜血为元神精气；明说并非肉身而来。',
 149:'原肉身仍在洞府，由海龙在旁；不得把先前离开理解为肉身传送。',
 156:'从第五层到十七层的既有叙述保原，不借统一名头重计层数或校字。',
 158:'册封挑战为皇帝仪式；所提仙祖分影认可为先前事件。',
 159:'九门象征皇权，与试炼十层资格不合并。',
 161:'朕册封属于仙皇这次发话，不能以1946分影事件替代。',
 162:'现行第一层及黑发王林阴冷／残忍笑容保留，不补十。',
 163:'久帝猜测力量来由，不升格为无声源结论。',
 164:'回认仙祖分影、雕像、名字为王林此处经历，不倒灌早章。',
 165:'仙祖创造试炼之地的明述独立保留，名中属格不改成其所有物。',
 166:'武封曾过十九层是其经历；不归给王林。',
 167:'门派诸人从传闻及迹象认出白发跃天尊，为渐认，不提前全知。',
 168:'九人战力堪比十三层、其中一人波动如十四层，不指他们都参加过。',
 169:'王林已学六道是后期事实，不推出所有关卡或所有参加者同所得。',
 170:'当前幻见与先前天尊涅所见凶兽相联，保曾见与似发觉的认识限度。',
 171:'大长老据说有天尊实力，却没有去闯；未参加不能改成失败。',
 172:'多人仅被王林认作曾见之人，不在此批量补名或重述全部关卡。',
 173:'SU-001912显示第1921章，完整天尊涅试炼之地只发一次Trials和空间外层。',
 174:'SU-001918显示第1927章，原裸名不强补grounds。'}
first=[
 '支持1390完整／短式与1389同头；grounds为透明空间外层，不合并两个治理对象。',
 '支持词族一致性及文学代价比较；Nirvana的积极语源依据撤出有效消费，专业备用译头仍可用。',
 '支持Nie释名片段；保长者声源、后九层及1945没字未校，不预断完整宗教涅槃。',
 '支持汇总行同步，精确单片段后继；同一行其他名称不纳本C新采用范围。',
 '支持撤Nirvana积极借义，继承通关所得最低意义和未校字限度；不额外改中文。',
 '支持撤one cause与恢复一个名字的条件设计；当前界外实字不支持Inner安装。仍缺中文patch实际P/C/A、安装及新中文上的英语实际重绑定审裁。',
 '支持现行our side／those保炎雷子我彼与同时分区控制；明列不发出冲突地域字的代价，保昆虚、七彩界原因及似。']
ops=[]; use_rows=[]
for i,o in enumerate(d['operations']):
    if i<7: rationale=first[i];group='R2-1518' if i==5 else ('R2-1537' if i==6 else 'R1-fields')
    else:
        k=i-7;x=u[k]
        _,_,group,base=next(g for g in scene_groups if g[0]<=k<=g[1])
        rationale=special.get(k,base)
        use_rows.append({'use_index_0_based':k,'operation_index_0_based':i,'source_anchor':x['source_anchor'],'source_text_sha256':x['source_text_sha256'],'upstream_line_1_based':x['upstream_line_1_based'],'consumed_span':json.dumps(x['consumed_span']),'consumed_surface':x['consumed_surface'],'full_noun_construction':x['full_noun_construction'],'contextual_short_form':x['contextual_short_form'],'C_disposition':'support-current-proposal-awaiting-distinct-A','reason_group':group,'C_reason':rationale,'direct_read':'当前完整原段／题头已亲读；连读窗口见review-source-context及reading-scope。'})
    ops.append({'producer_operation_index_0_based':i,'producer_delta_sha256':sha((P/'precise-delta.json').read_bytes()),'reviewed_operation':o,'C_disposition':'conditional-design-only-current-installation-blocked' if i==5 else 'support-current-proposal-awaiting-distinct-A','current_adoption_supported':i!=5,'reason_group':group,'C_reason':rationale,'not_A_or_accepted':True})
write('delta-dispositions.json',{'counter_reviewer_task_id':C_ID,'producer_task_id':P_ID,'producer_handoff_sha256':sha((P/'handoff-locks.json').read_bytes()),'status':'completed-counter-review','binding':h['binding'],'operations':ops,'retained_BX_actual_fields':[{'reviewed_field':x,'C_disposition':'support-retention-only','C_reason':'准确保留BX现存后继及共同天尊词头；非重签全体称号。'} for x in d['retained_BX_actual_fields']],'heading_interface':[{'reviewed_field':x,'C_disposition':'support-retention-plus-local-outer-span','C_reason':'三字名头保持，处所外层按175绑定173项消费，174项裸称不添。'} for x in d['heading_interface']],'R2_source_units':[{'reviewed_unit':x,'C_current_adoption_supported':i==1,'C_reason':first[5+i]} for i,x in enumerate(d['R2_source_units'])],'remaining_work':{'R1_and_1537':'Distinct qualified A must read exact P/C locks and explicitly adjudicate; no acceptance here.','1518':'Current installation blocked. No Chinese patch payload P/C/A supplied in this handoff. Obtain exact-anchor/baseline-bound Chinese repair P, real distinct C and qualified A; after installation, bind actual English successor to actual regenerated Chinese and independently review/adjudicate affected bytes. No future hashes certified.','1945':'Retain inherited narrow minimum sense and unresolved 没字; no expansion or patch here.'},'accepted':False,'M3_passed':False})
with (JOB/'use-review.tsv').open('w',encoding='utf-8',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(use_rows[0]),delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(use_rows)
context=[json.loads(s) for s in (JOB/'review-source-context.jsonl').read_text(encoding='utf-8').splitlines()]
groups=collections.defaultdict(list)
for x in context:
    if '-P' in x['anchor']:su,n=x['anchor'].split('-P');groups[su].append(int(n))
ranges=[]
for su,nums in sorted(groups.items()):
    lo=pr=nums[0]
    for n in nums[1:]+[None]:
        if n is not None and n==pr+1:pr=n;continue
        ranges.append({'source_unit_id':su,'first_paragraph':lo,'last_paragraph':pr,'count':pr-lo+1})
        lo=pr=n
write('reading-scope.json',{'counter_reviewer_task_id':C_ID,'context_policy':'isolated-context','actual_reading_date':'2026-10-07','body_paragraphs':516,'headings':['SU-001912#heading','SU-001918#heading'],'continuous_ranges':ranges,'actual_read_anchors':[x['anchor'] for x in context],'use_coverage':{'bindings':175,'body_paragraphs':162,'headings':2,'P_context_rows_also_read':137,'P_this_round_read_binding_flags_true':34,'remaining_bindings_C_now_read':141},'claim':'本C已在输出窗口亲读全部列出的完整中文，提取本身不构成阅读；与P source-context137行原字及hash逐一核符。','inherited_not_reread':'W/AY/BS未受影响369整包、TP/N0/M2整池、其他天尊称号全包均保旧责任；全书穷尽检索与未列段不是本C实读。','P_substantive_read':'producer/reading-scope/sources全篇；precise-delta182项与7保留字段/2R2/2题名/排除项全部；use-bindings全部175的完整不同文字、每项位置及共同字段全部；source-context135正文+2题头文字全部。','normalization_note':'共同重复文本读全部5类，175行独特定位逐项展开；逐字QA连接原JSON，不是抽样审读。'})
scope={
 'AGENTS.md':'全文亲读；现行入口用宿主所给节，不重读continuation历史。',
 'data/nomenclature/batches/attempts/M3-places-20261007-local-issues/adjudication.md':'全文亲读；仅执行R1/R2。',
 'build/zh-critical.txt':'仅整文件hash；中文实读通过同锁段索引逐段完成。',
 'build/manifests/paragraphs.jsonl':'516完整正文段亲读，确切锚见reading-scope；其余只机械过滤/文件hash。',
 'build/manifests/source-units.jsonl':'SU-001912/001918两题头亲读，其他仅过滤/文件hash。',
 'data/editorial/m2-chinese-nomenclature-snapshot.json':'全文版本字段亲读；只核F0CA绑定，不重算投影。'}
for x in h['outputs']:
    n=Path(x['path']).name
    scope[x['path']]=({'producer.md':'全文亲读。','precise-delta.json':'全部182差分、7保留字段、2R2单元、2题名与排除项；重复部分按完整不同文本＋175逐项矩阵全读。','use-bindings.json':'全部175独特定位、完整共同字段与全部五类不同consumption；逐条对应独立中文。','source-context.jsonl':'137行文本通过同字节核符的独立上下文全读；read_by保持P原责任。','reading-scope.md':'全文亲读。','sources.md':'全文亲读；本C另复访四确切来源，原日期不改。','input-locks.json':'全文责任／版本字段已读并锁核；不冒认各从属文件全文。','qa-report.json':'报告结构/有限范围及摘要读取、整件校锁；1064明细未逐行亲读，独立QA另作。','build_delivery.py':'只核锁，不执行也不声称全文亲读。'}[n])
oldscopes={
 'm3-places-resume-titles-counter-20261007-bs/job-01/producer.md':'R1被替换完整行59/61/63/69及其精确old/new；未通读整包。',
 'm3-places-resume-titles-counter-20261007-bs/job-01/use-review.md':'前28行连续亲读，尤其天尊涅声源/时序/原1945说明；其他未通读。',
 'm3-places-resume-titles-counter-20261007-bs/job-01/sources.md':'全文来源说明亲读，仅天尊及Nirvana相关结论纳入本C。',
 'm3-resume-natural-producers-20261007-ay/job-02/producer.md':'267/279完整旧行及所替换片段亲读；其他仅hash。',
 'm3-six-ready-counters-20261007-cc/job-06/counter-review.md':'1–67行已读，采用R1/R2和1945旧限度；其余疑点不重审。',
 'm3-six-ready-counters-20261007-cc/job-06/sources-review.md':'9–10行两来源亲读。',
 'm3-artifacts-titles-local-producers-20261007-bx/job-02/producer.md':'1–46行已读，消费仅1389及共同构件、优先序。',
 'm3-artifacts-titles-local-producers-20261007-bx/job-02/precise-delta.json':'operations40–43/45–47完整字段通过CR精确保留值亲读并与原JSON相等核实；其余未重审。',
 'm3-artifacts-titles-local-producers-20261007-bx/job-02/nie-use-bindings.json':'完整共同字段和175映射依CR逐项矩阵读/核；原new_head、consumption和各锚精确核。',
 'm3-artifacts-titles-local-producers-20261007-bx/job-02/heading-heads.json':'索引5/6名头通过CR准确保留值读取并原文件核实；其他11项未重审。',
 'm3-artifacts-titles-local-producers-20261007-bx/job-02/sources.md':'本地说明全文已读；本件只消费天尊词头先例及其限度，未重研其他组件。',
 'm3-org-chinese-titles-local-counter-20261007-cb/job-02/counter-review.md':'1–40行已读；本件消费共同词头/175用法/题名界面和未扩大范围。',
 'm3-org-chinese-titles-local-counter-20261007-cb/job-02/sources-review.md':'本地说明全文已读；本件只复核Heavenly/Celestial相关来源，不复访其他八页。'}
scope.update({'build/cli-construction/'+k:v for k,v in oldscopes.items()})
scope[rel(P/'handoff-locks.json')]='全文亲读，指定身份/版本/全部输出锁实核。'
inputs=[]
for x in obj(JOB/'initial-input-observations.json'):
    n=x['path'];s=scope.get(n,'仅只读hash／锁依赖检查，未声称本C文学通读。')
    if n.endswith('handoff-locks.json') and n!=rel(P/'handoff-locks.json'):s='只核确切handoff字节及链引用；身份/范围采用被实际读取的对应P/C正文；不据清单冒全文审查。'
    if n not in {y['path'] for y in inputs}:inputs.append({'path':n,'sha256':x['sha256'],'bytes':(ROOT/n).stat().st_size,'actual_reading_scope':s})
for n,s in [('data/governance/schema.md','全文亲读；不写收据。'),('docs/editorial/codex-governance.md','33–48行context_policy定义和边界定向亲读。')]:
    f=ROOT/n;inputs.append({'path':n,'sha256':sha(f.read_bytes()),'bytes':f.stat().st_size,'actual_reading_scope':s})
write('input-locks.json',{'counter_reviewer_task_id':C_ID,'identity_source':'own job stdout.jsonl first thread.started only','producer_task_id':P_ID,'producer_handoff_sha256':sha((P/'handoff-locks.json').read_bytes()),'binding':h['binding'],'inputs':inputs,'scope_claim':'Only declared actual_reading_scope is a C reading claim; hashing whole files is not full literary review.','context_policy':'isolated-context'})
write('identity-evidence.json',{'counter_reviewer':{'event':json.loads((JOB/'stdout.jsonl').open(encoding='utf-8').readline()),'source':rel(JOB/'stdout.jsonl'),'event_position':'first line'},'producer':{'event':json.loads((P/'stdout.jsonl').open(encoding='utf-8').readline()),'source':rel(P/'stdout.jsonl'),'event_position':'first line'},'logs_are_host_owned_and_mutable':True,'whole_log_hash_not_frozen':True,'P_C_distinct':True})
print(json.dumps({'operations':len(ops),'uses':len(use_rows),'body_paragraphs':516,'headings':2,'input_locks':len(inputs)},ensure_ascii=False))
