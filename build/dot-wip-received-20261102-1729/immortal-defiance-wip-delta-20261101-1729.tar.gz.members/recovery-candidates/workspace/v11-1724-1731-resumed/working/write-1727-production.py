from pathlib import Path
import json,hashlib,shutil,copy
b=Path('[historical staging path omitted]');r=b.parent/'immortal-defiance-translation';f='data/editorial/m5/local-20261101/v11-1724-1731'
def lock(p):
 a=p.read_bytes();return f'{len(a)} B / {hashlib.sha256(a).hexdigest().upper()}'
p=b/'working/selfchecked-SU-001727.json';d=json.load(open(p));cs=[json.loads(l) for l in (b/'local-surfaces-02/producer/carriers.jsonl').read_text().splitlines()]
for c in cs:
 s=next(s for s in d['segments'] if s['source_paragraph_ids']==[c['source_paragraph_id']]);assert s['en']==c['en'] and s.get('notes','')==c['notes']
assert (b/'working/qa-units/SU-001727.json').read_bytes()==p.read_bytes()
shutil.copyfile(p,b/'final/SU-001727.json');shutil.copyfile(b/'qa-all.json',b/'technical/qa-1727-reception.json');shutil.copyfile(b/'working/1727-selfcheck-diff.json',b/'final-1727-selfcheck-diff.json')
a=json.load(open(b/'candidates/SU-001727.json'));diff=json.load(open(b/'final-1727-selfcheck-diff.json'));rev=copy.deepcopy(d)
for z in diff:rev['segments'][int(z['source_paragraph_id'][-4:])-1]=z['before']
assert (json.dumps(rev,ensure_ascii=False,indent=2)+'\n').encode()==(b/'candidates/SU-001727.json').read_bytes()
s='''# SU-001727《唯心故动！》完整 M5 draft 生产说明

原作者 `/root/resume_1315_1322_drafts`，2026-11-01 UTC。稳定SU-001727、显示第1737章、54段；题 The Mind Sets It in Motion!。正式拟本批同名production-SU-001727.md。仅候选制作，root唯一正式接收/收据/Git。本章draft不是全章accepted；三个独立A只各完整联合对象，其他51段仍由本作者本职全文核读负责。

## 实际全稿、源输入和原责任

本批native16:13:47生成，global B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0；本unit060A0E4951BAF440E9802DBB3AE15920C35EB77F0D995B6AFE4E73D0C0EFB692。54段逐段patch_ids实际均为空，不由标题normal猜正文。必要1723前接、1724–26中文全读有效；本54源16:56:30实际读、16:59:43完整初译，17:03:37全54源英逐段对照，17:04:01另轮连续全54英文读。原有效双核此次不重复；17:24:27完整实际读新C与A全文，精确载体核合不冒旧阅读为新C/A。

最终final/SU-001727.json __FINAL__。初稿18763 B / 472EFE077390D7C542D89E7D16869E8923D512167E0D3D3A76435C70E07F266F原字节保。两普通未冻自核P7/P49完整差分final-1727-selfcheck-diff.json __DIFF__，可逆全raw至初稿；52其他en/全部ID/源序/源SHA/题/注不变。P7删far，原源只星外不定遥远；P49certain to die保老者未来必死夸口，不先认证W已死。二处不是新A改串；三准joint与其原必注全未触及。

完整54源ID依P0001–0054一一对应，三必注只在P8/P24/P48，其他51文学无注native省键，章notes本正式说明地址。没有null、无空英语、无合并源段。相接1728旧未决P38不由本章放行。

## 全章已完成的本职双核与连续英语判断

前段塔内解释九转每九息，心动越快越难破，是角色所知机制而非译者补现实时间物理；普通mind不误为每次心跳，原九息不换seconds或固定总计。王林看到转星、星速变化与自身心绪对应，旁观金袍者的威胁、玄罗的犹豫交替，英文保三重声源。称谓Great Heavenly Venerable Xuanluo与Imperial Venerable of Daogu依现行TITLES/PERSONS完整边，不用Grand Celestial旧形、不把皇家尊号等同修为层阶。玄罗星外而非无据far，王林未因此知道他在场。

P8让的语法不整是独立联合案，不以中文修字消掉；P9玄罗判断不能破而心里仍希望，不能平整成全知必败。祖国皇尊闯阵的比较维持条件/往昔例证，不推全谱实力排序。W所遇不是看见名字就先知结构，心轮名与原人物认知在各自声源分用，普通源名出现不自动升级W全知。

中段转数推进、眩晕/目中图景与心绪更急互相加剧。P15地/旋转只以自然从句关系承中文所述，不声明新校字。P24独立所选planet外观图景/At a glance及其解释成本按下A，不把代词当字形已证。P26后退时距离“不减少”明确保not diminished in the slightest，不借前后空间逻辑改not increased、unchanged或更远；没有改源或用P24的A跨签本段。第五转才完全不见星样与此前似涡旋程度不同，不能提前完全变形。

观者以修为强弱预测失败与W亲历恐怖均保比况和说话位置。P31出了/外关系以其实际出/外动作自然组句，不认证某字错；宗名全称School of Return to the One准确保the，星Xiangang/Five-Element的current根与本批此前一致。玄罗愿让W继续体验到九转，是其具体选择而非永久不救；由此也限制P8容许义的解释不能排除。

后段九转逼近、金袍者得意收尸的口气与突然愕然反转，P49 futuredoom而非已死既成事实。P48大修一甩原问题由独立三方承担，正文不添袖或新等级。出塔前仍九层、出塔后二人在天上不矛盾，也不把带纳多写押送。纳多笑转惊与老者笑声骤停分别落实，未混两人。P52玄罗举手拟出手又停、身体心跳可真实写心脏，与Mindwheel机制mind不是被同一个英文词机械吞并。最后王林把心神/魂/身关系付诸行动是本地破阵思路；唯心故动题译The Mind Sets It in Motion!保这场阵的因果，不冒某佛经引文/哲学唯心主义整套外源。没有新增历史文化主张，也未查现成英文小说。

## 三个真实独立联合对象的消费

P=`/root/resume_1315_1322_drafts`；C=`/root/review_1727_three_surfaces`；A=`/root/adjudicate_1727_three_surfaces`，三身份不同。P及carriers本人17:05:41formal cmp冻；C/A各本人formal冻状态由root17:20:32明确转交，本作者17:24:27完整新读两文后消费。下处分遵A完整原论，不只截accepted。

### P8／C08：原全文＋原必注

玄罗为I、W为he由局部话轮明示，不另指定第三被困者。原英文If he is trapped inside, I'll intervene保持受困条件与出手，不保证必能救出、立刻毁阵或已经救援。前半modest power/but结构、difficult、probably、cannot do it承破阵、Well仍继续看，不滑为必死或彻底抛弃。

本P此前把让的主动容许说得太弱，现明确服从C/A收紧：P39让再体验、第九转我出手是真场景正证，P52抬手又停也支持观察者有选择介入时机；“我让他继续被困”不是凭空造意愿。A仍接受原句，因为I'll watch a little longer紧接条件介入，完整话轮尚有自主等待/救援安排。省去明确letting词是真中性化成本，不是让为空字，不能推广随处可删。原注without treating让as a separate act只说明本英文选择，不断言让无容许义；有注不补回丢失层次，不以注免责。原中文不改，原全注必须随原全句。

### P24／C24：原全文＋原必注

转速暴增后目中星大片模糊，后来第五转才完全失星样。原seemed约束观感，不先认证真实地理星体被毁；great swathes指视觉影像模糊，具象承载稍向planet而非rotation偏。一下子未单译是突发时间压缩，At a glance是观看而不能冒逐词补回它。方眼一望的宽视／方才竞争、At a glance的一瞥语感保留，不立放眼中文校字。

此行也可运行过程，不必改此星。it在原英文确接planet，不能称完全中性；源中星与其旋转的外观紧密，使这次实体定向可承但有取舍。原注不加journey、不correct either expression只指中文未改，不能对外声称英文毫无解释。注公开两实际源串，不把行=星作词义接受。以上取舍仅本整句/整注，P26不减少仍独立原样。

### P48／C48：原全文＋原必注

同金袍老者从塔九层带纳多出塔，两人站天空，前笑后惊连续。大修可同位强修士描述，也会使人联想到大袖，但没有校袖证据，更没有另新人断口。made a sweeping gesture选人体姿态与一次甩动，sweeping较展开，gesture已组织框架，不是毫无色彩保守串。它不指定袖/手臂/被甩物，不增攻击命令传送或押送。

原描述强修士若实应直译有遗漏，袖飘动若相应则失物件质感；二者不被注补回。A明确不采“省大修或造等级二选一”绝对化：普通强修士也可译而不造等级，只是本处其描述地位未足够稳，最低动作在笑着带出节奏中仍可承。注new person/rank不否认大修可能描述同一人物。保其未知和损失，非全书大修免译令。三原载体均无字串返修，后续不得自行补袖或删必注。

## 准根/来源读取范围

本批1726 production载有FORMATIONS39/NOM1296完整currentP/C/A与旧P61/C/A条件、Five-Element母阵及下层/星、School of Return to the One等原责任，未变继承不重复。1727实际新读PERSONS87及TITLES66在16:57–58：各完整record和准确C/A；PERSONS current-decisions L51/旧C94；TITLES原AY308/旧C305/完整A AY08/D01。首次误取TITLES54非目标，已补准确66，不把54当NOM927输入。Great Heavenly Venerable及Imperial Venerable的不同意义、Daogu与Gudao、魂/完整人物、实际声源的全部限定保。Xiangang Continent不是旧Immortal Astral，普通星外space不是新Star Domain。神通supernatural powers、神识spiritual consciousness等现根按实际，不额外翻译文学未出现的根。

C/A本人只新读21中文局部，不署为我54全文的独立复读；本章全54制作/双核是我本人。P/C/A锁容器不等全书新读，也不代表本章当前每句获旧术语A预签。

## 必要域原件与准确锁
__LOCKS__

## Native QA及接收

最新标准native session51701实际exit0于17:24:10取回：6文件351段、0 errors/0 warnings，本54完整覆盖。working/qa-units/SU-001727.json与final全bytes一致；没有需要修改三原carrier的后继。technical/qa-1727-reception.json __QA__。同一未变输入验证结果复用，不重复跑已返回native，不以机械QA解除1728独立hold。validation_only不宣告安装/全章accepted。

请root按同名正式路径原字节放本说明、final-1727-selfcheck-diff.json及technical/qa-1727-reception.json，本人cmp冻结后仅接完整final54。原P/C/A及初稿/两普通差分全保，不改任何已冻旧件，不把派单或候选计正式交付，不进入M6/M7。
'''
rels=[f+'/local-surfaces-02/producer/1727-P8-P24-P48-P.md',f+'/local-surfaces-02/producer/carriers.jsonl',f+'/local-surfaces-02/counter-review/1727-P8-P24-P48-C.md',f+'/local-surfaces-02/adjudication/1727-P8-P24-P48-A.md',f+'/production-SU-001726.md']
for cat in ['PERSONS','TITLES']:
 t='data/nomenclature/batches/attempts/M3-N2N4-20261011-'+cat+'.cultural-20261022';rels +=[t+'.producer.reading.json',t+'-counter/counter-review.json',t+'-adjudication/adjudication.json']
rels+=['data/nomenclature/batches/attempts/M3-persons-20261007-complete/current-decisions.md','data/nomenclature/batches/attempts/M3-persons-20261007-complete/item-review.md','data/nomenclature/batches/attempts/M3-titles-20261007-local-issues/original-evidence/01a1154b-065c-7313-91c7-d8c2073b81ee/producer.md','data/nomenclature/batches/attempts/M3-titles-20261007-local-issues/original-evidence/01a115c3-0f74-7f70-af99-79e0ecbfbb49/item-review.tsv','data/nomenclature/batches/attempts/M3-titles-20261011-delegated-final/adjudication.md']
s=s.replace('__FINAL__',lock(b/'final/SU-001727.json')).replace('__DIFF__',lock(b/'final-1727-selfcheck-diff.json')).replace('__QA__',lock(b/'technical/qa-1727-reception.json')).replace('__LOCKS__','\n'.join(f'- `{p}`：{lock(r/p)}' for p in rels))
p=b/'production-SU-001727.md';assert not p.exists();p.write_text(s)
for p in [b/'final/SU-001727.json',p,b/'final-1727-selfcheck-diff.json',b/'technical/qa-1727-reception.json']:print(p,lock(p))
