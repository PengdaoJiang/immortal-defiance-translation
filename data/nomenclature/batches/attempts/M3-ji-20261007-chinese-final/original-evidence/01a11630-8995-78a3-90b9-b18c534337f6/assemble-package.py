"""Assemble this job's authored Chinese P proposal; never install root changes."""
from pathlib import Path
from collections import defaultdict
from datetime import datetime, timezone
import copy
import csv
import hashlib
import json

JOB = Path(__file__).resolve().parent
ROOT = Path('.')
P = 'build/cli-construction/m3-ready-counters-species-local-20261007-by/job-03'
C = 'build/cli-construction/m3-six-ready-counters-20261007-cc/job-01'
A = 'data/nomenclature/batches/attempts/M3-species-20261007-chinese-local/adjudication.md'
DOS = 'data/nomenclature/batches/M2-N1-0116.m2-repair-20260828.producer.json'
ITEM = 'NOM-002314'
P_ID = '01a115fc-be34-7d21-b611-cfbd58fbd875'
C_ID = '01a11617-311d-7501-8aa2-4312fef0fd1d'
A_ID = '01a0b8cd-4168-7bb2-a7fd-afa33b150d85'
RANGES = [('SU-001098', 30, 48), ('SU-001112', 1, 11), ('SU-001114', 1, 32)]

SENSE = 'SU-001098-P0040—P0042是叙述中的太古传说，明言“未必可信”：传说称吉具人形、为造化所生、出生三日成年，逆噬苍穹败亡后头颅化血，尸身内诞生名为吉穷的兽；P0042“此兽生时一头，吞天地一次，可长一头”最近承吉穷。SU-001112-P0003—P0011另明写王林脑中涂司记忆及三十六头吉穷。SU-001114-P0013以涂司记忆中的吉穷对照现场吉穷，P0018则写王林脑中浮现“太古有灵，名为吉，吞天地一次，可长一头！”的引句。保留这次字面“吉”称名；两处称名与增首归属的表面不整齐有界未决，既不以1098的局部回指排除1114引句，也不把1098倒署为涂司记忆。'
UNCERTAINTY = '1098传说的“未必可信”不因后来记忆而撤销。1114P0018自身明示王林脑中浮句，P0013提供涂司记忆语境，现场前后仍称吉穷；现有局部证据不证明简称、漏字、误记或两类共有能力，不改吉／吉穷源字，不合并ID。P0016—P0017的“似乎／仿若”保留；十八头、三十六头及受伤后复首均不用于倒算吞天地次数。吉是否只有一只始祖或曾有族群不可判，1098P0040“此兽也非天下只有一头”不能反用作吉的族群证据。'
LOCATOR = 'SU-001098-P0040—P0042（连续语境P0030—P0048）；SU-001112-P0003—P0011（连续语境P0001—P0011）；SU-001114-P0013—P0018（现场吉穷及前后动作P0001—P0032）'
CLAIM_NOTES = '本后继区分1098的有可信性限制的叙述传说、1112明示的涂司记忆和1114王林脑中“名为吉”的引句；P0013的涂司记忆语境与现场吉穷称名一并保留，不将1098的声源倒署给涂司。两处称名与增首归属的表面不整齐有界未决，不证明简称、漏字、误记或两类共有能力，不改源字、不合ID。1114P0016—P0017的“似乎／仿若”不是已完成吞天地的事实，现场被吞与伤后复首不用于倒算次数；吉的个体或族群范围仍不定。旧claim、旧收据、锁稿及外源查询按原身份和日期保留，查询措辞不作本地内证；没有新外部源流结论。'
REASON = '1098P0041从吉败亡转到尸中生兽名为吉穷，P0042最近承吉穷，且P0040明说传说未必可信；这是本段回指判断。1112P0003明写涂司记忆，1114P0013再次置于该记忆语境，P0018又确有完整“名为吉”并接吞天地增首的脑中引句，现场却仍连续称吉穷。新后继并列三层证据，恢复被直接P漏掉的真实用法而不强行统一。'
LIMITS = '只修NOM-002314当前中文说明及ZHOR-004197拟议后继；两处表面不整齐有界未决。不改源字、对象ID、词形、种类或归属指针，不证明简称、漏字、误记或共同能力，不由头数、被吞或伤后复首倒算吞天地次数；不扩全史、全书召回、外源研究或英语候选。旧查询和旧审裁原字节保留，不能用查询措辞替代正文。'

REPLACEMENT_SECTION = '''## NOM-002314：1098局部回指与1114脑中引句并存

1098P0036切到深渊凶兽，P0040明说太古传说“未必可信”；P0041由吉败亡转至尸中生兽“名为吉穷”，P0042的“此兽”最近承吉穷。P0043又切回雨界，不能把这段叙述中的传说倒署为王林脑中涂司记忆。吉的人形、三日成年和败亡均留在传说声源内；P0040“此兽也非天下只有一头”不反证吉有族群。

1112P0003另明写王林脑中涂司记忆，P0005—P0011展示另一幅三十六头吉穷画面。1114P0013仍将涂司记忆里的吉穷与现场吉穷相对照；P0018则明确写王林脑中浮现“太古有灵，名为吉，吞天地一次，可长一头！”这是字面“吉”的真实称名及脑中引句，不能用1098P0042的局部回指排除。P0018本句没有另写发话者，故保留它自身的脑中浮句层级和P0013所给记忆语境，不把1098整段传说逐项算作涂司证言。

1114P0008—P0012、P0025—P0029持续称现场凶兽为吉穷；P0016—P0017的吞天地表现仍带“似乎／仿若”。两处称名与增首归属之间的表面不整齐有界未决，不判定简称、漏字、误记或两类共有能力，不改吉／吉穷源字，不合ID。P0001—P0006的斩首、P0027的被吞和P0032的复首不能转成吞天地次数；十八与三十六也不用于倒算。

本后继仅改2314的item notes、有效dossier本书义／不确定性和ZHOR-004197拟议后继的文字、锚、证据、notes及本次证据日期。旧稿、旧claim、旧收据和旧外源查询保原字节、身份、版本与限度；旧查询不是内证，也不代替1114正文。采用须另经真实独立C与适格A，当前只是新P提案。'''

def sha(data):
    return hashlib.sha256(data).hexdigest().upper()

def load(rel):
    return json.loads((ROOT / rel).read_text(encoding='utf-8'))

def record(rel):
    b = (ROOT / rel).read_bytes()
    return {'path': rel, 'sha256': sha(b), 'bytes': len(b)}

def write(name, data):
    target = (JOB / name).resolve()
    assert target.parent == JOB
    assert name not in {'prompt.txt','request.json','stdout.jsonl','stderr.log','result.md'}
    target.write_text(data, encoding='utf-8', newline='\n')

def save(name, data):
    write(name, json.dumps(data, ensure_ascii=False, indent=2) + '\n')

def table(rel, key, value):
    with (ROOT / rel).open(encoding='utf-8-sig', newline='') as f:
        return [row for row in csv.DictReader(f, delimiter='\t') if row[key] == value]

def main():
    assert not (JOB / 'handoff-locks.json').exists(), 'Frozen package must not be rewritten'
    event_raw = (JOB / 'stdout.jsonl').open('rb').readline()
    event = json.loads(event_raw)
    assert event['type'] == 'thread.started'
    identity = event['thread_id']
    assert identity == '01a11630-8995-78a3-90b9-b18c534337f6'
    assert identity not in {P_ID, C_ID, A_ID}
    # Actual independent reading date, recorded during this task; reproducible on later replay.
    date = '2026-10-07'
    save('identity-evidence.json', {'producer_task_id': identity, 'role': 'producer', 'event_source': (JOB / 'stdout.jsonl').relative_to(ROOT).as_posix(), 'event_line': 1, 'event': event, 'event_raw': event_raw.decode('utf-8'), 'event_line_sha256': sha(event_raw), 'note': '仅本job首thread.started；未用owner、继承环境ID或宿主身份。日志为宿主维护，未写入。'})
    p_old = next(s for s in load(P + '/nomenclature-successors.proposed.json')['successors'] if s['item_id'] == ITEM)
    old_dec = next(s for s in load(P + '/decisions.authored.json')['nomenclature_decisions'] if s['item_id'] == ITEM)
    root_item = table('data/nomenclature/items.tsv', 'item_id', ITEM)
    root_origin = table('data/nomenclature/chinese-origins.tsv', 'item_id', ITEM)
    root_dossier = table('data/nomenclature/dossiers.tsv', 'item_id', ITEM)
    assert root_item == [p_old['item_old']]
    assert root_origin == p_old['origin_rows_observed']
    assert root_dossier == p_old['dossier_rows_observed']
    effective = next(x for x in load(DOS)['item_records'] if x['item_id'] == ITEM)
    assert effective == p_old['active_dossier_item_old']
    # Standard pipeline outputs are consumed as-is; extraction does not rebuild or patch the corpus.
    lines = (ROOT / 'build/zh-critical.txt').read_text(encoding='utf-8').splitlines()
    positions = defaultdict(list)
    for n, s in enumerate(lines, 1):
        positions[s].append(n)
    evidence = []
    with (ROOT / 'build/manifests/paragraphs.jsonl').open(encoding='utf-8') as f:
        for raw in f:
            p = json.loads(raw)
            if any(p['source_unit_id'] == u and a <= p['ordinal'] <= b for u,a,b in RANGES):
                hit = positions[p['zh_critical']]
                assert len(hit) == 1
                n = hit[0]
                assert sha(lines[n-1].encode('utf-8')) == p['critical_sha256']
                evidence.append({**p, 'critical_text_line': n, 'source_id': 'SRC-LOCAL-CRITICAL', 'accessed_at': date})
    assert len(evidence) == 62
    ev = {p['paragraph_id']: p for p in evidence}
    for u,a,b in RANGES:
        seq = [ev[f'{u}-P{i:04d}']['critical_text_line'] for i in range(a,b+1)]
        assert seq == list(range(seq[0],seq[-1]+1))
    for rel, units in [(P+'/direct-evidence.jsonl', {'SU-001098','SU-001112'}), (C+'/supplemental-evidence.jsonl', {'SU-001114'})]:
        for raw in (ROOT/rel).read_text(encoding='utf-8').splitlines():
            p = json.loads(raw)
            if p['source_unit_id'] in units:
                assert all(ev[p['paragraph_id']][k] == v for k,v in p.items())
    write('direct-evidence.jsonl', ''.join(json.dumps(p,ensure_ascii=False)+'\n' for p in evidence))
    write('direct-evidence.md', '# 吉局部返修：连续中文正文\n\n来源SRC-LOCAL-CRITICAL；访问'+date+'。独立回读B571读本，62段；source_line是底本源行，critical_text_line是现行生成读本物理行，两者不可混用。\n\n'+ '\n\n'.join(f"## {p['paragraph_id']}（底本源行{p['source_line']}；B571行{p['critical_text_line']}）\n\n{p['zh_critical']}" for p in evidence)+'\n')
    selected = ['SU-001098-P0040','SU-001098-P0041','SU-001098-P0042','SU-001112-P0003','SU-001112-P0007','SU-001112-P0011','SU-001114-P0008','SU-001114-P0013','SU-001114-P0016','SU-001114-P0017','SU-001114-P0018','SU-001114-P0025','SU-001114-P0027','SU-001114-P0028','SU-001114-P0032']
    excerpt = '\n'.join(f"{pid}：{ev[pid]['zh_critical'].strip()}" for pid in selected)
    s = copy.deepcopy(p_old)
    s['limits'] = LIMITS
    s['effective_successor_check'] = '本次对应现行items／chinese-origins／dossiers及有效档案2314整项与直接P旧值相符；按直接A返修。只核此明确链条，不声称查尽其他任务或重审M2。'
    notes = p_old['item_old']['notes'].replace(effective['novel_sense'], SENSE).replace(effective['uncertainty_confidence'], UNCERTAINTY).replace('证据锚：SU-001098-P0041。', '证据锚：'+LOCATOR+'。')
    s['item_changes']['notes']['new'] = notes
    s['dossier_passage_successor']['novel_sense']['new'] = SENSE
    s['dossier_passage_successor']['uncertainty_confidence']['new'] = UNCERTAINTY
    nf = s['claim_successor']['new_fields']
    nf.update(claim_text=SENSE, locator=LOCATOR, evidence_excerpt_or_fact=excerpt, notes=CLAIM_NOTES, accessed_at=date)
    s['claim_successor']['claim_id'] = None
    s['claim_successor']['evidence_receipt_id'] = None
    s['claim_successor']['status'] = 'proposed'
    payload = {'producer_task_id': identity, 'role': 'producer', 'stage': 'M3', 'accepted': False, 'successors': [s], 'limits': LIMITS}
    save('nomenclature-successors.proposed.json', payload)
    dec = copy.deepcopy(old_dec)
    dec.update(new_novel_sense=SENSE, new_uncertainty=UNCERTAINTY, new_locator=LOCATOR, new_claim_notes=CLAIM_NOTES, reason=REASON, limits=LIMITS)
    save('decisions.authored.json', {'producer_task_id': identity, 'role':'producer', 'stage':'M3', 'status':'completed', 'context_policy':'full-context', 'accepted':False, 'nomenclature_decisions':[dec], 'new_external_conclusions':[], 'source_patches':[], 'unresolved':UNCERTAINTY})
    # Exact values for adoption, with a distinct comparison against the rejected proposal.
    formal = []
    def delta(path, selector, field, old, new):
        formal.append({'path':path, 'selector':selector, 'field':field, 'old':old, 'new':new, 'mode':'拟另立后继；本job不改该文件或锁定记录'})
    delta('data/nomenclature/items.tsv', {'item_id':ITEM}, 'notes', root_item[0]['notes'], notes)
    for field,new in [('novel_sense',SENSE),('uncertainty_confidence',UNCERTAINTY)]:
        delta(DOS, {'item_records.item_id':ITEM}, field, effective[field], new)
    for field in ['claim_text','locator','evidence_excerpt_or_fact','notes','accessed_at']:
        delta('data/nomenclature/chinese-origins.tsv', {'claim_id':'ZHOR-004197'}, field, root_origin[0][field], nf[field])
    proposed = []
    def pdiff(pointer,old,new,destination):
        proposed.append({'path':P+'/nomenclature-successors.proposed.json','json_pointer':pointer,'old':old,'new':new,'destination':destination,'action':'该旧new字段只作被退回历史；新提案取本job后继。禁止改旧文件。'})
    pdiff('/successors/1/item_changes/notes/new',p_old['item_changes']['notes']['new'],notes,'nomenclature-successors.proposed.json#/successors/0/item_changes/notes/new')
    for field in ['novel_sense','uncertainty_confidence']:
        pdiff('/successors/1/dossier_passage_successor/'+field+'/new',p_old['dossier_passage_successor'][field]['new'],s['dossier_passage_successor'][field]['new'],'nomenclature-successors.proposed.json#/successors/0/dossier_passage_successor/'+field+'/new')
    for field in ['claim_text','locator','evidence_excerpt_or_fact','notes']:
        pdiff('/successors/1/claim_successor/new_fields/'+field,p_old['claim_successor']['new_fields'][field],nf[field],'nomenclature-successors.proposed.json#/successors/0/claim_successor/new_fields/'+field)
    repeats=[]
    for field in ['new_novel_sense','new_uncertainty','new_locator','new_claim_notes','reason','limits']:
        repeats.append({'path':P+'/decisions.authored.json','json_pointer':'/nomenclature_decisions/1/'+field,'old':old_dec[field],'new':dec[field],'destination':'decisions.authored.json#/nomenclature_decisions/0/'+field,'action':'旧字节保留；2314活跃说明由新P同字段后继'})
    old_md=(ROOT/P/'local-chinese-production.md').read_text(encoding='utf-8')
    start=old_md.index('## NOM-002314：')
    end=old_md.index('\n## 交付与采用边界',start)
    old_section=old_md[start:end].rstrip('\n')
    repeats.append({'path':P+'/local-chinese-production.md','selector':'完整NOM-002314小节（原第59—69行）','old':old_section,'new':REPLACEMENT_SECTION,'destination':'production.md：局部文学说明','action':'只后继2314当前意义；该小节中原任务阅读／检索范围仍作原P历史，不改写成新P实读'})
    handoff_old='2314把增首留给最近承接的吉穷并还原1098的传说声源，拟以新claim后继ZHOR-004197。'
    assert (ROOT/P/'handoff.md').read_text(encoding='utf-8').count(handoff_old)==1
    handoff_new='2314保1098有“未必可信”限制的传说及P42最近承吉穷，补1114P13涂司记忆语境、P18王林脑中“名为吉”的引句与现场吉穷称名，两处不整齐有界未决；以本job新P后继ZHOR-004197提案，待独立C/A。'
    repeats.append({'path':P+'/handoff.md','selector':'第9行2314句（唯一匹配）','old':handoff_old,'new':handoff_new,'destination':'handoff.md','action':'本项交接摘要由新P后继；117及798内容不改'})
    repeats.append({'path':P+'/nomenclature-successors.proposed.json','json_pointer':'/successors/1/limits','old':p_old['limits'],'new':LIMITS,'destination':'nomenclature-successors.proposed.json#/successors/0/limits','action':'补齐1114关系未决边界；不改旧锁'})
    historical=[
        {'path':P+'/nomenclature-successors.proposed.json','selectors':['/successors/1/item_old','/successors/1/origin_rows_observed','/successors/1/dossier_rows_observed','/successors/1/active_dossier_item_old','/successors/1/item_changes/notes/old','/successors/1/dossier_passage_successor/*/old','/successors/1/claim_successor/old_record'],'disposition':'旧记录／old证据照存；其中旧涂司声源、增首措辞和外源查询不得作为当前新结论。'},
        {'path':DOS,'selectors':['/item_records[item_id=NOM-002314]'],'disposition':'有效档案原锁不覆写；本书义和不确定性由拟议后继另行审裁。构形、义界等未列字段不作新判；外部研究和search_scope留在原任务层级，不充本次正文证据。'},
        {'path':P,'selectors':['reading-scope.json','direct-evidence.md','direct-evidence.jsonl','input-locks.json','production-subject.json','verification.json','identity-evidence.json','assemble-package.py','verify-package.py','freeze-package.py','handoff-locks.json'],'disposition':'证据、机械派生、封装、脚本与原P实读历史原字节保留；不把其旧范围当新P范围、不运行旧组装器恢复被退回说明。'},
        {'path':P+'/local-chinese-production.md','selectors':['第7、17行及2314小节外的全包说明'],'disposition':'原七点包摘要、原阅读与交付事实留作历史；2314当前意义只消费本job，不在旧包上静默改字。'},
        {'path':C,'selectors':['counter-review.md#R1','review-decisions.json','supplemental-evidence.md','supplemental-evidence.jsonl','reading-scope.json','handoff-locks.json'],'disposition':'C的要求、引用及R1责任保原任务；不把旧C视为已审本次新字节。'},
        {'path':A,'selectors':['全文'],'disposition':'直接A退回2314及采用其余六点的既成范围保留，不改裁定、不预签新P。'}]
    save('exact-diff.json', {'producer_task_id':identity,'scope_id':ITEM,'accepted':False,'formal_record_differences':formal,'rejected_proposal_differences':proposed,'active_repeat_dispositions':repeats,'historical_references_preserved':historical,'unchanged_fields':'未列字段不改；旧ID、种类、词形、归属指针、历史收据和claim身份保留。本提案不给正式新claim／收据编号。','limits':'旧基线→唯一新值与被退回提案→同一新值分栏，绝不把上轮proposed当已安装记录。所有差分仅供后继受审，不是原地修改指令。'})
    pretty=['# NOM-002314 精确差分与重复去向','', '唯一拟议新载荷为nomenclature-successors.proposed.json。以下old均按声明层级逐字提取；旧档案一律保留，不执行替换。','']
    for group,rows in [('现行记录到拟议后继',formal),('被退回提案到本次后继',proposed),('直接P活跃重复的后继去向',repeats)]:
        pretty += ['## '+group,'']
        for row in rows:
            selector=row.get('field',row.get('json_pointer',row.get('selector','')))
            pretty += ['### '+row['path']+' · '+selector,'','old：','','```text',row['old'],'```','','new：','','```text',row['new'],'```','']
            if 'destination' in row:pretty += ['去向：'+row['destination'],'']
    pretty += ['## 保留的历史引用','']
    for row in historical:pretty += ['- '+row['path']+'：'+row['disposition'],'']
    write('exact-diff.md','\n'.join(pretty)+'\n')
    reading={'producer_task_id':identity,'source_id':'SRC-LOCAL-CRITICAL','accessed_at':date,'current_entry':'仅用宿主所摘现行节；未重读入口页或历史','full_reads':[A,'AGENTS.md','data/governance/schema.md',P+'/local-chinese-production.md',P+'/decisions.authored.json',C+'/counter-review.md',C+'/review-decisions.json',C+'/supplemental-evidence.md'], 'targeted_full_item_reads':[P+'/nomenclature-successors.proposed.json：2314全部old/new、observed及历史字段',DOS+'：2314整项','items/chinese-origins/dossiers：2314全部对应行',P+'/handoff.md：全文','直接P/C reading-scope及handoff-locks；P input-locks：全文'], 'independent_continuous_ranges':[{'source_unit_id':u,'first_ordinal':a,'last_ordinal':b} for u,a,b in RANGES], 'actual_unique_paragraphs':62,'direct_evidence_relation':'三组从根段落表定位并在B571生成正文逐段唯一匹配、校验哈希和连续性；前30段同直接P相关证据，后32段同直接C R1补充证据。文学实读为本P，不把字节校验当文学审查。', 'navigation_scope':'仅直接P包中2314、004197及争议措辞、有效根记录、指定连续正文。未做全书召回。','inherited':[{'task_id':P_ID,'version':'05E548561868DEEACE3CF66853CDCB5385A5179426175D8D85A18D7CE944FD2F','extent':'原255段实读归旧P；本次只回读上述30个相关段，2314旧new为被退回稿。'},{'task_id':C_ID,'version':'5A854B8FE10A5658C2AE419E0011D8E8FA124D6A0B552B6391A4DCA6DC66ED95','extent':'原287段、旧ac提醒及完整族类链归原C叙述；本次独立回读本项62段。未另读旧ac/ay/bh稿，不冒称其全书或英语研究为本人实读。'},{'task_id':load(DOS)['producer_task_id'],'version':record(DOS)['sha256'],'extent':'有效M2档案2314旧说明为后继基线；原外源检索身份/root/name_rewrite_001_059及日期原样保留。本次不重做、不升级外源结论。'},{'task_id':A_ID,'version':record(A)['sha256'],'extent':'直接A全文读；继承退回2314和其余六点不重开的派单范围，不代表A预接受本稿。'}], 'unresolved':UNCERTAINTY,'not_reopened':['四源补丁','798保字','117说明及ZHOR-006200','TP/N0/M2穷尽负审','生物史／全书召回／外版／英语候选'], 'read_mapping_note':'首次只读定位曾误把source_line当生成读本行号，断言即停且未产出证据；随后以整段唯一匹配取得独立critical_text_line（本窗口较底本源行+1），校验全文段字节及连续性。没有改变底本、段锚或读本。'}
    save('reading-scope.json',reading)
    input_paths=['AGENTS.md','data/governance/schema.md','仙逆.txt','build/zh-critical.txt','build/manifests/paragraphs.jsonl','data/editorial/patches.json','data/editorial/m2-chinese-nomenclature-snapshot.json','data/nomenclature/items.tsv','data/nomenclature/chinese-origins.tsv','data/nomenclature/dossiers.tsv',DOS,'data/governance/task-receipts.tsv',A]
    for base,names in [(P,['handoff-locks.json','input-locks.json','reading-scope.json','local-chinese-production.md','decisions.authored.json','nomenclature-successors.proposed.json','direct-evidence.jsonl','direct-evidence.md','handoff.md']),(C,['handoff-locks.json','counter-review.md','review-decisions.json','reading-scope.json','supplemental-evidence.jsonl','supplemental-evidence.md'])]:
        input_paths.extend(base+'/'+n for n in names)
    inputs={'producer_task_id':identity,'accessed_at':date,'inputs':[record(p) for p in input_paths],'snapshot_declared_chinese_projection_sha256':'F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C','limits':'文件锁不声明全文文学实读；实读范围见reading-scope。本次只锁旧B571/D82B，不生成新投影。'}
    save('input-locks.json',inputs)
    subject_names=['nomenclature-successors.proposed.json','decisions.authored.json','exact-diff.json','direct-evidence.jsonl','reading-scope.json']
    subject={'scope_id':ITEM,'stage':'M3','payloads':[record((JOB/n).relative_to(ROOT).as_posix()) for n in subject_names],'limits':'本job提案字节绑定；不冒充正式阶段投影或正式接受。'}
    save('production-subject.json',subject)
    subject_hash=sha((JOB/'production-subject.json').read_bytes())
    production=f'''# 吉（NOM-002314）必要中文局部返修P

subject_sha256: {subject_hash}

生产任务：`{identity}`，身份取本job首条thread.started。日期{date}，角色仅P，full-context；见identity-evidence.json。已读根AGENTS与宿主摘入现行入口，止于M3。未派生任务；本稿待另一真实独立C读锁定字节及适格A明确裁定，未获accepted。

返修恢复1114P0018的真实“名为吉”脑中引句，与1098P0042最近承吉穷的判断并存。当前只做中文局部后继，不生成源文补丁、英语候选或外源结论。

{REPLACEMENT_SECTION}

## 唯一后继文字

本书义／claim_text：{SENSE}

不确定性：{UNCERTAINTY}

claim locator：{LOCATOR}

claim notes：{CLAIM_NOTES}

item notes保留原构形和义界栏字面，只把本书义、不确定性与证据锚换成本次唯一新值。原义界中的尸生关系只在上述1098传说的声源和可信性限度内消费，不成为独立生物谱系判定。有效dossier仅本书义／不确定性提出后继，旧锁本体及外源查询原样留存。claim证据字段逐段附锚摘录15段，其全部连续上下文见direct-evidence.md（62段）。本次本地证据访问日期为{date}，不覆盖旧2026-08-28记录日期。

## 锁、实读与继承

直接A全文读：{A}。直接P `{P_ID}`，handoff `05E548561868DEEACE3CF66853CDCB5385A5179426175D8D85A18D7CE944FD2F`；直接C `{C_ID}`，handoff `5A854B8FE10A5658C2AE419E0011D8E8FA124D6A0B552B6391A4DCA6DC66ED95`。P的2314全部有效说明、精确old/new、decisions、交接摘要和C的R1及补充证据已读。直接P可读稿与C主稿全文读；其他六点只知既成裁定，不重做其正文判断。两个包的28个输出锁机械复核相符。

本人独立实读1098P0030—P0048、1112P0001—P0011、1114P0001—P0032共62段，均在B571正文匹配完整段字节、段哈希及连续行序。底本源行不等于生成读本物理行，证据同时给两列。原P的255段、原C的287段、旧ac提醒及其他全书／英语研究仍按原身份、版本和层级继承，未转署成本次新读；未打开ac／ay／bh旧稿扩查。

当前读本`B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0`，M2快照`D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA`；快照声明中文投影`F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C`，本次未全量重算投影。有效M2档案2314旧说明生产身份为`{load(DOS)['producer_task_id']}`，外源检索另署`/root/name_rewrite_001_059`，均不改名、不重新签其研究。input-locks.json锁文件，不等于全文实读声明。

## 差分与交付

exact-diff.json／md区分现行记录→新提案（8字段）和被退回proposed→同一新值（7字段）；另逐项列直接decisions六字段、P整项小节、交接2314句及successor limits的重复去向。旧记录old、旧查询、旧审裁、原阅读范围、脚本和封装元数据一概保存为历史。上轮提案从未安装，不得作为现行表的old值；只有本次唯一载荷交新链审查。

有限QA只检身份、版本、锚、连续性、old/new一致、重复去向和输出锁，见verification.json；不能替代文学C/A。没有正式claim／收据ID，没有源修或正式表安装，未改根、源、旧锁、他人稿或宿主文件。四源补丁、798保字、117及正确ZHOR-006200按直接A裁定不重开。冻结后本job停止，不预接受未来字节。
'''
    write('production.md',production)
    write('handoff.md',f'''# NOM-002314 中文返修P交接

P：`{identity}`；仅本job首thread.started身份。生产完成，待独立真实C及适格A；未accepted，未安装。

先读production.md，再核exact-diff.md／json及nomenclature-successors.proposed.json。{handoff_new}

本人实读62段，见direct-evidence.md／jsonl：1098P30—48、1112P1—11、1114P1—32。旧P/C包和原外部研究按原身份、版本与限度保留；源字、ID和正式表不改。

局部subject：`{subject_hash}`。input-locks.json绑定输入，handoff-locks.json最终绑定全部交付字节（不锁自身）。有限QA可只读重跑`python -B verify-package.py`；冻结后禁止重新运行组装或写报告。后继正式登记只由主任务按新C/A链受控进行，本包不预签未来版本。
''')
    print(json.dumps({'assembled':True,'producer_task_id':identity,'paragraphs':62,'formal_fields':len(formal),'prior_proposal_fields':len(proposed),'repeat_dispositions':len(repeats),'subject_sha256':subject_hash},ensure_ascii=False))

if __name__ == '__main__':
    main()
