from pathlib import Path
import json,hashlib
p=Path(__file__).resolve().parent
h=lambda b:hashlib.sha256(b).hexdigest().upper()
e=(p/'SU-001588-en.txt').read_text().strip().split('\n\n'); e[44]="Seen from afar, Su City looked grand and imposing. Yet that was only its outer face. Within, though, lay a delicate grace, as of Jiangnan's waters and moonlight.";e[58]='“Take out what you\'ve hidden away. Buy your young master some osmanthus wine and hire a small painted pleasure boat. We\'ll be living aboard for a while.” Wang Lin turned away with a smile, no longer looking at Big Fortune.'
(p/'SU-001588-en.txt').write_text('\n\n'.join(e)+'\n')
r='''# SU1588 酒、画舫与江南地景：必要新研究

实际作者 `/root/resume_1331_1338_drafts`；2026-10-31 18:39–18:40 UTC 实际访问。拟正式 `data/research/m5/local-20261031/1588-water-city-culture-P-sources.md`。仅为小说四完整载体提供中文背景与英文对应，不研究现实旅程，不参照英语小说。

## R1 桂花酒
上海市政府英文站2024-10-11《A culinary journey through osmanthus-infused delicacies》实际打开并定位“Osmanthus wine”小节：<https://english.shanghai.gov.cn/en-Seasonal-travelinshanghai/20241011/bf6e92f4ee65476da54622de22e19031.html>。正文列花与酒浸制的示例，确证这一通用英语饮品称形，而非仅搜索标题。上海新闻办2016-10-28《Autumn fragrance osmanthus oozes depth》实际打开完整相关38–46行：<https://touch.shio.gov.cn/jsp/jrsh_detail.jsp?id=2468>，明确有不同地区／不同酒基的制法，故只用 osmanthus wine，不能擅加 rice、grape、distilled、某浓度或冬酿时节。文中神话不是本研究采用结论，现代苏州不等于小说苏城。花香是构词背景，不在本四段另添闻香或配方。

## R2 画舫
MOE《重編國語辭典修訂本》畫舫完整词条实际打开：<https://dict.revised.moe.edu.tw/dictView.jsp?ID=83894&la=0&powerMode=0>。释义为装饰华丽的游船，两古例包含湖中音乐和游赏，支持娱乐舟类而非画家的画室或画在纸上的船；个别引例名妓不能推本小说每一舟均妓院。
北京市场监督管理局所存2023《公共场所中文标识英文译写规范 第1部分 交通》**征求意见稿**，非宣现行强制标准：<https://scjgj.beijing.gov.cn/hdjl/myzj/bzzxdyjzj/202310/P020231027509106680473.pdf>。实际读封面与PDF第39页（零基38）末表其他服务第4项：画舫／Painted Pleasure Boat。这里只作为专业英语译写正证，不拿交通标牌规范命令小说。Nanjing旅游页面搜索得到同形，但直接打开502，故不以未实读页充主证。

## R3 江南
Cleveland Museum of Art《To the River’s South in Japanese Painting》实际打开全文相关展览说明：<https://www.clevelandart.org/exhibitions/rivers-south-japanese-painting>。馆方以 Jiangnan 与 river’s south 解释地域名，并论其跨地域艺术／文学图景。它证江南不仅泛指南边任何一条水岸，亦是有识别度的文化地景；不证明小说苏城地理位于现实长江以南。另同馆《China’s Southern Paradise: Treasures from the Lower Yangzi Delta》实际检索完整官方摘要：<https://www.clevelandart.org/exhibitions/chinas-southern-paradise-treasures-lower-yangzi-delta>，河湖城市与图景关联只辅助前者，非小说史实。采用文化对应必须保如的比拟资格。

## 开放限度
这是有限正面研究，未穷尽旧档亦不声称三词从未被译。本次不认最早源头、不认作者具体借用某展览，不合并苏城／苏州或把当地幻想世界按现实朝代地图重构。以上资料只支持最低中文与英语选择；完整四句由 P 提案再交不同 C/A。
'''
(p/'1588-water-city-culture-P-sources.md').write_text(r)
a=json.loads((p/'SU-001588-source.json').read_text());t='''# SU1588 水城文化四完整载体：P

实际P `/root/resume_1331_1338_drafts`，2026-10-31。拟正式 `data/editorial/m5/local-20261031/v10-1588-1595/local-issues/producer/1588-water-city-culture-P.md`。这是新局部提案，非 accepted，root 原字节放域后由本人 cmp 冻结，交不同 C/A。唯一对象 P33/P36/P45/P59，全部完整英文、notes=null；不代邻1586/87或后1589英语署责。

## 来源与有限查核
原生成源 `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl` 80836528 B / BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD；SU1588源显第1598章《一次约会》，critical 9532E59BCE22A973E2B309A8ABD798A935BDAEC1E5CCD27A3875BE4C60D32080。61源段全文、初稿逐段源英和独立连续英读已经实际完成；本四对象再作局部源英读，不把自核当独立接受。四对象无patch；本章实际P26 PATCH-GLOBAL-0133不在此。

当前ARTIFACTS、CULTURE、PLACES有限items/forms与已读旧原件必要行，未持这四新完整组合的可直接继承许可；这不证明全史无准。旧AY器物P（resumed-natural-producers/artifact-naming.md，5340299ABAFFC96D408DBE7A81149DBD263840F7388CC7208210BC7E0FEC53F6）L29排除这里桂花酒为Blue-Tress Wine，仅排除不作新称形批准。PLACES140 NOM1156/current P/C/A和原AY L212已准 Su City，并不把小说城等同苏州，本文保此边。PERSONS181 Big Fortune整昵称沿已准实际主人命名边，不另新造大福。秀才另依邻1585唯一链，不混本案。

## 独立文学判断与真实竞争
1. 桂花酒取 **osmanthus wine**，P33听闻不错/去等人，P59命令买酒。R1有真正专业公共英语实证；普通酒种不是法宝／品牌／新仙酒，仍由这条局部链承担新文化用法而非小写自动豁免。**osmanthus liquor**能避免今读者默认葡萄酒，真优势，但会收紧成烈酒；**osmanthus-flavored wine**显出花的介入，代价是说明式长且仿佛只加香精，源未定配方；**cassia wine**有历史植物混称空间，今词歧义较强而本最低桂花明确，故不选。正文不指定酒基、花季、产区、酒力或实际对王林的效果。既有桂花酒若下文同类回指，作者仍需自行核适用，不由本P全书放行。
2. 画舫取 **painted pleasure boat**，复数/小舟按源，P36全年歌舞诗乐和绯色，P59租住。R2中文定义与专业译写正证支持，而非由画逐字臆造。**ornate pleasure boat**更直接传装饰华美，也是真竞争；主形painted保字面色彩和已有英语成式，不能据它新增船上某幅画。**houseboat**利于P59住船，但弱化P36娱游且把用途凝成构型；**pleasure barge**流畅却更指定平底大舟，与小画舫无必要一致；**painted boat**保短、少pleasure解释，却让游赏音乐环境的舟类含义弱。pleasure不等性交易，不能借P36佳人、绯色认全城娼妓。P36的rosy haze of romance保绯色气氛，也承担将绯色解为浪漫／艳色情调而非只红色的轻度释义；它不删全年、昼夜、才子作诗／佳人起舞／琴弦。graced对存在略增审美动词，源整个歌舞色景提供支持；单pure were on最朴而少桥接诗性，留为真实替代。
3. **Jiangnan**保有文化识别度的地景称形，P45以 **as of** 明确保如，不断言苏城就是现实江南。早未冻英语south of the river保构词透明但磨平地域文化名，现窄改，不改任何锁件。**the lands south of the river**不要求读者识名，真优势；仍会使它像小说某条不具名的河以南，且失旧文学江南地景回声。主选未知名会造成部分读者只知是某地的距离，waters and moonlight与delicate grace供现场意象，非靠脚注免责。**the water towns of Jiangnan**能给背景，但源未在此列镇，也把水月缩成镇；**southern waters and moonlight**最顺，却删除名文化关联。water/moonlight是本地名词画面，不强加佛教水月空幻术理；gentle不是直接某历史词派。P45完整英语不另添中国／长江／某朝；因正文比拟显式且景物足以承载，主张null注，读者对江南不熟的剩余代价接受但须独立审。

P59最后no longer looking at Big Fortune完整保不再去看，而非添转身后回头；P33未预说等的是梦中自己。P36银龙溪沿源对围城溪流比拟，不独立造Silver Dragon River新专名。整句具体选择均是本P责任，不把研究词头自动签全句。

## 必要研究附件
`data/research/m5/local-20261031/1588-water-city-culture-P-sources.md`，附件必须先原字节入域；下列锁绑定本次实际版本。
'''
t+=f'研究 {len(r.encode())} B / `{h(r.encode())}`。\n\n'
for n in [33,36,45,59]:
 z=a[n-1];s=e[n-1];t+=f"## {z['paragraph_id']}\nsource_line {z['source_line']} / critical `{z['critical_sha256']}` / patch_ids {z['patch_ids']}\n\nZH：{z['zh_critical'].strip()}\n\nEN：{s}\n\nNOTES：null（明确无注）\n\nEN {len(s.encode())} B / `{h(s.encode())}`\n\n"
(p/'1588-water-city-culture-P.md').write_text(t)
for f in [p/'1588-water-city-culture-P.md',p/'1588-water-city-culture-P-sources.md']:print(f.name,len(f.read_bytes()),h(f.read_bytes()))
