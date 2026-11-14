from pathlib import Path
import json,hashlib
b=Path(__file__).resolve().parents[1];repo=Path.cwd();f=repo/'data/editorial/m5/local-20261101/v11-1708-1715';u='SU-001709'
def sha(p):a=p.read_bytes();return f'{len(a)} B/{hashlib.sha256(a).hexdigest().upper()}'
source=json.loads((b/'source-reading.json').read_text());d=json.loads((b/'working/selfchecked-SU-001709.json').read_text())
for l in (f/'local-surfaces-01/producer/carriers.jsonl').read_text().splitlines():
 c=json.loads(l);s=next(s for s in d['segments'] if s['source_paragraph_ids']==[c['source_paragraph_id']]);assert s['en']==c['en'] and s['notes']==c['notes']
(b/'final'/f'{u}.json').write_bytes((b/'working/selfchecked-SU-001709.json').read_bytes())
(b/'qa-1709-reception.json').write_bytes((b/'qa-all.json').read_bytes())
locks='\n'.join(f'- {r}：{sha(f/r)}' for r in ['local-surfaces-01/producer/1709-P32-P43-P.md','local-surfaces-01/producer/carriers.jsonl','local-surfaces-01/counter-review/1709-P32-P43-C.md','local-surfaces-01/adjudication/1709-P32-P43-A.md'])
t=f'''# SU-001709《诡异！》完整M5 draft生产说明

真实原P /root/resume_1315_1322_drafts；2026-11-01 UTC。显示第1719章，Uncanny!，完整55段。拟正式 data/editorial/m5/local-20261101/v11-1708-1715/production-SU-001709.md。root唯一formal/安装/收据/Git；本完整稿为draft，不把两局部A扩成全章accepted。1710/11及后章局部hold各自保留，不连带放行。

## 精确源、成稿与真实阅读

标准native 14:14:53生成本8加1707前接，global critical B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0。本SU unit critical {source['units'][u]['critical_sha256']}。正式源历史 data/source/history/paragraphs-BFB1F7BD9B4C.jsonl /BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD；source-units-8E0A7047DCB2.jsonl /8E0A7047DCB2B6A968360736C9C8F6B8F2CE8A27A87B0ECB0BE37D7A449E6141。翻译以native当前zh_critical为准，不以SU冒显示章号，不引用英文小说或平台目录。

本章P33实际PATCH-GLOBAL-0001（一摸一样→一模一样），已读准确全局规则和本锚生成结果；P32/P43两新源面各patch_ids空，不能由邻段补丁校它们长/在。其余各段native patch状态已逐项核；heading空补丁不等全段无补丁。

14:23:21全55源实读；14:28:53全部55英文写成；14:31:45逐段中英对照完整自核；14:31:55另轮完整连续英文读。独立英读是本人第二轮方法，不冒另Codex C身份。14:32–33交前实际准根核P9，将未冻初稿Planet Suzaku恢复当前Vermilion Bird Planet；原初稿保，其他段/两joint没动。14:52:49完整读新正式C，14:53:25完整读新正式A；原P和两carrier此前本人完整制作/正式冻责任继承。今只逐项比对准对象字节和条件，不无益重做已有效55全文双核。

最终唯一接稿 final/{u}.json：{sha(b/'final'/f'{u}.json')}。
原未冻candidates/{u}.json：{sha(b/'candidates'/f'{u}.json')}保留。最终与初稿仅P9地名一句对应span由Planet Suzaku改Vermilion Bird Planet；这是本职当前根恢复，非P32/P43 A审签。原selfchecked工作稿与final原字节完全同一。其余54英文、全部段注及元字段无变。仅P32/P43有下述不可拆整注，其他53段文学无注，native缺省notes键非null。章级notes指本说明。

## 两条独立完整联合载体的精确消费

原P=/root/resume_1315_1322_drafts，C=/root/review_1709_two_surfaces，A=/root/adjudicate_1709_two_surfaces。三真实身份互异。root已明报C/A本人正式cmp冻结，现本人实读处分并复算正式字节；不是仅凭存在即消费。以下正式路径相对本批域：
{locks}

C32完整224B英文+209B整注、C43完整298B英文+203B整注均原样接受，没有另修正文或删注。最终JSON对两行解码en/notes逐字段完全相同，源zh/critical同锁。P32 EN558E3E09042A03549D2CC7D7F3823163BDF93D530EBA9623CF6AF0B01947D423、注9A456B4A9338B546300FCB47BA9AAC66E633E6201FE6EF9FF2F4C444253F5F16；P43 EN11F36260A70A98C231863B58714DCC9F8A78C48924CC4FBEEBC4E7CADFB68DB9、注D0A354B1AF8DA9A04C094797008FA53D68044C37A80E8DA95A2522F3905CDE30。两完整载体保存在原producer/carriers.jsonl，不在这里再造另一套散文版本。

P32“长”确有长度/生长线索。spread让手指张开，是同句并拢成拳及同刻抓握支持的有代价补足，不是字形正证。P33对称抓与P35都会的说辞能支持动作呼应，不能排双方都伸长；P34没写长度也不是没有长度的证明。lengthened fingers会重组掌，elongated palm会决定形变受体，long fingers and palm会添并列及静态外貌；这些是真竞争非稻草。英语较少添设只限当前具体动作机制比较，不能升级原字无歧义。P/C/A共同留长度路线；整注less clear here不是“不成立”，不能在记录里说明显笔误已修复。

P32全文微笑/观看/轻摇头无预加得意，right hand/its five fingers保指称；grasped through empty space toward Wang Lin不是实际攥住人或碎空间；As he grasped保抓时成拳不变成先拳再抓。末拳形及突发语势保。注公开解释选择且打断战斗节奏，文学成本真实但由独立A认为相称；不可借有注免责正文，也不可拆注宣无争议。

P43“使得在魂”有受事结构缺口，that soul是英语补足不等在字词义，更不在→这校勘。本句紧接既有分身魂融合，P44又按相同时间/所在/具体分身魂直接回指增强，故证据强于P32，不把两源面不确定性统成同级。受事是王林体内既有天运子分身魂，而非W独立魂/全身战力、刚飘出气息单独增强或本尊全部魂已合一。

P42“你就是我的分身”仍人物声口，不能作为旁白吞并王林本魂。P43 aura of soul保气息而非完整灵魂离体，only见于本刻，不设永久感知资格；飘出再直奔、非意愿前提、入体与合魂、少量增强的顺序与力度全保。within him的附着形式不是绝对无歧义，但中心魂、入体和P44共同约束，不能读成一个完整实体分身住在W体内。P43注无需塞P44额外证明，现注并未声称只有紧邻为依据。整注203B虽对相邻可理解的受事显得更重，仍为源面缺口透明化被A接受，不得擅删。

## 其余本职段落与连续叙事责任

P1–6蓝梦怒与青霖等感叹分声源。P3女婿和叙述像自己侄子分别保son-in-law/like his own nephew，不把亲属比拟校成真的侄子或消除尴尬语气。P4神念divine sense不偷换神识/元神；P5青霖一句未必有弟子之名关系不添。红衫子和红杉子按已准同人整体称名Hongshanzi，不让字形差新立血衣者。

P7–16天运子熟悉声口、王林敬语与冰冷相对，旧恩/谋算各为当事人回看，不替他俩裁统一道德真相。P9地点只Vermilion Bird Planet，当前root所限，不拿Suzaku音形冒自由别称。P13问题、P14解释和P15要杀我先找本尊保条件；并非任何时候杀分身都会永久毁本尊。P16一步穿空后本尊与分身所在不合并。

P17–24追踪/蓝光显示和跟随保持空间方向，蓝梦与青霖不是被卷入同一魂融合。P23源蓝芒以Dao Venerable Lanmang实际变体处理，其余蓝梦仍Lanmeng，不暗中改中文。P24尊长允帮而王林自己动手的限定承前不消失。

P25–31追杀与复制是战局内逐步揭示：开天之雷用a vast, heaven-cleaving thunderbolt保普通动作修饰，不新授一门具名雷术或开天斧；雷来源/粗细与攻向按当段保。P32–35已准动作及对称后天运子吐血倒退、声称都会不等于本尊被打伤，不能把复制说成完美无代价系统机制。P36–39 restriction Origin/current根及规则丝线是角色发动和眼中投影，保喝令“Restriction Origin!”与后句threads/rules，P41 Killing restriction!为当地杀禁呼令，不新立独立owner或替换已准四大禁体系。

P40–42被杀分身肉体分解与他得意声口相接，并非英文否定死亡；人物称王林为己分身不由译者宣布未来附体完成。P43–46融合、远处新气息和另一老者依原连续发生，不能把不愿吸收改为W主动启动。P47–50天运子私下觉醒次数是其所言，王林未听该私语；九十七次以前/眼下九十八/最后尚待等按各实字保，不把计数提前压为全部九十九已成。P51–55最后追踪与王林的沉默/思索保现场知识限制，不提前使用1712之后“天道实体”披露。P54内心疑问与外观不语可并存，不为了英语问号给他加对外出声。标题Uncanny!承原怪异感，未改成揭示谜底的术名。

## 当前有效根与原判断继承

本章未变基础完整准据沿本批正式production-SU-001708.md中本人实际读责（11371B/23CCE79D13B42248C0745DEEBC9611E6869775450C4496B34BC3E3B02E866152），该说明是导航/责任记录，不代替原P/C/A。PERSONS当前9天运子、21青霖、61蓝梦实际完整current及旧current-decisions L19/L26/L43，current reader57409324FBF6714A7DA1548F5FA8D39C159D44F96B3DCB24715D9F7ADCECF683、C F0EF86B4F3F6FF8AD3B136DB9DCF812134C75D65F1C0AF7C3B2596570C2B242E、A6F33D5AFAF8A067939CC9C4C269C37DE7B05FD85B8A9E2E0900120E27E67AFF9，均 data/nomenclature/batches/attempts/M3-N2N4-20261011-PERSONS.cultural-20261022 同前缀 reader /counter/counter-review.json /adjudication/adjudication.json。Tianyunzi整名不Tian姓，不提前泄露器灵；Qinglin不并Qingshuang。旧persons完整A3415B2C2D81753D6548150B3CB2C43CF9FA16E29CE108C437821808AE61DE2C1保。

14:26–27实际新读TITLES cultural-20261022 /82 NOM1218与/324 NOM3161完整current record/C/A。旧AY producer L145及137对红杉/红衫异形明确Hongshanzi，1706/09/11/13/14/15实际复现，不能主头Blood-Robed Boy代掉每处本地称名；Nanyunzi保整体号而非Nan姓。TITLES readerB28D0887CA7051AA2540551EC95FECE34AE7F3D19FD297337C75EEE37C1EB425、C2A8DE2BB0BD20E02AB9199409FFCA42C6F9F4D9EEEB3BBF8203CBA4B2C775F43、A3D8D169E8DA9B892C0D419852AD672191B70D2A13220A31CBE04AD12C67D306C；旧AY正式producer域 data/nomenclature/batches/attempts/M3-titles-20261007-local-issues/original-evidence/01a1154b-065c-7313-91c7-d8c2073b81ee/producer.md /A41EF6D7F488A4DDC883A6AE8C4C5193604C4DA62756666D61FA647CFD7AB405。旧完整A7BA062F77A19B9AF1892FC9B58EF44114F8A07A366E022F76A6AFA286811DAA6有效，异形不成为全局拼音自由替换。

PLACES当前cultural20261022/15 NOM196及现C/A14:32:34实读，P9实际单span恢复Vermilion Bird Planet，不取先前未冻工作错误Planet Suzaku。该reader引用的完整准投影实际在 data/nomenclature/batches/attempts/M3-cultural-transfer-20261022-evidence/original-evidence/final-combination-20261022/M3-N2N4-20261011-PLACES.producer-C7CB673C39D4.json /C7CB673C39D4D91A5441E290A7F29361AD65BDAA70F1224D27D31A45FA4EAC6A；不是因当前reader仅ref就声称没准。当前C6CA67EBC9D670DCCDD7CB3A8A11109795530CE91A52836616FAEEAA2465BDBF1、A CB9D7C561C3D25F3550C6206BF458AF11DC57616C7CC90F1593B1FEB43F58E10。旧W producer L71完整星/国/鸟分界实读，正式域 M3-places-20261007-local-issues/original-evidence/01a1146c-1b1a-74d2-b4c8-9b0d8c312534/producer.md /B2512546D88AE5277E11EB1612C416BE17F8DEF43E0B1C15362B9D296455C6EE。旧A4FA65140CA996F25B771BA44551C5B224F95D1CCE9DD1A10AA73ABB421EB9A93有效继承。Zhaohe Star Domain/源短Zhaohe保持完整与可省条件，不把星空通称变行政域。

ABILITIES33 restriction Origin、4 spiritual consciousness及神通supernatural powers、魂soul/元神original spirit按实际已读全链分层；旧producer-inherited L799对1709同属性复制并非原实例无损迁移，当前C/A和continuation L149后继不准Origin of Restrictions自由变体。本55稿现相关用法均核，不从主头单行裸替。其他普通动作语法由本人承担，未查全史空证明，也不以透明英语自动批准新文化/名称接口。

## Native QA与接收

session25923在14:50:28实际回收exit0，native validate_translation_units(validation_only=True)对当前四整候选57/55/50/56=218段返回valid=true、完整覆盖、非空、标题全通过、errors[]/warnings[]。本1709输入即上述selfchecked/final锁，后无任何英/注变动。报告qa-1709-reception.json {sha(b/'qa-1709-reception.json')}；它真实含另外三稿机械覆盖，不冒那三稿全部正式或独立链已闭。entry_authorized/production_authorized=false是validation_only正常返回，非新文学门槛。

root原字节放本说明与QA到拟formal同名后，本人cmp确认冻结最终组合，root再标准接55段；实际安装退出后本人末cmp。现可ready仅本完整1709，既有1708已闭，其余真实held状态不混签、不预计本8/432全部交付。保原P/C/A及长度/在魂缺口、注负担和未变准根全部原责任。
'''
(b/f'production-{u}.md').write_text(t)
for p in [b/'final'/f'{u}.json',b/f'production-{u}.md',b/'qa-1709-reception.json']:print(p,sha(p))
