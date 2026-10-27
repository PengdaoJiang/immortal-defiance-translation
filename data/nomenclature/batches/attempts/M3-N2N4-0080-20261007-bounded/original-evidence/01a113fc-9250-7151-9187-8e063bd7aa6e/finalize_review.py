"""Project explicitly written C judgments onto already-read, locked P records.

No literary choice is inferred by this script. It writes only this job, refuses
to overwrite a frozen handoff, and does not run the repository's formal pipeline.
"""
import csv, json, collections, datetime
import review_support as s

TASK='01a113fc-9250-7151-9187-8e063bd7aa6e'
P_TASK='01a110b8-21ad-7fe1-92ef-641ea76943dd'
assert not (s.JOB/'handoff-locks.json').exists(), 'Frozen C must not be rewritten'
assert json.loads((s.JOB/'stdout.jsonl').read_text(encoding='utf-8-sig').splitlines()[0])['thread_id']==TASK

FINDINGS=[
 dict(finding_id='F01',prior_cases=['R02-RU','R02-WAN'],delta_ids=['D0337'],interface_item_ids=['NOM-000226'],kind='needs-phrase-rework',
      anchors=['SU-000389-P0055','SU-000390-P0046','SU-000390-P0048','SU-000390-P0049'],
      finding='整个已选span消费了在你眼中，但英语am I只余自我存在疑问；本处关系重心是叔叔如何看她。',
      minimum_change='由P在同一短句明确保to you/in your eyes意义；保第一人称、叔叔及婉儿借身体界线。',
      example_not_selected="Uncle, am I nothing more to you than a body for Sister Wan'er to awaken in?"),
 dict(finding_id='F02',prior_cases=['R02-XU'],delta_ids=['D0424'],kind='needs-phrase-rework',
      anchors=['SU-001078-P0015','SU-001078-P0016'],
      finding='给许爷爷等着为咒骂/威胁；普通me受事构式没有兑现这个非字面的给/等着关系。',
      minimum_change='仅为后一个威胁短句选择实际英语，或明定能使用me的自然威胁构式；保夸口与重复，不增具体报复手段。D0423不返修。',
      example_not_selected=None),
 dict(finding_id='F03',prior_cases=['R06-LV-ROUTE'],delta_ids=['D0503','D0504','D0505','D0532'],kind='retain-english-correct-reading-note',
      anchors=['SU-001160-P0003','SU-001160-P0005','SU-001248-P0002','SU-001248-P0010','SU-001248-P0011','SU-001248-P0012','SU-001248-P0014','SU-001248-P0016'],
      finding='1160三条note误署吕烟菲，应为苍松子；1248水道子对不在场者自语式遥指，不能理解为当面对王林呼名。',
      minimum_change='更正四条语境说明。Lü Zihao、956接口与address的语法功能可保；不从苍松子段额外断定全程无声。',example_not_selected=None),
 dict(finding_id='F04',prior_cases=['R02-ZHOU'],delta_ids=['D0041'],kind='retain-english-correct-reading-note',
      anchors=['SU-001915-P0053','SU-001915-P0055','SU-001915-P0056','SU-001915-P0057'],
      finding='repeated dying address的dying与照拂转世挚友后离去的场景不符。',
      minimum_change='改说明为离去时告别呼名；Zhou Yi—Brother Zhou—forget me原英语保留。',example_not_selected=None),
 dict(finding_id='F05',prior_cases=['R01-CHEN'],delta_ids=['D0012'],kind='retain-english-correct-reading-note',
      anchors=['SU-000266-P0037','SU-000266-P0038','SU-000266-P0039','SU-000266-P0040','SU-000266-P0041'],
      finding='parental不能被当实证父子，邻文明确师徒；少门主说明亦不能认证领袖之子的血缘。',
      minimum_change='说明用师长对弟子亲称，或明限parental只是语气类比；收窄source-notes血缘措辞。Huan’er/young master of the Ink-Wash Order可保。',example_not_selected=None)
]
dm={x['delta_id']:x for x in s.DELTA}
for f in FINDINGS:
    f.update(counter_task_id=TASK,producer_task_id=P_TASK,status='counter opinion; not adjudication or acceptance',
             producer_rows=[dm[d] for d in f['delta_ids']],
             item_ids=sorted({i for d in f['delta_ids'] for i in dm[d]['item_ids']}),
             original_critical_paragraphs=[{'anchor':a,'critical_sha256':s.PARA[a]['critical_sha256'],'text':s.PARA[a]['zh_critical']} for a in f['anchors']])
(s.JOB/'review-cases.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in FINDINGS),encoding='utf-8')

# These 24 responses are C's explicit literary judgments, not generated scores.
RESPONSES={
'R01-ZHOU':('support-repair','Senior Sister Zhou保姓；115纠错较长span保Ziwei和Zihong，未把其它周姓短称迁入199。'),
'R01-LIU':('support-repair','柳/柳风称谓与水幕所有格均为实际英语；56同段柳眉称谓及周鹏比较完整。'),
'R01-ZHOU-PENG':('support-repair','Eldest Senior Brother两锚可用，内语与修为比较领属保原关系，不补全名。'),
'R01-CHEN':('support-english-correct-note','young master of the Ink-Wash Order及Huan’er可保；F05收窄师长/血缘说明。'),
'R01-ANCESTOR':('support-repair','10映射/8段保序位与有名/未落名差别；title+name只输出一次。'),
'R01-LV':('support-repair','Junior Brother Lü and I为完整名单，后次Junior Brother Lü为呼语；没有把I重复输出。'),
'R01-YUE':('support-repair','Junior Sister Yueyue→Senior Sister加拘谨请求保改口顺序；无需硬加身体年龄。'),
'R01-HUANG':('support-local-interface','7锚有/无title分流准确；三个英语title限本地，来源限度见source-review。'),
'R02-ZHOU':('support-english-correct-note','自责句与第三人称Brother Zhou可保，1915重复呼名可保；F04只改dying说明。'),
'R02-LI':('support-repair','43跨度/40段完整核，排另主3，余40/37；明确you/your与独立呼语，758不在场例保Brother Li。'),
'R02-XU':('bounded-single-phrase-rework','82锚/100基础观察及6许哥哥、条件改姓均核；主要声源修复成立。仅F02给许爷爷等着需实际威胁构式。'),
'R02-PING':('support-repair-with-bounded-unresolved','40段44观察含自称、他称及一未决，39段43正向可保；1594撤出正向不强校源。'),
'R02-RU':('bounded-single-phrase-rework','51段59观察含自我恐惧、改口、身份辨认均成立；仅F01长句补回对叔叔目光的归因。'),
'R02-WAN':('support-repair-shared-phrase-interface','144五次及393三次第一人称可保，借周茹身体的声源仍李慕婉；共享D0337随F01同步。'),
'R02-JIN':('support-repair','金彪子15次/14段区分自报、自夸、他人称呼、追捕和内语；1992裸金彪不冒充精确金彪子。'),
'R03-JIN':('support-repair','金彪大仙11/7、小彪子7/7、金彪3次、小彪求饶及小宝贝戏弄实际英语成立；Jin非姓，1960抗拒保留。'),
'R03-QIANMEI':('support-repair','68次/46段逐核，自称I/me/my、朋友熟称、杨越界及禁称、王亲称分路明确；杨道友三处保疏离。'),
'R03-SONG':('support-repair','宋尊14次/12段均有去向，后人真实领属保a descendant of，短称不补完整天尊名。'),
'R03-SONG-UNCLE':('support-repair','三处Uncle Song及其his组合成立，不据熟称认证血缘。'),
'R03-ZHONG':('support-repair','两次Zhong/Hong无帮助的自介保原构件笑话，不另造字源。'),
'R03-XU':('support-repair','许哥哥6处含自称、内语和584反事实；569爷爷改口与591条件改姓均保，未注册已用Hu Liguo。'),
'R04-PING-BOUNDARY':('support-bounded-unresolved','1594P20—38核读，撤出676普通正向且保平字/Ping’er；不静改林儿/铁柱或新造alias。'),
'R05-MU-SPEAKER':('support-repair','1251P1/P3木冰眉具名与P5柳眉母亲申明分时点，P4引语不增说话人；WANER111/112均覆盖。'),
'R06-LV-ROUTE':('support-routes-correct-notes','52/48一一对应原candidate_id；历史1、混合1、借名50保当地名字/猜测。F03只更正四条声源/场景说明。')
}
oldcases=s.jl(s.C/'review-cases.jsonl');assert set(RESPONSES)=={x['case_id'] for x in oldcases}
case_out=[]
for old in oldcases:
    status,reason=RESPONSES[old['case_id']]
    case_out.append(dict(case_id=old['case_id'],counter_task_id=TASK,item_ids=old['item_ids'],
        disposition=status,reason=reason,finding_ids=[f['finding_id'] for f in FINDINGS if old['case_id'] in f['prior_cases']],
        prior_case_path=str(s.C/'review-cases.jsonl'),prior_case_sha256=s.sha(s.C/'review-cases.jsonl'),
        prior_task_id='01a11092-cbfa-7170-ab82-4317a746262f',
        original_case_anchors_read=[v['anchor'] for v in old['original_critical_paragraphs']],accepted=False))
(s.JOB/'case-review.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in case_out),encoding='utf-8')

def tsv(name,rows):
    with (s.JOB/name).open('w',encoding='utf-8',newline='') as out:
        w=csv.DictWriter(out,fieldnames=list(rows[0]),delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(rows)

use=[]
for d in s.DELTA:
    fs=[f for f in FINDINGS if d['delta_id'] in f['delta_ids']]
    if fs: disposition=fs[0]['kind']; reason=fs[0]['finding']
    elif d['route'].startswith('unresolved'):disposition='retain-bounded-unresolved';reason='保平儿原字/工作表层，撤出王平正向，不新校中文或造alias。'
    elif d['route'].startswith('excluded'):disposition='retain-other-referent-exclusion';reason='李兄同形另主，不归李元；保表层工作英语、不新增另一人物身份结论。'
    else:disposition='support-local-choice';reason='已完整读当地原段；按counter-review中本家族的具体语用理由保留，非以英语非空为依据。'
    use.append(dict(delta_id=d['delta_id'],family=d['family'],item_ids=';'.join(d['item_ids']),anchor=d['anchor'],span=json.dumps(d['span_0_based']),source_surface=d['surface'],P_english=d['english'],P_route=d['route'],C_disposition=disposition,C_finding_ids=';'.join(f['finding_id'] for f in fs),C_reason=reason,counter_task_id=TASK))
tsv('use-review.tsv',use)
um={x['delta_id']:x for x in use}
coverage=[]
for x in s.jl(s.P/'coverage-map.jsonl'):
    d=dm[x['selected_delta_id']];u=um[d['delta_id']]
    coverage.append(dict(coverage_id=x['delta_id'],anchor=x['anchor'],span=json.dumps(x['span_0_based']),source_surface=x['surface'],selected_delta_id=d['delta_id'],P_selected_surface=d['surface'],P_selected_english=d['english'],single_consumption='one selected span; suppress all nested inherited name outputs',C_disposition=u['C_disposition'],C_finding_ids=u['C_finding_ids']))
tsv('coverage-review.tsv',coverage)

oldopinions={x['item_id']:x for x in csv.DictReader((s.C/'item-review.tsv').open(encoding='utf-8-sig'),delimiter='\t')}
items=s.jl(s.P/'item-decisions.jsonl');ir=[]
for p in items:
    fs=[f for f in FINDINGS if p['item_id'] in f['item_ids']]
    local=('bounded-rework:'+','.join(f['finding_id'] for f in fs)) if fs else ('support-current-local-repair' if p.get('bounded_rework') else 'inherit-unchanged-prior-C-scope')
    if p['item_id']=='NOM-000676':local='support-repair-and-1594-bounded-unresolved'
    ir.append(dict(item_id=p['item_id'],source_surface=p['item_surface_zh'],P_selected_english=p['producer_selected_english'],C_base_selection='retain with inherited stated limits; not accepted',C_local_disposition=local,C_finding_ids=';'.join(f['finding_id'] for f in fs),C_case_ids=';'.join(x['case_id'] for x in case_out if p['item_id'] in x['item_ids']),prior_C_task_id='01a11092-cbfa-7170-ab82-4317a746262f',prior_C_base_reason=oldopinions[p['item_id']]['C_base_reason'],prior_C_pronunciation_residual=oldopinions[p['item_id']]['P_pronunciation_residual'],P_selected_delta_ids=';'.join(p.get('bounded_rework',{}).get('selected_delta_ids',[])),counter_task_id=TASK,limit='本C未重读未变用法全量；i仅输出锁及根版本桥；正式接受留根A。'))
tsv('item-review.tsv',ir)

s.write('source-evidence.json',dict(counter_task_id=TASK,accessed_at='2026-10-07',source_id='C0080-YALE-20261007',
    url='https://fore.yale.edu/Publications/Books/Religions-World-and-Ecology-Book-Series/Daoism-Table-Contents/Daoism-Introduction',
    authors=['N. J. Girardot','James Miller','Liu Xiaogan'],title='Daoism and Ecology: Introduction',
    locator='The Ecological Landscape of Religious Daoism, second paragraph; browser extraction L109–113',
    minimal_quote='“perfected persons” (zhenren)',
    actual_access='Opened author text and located term in context; no PDF or complete-volume reading claimed',
    C_disposition='Supports perfected component; whole epithet and local application remain literary choices, not historical identity or project-wide acceptance.'))

scope=s.js(s.JOB/'reading-scope.json')
for f in FINDINGS:assert set(f['anchors'])<=set(scope['completed_body_anchors'])
assert len(scope['completed_body_anchors'])==503 and set(scope['completed_delta_ids'])==set(dm)
assert len(use)==487 and len(coverage)==553 and len(ir)==280
assert set(x['item_id'] for x in ir)==set(oldopinions)
assert all(p['producer_selected_english']==oldopinions[p['item_id']]['P_selected_english'] for p in items)
checks=dict(counter_task_id=TASK,producer_task_id=P_TASK,body_paragraphs=503,delta_paragraphs=395,
    new_independent_headings=0,items=280,delta_rows=487,coverage_rows=553,prior_cases=24,
    findings=5,phrase_rework_rows=2,note_correction_rows=6,
    disposition_counts=dict(collections.Counter(x['C_disposition'] for x in use)),
    source_version=s.sha(s.FIXED/'build/zh-critical.txt'),
    status='C review complete; frozen only by --freeze; not accepted',
    mechanical_limit='Local audit only. No formal package assembly or package QA was run.')
s.write('final-checks.json',checks)
print(json.dumps(checks,ensure_ascii=False,indent=2))

if '--freeze' in __import__('sys').argv:
    # Recheck all P input/output bytes; the instruction-only authorized drift remains explicit.
    verify=s.js(s.JOB/'input-verification.json')
    for rec in verify['records']:assert s.sha(__import__('pathlib').Path(rec['read_path']))==rec['actual'],rec['read_path']
    assert s.sha(s.P/'handoff-locks.json')==verify['P_handoff_sha256']
    assert s.sha(s.FIXED/'build/zh-critical.txt')==verify['fixed_critical_sha256']
    declared=[]
    for name in ['AGENTS.md','data/cli-construction/m3-0080-bounded-rework-counter-20261006.txt','data/nomenclature/batches/attempts/M3-N2N4-0080-20261006/adjudication.md']:
        path=s.ROOT/name;declared.append({'path':str(path),'sha256':s.sha(path),'use':'instruction / adjudicated bounded dependency'})
    for path in [s.P/'handoff-locks.json',s.C/'handoff-locks.json',s.OLD/'producer.md',s.OLD/'item-decisions.jsonl',s.FIXED/'build/zh-critical.txt',s.FIXED/'build/manifests/paragraphs.jsonl',s.FIXED/'data/nomenclature/chinese-origins.tsv']:
        declared.append({'path':str(path),'sha256':s.sha(path),'use':'locked review dependency; actual literary reading versus mechanical verification distinguished in reading-scope'})
    checks['status']='frozen independent C; bounded rework recommended; not accepted';s.write('final-checks.json',checks)
    names=['counter-review.md','source-review.md','source-evidence.json','item-review.tsv','use-review.tsv','coverage-review.tsv','case-review.jsonl','review-cases.jsonl','reading-scope.json','input-verification.json','linkage-audit.json','final-checks.json','review_support.py','finalize_review.py']
    lock=dict(lock_version=1,package='M3-N2N4-0080',artifact_role='independent bilingual counter-review of bounded rework',
        counter={'task_id':TASK,'task_id_source':'this job host stdout.jsonl first thread.started.thread_id; mutable host log not locked','model':'GPT-6 Astra/xhigh'},
        producer_task_id=P_TASK,status='frozen C; bounded local rework recommended; not accepted',created_on=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(),
        input_artifacts=declared,P_input_output_verification='input-verification.json: 93 direct P inputs plus 12 outputs, with authorized AGENTS policy drift recorded; not a claim to reread every listed file',
        outputs=[{'path':str(s.JOB/n),'sha256':s.sha(s.JOB/n)} for n in names],
        scope=checks,inheritance_limits=scope['inherited'],formal_subject_or_receipt=None,
        next='Main task reads locked P/C and explicitly adjudicates; C examples are not selected P English. Stop here, no M4/pilot/full translation.')
    s.write('handoff-locks.json',lock)
    print('FROZEN handoff SHA256',s.sha(s.JOB/'handoff-locks.json'))
