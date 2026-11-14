from pathlib import Path
import hashlib,json
b=Path(__file__).resolve().parents[1];repo=b.parent/'immortal-defiance-translation';rel='data/editorial/m5/local-20261031/v10-1476-1483/'
def lock(p):
 a=p.read_bytes();return len(a),hashlib.sha256(a).hexdigest().upper()
s=(b/'working/production-common-roots.md').read_text();s=s.replace('原Xi Zi五整段仍交该新局部A，不代A宣布接受。','随后08:40完整实读同scope/adjudication/1477-1479-two-surfaces-A.md（17791 B / 69944358301C3448FA2D80B7E92CC706A7C82FC03E0CB6B116959B86F9015D5A）：A接受C01/C07，但依本场与邻章实际连续的新局部判断，退五Xi Zi段礼称为Fellow Cultivator；不是以旧全书独占边强迫。本记录不把选择词面等同已接受五个尚待后链的新整段。')
s=s.replace('## 责任边界','## 记录时点与逐章末稿\n\n本共同记录截至08:42 UTC已完成阅读事实；其中局部后链或后续章准确最终字节，分别由各章production说明及真实新P/C/A接回，不涂改本已冻阅读记录。1477的两个局部接口已经分别接受；其他章不因此自动获准。这一共用记录不是要求全批同时结案的门槛。\n\n## 责任边界')
p=b/'production-common-roots.md';assert not p.exists();p.write_text(s);common=lock(p)
j=json.loads((b/'candidates/SU-001477.json').read_text())
for scope,carrierfile in [('local-surfaces-01','carrier.jsonl'),('local-names-01','carriers.jsonl')]:
 for line in (repo/rel/scope/'producer'/carrierfile).read_text().splitlines():
  c=json.loads(line)
  if c['source_paragraph_id'].startswith('SU-001477-'):
   t=next(x for x in j['segments'] if x['source_paragraph_ids']==[c['source_paragraph_id']]);assert t['en']==c['en'];assert t.get('notes','')==c.get('notes','')
s=(b/'working/production-SU-001477.draft.md').read_text().replace('（最终局部链待精准接回）','（两个必要局部接口已精准接回）').replace('本文仍是准备说明，局部待链写明处未闭前不交root安装；不是整章独立A。','本章完整正文与两个必要局部接口现已就绪；待root原字节放本说明与共享说明、本人cmp冻结组合后即可正式接收。不是整章独立A。')
s=s.replace('详同批拟域 `production-common-roots.md`（待root原字节放域与本人核冻后才以准锁引用）。',f'详同批 `production-common-roots.md`，{common[0]} B / `{common[1]}`（root原字节放域与本人核冻后以此准锁引用）。')
s=s.replace('待接区：local-names-01 C01完整P37/整注的真实A须另记；不因P30已闭就宣全章ready。','08:23–24本人完整实读姓名C1与其研究附件，08:34完整读C2，08:40–41完整读新姓名A。C01完整P37＋整注接受，现已准确原字节对回；五Xi Zi礼称的后继仅影响1478/79，与本章不同对象，不连坐本章。')
s=s[:s.index('## 最终局部链／稿件准锁')]+'''## 最终局部链／精确处分\n\n以下路径共同前缀是 `data/editorial/m5/local-20261031/v10-1476-1483/`。本人是两链真实P，源面C `/root/review_1416_1420_surfaces`、姓名C1/C2 `/root/review_1334_source_control`、两A `/root/adjudicate_v09_pending_chains`，与本人均不同。原各P及C/A必要领域原件全保字节，root已交其本人域冻，不把作者消费写成作者独立审自己。\n\n| 文件 | bytes | SHA256 |\n|---|---:|---|\n'''
for path in ['local-surfaces-01/producer/1477-P30-P.md','local-surfaces-01/producer/carrier.jsonl','local-surfaces-01/counter-review/1477-P30-C.md','local-surfaces-01/adjudication/1477-P30-A.md','local-names-01/producer/1477-1479-two-surfaces-P.md','local-names-01/producer/carriers.jsonl','local-names-01/counter-review/1477-1479-two-surfaces-C.md','local-names-01/counter-review/1477-1479-honorific-scope-C2.md','local-names-01/adjudication/1477-1479-two-surfaces-A.md']:
 n,h=lock(repo/rel/path);s+=f'|`{path}`|{n}|`{h}`|\n'
s+='''\n**P30整段＋整注。** 原近距/疏避竞争是真冲突，不能因毁容或厌恶便逻辑推出全体退远。接受的unwilling是不整“似不远离她太近”的具体意愿读法，既非逐字无解释，也非校远为愿。保seemed、意向未必实现与群体中仍会受欺辱；心理/人际叙述不成为安全保证。整注明确原字、所选上下文读法与未定校源，不能安装时剥离。此接受来自本段独立C/A，不拿它替1478的避见方向审判。\n\n**P37整段＋倒序整注。** 新姓名A的正证是1125归元宗唯一女长老与此处云海/归元宗/处境比较，不是仅四字形近。这里Lü Feiyan两个称名均保菲烟源次序；整注同时写吕菲烟、吕烟菲及对应英语，解释保留，不宣判作者故意、排印原因或已校中文。真实竞争是正文归一Lü Yanfei且另注，可更易认人，但会把源差异移出正文；保形却不注易误认另一女性，匿名化又丢称名。新A选择当前联合对象，本人沿用而不新造全书alias。她毁容更决断不反推吕烟菲也毁容；every covetous gaze是源旁白绝对化，不变成现实或未来的无觊觎担保。\n\n同一姓名A接受C07题头与对五Xi Zi段的窄返修不属于本章P37的额外门槛。C提出的西子/西施文化回声及保音损失、A选Cultivator的本地新理由保留于原领域链，不把它们冒成P37需要新读者注。外部词典访问归真实C/A，本人只完整消费正式研究说明与处置，不认领其网页访问。\n\n## 唯一最终稿件准锁与QA\n\n`SU-001477.json`：**20169 B / `C2927E0189454636F82E416A194E2E7D35ABB8ADEAEE7F6468A9F1E48436C1B6`**，仍为本人原完整双核候选，源面/姓名原载体与各整注均机械逐字对同，未新增英文改动。全60稳定源段按序、非空，标题完整，chapter.notes指本正式域说明；只有P30与P37两段含上述必要注。源critical依本章锁，P44保实际已生成全局补丁。\n\n08:08–09标准novel_pipeline对本批8稿473段QA实际valid=true，errors=[]、warnings=[]、本章60/60完整覆盖；不改validation_only/授权标记。此后本章JSON未变，QA有效继承，不用新的重复全文核读制造进度。root放本说明/共同说明后，本人以cmp/bytes确认领域同字节并冻结最终完整组合，root才能安装。此为M5 draft，不是M6或整章独立文学接受；无任何正式仓/中文/ID/Git写入由本人执行。\n'''
p=b/'production-SU-001477.md';assert not p.exists();p.write_text(s)
for p in [b/'production-common-roots.md',p,b/'candidates/SU-001477.json']:print(p,lock(p))
