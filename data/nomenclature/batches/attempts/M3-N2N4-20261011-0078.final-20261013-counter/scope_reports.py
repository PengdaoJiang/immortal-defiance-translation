"""Serialize the reviewer's actual reading boundary and supplementary opinions."""
import sys
sys.dont_write_bytecode=True
from read_review import *
assert not (JOB/'output-locks.json').exists(), 'frozen'
TASK=json.loads((JOB/'stdout.jsonl').read_text().splitlines()[0])['thread_id']
def write(n,v):(JOB/n).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
attachment_scopes={
'actual-use-current.jsonl':('18主项的完整实际用法','2046载荷通过308组完整语义去重实读，映射逐条核对；所有新增字段／独有条件均保。2040主项＋6已存在after，不另算独立原文例。'),
'complete-owner-chain-interface.json':('0078十项owner与完整171原链接口','完整接口根、BE/BJ/A实际主稿与本十项字段/指针已读；BE171载荷完整保全机械核对。其余161不署本C文学意见。'),
'complete-package-condition-carriers.jsonl':('0078完整旧候选与use/row差分','四份嵌入载荷哈希全核。18旧候选六试/N2/N4全部实读；2041use由308组及1080接口完整消费；6after相同；96row-diff与已读当前字段比对，所有不同残留另读。'),
'current-original-P-operations.jsonl':('18当前NAME补充英语strategy操作','18操作及关联NAME全文已读；pinyin是M3明确当前补充，不改中文M2，不据空current文件创造判断。'),
'exact-P-scope-handoffs.jsonl':('18完整当前/继承P逐项论证','全部18full_inherited_P_line的六试/N2/N4、当前owner/NAME/selection与对应受审P已读并核相等；不拿P读过当本C读过。'),
'input-manifest.json':('正式受审版本输入约束','完整读取；标准canonical函数核摘要；只核manifest绑定，不冒称重跑M2接受guard。'),
'shared-additional-source-records.jsonl':('共享三条有限补充，含慕容云／落下与两条掌尊会','三个完整当前载荷已读；相关词界排除保留，另外两条不赋本18新选择或owner。'),
'shared-package-bounded-records.jsonl':('其他culture/species的共享有界记录','47当前投影完整按精确结构差分实读，截断的8—18另完整补齐；关联字段另核。19条操作/继承、19条条件、9条实际after不生成0078当前新形。本C仅判断无跨入本scope，不重审其外包文学接受。'),
}
attachments=[]
for name,a in A.items():
    if name in attachment_scopes:owner,reading=attachment_scopes[name]
    else:
        assert asset(name).stat().st_size==0
        owner='零载荷附件；无当下文学新增'
        reading='完整检查零字节；不是遗漏文句已读或已裁的声明。current-effective/priority/copy-map等空件不获得新增优先规则。'
    attachments.append({'filename':name,'formal_target_path':a['formal_target_path'],'candidate_local_path':a['candidate_local_path'],'sha256':a['sha256'],'bytes':asset(name).stat().st_size,'structural_ownership':owner,'actual_reading':reading})
archive_notes={
0:'18全项论证从full handoffs实读；根范围、接口、中文依赖、source/version影响与必要更正字段已读。',
1:'历史before载荷只作AO精确重构与差异基础；全部当前文学字段在后继use组实读，不把old重复签成当前。',
2:'115当前处置按12同类结论合读；114排除＋1080一转正。有限具体冲突回核，不重读115全段或穷尽负审。',
3:'8题名全文读，含每个segment、问号/感叹、未分配owner与来源限度。',
4:'4未决完整记录＋四个当前原段已读；维持无owner/无英语。',
5:'14场景全部当前文字已读，语气、识认、同位及重复消费限制均纳入C意见。',
6:'Bender两落点页码更正与原访问限制全文读。',
7:'ai完整reading-scope读；其64原段署原P，不署我。',
8:'am完整reading-scope读；其46及前C188原段署原责任，不署我。',
9:'七来源实际取得层级、URL/日期、403/429、未见页版及不能主张内容全文读。',
10:'仅锁定/可达性核；未执行或逐行代码审阅，不属于文学判断。',
11:'仅机械报告载荷锁定；不宣称本C重跑旧结果。',
12:'表示handoff全文读；其待审文字/旧待办由有效后继承接，不作现行接受。',
13:'BG完整独立文学C全文读，第一次截断处补齐。',
14:'BD完整文学P全文读。',
15:'BE交接索引及锁归属核验；非新增文学主体。',
16:'BE完整主稿全文读；171职责仅旧P，本C只签0078十项。',
17:'0078十项identity-decisions实读；其余161无本C新签。',
18:'完整171载荷读取/数量/哈希/十项指针机械核，十项实际实体及更新文学实读；其余161不宣称文学全审。',
19:'owner-map的十项与当前实体对齐核，其他行仅载荷保全。',
20:'owner-evidence前10项全部字段实际实读，以相邻条完整差分去重，6/7截断另补；后161仅保全。',
21:'source-index哈希/可达性核，不将索引列出的所有原件算文学已读。',
22:'输入锁载荷核，不将文件清单等同逐件文学读完。',
23:'保留号机械载荷锁定；本C不分配ID。',
24:'local QA锁定继承，不重跑生成器或当文学裁定。',
25:'serialization机械载荷锁定。',
26:'脚本锁定未执行，不计文学阅读。',
27:'脚本锁定未执行，不计文学阅读。',
28:'BJ交接锁/路径归属核，非新阅读其它161的凭据。',
29:'BJ完整主稿实读；旧C完整171判断保原署属。',
30:'本0078十项完整counter-decisions实读。',
31:'本0078十项item-review独立理由实读。',
32:'完整reading-notes实读，区分BJ171阅读与本C十项职责。',
33:'finite-validation机械锁定继承，不运行旧报告写入脚本。',
34:'脚本锁定未执行。',35:'脚本锁定未执行。',36:'脚本锁定未执行。',
37:'representation A全文读并明确采用其条件，不以其代替本C当前判断。',
38:'同SHA representation A副本，核相同字节后继承本C对37的阅读。',
39:'同SHA representation A副本，同上。',40:'同SHA representation A副本，同上。',41:'同SHA representation A副本，同上。',
42:'reproduction-final A全文读；C1/C2和旧源码缺存边界保留。',
43:'同SHA reproduction-final A副本，继承42已读。',44:'同SHA reproduction-final A副本，继承42已读。',45:'同SHA reproduction-final A副本，继承42已读。',
46:'initial-owners A全文读；完整BE171可达不等于本C签其它161。',
47:'BD正式归档同SHA副本，继承14完整阅读。',48:'BG正式归档同SHA副本，继承13完整阅读。',
}
assert set(archive_notes)==set(range(49))
sources=json.loads((JOB/'source-reading.json').read_text())
scope={'reviewer_task_id':TASK,'context_policy':'isolated-context','identity_event':{'type':'thread.started','thread_id':TASK},'identity_source':'this job stdout.jsonl first record; host file not modified or frozen','model_evidence':{'requested_model':'gpt-6-astra','requested_effort':'xhigh','launch_model_argument':'gpt-6-astra','launch_reasoning_effort':'xhigh','source':'this job request.json args','limit':'No independent server-side model telemetry claimed.'},'instructions':'Root AGENTS read completely once in this job; schema and codex-governance full; pipeline M3 review required keys and relevant validator full. No duplicate whole AGENTS reading after same bytes.','exact_producer_sha256':hashlib.sha256(P.read_bytes()).hexdigest().upper(),'attachment_reading':attachments,'archive_bindings_reading':[{'index_0based':i,**b,'actual_reading':archive_notes[i]} for i,b in enumerate(B)],'additional_complete_literary_chain_reads':['AO producer.md and precise-delta.json: all five final rows, seven field updates, six use updates with before/after and reasons','ai producer.md, am counter-review.md, final-rework adjudication.md: all effective main reasoning','Original P final-standard-0078-v14 confirmation.md and inherited-full-confirmation-reading.md: all text'],'semantic_group_reading':{'groups':308,'aggregate_rows':2046,'method':'Groups 1–35 full; 36–308 complete recursive differences relative to preceding same-item group; no literary field elision; truncated output supplemented. Exact mapping independently checked.','new_paragraph_count':len(sources),'new_paragraphs':[{'paragraph_id':x['paragraph_id'],'critical_sha256':x['critical_sha256']} for x in sources],'whole_book_reread':False},'inherited_boundaries':{'thirteen_v8_attachments':'Same bytes may inherit prior effective judgments, but this C still consumed current necessary literary arguments; original P reading not attributed to C.','exclusions':'115 disposition rows grouped into12 conclusions; actual inherited114 exclusions+one positive reclassification; specific conflicts sampled, no exhaustive negative rereview.','external_access':'0 new visits; source access, original dates, page corrections and failed direct requests inherited with attribution.','other_161':'Not within this C literary signature. Complete BE171 bytes retained; own actual scope ten0078 plus eight existing owners.','old_AT_source':'Old50634-byte3E14 file unavailable; current50466-byteBAA8 not original reconstruction.','M1_M2_M3':'Current M1/M2 independently accepted; M3 not accepted by this review; no guard or fake receipt chain.'},'remaining_required_literary_reading_for_assigned_C_scope':[]}
write('reading-scope.json',scope)
titles=[json.loads(s) for s in readbind(3).splitlines()]
title_reasons=[
'纯姓名题使用既定主形，不引入称号或解释。',
'两问号均保；Second-Generation限定题称层，朱雀词汇对应不能补owner或判与司徒南同一。',
'与343同名题同主形，但保独立题名位置，不改章号。',
'慕容／云主形与本项一致，不与慕容卓并。',
'Enters和Again保进入及再次；是本题动作，不批准新的稳定术语。',
'Emerges from保出关方向，与此前进入相反；不补闭关所得结果。',
'The Secret of保姓名与秘密领属；不得把研究知道的秘密写入题名。',
'You Are及感叹号保当场识认，不变成旁白解释；正文未识的Who is Situ?仍独立成立。']
contexts=[json.loads(s) for s in readbind(5).splitlines()]
context_reasons=[
'Brother的熟称可以承冷斥，须由语境维持锋芒，不自动温情化。',
'内心冷笑与表面怜悯分层，不能合成真同情或仅一句讥笑。',
'标题先出，实名不提前，既定owner也不增加读者披露。',
'unaffiliated保不隶属；and所连为一人身份，非两个人或四处漂泊。',
'后见称号加全名是一人同位；只消费一次组合。',
'两种名称的逼问保王林声源与强硬语势，不能替角色直接确认改名机制。',
'explicit denial保人物否认及Dao name，不由话语否认推翻M2同指，不抹去否定。',
'Sima… come home with me… please?保哀求、停顿及疑问，不补Mo；仅NOM1080单一接口。',
'老将反复听姓仍不识人，短姓疑问不能代答。',
'同一亲密请求及声源注释属于一用，不新添正向行。',
'迟疑的第三人提问应和包裹问句共同消费，姓名形不造成第二用。',
'同一称呼被场景解释重复提到不重复翻入。',
'同位称号和本名共一指称，词槽可分但句中不是两人。',
'说明性大框架不是英语输出占位句，嵌入人名不再重复生成。']
unresolved=[json.loads(s) for s in readbind(4).splitlines()]
extras={'reviewer_task_id':TASK,'title_reviews':[{'source_record':r,'recommendation':'accepted','reason':reason} for r,reason in zip(titles,title_reasons)],'context_reviews':[{'line_1based':i+1,'source_record':r,'recommendation':'accepted','reason':reason} for i,(r,reason) in enumerate(zip(contexts,context_reasons))],'unresolved_title_reviews':[{'source_record':r,'recommendation':'retain-bounded-unresolved','reason':'已读此完整当前原段。当前局部称号不足以独立把该早期实例确定为东临泰；沿有效A保无owner/无英语，不扩大成肯定异人，也不补新称呼。'} for r in unresolved],'NOM_001080_interface':{'item_id':'NOM-001080','paragraph_id':'SU-001412-P0063','english':'Sima… come home with me… please?','recommendation':'retain-existing-interface-with-limits','reason':'前段司墨子动作与后方叹息支持这是对他的亲密请求，但文本只用司马；本C不将该接口变为第19item或直接替换Sima Mo，也不新裁别名机制。'},'historical_row_diff_disposition':'96历史操作与当下已读字段逐字段对照。题称绑定、Bender页码与Lei/Hu范围的不同由AO准确after承接；Cambridge与Wang功能来源在完整旧condition carrier保有，不因未列入每item直接sources就删掉。原before保全，不以其逆改after。','count_limit':'All recommendations are C opinions. Eight headings and fourteen scene notes are not extra independent body occurrences.'}
assert len(titles)==8 and len(contexts)==14 and len(unresolved)==4
write('additional-scope-reviews.json',extras)
print(json.dumps({'attachments':len(attachments),'archive_bindings':len(B),'new_paragraphs':len(sources),'titles':len(titles),'contexts':len(contexts),'unresolved':len(unresolved)},ensure_ascii=False))
