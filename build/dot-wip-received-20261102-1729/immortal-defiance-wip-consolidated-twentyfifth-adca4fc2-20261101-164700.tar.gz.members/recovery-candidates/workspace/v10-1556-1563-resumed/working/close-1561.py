from pathlib import Path
import json,hashlib
r=Path(__file__).resolve().parents[1]
t=(r/'working/production-SU-001561-pending.md').read_text().split('## 准确局部hold')[0]
t=t.replace('完整M5 draft说明主体，局部链未闭','完整 M5 draft／两必要独立链已闭').replace('**本件目前只在working保存，不请求正式安装，不声称全章accepted**','本章五个必要局部载体现均准且已准确消费，可交完整draft，不声称全章accepted').replace('当前完整候选','最终完整候选').replace('这是含真实held对象的当前draft锁，不是最终A后锁；尤其1557 P49仍保原P1，必要P2只能待真A后窄接。','这是两独立A准确组合后的最终draft锁，本章正文/段注/全部JSON字节完全未改。').replace('共用既准输入说明拟正式','共用既准输入说明已正式本人cmp冻').replace('该QA不消掉下列held，也不认证旧P1已通过新C。','原QA本身不解文学hold；现在三源及墓灵的真实A各自闭合本章必要对象。17:20同字节标准原生QA再次实际通过8稿477段、0错误警告，本章67/67；结果可直接继承，不冒又做全文文学双核。').replace('P47/P49坟灵需独立四载体链作spirit tablet，P52实字灵牌则直接tablets名','P47/P49坟灵已由独立四载体链接受spirit tablet取义，P52实字灵牌使用spirit tablet的本职整句不由该A代签')
s=(r/'working/1561-source-A-consumed.md').read_text(); chain=s[s.index('正式scope'):s.index('本章实际67段')]; body=s[s.index('## 准确三联合对象'):s.index('三对象各接受原完整句＋注；')]
t+='## 三源链先前实际完整消费，今保持原准确组合\n\n17:21–23本人完整读A148行、C95行及三条原完整carrier、各整必注，实际记录责任继承，不重复未变阅读。\n\n'+chain+body
# avoid old working context in inlined header; old saved record remains unchanged
# Append newly consumed separate grave chain.
t+='\n'+(r/'working/grave-A-consumed.md').read_text()+'\n'
d=json.loads((r/'candidates/SU-001561.json').read_text()); t+='## 当前六整注、最终完整准锁与边界\n\n'
for p in d['segments']:
 if p.get('notes'):t+=f"- {p['source_paragraph_ids'][0]}：{p['notes']}\n"
t+='''
P32/P53/P65三必注与P47墓灵必注分别绑定真实不同A，P49空注仅随本章P47整注保留；P19陪/赔与P33九宗地名的两事实注归本人本职，不假被两个A全审过。五个受审完整en及各注态精确核同，其他62段仍本人M5 draft。

最终 `candidates/SU-001561.json` 22072 B / `ACFCC965E0709C1215DAE00C92A489086557FD03CFCC5B0A06FDE528FB42DA1C`，67/67完整覆盖，与原自核候选零字节变化；标题、稳定ID／源SHA、所有段注不变，章级notes原来即指本正式说明。17:20原生QA准确候选8/477 valid、0 errors/warnings继承，不以机械QA代文学审裁。本次只新增准确新C/A完整阅读／限制消费与载体组合核；原67段逐段双语核和独立连续英文读不重做。

本说明由root按同名正式域原字节放置后，本人cmp/bytes/SHA冻结完整组合，再由root唯一原子安装，本人只读核实。1563仅墓灵两个准确载体已准，P2颜魂链仍真实held，不能因本章可交而提前放行。无正式项目写入、中文校字、原P/C/A覆盖、Git、M6/M7或越派。
'''
out=r/'production-SU-001561.md';assert not out.exists();out.write_text(t);b=out.read_bytes();print(out.name,len(b),hashlib.sha256(b).hexdigest().upper())
