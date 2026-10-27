from review_tools import *
data='''2852|Qi Zhi夺后期于非洞府，与来索物者邱德海分人；记忆揭旧事不提前成初见信息。
2853|Qiu Dehai承天雷宗四长老之一，自报与邱道友确认；不与齐治、钟大洪或其余三长老合并。
2855|Chen Dongfeng保硐字原形，Dong/Tong材料异读仍留；投降随从不并探路者。
2862|Zhang Jingyun诱邀的是化名于非的王林，不把借名者并原于非；Jing/Ying保未证限度。
2866|Gong Mo为创始者与陈冲之师，发现原术和弟子遗刻分责，不凭墨字造别号。
2867|Chen Chong为刻残本的弟子，不获移植创始者身份；冲的字义不强选道家寓意。
2871|Teng Xiuxiu双字名连写；225P3秀秀保父对女儿亲称，不在短称中补姓。
2872|Teng Gao是下任掌门候选而非已任掌门；斩首后辨认与同族他人分立。
2914|Pang Decai为苍松子长期合作者，首见判断是苍松子心念，不冒本人在场。
2924|Qian Pinghai与后人乾风分人；首见你若有灵的激愤呼告保原声源，Qian限姓氏读法。
2955|Luo Yun为天鬼道门人，不并师尊鬼真人或后期罗云海；死后被调用记忆不写本人复生。
2968|Zhao Yixuan与同行徐飞分人，自报小妹为礼语，不据此新增血亲。
2991|Yao Mengyun与姚云、姚冰云分别保父女姐妹关系；命灯所有关系不把人改成器物。
2999|Zhou Yunsong承无极宗首代宗主，梦中鲁肃为山名，不登记作其个人别名。
3047|Zhou Rui是梦道人生紫衣女修，不并周茹；熟悉感保模糊，不替人物宣告记忆已恢复。
3061|Song Ying送果女弟子与宋莹分立；同行者形貌及性别不由名字补证。
3072|Luo Yunhai与Ninth Ancestor全短形按实际span；第九为祖系位置，不改第九次召唤，不重复内部姓名。
3107|Yin Dong为向副帅请战者，不截取尹东申当同人；东字不作方向词。
3152|Liao Yun与凤姗并列受问、分别表态，恭迎关系不吞并两个人物。
3153|Feng Shan由称名与女性叙述确认，不据凤字设凤凰族或并其他凤姓者。
3158|Li Yingzhi为尸阴宗来使，宗门与见礼对象明确；莹芝不作药材，职级不擅补。
3159|Zhou De的受邀求援与后出自报依原次序；道灵是报酬而非名字组成。
3194|Yang Yu与Fellow Cultivator Yang分用，李倩梅礼貌疏离及斥责不变恋人关系。
3211|Xiao Jing经同伴点名及萧某自称对应，高姓禁制修士另人，羽扇是外貌辨识。
3213|Xu Fu是持算盘、穿员外袍的修士；员外不自动当正式身份，不并许封寒。
3272|Shi Luoxing承当前华清宗弟子owner；旧说明未见宗门不压过当前身份，毒伤交易与毒婆子分立。
3278|Song Luohai为图擒蚊王的潜伏长老，不并蚊王；初见动机与后续揭示分别保留。
3279|Lü Yingjie首处想必是观众推认，名字正确不抹推测语气，不并吕烟菲。
3280|Zhao Long后期外事长老与2063早期凝气弟子分立；同拼写不合owner，龙不设龙族。
3286|Su San的三兼门生序位，自报和回应支持称名；与苏一、苏道分立，不译作三个苏姓者。
3292|Su Yi的第一门生关系不取代姓名，求大儒声望仍是人物立场，不升格客观学术称号。
3293|Dong Yun自报同届秀才及殿臣身份，云不作景物，与同来苏一分人。
3317|Zhao Yu归元宗选徒者与972赵宇分立；被控引路是后续事件，不回改初见意愿。
3318|Lu Di为胁迫双修的被护送者，宋五德是护送者；要求不写成已成婚姻。
3325|Li Xiangdong自报死战与长老议事连贯，向东不是方向描述，四长老不写唯一长老。
3326|Song Wude保双字给名；Uncle Song仅当地亲称不证血亲，五德多义背景不选定德性或资质。'''
with (JOB/'item-reasons-draft.tsv').open('a',encoding='utf-8',newline='') as f:
 for l in data.splitlines():
  n,t=l.split('|',1);f.write(f'NOM-{int(n):06d}\t{t}\n')
write('reading-progress-draft.json',{'status':'in-progress','task_id':'01a13449-100f-77a1-9edf-04683f134dea','item_field_read_indices_inclusive':[0,279],'adjudicated_use_read_indices_inclusive':[0,486],'historical_AX_item_reviews':280,'remaining':'binding checks; title retained-record equality; bounded conflict probes and evidence; final report/QA/locks','not_acceptance':True})
print(len(data.splitlines()))
