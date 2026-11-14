from pathlib import Path
import json,hashlib
b=Path(__file__).resolve().parents[1];p=b/'working/1534-en.txt';s=p.read_text().replace('Greedy though he was, he knew when to stop.','Greedy though he was, he knew when to press and when to draw back.');p.write_text(s);es=s.splitlines();d=json.loads((b/'source-reading.json').read_text());ps={x['paragraph_id']:x for x in d['paragraphs']};out=b/'local-surfaces-02/producer'
notes={18:'The Chinese reads 也只进退, with 只 (“only”), not 知 (“know”). The translation interprets the phrase as knowing when to press and when to draw back, in the context of Wang Lin deciding not to demand more. This is an interpretation of the uneven phrase, not a correction of the Chinese.',21:'The source writes 在压一下 and then 却完成. The translation reads the line as a plan to suppress the force further so that Wang Lin can finish his remaining tasks. It thus selects a purpose-and-enabling connection, rather than preserving 却 as an adversative “yet”; neither 在 nor 却 is corrected in the Chinese.',60:'The Chinese calls the hand pose 兰花指, literally “orchid fingers.” Its stylized, feminine suggestion belongs here to the madman’s playacting; the source specifies neither an operatic school nor the exact arrangement of his fingers. The preceding verb is written 涅起, not 捏起; the English interprets it as forming the gesture without correcting that reading.'}
cs=[]
for i,n in notes.items():
 p=ps[f'SU-001534-P{i:04d}'];cs.append({'source_paragraph_id':p['paragraph_id'],'source_sha256':p['critical_sha256'],'zh_critical':p['zh_critical'],'en':es[i-1],'notes':n})
(out/'carriers.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in cs));research=b/'research/1534-orchid-gesture-P-sources.md';rr=research.read_bytes()
body=f'''# SU1534 P18/P21/P60：两源面与手势适用的完整薄 P

实际P `/root/resume_1315_1322_drafts`。拟正式 `data/editorial/m5/local-20261031/v10-1532-1539/local-surfaces-02/producer/`。三个对象各为完整英文段＋完整必注，可分别处分；不要求重开全M2/M3、不设中文链后再英文链的双门槛。root先原字节放本件、carriers及必要研究原件，本人cmp后才冻结；当前仅候选。

## 准确输入和真实已做阅读

本章SU001534显示第1544章《离去》，66段；当前单元critical `566D644299D100D8A44FACE0814BA25758639F7A58CD63EC071E5DAEEDBB16FA`，全critical `B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0`。必要源原件 `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`（80836528B / BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD）及同目录 `source-units-8E0A7047DCB2.jsonl`（1370066B /8E0A7047DCB2B6A968360736C9C8F6B8F2CE8A27A87B0ECB0BE37D7A449E6141）。实际逐段patch核实本章为空，不由题头标记推断。本作者13:14–15 UTC已完整读本批450段及1531前接，13:29:38再读本66段。13:37已写全66英文，当前逐段双核尚未完成，不冒全部自核。

P60唯一新增外证及有界中文适用为 `data/research/m5/local-20261031/1534-orchid-gesture-P-sources.md`，{len(rr)} B / `{hashlib.sha256(rr).hexdigest().upper()}`。源网页及访问层级、转述、小说应用推断和不采事项都在该必要原件。此前对items/forms、chinese-origins/english-precedents及当前文化P-CU/P-BZ用法的兰花指字串做了有限定点查看，没有取得该锚的已有正面英语处分；不把这说成全史无准。最低中文构形＋必要外证＋完整英语在本单链实审，非用小写或注释绕开文化判断。

本王在这里依实际叙述为皇家自称，不建立新本名；七彩小娘子继承准确旧PERSONS `M3-persons-20261007-complete/current-decisions.md` L123（82C1E516B181FB5DE9019B432651E8E0DCE7ADAC38A5681C6E5FA19020E4E478）及完整同包A（3415B2C2D81753D6548150B3CB2C43CF9FA16E29CE108C437821808AE61DE2C1），本作者已实际读完整适用行及A。其 **little lady of Seven Colors** 是1525–1534女性戏称与自导声源，不挂男道人、不给妻子/已知姓名；不是本P新立第4个名。下文新整段不冒旧A已审。

'''
for i,c in enumerate(cs):
 body+=f"## S0{i+1} — {c['source_paragraph_id']}\n\n源SHA `{c['source_sha256']}`。完整中文：\n\n> {c['zh_critical'].strip()}\n\n完整英文：\n\n> {c['en']}\n\n**不可拆整注：**\n\n> {c['notes']}\n\n"
 if i==0:body+='''当前“只”可表仅仅/限制，并不等于“知”。正文 **knew when to press and when to draw back** 是实质语义解释，把进退取为行为尺度而非身体前后移动。前句明确不再问，后句明确若再贪会过分；P19又解释四术已经需要大量时间。因此选知道收放、不是人物真的交替向前后走。与“只”同音的知是便于讲明竞争的参照，非获准校字。

真竞争：①拟取进退分寸＋整注，收益是贪而自限的转折清楚，代价是英文增加知的理解，并展开两个方向；②he only advanced and retreated 保只/进退表面，却凭空给静坐询问场景加身体移动，且无法承虽有贪心的让步；③he merely held back 可取只限定退让，较短，但丢进且仍选择退的实意，不能声称全字无损；④he knew when to stop 更自然紧凑，却把进退两端压成退一端，本P在完整段选press/draw back保两端；⑤不补认知、保a matter of advance and retreat可见断裂，却转成抽象名词评语。后面great opportunity不是再添一个新法宝，条件if implied by“would be”保评价未成为事实的贪得无厌。
'''
 elif i==1:body+='''此处有两个真正连接问题，不能只以“在/再、却/去常混”归零。当前在压一下可让读者想到正在压、所在或句法不整；却完成可是真逆接“却仍完成”，不是现成的去完成。英文 **further…so that…retain… and finish** 选择继续压低、维持战力从而完成余事，明确把逆接压成目的协调关系。P20说时间紧迫、要获得足够道果以完成计划；P22–55训练同时，P56三日后结束吐纳离开，支持临时压制后保战力办事，并非这三天内所有计划已完成。

真竞争：①拟取计划/使能＋整注，完整说明解释而不认证再/去；②over these days, keep the force suppressed, yet finish the remaining tasks 保在的持续和却的逆接，确有语法/计划意义，不能说是无意义垃圾；但它容易把办完任务也规定在这三天内、或说压制本身与办事对立，前后并无明确这样一组反差；③suppress it once, but finish…保一下的一次小幅和却，反而强调原没精确限定的次数并淡化以便；④preserve a measure of strength to finish…省压制逻辑虽顺，却丢主要行动；⑤把中文在/却直接改再/去不请求。further未保证彻底消除，a measure不许满修为，needed to仍是计划，不是事成。
'''
 else:body+='''本段有连续可见的角色切换：疯子先当本王向七彩小娘子威逼，随即跑到另一堆石头里，扭身、手势、妩媚细声，P61接对面角色斥淫贼。英文保这一人自导两方，不把女性说话者变新现场人物，也不把submit淡成已同意亲密关系。上万只依原夸口保over ten thousand，未校兵数。

**涅起与兰花指作为一个真实对象处理。** 涅有染黑等字义且常见于涅槃字串；本句后接兰花指，结合扭身、妩媚、细声，拟读为做出手势，不引涅槃修炼、黑色手指或一种攻击。英语curled实际选择手指弯曲的形态，不是把涅字译作curl；整注明确其书面字。正文未指定手的左右、指尖接触点或哪个戏曲流派，外证描述的具体教学不能全部灌进小说。

国家大剧院演员教学的花苞比形和女角表演情境，为最少文化背景提供正证；本书使用为疯子滑稽角色扮演，不是专业演出身份。这是本P的有界应用，不宣作者直接借某一剧种或名家，更不以妩媚动作推当代性别/性取向。引用见上述研究原件的直接URL与访问日期。

真竞争：①**curled his fingers into a delicate orchid gesture + 整注**（拟取）保花形与动作、为英文读者提供可想象的手势；代价是正文淡化“指”作为固定手式名称的标记，整注用orchid fingers补最少辨识但不能恢复熟悉汉语读者的全部表演联想；②**formed an orchid-finger gesture** 更贴固定文化称形，流畅度稍硬，却是有力对照，并非不专业而禁；③**made a coy gesture** 为语气服务，丢掉兰花图像和指形，故不取；④**made an effeminate gesture** 过度把女性表演改成评价男子是否够男性的标签，非本场必要；⑤**pinched his thumb and middle finger together** 提供一种常见形态，却把外证的某个动作版本指定给小说，且删花名；⑥只留lanhuazhi让读者自猜不更中立。新注不讲起源/年代，不设“戏曲手势即同性恋”一类联想，亦不证明源字应校。
'''
body+='''
## 请求与保留

请不同真实C实际读三套完整正文与整注、上述竞争和P60必要研究，分别处分；第三真实A再接完整锁链。可以接受一个、退回另一个，不因局部争议重做其他章。不是全66段或本批450段接受。既有Dao Oath、Light-Form Passage等旧根仍另按其准确条件继承，未顺带重命名。本P不写正式中文、不回填accepted，不覆原件，不给未来不同字节预签。root放域后由本人另报cmp/bytes冻结。
'''
(out/'1534-P18-P21-P60-P.md').write_text(body)
for p in [research,*out.iterdir()]:a=p.read_bytes();print(p,len(a),hashlib.sha256(a).hexdigest().upper())
