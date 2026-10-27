"""Render this C's authored recommendations and bounded evidence manifests.
Does not edit P or any repository inputs. Do not run after freezing.
"""
import json
import re
import sys
from pathlib import Path
sys.dont_write_bytecode = True
import review_qa as q

assert not (q.JOB/'handoff-locks.json').exists(), 'Frozen'
P, C, OLD, AY = q.P, q.C, q.OLD, q.AY
TASK=json.loads(q.read(q.JOB/'stdout.jsonl').splitlines()[0])['thread_id']
assert TASK=='01a1292c-315c-71f2-b497-2cc8d951ad39'
assert q.sha(P/'handoff-locks.json')=='600C99F5B3EC74D04D64E7D5ECA2320494CBC03D127230F9D9090D88748F7B10'

rows={r['行键（仅本job）']:r for r in q.tsv(P/'candidate-dispositions.tsv')}
# Authored literary recommendations, not decisions inferred from a validator.
fixes=[
('R006','声源／条件／同指限制','250P34明列为我四派之一，组织义成立；258P42另有所在之处与驻地转指，不能仅作地名，亦不另造地点身份或机构沿革。','SU-000250-P0034；SU-000258-P0042','载荷已正确保组织／驻地转指，处分表不得继续悬组织义。'),
('R009','本案挂接提案','拟新增登记字段：组织／门派；保原名豸魔道及401P17—21的虫修、分散门派描写，不由道字补现实道教或创派史。','SU-000401-P0017—P0021','根理由明确不用暗加现实道教属性的道门；新载荷已经改正。'),
('R016','P既有报告与理由','继承P列为仙罡宗派称名；1802P57三大道宗定位来自杜青所述，1803P5—10才以偷学或深厚背景为条件猜测传授与王林来历。','SU-001802-P0057；SU-001803-P0005—P0010','不能把已有角色知识与后续条件推理压成同一排位猜测。'),
('R016','声源／条件／同指限制','1802P57三大道宗定位为杜青所述；1803P5—10的偷学／深厚背景、送法与传授为条件猜测。各守声源，不登记王林实际门籍或确定传授关系。','SU-001802-P0057；SU-001803-P0005—P0010','同步载荷已正确划分的声源；也不升级为全知制度事实。'),
('E006','最小中文义与词界','五派联盟在233P56被地图称为四级修真国；四派联盟在250P34明列四成员。两种称名、成员数实字均保，二者全部地域、历史及组织关系未证，不自动合并或改数。','SU-000233-P0056；SU-000250-P0034','组织生态不同超出局部证据，与R005新限制相冲突。'),
('R037','固定表对照','NOM-000823联盟长老团为在册对照；1071P44由修真联盟总部许抗罗天者进罗天长老团，归属／称名冲突未裁，不先认两机构权限、来源不同，也不强并。','SU-001071-P0040—P0048','不能以尚未辨明的机构身份证明与823存在制度差异。'),
('R037','本案挂接提案','不提交独立新增条目提案；保联盟总部、抵抗罗天一甲子、进罗天长老团三个句内关系，交A裁定此处称名／同指范围或仍未决；不以未实际入团否认称名，不静改为NOM-000823。','SU-001071-P0040—P0048','独立团体／入团身份二选没有准确表达根指出的敌我称名冲突。'),
('E018','P既有报告与理由','既有NOM-000823制度与身份沿固定输入及旧有效审查；1071P44是本案R037的争议称形，联盟总部许抗罗天者进罗天长老团，不能据此断两者地点、来源、功能均不同。','SU-001071-P0040—P0048；NOM-000823固定记录','删除已证区别的过断；只修本案对照，不重裁823。'),
('E018','声源／条件／同指限制','1071P44保抵抗一甲子条件及敌我归属／称名冲突，只作R037争议锚，不作NOM-000823新增直接正面锚；实际归属与同指范围未裁。','SU-001071-P0043—P0045','不得把另有条件承诺变成机构已异的理由，亦不以旧ID吸收争议字面。'),
('R043','固定表对照','NOM-000964破天宗已登记；当前固定表无破灭宗FORM。1498P18、1499P42、1502P19同一宗主行动强支持局部同指疑点，仍未正式裁定异写或独立身份。','SU-001498-P0018；SU-001499-P0042；SU-001502-P0019','无正式FORM不等于全无同指证据；须保具体连续性。'),
('R043','最小中文义与词界','1502P19实称破灭宗宗主，旁白写水道子放弃以其破坏王林道心；此前破天宗宗主被命赴死并赴神宗，强支持本局部同指疑点。字形原因与正式挂接待裁，不先建第二宗。','SU-001498-P0018；SU-001499-P0042；SU-001502-P0019','独立称名／形误不应被写成未加权的对等可能；保持未决且不抹强证据。'),
]
corrections=[]
for i,(key,field,new,anchors,why) in enumerate(fixes,1):
    corrections.append({'correction_key':f'CF{i:02d}','source_file':(P/'candidate-dispositions.tsv').relative_to(q.ROOT).as_posix(),'source_sha256':q.sha(P/'candidate-dispositions.tsv'),'row_key':key,'field':field,'old':rows[key][field],'new':new,'source_anchors':anchors,'rationale':why,'status':'本C限定建议；未采用；不得覆盖冻结P，后继由根裁范围'})
correct=q.sha(q.ROOT/'build/zh-critical.txt')
for fn,keys in [('handoff-locks.json',['fixed_versions','critical_sha256']),('handoff-locks.json',['evidence_boundary','new_direct_read','sha256']),('qa.json',['fixed_versions','critical_sha256'])]:
    v=q.js(P/fn)
    for k in keys:v=v[k]
    corrections.append({'correction_key':f'CF{len(corrections)+1:02d}','source_file':(P/fn).relative_to(q.ROOT).as_posix(),'source_sha256':q.sha(P/fn),'json_path':keys,'old':v,'new':correct,'rationale':'实物及P正确inputs哈希为F6E3；该处F6F3是抄写偏差。只要求后继澄清，不改旧锁。','status':'版本元数据纠正建议；非源字修订、非新版本接受'})
(q.JOB/'field-corrections.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in corrections),encoding='utf-8')

opinions={}
for line in q.read(q.JOB/'item-opinions.md').splitlines():
    if re.match(r'^\|[REX]\d{3}\|',line):
        _,key,status,reason,_=line.split('|');opinions[key]={'opinion':status,'reason':reason}
assert set(opinions)==set(rows)
screen_judgments={
130:'属继承C108后的中间摘要，不是最终字节；被136整体头替换。37待审、7未决的意思保留，不能按此new复现终稿。',
131:'撤元奎独立候选的摘要同步可保；计数不作接受。',
132:'撤火焰、限定宋家父层、标白虎分层可保；保限度分组不抹青云宗或天门道的后出旁白证据。',
133:'七项有界未决及罗天敌我冲突可保；范围引用最后由140再修，此new为过程字节。',
134:'派字背景缩至通用构件，不替元奎／元兲身份判定，可保。',
135:'四／五、元奎／元兲、火焰／火雀关系限制方向正确；须同步表内E006等残留，不能仅凭摘要宣称已全部落实。',
136:'最终身份／范围头与锁定P一致、37未接受明确；与130重叠，不是顺序可直接重放操作。头内正确critical哈希须用于修正handoff／qa三处错写。',
137:'根要求多数落实及阅读继承边界可保；其中声称表已按根全部修入，须以本C七行残留为准，不能让正确摘要覆盖错误字段。具体文学论证见69行意见。',
140:'补齐未决索引至R004／R021／原五项，可保。',
141:'只沿具体身份冲突局部回源，不扩全类复查，可保。',
142:'后继边界保七行未决、不静改源，可保；不预签后继字节。',
}
ledger=[]
for i,d in enumerate(q.jl(P/'exact-diff.jsonl'),1):
    key=d.get('row_key')
    if d['source']=='use-addenda.tsv':key=d['new']['归属行']
    if d['source']=='screening.md':
        status='过程记录澄清' if i in [130,133,136] else '限定支持'
        reason=screen_judgments[i]
    else:
        status='支持该变更；不等对象接受'
        reason=opinions[key]['reason']
        if d.get('field')=='建议类别':reason='本C支持此候选的类别修正；构形仍在最小义字段。'+reason
        elif d.get('operation')=='remove_record':reason='支持撤独立新对象载荷；保表行和锚的有界未决。'+reason
    ledger.append({'diff_line':i,'diff_source_sha256':q.sha(P/'exact-diff.jsonl'),'source':d['source'],'row_key':key,'field_or_operation':d.get('field',d.get('operation')),'record_sha256':__import__('hashlib').sha256(json.dumps(d,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest().upper(),'record_sha256_encoding':'UTF-8 canonical JSON, ensure_ascii=False, sort_keys=True, separators=comma/colon','C_disposition':status,'reason':reason,'readable_reference':'item-opinions.md#69行中文反审意见' if key else 'counter-review.md（版本与差分QA）'})
(q.JOB/'diff-review.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in ledger),encoding='utf-8')

# Verify the inherited 111 suggestions against old bytes, without endorsing all wording.
oldtables={'candidate-dispositions.tsv':{r['行键（仅本job）']:r for r in q.tsv(OLD/'candidate-dispositions.tsv')},'payload-proposals.jsonl':{r['提案键']:r for r in q.jl(OLD/'payload-proposals.jsonl')}}
suggestion_audit=[]
for d in q.jl(C/'field-corrections.jsonl'):
    fn=Path(d['source_file']).name
    if fn=='screening.md':ok=d['old'] in q.read(OLD/fn)
    elif d['field']=='$record':ok=oldtables[fn][d['row_key']]==d['old']
    else:ok=oldtables[fn][d['row_key']][d['field']]==d['old']
    suggestion_audit.append({'correction_key':d['correction_key'],'old_matches':ok})
assert len(suggestion_audit)==111 and all(d['old_matches'] for d in suggestion_audit)

paths={}
def add(p,level):paths[p.resolve()] = level
for name in ['AGENTS.md','data/governance/schema.md','data/nomenclature/batches/attempts/M3-organizations-additions-20261007-local-issues/adjudication.md']:
    add(q.ROOT/name,'完整阅读')
for fn in ['screening.md','candidate-dispositions.tsv','payload-proposals.jsonl','use-addenda.tsv','exact-diff.jsonl','exact-diff.md','qa.json','handoff-locks.json']:
    add(P/fn,'完整阅读；受审直接P')
for fn in ['screening.md','candidate-dispositions.tsv','payload-proposals.jsonl','handoff-locks.json']:
    add(OLD/fn,'实质差分相关部分文学阅读＋全文字节／结构核对；不冒称重演原生产')
for fn in ['counter-review.md','item-opinions.md','source-checks.md']:
    add(C/fn,'完整阅读，复用旧有效审查与真实阅读限度')
add(C/'handoff-locks.json','完整JSON结构／hash核对；读取身份、锁与本案相关输入字段，不冒称全部叙事重读')
add(C/'field-corrections.jsonl','111条原值核对；相关实质已在逐项意见阅读；重复载荷未另计全读')
add(C/'read-evidence.jsonl','锁核及段ID交叉比较；306段旧阅读由CI承担，不全量新读')
for fn in ['build/zh-critical.txt','build/manifests/paragraphs.jsonl']:
    add(q.ROOT/fn,'全文hash及稳定段核对；仅read-evidence列192段实质新读')
add(q.ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json','全文件hash；不重审M2、不重算projection')
add(q.ROOT/'data/nomenclature/chinese-origins.tsv','全文件hash；九条完整claim新读，清单见source-checks')
add(q.ROOT/'build/translation-preparation/tp4-v2/materials-v2.json','全文件hash；TP-092／119／187／261／373完整条目新读，未重演原长稿')
for fn,lev in [('build/inputs/items.tsv','全文件hash；本案38个引用对象名称／类别，非211全量文学重审'),('build/inputs/forms.tsv','全文件hash；112／219／472完整行'),('use-review.md','只读53、63关联段；未审其中英语'),('build/inherited/use-review.md','只读63、458关联段；未审其中英语'),('use-map.tsv','全文件hash；S2580／S2594／S2625／I3046四选择器定位')]:add(AY/fn,lev)
manifest=[]
for p,level in sorted(paths.items(),key=lambda x:str(x[0])):
    manifest.append({'path':p.relative_to(q.ROOT).as_posix(),'sha256':q.sha(p),'bytes':p.stat().st_size,'read_level':level,'read_only':True})
q.write('input-manifest.json',{'task_id':TASK,'direct_P_task_id':'01a11683-a07b-77e0-a839-9eb8f69698dd','direct_P_handoff_sha256':q.sha(P/'handoff-locks.json'),'host_entry':'现行入口按用户摘入原文；未另读取continuation或历史','inputs':manifest,'dynamic_identity_event':'identity-evidence.json；不把持续增长日志作为整文件稳定锁'})

qa=q.js(q.JOB/'qa.json')
evidence=q.jl(q.JOB/'read-evidence.jsonl');previous={x['paragraph_id'] for x in q.jl(C/'read-evidence.jsonl')}
qa.update({'read_evidence':{'unique_paragraphs':len(evidence),'all_present_and_hash_ok':all(x['paragraph_hash_ok'] and x['critical_line_positions'] for x in evidence),'overlap_with_CI_old_read_ids':len({x['paragraph_id'] for x in evidence}&previous),'outside_CI_old_read_ids':sorted({x['paragraph_id'] for x in evidence}-previous)},'inherited_C_suggestion_audit':suggestion_audit,'review_coverage':{'item_opinions':len(opinions),'diff_records':len(ledger),'substantive_correction_fields':len(fixes),'affected_rows':sorted({x[0] for x in fixes}),'metadata_hash_corrections':3},'source_access':{'direct_Chinese_pages_returned_body':10,'date':'2026-10-11','new_ctext_access':False,'CI_ctext_403_is_inherited_only':True},'scope_boundary':{'project_acceptance_checked':False,'accepted':False,'formal_IDs_assigned':0,'formal_receipts_written':False,'source_changed':False,'review_recommendation':'限定返修／分项裁定；非整包采用'},'input_manifest_sha256':q.sha(q.JOB/'input-manifest.json')})
# Recompute snapshots without installing any changes.
qa['fixed_version_checks']={
    'paragraphs':{'actual':q.sha(q.ROOT/'build/manifests/paragraphs.jsonl'),'matches_locked':q.sha(q.ROOT/'build/manifests/paragraphs.jsonl')=='4D6960D72CB039F5C23557820204448EAB82B8301E06C9F21AC8B3FEB40328BD'},
    'm2_snapshot':{'actual':q.sha(q.ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json'),'matches_locked':q.sha(q.ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json')=='D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA'},
    'projection':{'declared_inherited':'F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C','recomputed':False}}
assert len(evidence)==192
q.write('qa.json',qa)
print(json.dumps({'inputs':len(manifest),'opinion_rows':len(opinions),'diff_reviews':len(ledger),'corrections':len(corrections),'direct_paragraphs':len(evidence),'read_overlap':qa['read_evidence']},ensure_ascii=False))
