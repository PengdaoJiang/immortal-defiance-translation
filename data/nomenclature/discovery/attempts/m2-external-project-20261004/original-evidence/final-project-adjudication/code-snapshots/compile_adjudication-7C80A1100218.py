"""Serialize the adjudicator's decisions after reading; never infer them from C.pass."""
import json, hashlib, re
from pathlib import Path

ROOT=Path('.')
JOB=Path(__file__).resolve().parent
CPATH='data/nomenclature/discovery/m2-external-project-20261004.counter-review.json'
CJOB='build/cli-construction/resume-m2-final-project-counter-20261004-p/job-01'
AJOB=JOB.relative_to(ROOT).as_posix()
CHASH='0AB6AEB6B96485082659B87096B66C033C8654B5B044E7000648CAB73EBEF579'
TASK='01a10619-79fc-7dc3-a7e5-6568554afc31'

# These are authored dispositions, entered AFTER the complete semantic reading.
# The ranges address the immutable C array, not a future or computed pass pool.
DECIDED_RANGES=[
 (0,16,'OTHER_IDENTITY'),(16,141,'F198'),(141,480,'F388'),
 (480,563,'L115'),(563,743,'L499A'),(743,886,'L499B'),
 (886,909,'LAST24'),(909,1079,'M329'),(1079,1080,'EXTRA_FORM_DUPLICATE'),(1080,1081,'M329'),(1081,1391,'M391'),
 (1391,1416,'OTHER_IDENTITY'),(1416,1512,'TP96')]
BASIS={
 'EXTRA_FORM_DUPLICATE':'茶境是C实际额外检查的单项。同物、同形和同关系允许记录去重，但两处出现及旧记录历史不能抹掉；只接受这一输入的明确范围。',
 'F198':'四文化当前限挂把真实词义、称名构件与小说制度分开，限定具有辨义用途；不以背景填机制、姓界或宗教归属。因此采用本组明确选择及限制，未选旧关联不恢复。',
 'F388':'前批当前判断保住材料、功法、主体与感知的本地分层，也限定词族共享的实际入口；来源未被用来认证小说术效或全书规则，因此本组可按C所限用途采用。',
 'L115':'本组文学联系说明了句面、形象或节奏的具体用途，并保转录、转引、版本及声音层次；比较没有被提升为作者借用事实，故采用当前限界。',
 'L499A':'本组把文化名形与小说对象分开，类比、称号、数量及阶段仍由小说证据承担；没有以共有构件推出全名典源或同一对象，故采用受限应用。',
 'L499B':'本组当前称谓或概念的论证保存了指称、声源和条件，文化背景未替代姓名或身份内证；必要的后出纠正已进入当前用途，因此采用。',
 'LAST24':'最后批的独立C及第三A对辞书义、当地语用和取源未证分别负责；后继投影已保实际修句与限制，足以采用，不把旧P中被覆盖的句子一并接受。',
 'M329':'中329本组有具体构件或本地派生关系，来源只在该接口服务理解；概念、所指、声源及未定结构均未被一般文化背景吞并，故接受C的当前应用边界。',
 'M391':'中391本组所选背景与本地用法有明确联系，跨词泛挂及错误声源由后出差分排除；采用限域判断，保传闻、比况、阶段及版本资格。旧引文的已解决待办不复活。',
 'OTHER_IDENTITY':'本组类别、词形或退出去向以已裁的本地所指为依据，未拿文化关联充当同一性证明；当前差分与该理由相合。采用确切字段范围，不替旧项其余内容重签接受。',
 'TP96':'本TP接口保留准备材料的声音、动作、时点及条件，外证只支持明确选出的构件或文学比较；没有把整份TP改包成新N1。因此接受当前挂接及后出限制。'
}

# Explicit adjudicator reasoning for the disputed/new interfaces and longer chains.
SPECIAL={
 'item:NOM-000781':'明确接受本PROJECT新提案：canonical_owner_id由TERM-0446清为空。831的第二步悟境与元神仍在肉身的说明，与1281王林后创道术不是同一对象；继续连向术法owner会抵触已裁分立。此次空值由本A裁，不倒署旧retirements A；不删除TERM-0446、不新配owner、不改旧M3关系。彭祖仍为文本传闻。',
 'item:NOM-001169':'接受旧独立dream A所裁后创道术及当前必要短形映射，1281先于1413题头的命名不倒置。自身悟道用途不使781成为该术源头；种魔的一次用途、1414无意心魔与弃炼化、后融合均保原限制。',
 'item:NOM-001921':'明确接受保FORM-000214、去当前重复FORM-000545：359P58体内抗封印和379P48临敌喝出均指茶之意境的茶境短形，出现时点不同不足以再立同形。只去重复记录，不删后一次出现或旧545历史，不补新ID。此额外实审只覆盖item:NOM-001921。',
 'item:NOM-000459':'接受大罗构件的有限背景；该词具有称名辨识价值，却不证明小说星域或宗门就是传统大罗天。四项补保以其真正独立C/A为据，不把此C扩署另194组。',
 'item:NOM-000640':'接受罗天构件的有限背景；传统词义帮助理解名称而不建立两套宇宙地理同一，当前补保足用，不恢复过宽地域对应。',
 'item:NOM-003191':'接受蓬莱名称背景，名称的仙境联想有用而乱法赛事、下注、生死斗和胜者取宝仍属本书，不能把整套规则归给外典。',
 'item:NOM-001309':'接受昆鹏的鹏构件有限比较，保昆原字；外证不授权校为鲲，不证明姓氏或神格，故可采用而不补整名古源。',
 'item:NOM-003053':'接受当前只选ZHOR-012903／SRC-M2-L499B-030及既有单点A；它是理净署名解释《中论》的辅助，不是029个人页或机构统一立场。王林“我理解的”、结束又非结束而成空及说出梦结的条件必须并存。',
 'item:NOM-001616':'接受姓名独立C纠正及item同步：河族／川河族的全称关系未定。川形印记及后出的水波印记族长不能闭合女子或圣女职位，既不确认为同族，也不宣布必异；被选身份不变本名。',
 'item:NOM-002571':'接受当前王林作为朱雀觉醒者的共指及阶段限制，文化朱雀不证明持号者；当处正在第三次觉醒不改成已完成。',
 'item:NOM-002413':'接受独立姓名C恢复金叶衣着图纹的纠正：古战画面所见图纹与老道解释火团的短链可相接。不能过度收缩为毫无当地说明的区别词，也不补完整符族等级、姓氏或现实宗教职务。',
 'item:NOM-002519':'接受独立姓名C恢复王林共指：1013P65、72—73与1061P37的短证闭合持称者及受保护者。老者未见本人、不知序列来历的疑问仍留，文化朱雀不替传承资格作证。',
 'item:NOM-001696':'接受王林判窥涅、邪气青年叫三品天仙的双声源及item同步；这一个例不能产生全书等级换算表，旧“旁人／场外”说明不再采用。',
 'item:NOM-001660':'接受双人合称及情爱眷侣层；姚惜雪转述父亲所知数万年前，两人一府并非父亲另知第四府。不由道侣字典义抹掉情爱，也不补法定婚制。',
 'item:NOM-000813':'接受后出专案813→514，当前叶字、resolved和四段七字修复的锚相合；仍保借王林身体发声、雷吉回忆、似乎与神智模糊，不据文化C重批身份或将历史夜字当现行别名。',
 'item:NOM-001729':'接受1729→878，只继承dawn真正旧独立A；524部落不是189宗门或188功法。收短历史文字不成为新研究完成量。',
 'item:NOM-000267':'接受整件长衫的artifact类别；谭布仍为unresolvable-source／ISSUE-M1-FOR-U002。中心语类别明确不解决源字问题，故这不是暗中通过M1新校字。',
 'item:NOM-001413':'接受连姓云决名的已审结构；后证可以供研究，1939当地莫非的疑问不能因此消失。',
 'item:NOM-001498':'接受黄龙真人短称与姓界未定；整体称名有据不意味着黄／龙汉名切分或排除它，亦不凭外典联同形远古人物。',
 'item:NOM-003336':'接受祭祀礼俗基础义与小说职衔的分层复用。辞书不证明持职者族属、现实礼官制度或人身献祭；所献王林肉身不是老者自献，无神智元神是老者声称，代代职分不等于血缘。NAME852 proposed及清旧receipt符合真正独立last24 A。',
 'item:NOM-003338':'接受司徒南自述中假龙假凤的同性亲密情境及贬抑婚恋角色比拟；自利话语、窥看和刻录不证明许可，也不足定具体行为、婚姻或固定性身份。近形文化材料只作比较，不是四字直接典源。',
 'item:NOM-003339':'接受近便易得机会的惯语及司徒南调笑声源；王林随后否认道侣意图，故不能以古典求荐故事改其目的或补已得女子。',
 'item:NOM-003340':'接受未然强迫关系设想的当地语用；“到时候／不愿意也得愿意”不能被通行结果义洗成自愿，也不能补已婚、怀孕或既成性行为。做式书证不替煮式定最早出处。',
 'item:NOM-003353':'接受11117688实际核取版及无情的有限思想对照；9852906仍仅P历史记录，不说两版已比同。柳眉当地冷漠不被庄子对照抹去，不并其他功法。',
 'item:NOM-001991':'接受当代茶艺组织较初级称名的窄比较，不搬古代制度、五级规则或三年摘要。近十年经历归4P19叙述者而非女子自述，当前修正足以解除原冲突。',
 'item:NOM-002010':'接受撤掉无法定位的早期仙侠魔火类型史后，仅用魔构件的多义；“可以说是”的谨慎类比保留，既不续造毒火机制，也不声称旧源不存在。',
 'TP-067':'接受符构件书写语域及轮回分义的六接口后继A；两卷画轴与生死轮回画轴分物，星数分时点，三祖“莫非”不升格。背景不生产绘符造兽或宗教图式。',
 'TP-075':'接受W01楚译嵌套叙事与心說／心悦各存；悦慕不知的诗句张力有用，不将白薇轻吟变公开告白或性身份事实。朝问道仍单沿F11改句，不转署W01核了F11。',
 'TP-162':'接受造化两辞义分流及后出A的时序纠正：832P78已有执掌命运譬喻，836P24再明执网者，不能写全场首次。鱼网与回赠分别使用，不新增辞书第三义、神格或寓言来源。',
 'TP-178':'接受印器／手势／术名辨义而非三密来源认证；927P50确有菱形手势，不能套另一例无手指结印。矛与印、真器与幻体、两层王族条件各存。',
 'TP-189':'接受王湾固定页共享联及该页异题记录，不说两首相同或亲校古籍；小说生／升及1230P26定位保留。阶段代价、信术／魂铠和为婉儿／没有关联张力不能用诗境消解。',
 'TP-230':'接受李清照首联的两分句局部回声；小说少当、省动词不等于页面任一完整异文，战歌余文不并入诗。思想、回忆、发声及接唱层次和我被／我辈原字照存。',
 'TP-274':'接受019256／057短梦辞义与019266／058李白序文两接口，各负其责；不把李白倒署为辞书已核，不收唐文粹异题。四场声源、句序、停顿及心琴无外响保留。',
 'TP-323':'接受《中论》整理转录与理净辅助的限域资格；外力改变有因、二者成果及结束／成空转折仍归王林自释，不替他调和为各派标准定义。',
 'TP-327':'接受因果R02与缘过程G16并存；开掌为因、握为果、过程为缘由叙述承担，不增加王林口授或佛教手印来源。旧筛选计数不是后继未结清单。',
 'TP-338':'接受温酒段节拍比较的条件措辞，未温、续温、饮而寒和后出温了又温分开；不证明作者反写或九个月连续战斗。仙酒相邻文学接受不能替代本项研究及正式接收。',
 'TP-381':'接受独立C新增且经A采用的变数biàn shù词级证据；数珠sù不能移证变数，由／有异调及两断句不删除。保存凭证原字，不据标准音否定小说解码或新增方言说。',
 'TP-402':'接受王弼本有限文化参照；失去、重凝、消散条件不是有生于无的直接同义。国师署名和隐手声不合身，1967／1971为源单元而非年份。',
 'TP-408':'接受辞书鸡肋背景，撤未核《鸡肋编》附加故事而不宣判故事错误；或许、十三／十五层和两人互贬保声源，不转客观魂铠排名或补每次犹豫心理。',
 'TP-422':'接受背景仅挂TP吼辞的劫时／轮回接口，019264／019265从当前选择移除且不复用占号；NOM2251保其独立R28传闻链，不因同形重签或撤销。',
 'TP-423':'接受心亡／忘可见构形与两种字书转引、声义邻接；不立纯会意唯一字源，不定人物口音或心理规律。外声、心内和记忆声及墨智后出回指不抹平。'
}

def main():
 if (JOB/'handoff-locks.json').exists(): raise RuntimeError('Frozen handoff')
 raw=(ROOT/CPATH).read_bytes(); assert hashlib.sha256(raw).hexdigest().upper()==CHASH
 c=json.loads(raw); assert len(c['group_reviews'])==1512
 assert set(SPECIAL)<=set(x for g in c['group_reviews'] for x in g['checked_input_ids'])
 first=json.loads((JOB/'stdout.jsonl').open(encoding='utf-8-sig').readline())
 assert first['type']=='thread.started' and first['thread_id']==TASK
 ledger=json.loads((ROOT/CJOB/'reading-ledger.json').read_bytes())
 lr={x['group_id']:x for x in ledger['records']}
 ranges={i:b for a,z,b in DECIDED_RANGES for i in range(a,z)}
 assert set(ranges)==set(range(1512))
 judgments=[]
 for i,g in enumerate(c['group_reviews']):
  b=ranges[i]; assert lr[g['group_id']]['batch']==b
  ids=g['checked_input_ids']; assert len(ids)==1
  # A manually judged all records above. C's pass field is deliberately not used.
  reason=SPECIAL.get(ids[0], BASIS[b])
  n=g['inheritance_basis'].get('name106_current_independent_review')
  if n:
   reason+=' 姓名八栏采用当前独立姓名C/A的该项判断及必要同步；文化C不代签姓界，后证知识不取消当地披露条件。'
  t=g['reason']
  marker='本次实际接口处置（优先于旧引文不相容部分）：'
  if marker in t: t=t.split(marker,1)[1]
  if n: t=n['item_review']['reason']
  for p in ['我同意本输入在当前投影中继续采用这一受限判断：','我同意本TP输入按当前包装C的逐项判断采用：']:
   t=t.removeprefix(p)
  t=t.split('本判断来自下列实际阅读的旧C定位')[0]
  t=re.sub(r'\s+',' ',t).strip()
  quote=t if len(t)<=240 else t[:240]+'……（选摘，完整判断按下列JSON定位继承）'
  row={
   'group_id':g['group_id'],'record_sha256':g['record_sha256'],
   'checked_input_ids':ids,'disposition':'accepted',
   'reason':reason,
   'inheritance_basis':{'locked_review':CPATH,'json_pointer':f'/group_reviews/{i}',
     'adopted_fields':['reason','current_adopted_limits','inheritance_basis'],
     'batch_reason_key':b},
   'scope':'PROJECT-required' if lr[g['group_id']]['required'] else 'C实际额外检查的单一输入'}
  if ids[0] not in SPECIAL: row['C_judgment_locator_excerpt']=quote
  judgments.append(row)
 output={
  'schema_version':2,'stage':'M2','scope_id':'PROJECT','task_id':TASK,
  'producer_task_id':'01a0b8cd-4168-7bb2-a7fd-afa33b150d85',
  'counter_reviewer_task_id':'01a105f1-b039-72b0-9eb6-d05cacd23d40',
  'review_output_sha256':CHASH,'producer_output_sha256':c['producer_output_sha256'],
  'subject_sha256':c['subject_sha256'],'screening_sha256':c['screening_sha256'],
  'chinese_projection_sha256':c['chinese_projection_sha256'],
  'overall_disposition':'accepted','stage_accepted':False,
  'meaning_of_acceptance':'仅接受确切pre-receipt整包的文学裁定及本JSON所列实际checked范围；不写正式receipt、不替标准装配事务、不宣布M2阶段通过。',
  'candidate_root':'build/cli-construction/root-m2-combined-20261004-p',
  'reference_resolution':{'base':'.','review_attachment_base':CJOB,
    'note':'本A路径均相对仓库根。正式复制C内的附属相对路径仍按C原job解析；逐组旧锁、逐项来源、访问日期及投影指针留在原锁C，不再整链复制。逐组摘录仅助定位，不能独立消费或覆盖所指C的完整限制、后出专案和本A具体处置。'},
  'read_chain':[
   {'path':'data/nomenclature/discovery/m2-external-project-20261004.producer.json','sha256':c['producer_output_sha256'],'scope':'完整'},
   {'path':'data/nomenclature/discovery/m2-external-project-20261004.inputs.json','sha256':'97268C895ED0DC2CA90716B0807306DFF2A2B1477C447B4B874BA6162D7A3B0F','scope':'完整'},
   {'path':CPATH,'sha256':CHASH,'scope':'全部顶层内容及1512组的当前reason、limits、特殊处置、独特旧C原文／旧A摘句和106姓名八栏；字节相同段落以可逆索引共享，未以摘要替代独特实质判断'},
   {'path':CJOB+'/counter-review.md','sha256':'48B9669ABFC5F2E9CF8FA070FB04C02B6549AE7B83D49B5CFDEC878A5233CDBF','scope':'完整'},
   {'path':CJOB+'/interface-decisions.json','sha256':'6CC49FB19274D602AEB9109C334E7A17B3A8115FE85FDBB5E9D66DDF16526979','scope':'完整：83 item、2 TP、4 name、10 batch'},
   {'path':'data/governance/incidents/m2-current-name106-20261004.adjudication.md','sha256':'6D31DF7B298DBFA1D0ECBDFE05A7786169971A9DDE057B02691623615028F91A','scope':'完整：106八栏、三行五栏纠正及九处同步的第三裁范围'},
   {'path':CJOB+'/reading-ledger.json','sha256':'136D8038559EF16EEB7BF29A5ECF12D9D6377B2B5FFDD1606857283A27686CB9','scope':'全表映射核对；文学实读以C原文及本A实际分段阅读为据，账内布尔值不是阅读证明'}],
  'actual_scope':{'input_dispositions':3765,'screening_groups':2118,'inherited_members':1449,
   'required_groups':1511,'required_modes':{'reuse':1457,'no-additional-external':34,'historical-exit':20},
   'adjudicated_groups':1512,'accepted_groups':1512,'rework_required_groups':0,
   'extra_checked_input_ids':['item:NOM-001921'],
   'inherited_negative_spot_checks':27,'historical_negative_unread_count_retained':1458,
   'negative_scope_note':'全池去向可接受；逐项文学裁定范围只等于C checked_input_ids。27沿原独立链，1458保原历史未查范围；未扩为排除池全审。',
   'current_name_rows':106,'current_name_fields':848,'name_interface_synchronizations':9,
   'C_directly_read_novel_paragraph_ids':c['actual_review_scope']['directly_read_current_novel_paragraph_ids'],
   'A_new_novel_paragraph_read_count':0,'A_external_urls_revisited':0,
   'reading_method':'实际按冻结C数组0—1511逐项读完；相同字节引文只读一次，以reading-map的原字符串ID及精确区间保持映射。机器计数、散列与原C实读均不转署为A新研究。'},
  'batch_adjudication_reasons':BASIS,
  'specific_adjudications':SPECIAL,
  'new_proposal_adjudication':{'item_id':'NOM-000781','field':'canonical_owner_id','before':'TERM-0446','after':'','disposition':'accepted','reason':SPECIAL['item:NOM-000781']},
  'context_and_registration_decisions':[
   '接受90来源登记差分及141组准确重投影；008／009后退不为凑数复活。822为来源登记数量，不是本A新访数量。',
   '接受18未选追加退出及未选历史claims保留；旧锁保留不等于当前采用，19历史claim不因此删除或晋升。',
   '接受文学115的70格行隔符转空格：66 claim格、4 source格的正文字符及标点不改，机械核对支持无语义差异，不重开生产。',
   '保留24 warnings已审有界处置；781／1169按独立分立及本新指针裁定，其他22不因风险提示开新研究。',
   '接受503份重复A尾文、554份无新增挂接正文等的清退边界；减少1994781字符不记成新完成研究。四限保恢复，不计入无新增清退。',
   'C重现manifest仅路径不同，assembly-summary仅246姓名差分列表顺序不同、按键相同；这些不改变受审subject。'],
  'bounded_uncertainty':'未证明每个排除项绝无上游来源；作者取材路径、最早年代、未取得原版及词源归属仅保锁链所述资格。未定姓界、河族全称、谭布源字及其他本地歧义未被当前接受消除，不新建全池复审义务。',
  'rework_required':[],
  'group_adjudications':judgments,
  'handoff':{'readable_rationale':AJOB+'/adjudication.md','verification':AJOB+'/verification.json',
    'next_step':'根以此最终JSON真实字节出A receipt并复制正式data，三任务真实链只进另一个装配副本；标准m2-repair-assemble预检与正式事务完成前，M2仍未正式accepted。'}}
 (JOB/'adjudication.json').write_text(json.dumps(output,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps({'groups_written':len(judgments),'task_id':TASK,'sha256':hashlib.sha256((JOB/'adjudication.json').read_bytes()).hexdigest().upper()},ensure_ascii=False))

if __name__=='__main__':main()
