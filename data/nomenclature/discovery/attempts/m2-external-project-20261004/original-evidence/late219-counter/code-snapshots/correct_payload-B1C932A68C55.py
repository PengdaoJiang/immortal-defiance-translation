"""Deterministic C amendments to locked L499B P; emit apply_patch input, never write.

Usage: --catalog; --patch PATH CHUNK; --check; --validation-patch.
All output paths are restricted to this job. Old inputs and runtime files are read-only.
"""
import sys
sys.dont_write_bytecode = True
import copy, csv, io, json, re, difflib
from collections import Counter
import audit_payload as a

TASK = '01a104de-62de-7a03-aa01-17f3f6acadf4'
P_TASK = '01a104b4-9396-75f1-8e0c-8b58810c9aae'
MARKER = '__L499B_C_UNFINISHED_APPLY_PATCH_CHUNK__'
N = lambda v: f'NOM-{v:06d}'
Z = lambda v: f'ZHOR-{v:06d}'
S = lambda v: f'SRC-M2-L499B-{v:03d}'

# Explicit readings of old C/A, not keyword classification.
ADDITIONS = [
 (1819,12913,50,'NX14','institutional','宗族有同姓世代家族及族人义；这里只给藤家保留家族语汇背景，不据此合并人物、修补族谱或证明其统治权。'),
 (3020,12914,64,'ZHOR-005168','institutional','榜有公告、揭示名单义；只供太古星辰必杀榜的榜单构件，不由此认证司法定罪或与其他榜合并。'),
 (2590,12915,7,'R04','institutional','自在的一般自主无碍义为大自在崩溃道提供名称语感；宗教义仅作未选竞争项，符文崩溃的动作和因果由小说承担。'),
 (2591,12916,7,'R04','institutional','自在的一般自主无碍义为大自在切割道提供名称语感；宗教义未选，虚空裂开的效果不证明大自在天法力或经典切割法。'),
 (2592,12917,7,'R04','institutional','自在的一般自主无碍义为大自在绝空道提供名称语感；宗教义未选，不把绝空解释为空观、涅槃阶或补完整术效史。'),
 (2595,12918,7,'R04','institutional','自在的一般自主无碍义与另源轮回义分层；不选大自在天。前后百世崩杀保水道子声源，不把名称语感当教义因果。'),
 (2690,12919,7,'R04','institutional','自在的一般自主无碍义为大自在天地诀提供名称语感；宗教义未选，不认大自在天体系，不从天地二字补宇宙生成论。'),
]

CLAIM_TEXT = {
12779:'《逍遥游》篇名及篇末逍遥用语可与逍遥子的自在词干作有限共鸣比较；不证明作者取篇名、人物性格或正式道号。',
12791:'《逍遥游》首段名大鱼为鲲、大鸟为鹏并有鱼化鸟图像；整体鲲鹏可作称名素材参照，不证明人物化鸟能力或作者直接借典。',
12794:'《逍遥游》首段的鲲为大鱼，可供鲲虚中单字鲲的字面联想；不带入鹏鸟或化鹏属性，不认人物本体为鱼，不确证取典。',
12803:'《荀子·礼论》礼有三本段将君、师并举为治本，可与君师整词作词形比较；不证明同一古官职、苏道所说修行层级或作者直接取典。',
12865:'自在有一般自主无碍义，可用于大自在修罗术的自在构件；宗教义仅竞争背景，不认大自在天体系。修罗另由R09支持。',
12866:'阿修罗的整体异称修罗及战斗联想可供大自在修罗术作名称背景；不拆修、罗，不赋人物种族或神格；自在另由R04承担。',
12868:'玄天的自然之道、北方、山名仅为竞争义；原C/A未替玄天魔欲诀选定其中任何义，仅保排误，不作正向背景挂接。',
12869:'玄天上帝的真武归属限完整神号；这里只防把玄天魔欲诀自动补成该神号或归宗，不作正向背景挂接。',
12870:'教育部〈六欲〉记录佛教六欲的一种具体列法，仅为整体词义背景；不拼小说喜怒哀乐、古神六欲或九欲指为统一传统表。玄天另只保排误。',
12871:'第三方CBETA卷九转录列色欲、形貌欲、威仪姿态欲、言语音声欲、细滑欲、人相欲；细滑涉及柔软身体，人相涉及特定所爱之人，不压成任意触感或抽象人性，后述杂欲不添为第七项。不认该页为CBETA官方版本或小说本地体系。',
12878:'业火的辞书义为恶业所招地狱火；与本书主动执念火分层。章题魂中起的发生方向保留，不用静态业力标签替换小说燃烧机制。',
12879:'〈劫〉的灾厄义只供九转业火劫的劫字构件；不取佛教长时量义，也不由本源支持九转外丹或业火机制。',
12880:'〈业火〉的恶业所招地狱火义与本书主动执念火作有限文化对照；不以本源证明九转、炼丹程序或小说火劫机制。',
12888:'自在的一般自主无碍义只供轮回大自在神通的自在构件；宗教义未选，不认大自在天；轮回与神通由各自来源分挂。',
12889:'〈轮回〉的循环及佛教生命轮转义只供轮回构件分义；不代证自在、神通或佛教六道全体系，十息束蛟仍由小说承担。',
12890:'〈神通〉的高明本领与佛教神秘智力义可供神通构件辨义；不代证轮回、自在，不把十息束蛟认作佛教六通。',
12895:'〈轮回〉的循环与生命轮转词义只支持轮回构件；自在另源分挂。前后百世崩杀保水道子所说效能，不作真实教义或旁白保证。',
12897:'〈业火〉的恶业火义与小说执念火、火种作有限对照；焚魂、生机、火种和觉醒因果归小说，不由本源赋中医虚火病理或宗教程序。',
12905:'〈劫〉的灾厄义只支持天之极劫的劫字构件；最高劫类与灭生灵等仍是封界之主说法，不据辞书设固定古代宗教灾阶。',
12906:'邓韵娜2026年文章仅提供多重渡劫关口的当代类型回顾；用于天之极劫的现代类型语境，不证明《仙逆》直接出处、创作年代惯例或所有作品同制。',
12908:'〈劫〉的灾厄义只供骨劫的灾厄关口语感；不采用长时量义或脱胎换骨类比，不证明传统骨劫程序。',
12912:'〈劫〉的灾厄义只供肉劫的灾变关口语感；不采用长时量义或身体转化类比，不补传统肉劫仪程；小说猜测和无把握保留。',
}
LINEAGES = {
12863:'daoist-religious',12865:'institutional',12868:'institutional',12869:'daoist-religious',
12872:'chinese-buddhist',12873:'chinese-buddhist',12878:'chinese-buddhist',12879:'institutional',
12880:'chinese-buddhist',12882:'institutional',12883:'chinese-buddhist',12888:'institutional',
12893:'folk',12897:'chinese-buddhist',12904:'chinese-buddhist',12905:'institutional',
12907:'chinese-buddhist',12908:'institutional',12911:'chinese-buddhist',12912:'institutional',
}
TITLES = {
1:'DILA所收丁福保《佛学大辞典》〈天魔〉',2:'DILA所收丁福保辞典〈心魔／心魔贼〉',
3:'教育部〈神通〉ID131383',4:'教育部〈合欢〉ID79411',5:'教育部〈三尸〉ID144763',
6:'教育部〈寂灭〉ID88290',7:'教育部〈自在〉ID137955',8:'教育部〈玄天〉ID112094',
9:'教育部〈玄天上帝〉ID112095',10:'教育部〈魔〉ID1051',13:'教育部〈阿修罗〉ID146570',
17:'教育部〈金刚〉ID94086',18:'教育部〈煞气〉ID129202',19:'教育部〈道果〉ID43138',
20:'教育部〈业火〉ID152747',21:'教育部〈黄泉〉ID86579',24:'教育部〈四大皆空〉ID143568',
28:'《妙法莲华经》化城喻品固定版2407344',
}
SOURCE_USE = {
11:'继承cosmology-components C/A于2026-10-04实际所读deerpark卷九第三方转录。站方版本自述不等于官方全卷核同；六欲具体列法、细滑指柔软身体及人相指特定所爱之人保留，不加第七项，不投为小说统一六欲表。',
12:'继承cosmology-components C/A于2026-10-04所核教育部〈六欲〉63887辞书释义及其转引资格；本行只登记辞书，不兼登记deerpark。六欲整体背景可用，不拼成小说统一表。',
14:'继承buddhist-stages C/A于2026-10-04所核〈劫〉5564双义；本批四项只取灾厄关口，不取固定佛教长时量。此辞书行不承载邓韵娜文章，现代回顾另列015。',
15:'继承buddhist-stages C/A于2026-10-04所核邓韵娜2026文章，仅用于3222的当代类型回顾；不证本书直接来源、创作年代惯例或所有修真作品同制。此行不代〈劫〉辞书。',
16:'宗教余项C于2026-10-04实读〈轮回〉67041的循环与佛教生命轮转两义；本行只登记67041。六道63768只在原C的排误记录中，不作为这些名称采用六道全体系的证据。',
22:'宗教余项C于2026-10-04实读〈十八层地狱〉127388；仅保民间痛苦世界词义。臺大经文另列023，不在此辞书行声称读经，不制造小说宗教层级地图。',
25:'宗教余项C于2026-10-04实读〈莲台〉64126，有限采用佛教莲花座图像；本行只是辞书。XML经文另列026；不证八叶仪轨、摘瓣术或作者借经。',
26:'宗教余项C于2026-10-04实读cbeta-git P5 XML T10n0293相关段；卷五0681c14—17的如来结跏趺坐及宝莲华座可作有限图像对照。只读所列段，未全卷通读、未校影像；失败的tripitaka网页不是成功访问。Revision 1.42／2012-08-27为文件元数据，不是访问日。',
27:'宗教余项C于2026-10-04实读cbeta-git P5a XML T09n0278头部和卷六0434c06—20；只保微尘现无量刹的有限图像。保P5a载体、部分见证卷七起首校注，未遍读全卷或校影像；网页失败与XML段落实读分开，不认一花一世界为本经原句。',
29:'继承buddhist-bounded C/A于2026-10-04所核个人整理《中论》转录、科判及讲记，分层保有限论颂语境；不冒CBETA底本直校，不作全佛教唯一解释。理净文章另列030；不代证3055真空妙有整词。',
30:'继承buddhist-bounded C/A于2026-10-04所核理净《简述〈中论〉空的思想》，仅为该作者解释；个人整理转录另列029。3053保王林“我理解的”及人物递进，不作宗派标准答案，不代证3055。',
31:'宗教余项C于2026-10-04新核cbeta-git P5 XML《仁王护国般若经疏》T33n1705卷三0265c15—24，c18—21含真空妙有及动寂等语境；不倒署buddhist-bounded旧A。只核相关段，未校影像、作者考据或全卷；Revision 1.23／2009-04-23是元数据，不是访问日，不证明小说悟道链直出此疏。',
}

# Existing C/A explicitly correct these inherited summaries. Keep original bytes
# in field-changes, not as the effective in-book interpretation of this package.
CONFLICT_NOTES = {
1169:'旧notes把1169并入781，与本批C/A保独立后创术相反；本片段采用独立对象限制。当前items的deprecated未由本job改写，须根任务按现成裁差同步。',
1645:'旧notes把喊诏、秘诏载体和血祭力量串成实体机制；C要求只保向家老祖威胁声源，不认九代诅咒已实际发生。',
1651:'旧notes将献血命令直接写成以十万修士之血成功展开；C区分取物献血命令、寿元元神施法、老者说法与显光。',
1936:'旧摘要把祖训写成实际保命机制；C要求保男子复述遗训的条件，非本段实施成功。',
2251:'旧notes杂入铭文、玉简等声源并未清楚限定传闻；当前采用妖宗太上长老及传闻限制，不由文化词义担保天道等同。',
2450:'旧构形和义界无保留写开界结果；当前以C/A的好似、封印及逗号限制覆盖。',
3161:'旧notes误写封界之尊命令王林；A明确受令者为妖宗太上长老。',
3221:'旧notes将仙子定成女性中心；C/A明确名单不定性别，改用整词多义背景。',
3251:'旧notes把商旅队伍排除为帮派；C要求运输集团常义与眼前掠夺行为不视为逻辑互斥。',
3291:'旧notes以1591P36单锚写九道并强化已任职；C/A区分第五道及前五道、P49累计九道，仍是邀任。',
3320:'旧notes前填未定位兽力恢复条件；C/A要求本处保涂司记忆、王林猜测及无把握。',
}

def jd(x): return json.dumps(x,ensure_ascii=False,indent=2)+'\n'
def td(rows):
    buf=io.StringIO(newline='')
    w=csv.DictWriter(buf,fieldnames=list(rows[0]),delimiter='\t',lineterminator='\n')
    w.writeheader(); w.writerows(rows)
    return buf.getvalue()
def row_for(ident):
    return next((batch,r) for batch,d in a.MAPS.items() for r in d['inputs'] if a.p.input_id(r,batch)==ident)
def c_ref(batch): return a.MAPS[batch]['locks']['C']
def compare(x,y,path=''):
    if isinstance(x,dict) and isinstance(y,dict):
        return [e for k in sorted(set(x)|set(y)) for e in compare(x.get(k),y.get(k),path+'/'+k)]
    if x!=y: return [{'field':path,'before':x,'after':y}]
    return []

def build():
    locked=a.locks()
    for base,ident in ((a.P,P_TASK),(a.JOB,TASK)):
        with (base/'stdout.jsonl').open(encoding='utf-8') as f: event=json.loads(next(f))
        assert event=={'type':'thread.started','thread_id':ident}
    pipeline=a.p.load_pipeline()
    claims=copy.deepcopy(a.CLAIMS); sources=copy.deepcopy(a.SOURCES); fragment=copy.deepcopy(a.FRAGMENT)
    cs={r['claim_id']:r for r in claims}; ss={r['source_id']:r for r in sources}
    gs={g['item_ids'][0]:g for g in fragment['dispositions']}
    for num,title in TITLES.items(): ss[S(num)]['title']=title
    for num in (1,2): ss[S(num)]['publisher_or_owner']='DILA佛学规范资料库；所收丁福保辞典'
    ss[S(33)]['publisher_or_owner']='大阪外国语大学学术研究双书20；大阪大学机构知识库保存'
    for num,value in SOURCE_USE.items():
        src=ss[S(num)]; src['allowed_use']=value
        # Retain only this URL's qualification. Old full source records remain in locked P/C.
        prefix=src['notes'].split('；原访问日期记录=')[0]
        src['notes']=prefix+'；继承访问日='+src['accessed_at']+'；来源资格与限制='+value+'；本次载荷C未重新外访。'
    for num,text in CLAIM_TEXT.items():
        cl=cs[Z(num)]; cl['claim_text']=text
        cl['notes']+='；当前载荷C收准：只按本claim所选来源消费上述命题，整组原C行仅为共同当地限制；不得把相邻来源的命题算成本源证明。'
    for num,lineage in LINEAGES.items(): cs[Z(num)]['lineage']=lineage
    for num in (12868,12869):
        cs[Z(num)]['status']='superseded'
        cs[Z(num)]['notes']+='；本次撤正向挂接，保原编号为被替代包装记录；R05/R06仅在299组留排误，不进入required_claim_ids。'
    for num in (8,9): ss[S(num)]['notes']+='；该来源仅留排误登记；原正向claim已superseded，不参与299正向继承来源集合。'
    for num in set(SOURCE_USE)|{7}:
        for cl in claims:
            if cl['source_id']!=S(num): continue
            # Source-bound evidence, without adjacent URL qualification bleed.
            cl['locator']=ss[S(num)]['locator']
            cl['evidence_excerpt_or_fact']=ss[S(num)]['allowed_use']
            if num in {25,26,27,31}:
                cl['notes']=cl['notes'].replace('原源日期记录=', '原图混合日期记录（含元数据及邻源日期，非本源访问清单）=')
                cl['notes']+='；有效继承访问日仅2026-10-04；XML Revision字段不作访问日，本次载荷C未外访。'
    for item,num,srcnum,key,lineage,text in ADDITIONS:
        ident=N(item); batch,row=row_for(ident); src=ss[S(srcnum)]
        cl={'claim_id':Z(num),'item_id':ident,'claim_type':'established-sense','lineage':lineage,
            'claim_text':text,'source_id':S(srcnum),'locator':src['locator'],
            'evidence_excerpt_or_fact':src['allowed_use'],'accessed_at':src['accessed_at'],
            'evidence_receipt_id':'','status':'supported',
            'notes':'原映射键='+key+'；载荷P漏挂，当前C按原独立C/A恢复，非新文化研究；锁定C行='+a.p.c_row(row,batch)+'；当前反审task_id='+TASK}
        assert Z(num) not in cs
        cs[Z(num)]=cl; claims.append(cl)
        g=gs[ident]; g['mode']='reuse'
        g['rationale']=('按原A采用的完整C行恢复有限词义：'+a.p.c_row(row,batch)+
                       '；“只作”或宗教义未选不取消普通构件义。当前载荷C恢复原已裁范围，不增典源或小说因果。')
        g['limits']=g['limits'].replace('辨义/反例来源只作边界记录，不登记成该输入的正向外源结论。',
                                      '仅未选宗教义或反例留作边界，普通构件义按原C/A限用。')
        if 'inherited_chain' not in g:
            config=next(c for c in a.p.MAPS if c['name']==batch)
            template=next(q['inherited_chain'] for q in fragment['dispositions'] if q.get('inherited_chain',{}).get('counter_review',{}).get('artifact')==c_ref(batch))
            chain=copy.deepcopy(template); chain.pop('attachments',None)
            member=copy.deepcopy(chain['members'][0])
            member.update(item_id=ident,input_ids=g['input_ids'][:],claim_ids=[],source_ids=[],
                          name_analysis_ids=[],external_claims=[],local_anchors=copy.deepcopy(g['local_anchors']),projection_sha256='')
            ctext=(a.ROOT/c_ref(batch)['path']).read_text(encoding='utf-8')
            member['reviewed_scope']=a.p.exact_line_scope(ctext,a.p.c_row(row,batch),c_ref(batch))
            chain['members']=[member]; g['inherited_chain']=chain
    for cl in claims:
        if cl['source_id'] in {S(7),S(14),S(18)} or cl['claim_id'] in {Z(12868),Z(12876),Z(12882)}:
            cl['lineage']='uncertain'
            cl['notes']+='；这里只采用原C/A所限普通义或未定宗派的文化构件，未认定制度或宗教谱系；lineage=uncertain表示谱系未归属，不否定所录词义证据。'
    g=gs[N(299)]
    g['rationale']=('原C/A仅保R08六欲整体背景；R05/R06只排玄天上帝误补。'
                    '撤ZHOR-012868/012869正向成员，保编号为superseded及来源排误记录；deerpark保第三方资格。')
    g['limits']+='；R05/R06不参与正向claim或source成员；六欲具体列法不成为小说统一表。'
    # Metadata applicability lists now describe supported claims, not retired comparison rows.
    for num in (7,50,64):
        src=ss[S(num)]
        ids=sorted({c['item_id'] for c in claims if c['source_id']==S(num) and c['status']=='supported'})
        src['notes']=re.sub(r'本批适用输入=[^；]+','本批适用输入='+','.join(ids),src['notes'])
    for ident,g in gs.items():
        batch,row=row_for(ident)
        assert a.p.c_row(row,batch) in g['limits']
        if int(ident[4:]) in CONFLICT_NOTES:
            reason=CONFLICT_NOTES[int(ident[4:])]
            g['in_book_interpretation']='当前有效中文解释与限制（锁定C原行）='+a.p.c_row(row,batch)
            delta=row.get('a_overlay_differences',row.get('adjudication_delta',[]))
            if delta: g['in_book_interpretation']+='；锁定A差分='+json.dumps(delta,ensure_ascii=False)
            g['rationale']+='；载荷旧摘要补正：'+reason+'；原输入未改，原field全文保存在本C逐字段差分。'
        else:
            g['in_book_interpretation']='采用边界：下列items.notes仅保原输入上下文，非逐句新接受；当前有效解释以随后完整C行及本组锁定A差分为准，不据旧notes解除声源、条件、比拟、未定姓名结构或同指限制。；'+g['in_book_interpretation']
        if 'inherited_chain' not in g: continue
        required=sorted(c['claim_id'] for c in claims if c['item_id']==ident and c['status']=='supported')
        g['required_claim_ids']=required
        member=g['inherited_chain']['members'][0]
        member['claim_ids']=required[:]
        member['source_ids']=sorted({cs[c]['source_id'] for c in required})
        member['projection_sha256']=pipeline.canonical_payload_sha256(pipeline._m2_external_inherited_member_projection(
            g,member,tables={'chinese-origins':claims,'name-analysis':[]},source_metadata=ss))
    fragment['notes']+=' 当前载荷独立C '+TASK+' 提交补正；旧链只提供既裁文学依据，不代签新包装，待第三任务明确裁定。空names片段仅绑定本次实际版本，根合并names后须重算并交PROJECT。'
    assert len(gs)==219 and len(claims)==168 and len(sources)==95
    assert sum(g['mode']=='reuse' for g in gs.values())==143
    assert sum(c['status']=='supported' for c in claims)==166
    assert {c['claim_id'] for c in a.CLAIMS} <= set(cs)
    assert set(ss)=={s['source_id'] for s in a.SOURCES}
    assert N(1497) not in gs
    for batch,doc in a.MAPS.items():
        for row in doc['inputs']:
            ident=a.p.input_id(row,batch)
            positive=('限保' in a.p.disposition(row,batch) or '限用' in a.p.disposition(row,batch))
            assert bool(gs[ident]['required_claim_ids'])==positive,ident
    diffs=[]
    for table,old,new,key in [('chinese-origins',a.CLAIMS,claims,'claim_id'),('sources',a.SOURCES,sources,'source_id'),('fragment',a.FRAGMENT['dispositions'],fragment['dispositions'],'group_id')]:
        before={r[key]:r for r in old}
        for row in new:
            for d in compare(before.get(row[key]),row): diffs.append({'table':table,'id':row[key],**d})
    diffs+= [{'table':'fragment','id':'document',**d} for d in compare(a.FRAGMENT['notes'],fragment['notes'],'/notes')]
    checks=[]
    for batch,doc in a.MAPS.items():
        for row in doc['inputs']:
            ident=a.p.input_id(row,batch); g=gs[ident]; old=next(q for q in a.FRAGMENT['dispositions'] if q['item_ids']==[ident])
            checks.append({'input_id':'item:'+ident,'batch':batch,'group_id':g['group_id'],
                'original_c_row':a.p.c_row(row,batch),'c_artifact':c_ref(batch),'a_artifact':doc['locks']['A'],
                'p_required_claim_ids':old['required_claim_ids'],'corrected_required_claim_ids':g['required_claim_ids'],
                'corrected_source_ids':g.get('inherited_chain',{}).get('members',[{}])[0].get('source_ids',[]),
                'checked_scope':'current-source/claim/C-A-limits packaging' if g['required_claim_ids'] else 'disposition and non-return of withdrawn sources only',
                'new_external_research':False,'name_analysis_ids':[],
                'field_changes':[d['field'] for d in diffs if d['id']==g['group_id']],
                'judgment':'amend-as-recorded' if old!=g else 'retain-current-packaging-with-original-limits'})
    files={
      'payload/chinese-origins.tsv':td(claims), 'payload/sources.tsv':td(sources),
      'payload/input-dispositions.fragment.json':jd(fragment),
      'field-changes.json':jd({'task_id':TASK,'status':'proposed C corrections, awaiting A','changes':diffs}),
      'checked-inputs.json':jd({'task_id':TASK,'input_count':219,'items':checks}),
      'checked-sources.json':jd({'task_id':TASK,'count':95,
        'scope':'逐条核当前登记与锁定原P/C/A及源表的对应、采用范围、访问日和载体资格；未重新外访或冒称原典全读。',
        'sources':[{'source_id':s['source_id'],'locator':s['locator'],'source_kind':s['source_kind'],
          'authority_level':s['authority_level'],'accessed_at':s['accessed_at'],
          'supported_claims':[c['claim_id'] for c in claims if c['source_id']==s['source_id'] and c['status']=='supported'],
          'superseded_claims':[c['claim_id'] for c in claims if c['source_id']==s['source_id'] and c['status']=='superseded'],
          'field_changes':[d['field'] for d in diffs if d['table']=='sources' and d['id']==s['source_id']],
          'judgment':'按本C字段差分补正' if any(d['table']=='sources' and d['id']==s['source_id'] for d in diffs) else '保留登记，限原C/A资格'} for s in sources]}),
      'input-lock-verification.json':jd({'task_id':TASK,'producer_task_id':P_TASK,'runtime_identity_basis':'first thread.started event in each job/stdout.jsonl','locks':locked}),
      'root-attachment-notes.json':jd({'task_id':TASK,'status':'current C proposal awaiting distinct A; root files unchanged',
        'item_id':N(1169),'current_item':a.ITEMS[N(1169)],
        'current_items_sha256':a.p.TASK_ITEMS_SHA256,
        'locked_c':c_ref('religion'),'locked_a':a.MAPS['religion']['locks']['A'],
        'effective_c_row':a.p.c_row(row_for(N(1169))[1],'religion'),
        'root_attachment_requirement':'同步现成C/A保独立后创术、不得并入781早期悟境的裁差；当前deprecated与旧合并notes不能作为退出理由。实际research_status词汇及相关身份表由根任务按现行装配办理，本job不擅改正式字段。',
        'no_new_identity_research':True,'names_fragment_empty':True,'nom1497_in_scope':False}),
    }
    return files,claims,sources,fragment,diffs

def chunks(text):
    pieces=[]; buf=''
    for line in text.splitlines(keepends=True):
        if buf and len(buf)+len(line)>18000: pieces.append(buf); buf=''
        buf+=line
    if buf: pieces.append(buf)
    return pieces
def emit_patch(name,content,index):
    assert name not in {'prompt.txt','request.json','stdout.jsonl','stderr.log','result.md'}
    parts=chunks(content); assert 0<=index<len(parts)
    body=parts[index]
    if index<len(parts)-1: body+=MARKER+'\n'
    if index==0: head='*** Add File: '+name+'\n'
    else: head='*** Update File: '+name+'\n@@\n-'+MARKER+'\n'
    print('*** Begin Patch\n'+head+''.join('+'+s+'\n' for s in body.splitlines())+'*** End Patch')

def validate(files):
    pl=a.p.load_pipeline(); anchors=a.p.make_context_anchors(a.ROOT)
    forms=a.tsv(a.p.FORMS_PATH); receipts=pl.validate_task_receipts()
    assert receipts['valid']
    ids=[g['item_ids'][0] for g in a.FRAGMENT['dispositions']]
    full_census=pl.m2_external_input_census(a.ITEMS); census={f'item:{i}':full_census[f'item:{i}'] for i in ids}
    reports={}
    for label,base,scoped in [('p-local219',a.P,True),('corrected-local219',a.JOB,True),('corrected-full-pool',a.JOB,False)]:
        path=base/'payload/input-dispositions.fragment.json'; claim_rows=a.tsv(base/'payload/chinese-origins.tsv')
        source_rows=a.tsv(base/'payload/sources.tsv')
        manifest={'source_critical_sha256':a.p.TASK_CRITICAL_SHA256,'screening_evidence':{'path':path.relative_to(a.ROOT).as_posix(),'sha256':a.digest(path)}}
        original=pl.m2_external_input_census
        if scoped: pl.m2_external_input_census=lambda owners:census
        try:
            r=pl.validate_m2_external_screening(manifest,a.p.TASK_CRITICAL_SHA256,
                item_owners={i:a.ITEMS[i] for i in ids} if scoped else a.ITEMS,
                tables={'chinese-origins':claim_rows,'forms':forms,'name-analysis':[],'dossiers':[]},
                context_anchors=anchors,research_sources_path=base/'payload/sources.tsv',receipts=receipts)
        finally: pl.m2_external_input_census=original
        reports[label]={k:r[k] for k in ('valid','complete','input_total','disposed_inputs','screening_sha256','input_census_sha256','errors')}
        reports[label].update(claim_rows=len(claim_rows),source_rows=len(source_rows),
            inherited_groups=len(r['inherited_group_ids']),inherited_members=len(r['inherited_membership']),
            identity_review_group_ids=r['identity_review_group_ids'],
            claim_sha256=a.digest(base/'payload/chinese-origins.tsv'),source_sha256=a.digest(base/'payload/sources.tsv'))
    assert reports['corrected-local219']['valid'] and reports['corrected-local219']['complete'],reports
    assert not reports['corrected-full-pool']['valid'] and not reports['corrected-full-pool']['complete'],reports
    missing=sorted(set(full_census)-set(census))
    reports['full_pool_missing_inputs']=missing
    reports['scope']={'task_id':TASK,'pipeline_sha256':a.digest(a.p.PIPELINE_PATH),'receipt_registry_count':receipts['receipt_count'],
       'local_override':'only census and item owners reduced to these 219; original validators unchanged; actual fragment hash validated',
       'name_analysis_rows':0,'names_future_merge_reviewed':False,'nom1497_in_scope':False,
       'full_pool_input_total':len(full_census),'missing_count':len(missing),'M2_accepted':False,'PROJECT_accepted':False,
       'scope_note':'Full-pool run uses all current items and the unmodified census, but only this job claims/sources/empty names. This is a real incomplete screening diagnostic, not full formal m2-repair-assemble.'}
    return jd(reports)

if __name__=='__main__':
    files,claims,sources,fragment,diffs=build()
    command=sys.argv[1]
    if command=='--catalog': print(json.dumps({name:len(chunks(value)) for name,value in files.items()}))
    elif command=='--patch': emit_patch(sys.argv[2],files[sys.argv[2]],int(sys.argv[3]))
    elif command=='--delta-patch':
        name=sys.argv[2]
        old=(a.JOB/name).read_text(encoding='utf-8')
        diff=list(difflib.unified_diff(old.splitlines(),files[name].splitlines(),n=2))[2:]
        if diff:
            body=['@@' if line.startswith('@@ ') else line for line in diff]
            print('*** Begin Patch\n*** Update File: '+name+'\n'+'\n'.join(body)+'\n*** End Patch')
        else: print('UNCHANGED')
    elif command=='--check':
        for name,value in files.items(): assert (a.JOB/name).read_bytes()==value.encode('utf-8'),name
        print(json.dumps({'reproducible':True,'inputs':219,'positive_inputs':143,'no_positive_inputs':76,'claims':168,'supported':166,'superseded':2,'sources':95,'changes':len(diffs)},ensure_ascii=False))
    elif command=='--validation-patch': emit_patch('validation-report.json',validate(files),int(sys.argv[2]))
    else: raise ValueError(command)
