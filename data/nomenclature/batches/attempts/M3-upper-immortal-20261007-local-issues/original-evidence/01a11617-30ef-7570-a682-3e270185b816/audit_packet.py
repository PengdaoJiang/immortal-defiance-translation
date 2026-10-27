"""Assemble and verify this C packet only. No source transformation or installation."""
from pathlib import Path
import collections
import hashlib
import json
import re
import subprocess
import sys

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
REL = JOB.relative_to(ROOT).as_posix()
P = ROOT / 'build/cli-construction/m3-upper-immortal-local-producer-20261007-ca/job-01'
TASK = '01a11617-30ef-7570-a682-3e270185b816'
PTASK = '01a11603-5209-7941-b50e-ff09f3685064'
PIN = 'B2AF09C4AB2AA5704F860252CCB830BBF2EE60BB3DBCD38D48FEF0D749644F2F'
HOST = {'prompt.txt','request.json','request.json.tmp','prompt.txt.tmp','stdout.jsonl','stderr.log','result.md'}

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()

def obj(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def rows(path):
    return [json.loads(s) for s in path.read_text(encoding='utf-8-sig').splitlines()]

def rec(path):
    return {'path':path.relative_to(ROOT).as_posix(),'sha256':sha(path),'bytes':path.stat().st_size}

def write(name, content):
    assert name not in HOST and Path(name).name == name
    assert not (JOB/'handoff-locks.json').exists(), 'Packet frozen'
    target=(JOB/name).resolve()
    assert target.parent == JOB
    target.write_text(content,encoding='utf-8',newline='\n')

def jwrite(name, value):
    write(name,json.dumps(value,ensure_ascii=False,indent=2)+'\n')

def first(path):
    with path.open(encoding='utf-8-sig') as f:
        s=f.readline().rstrip('\r\n')
    return {'path':path.relative_to(ROOT).as_posix(),'locator':'first thread.started line',
            'event':json.loads(s),'event_text_sha256':hashlib.sha256(s.encode()).hexdigest().upper(),
            'limit':'Hash covers first event text only, not mutable host log tail.'}

def build():
    assert sha(P/'handoff-locks.json') == PIN
    hand=obj(P/'handoff-locks.json'); old=obj(P/'input-locks.json')
    pins={x['path']:x['sha256'] for x in old['inputs']}
    for x in hand['outputs']: pins[x['path']]=x['sha256']
    pins[(P/'handoff-locks.json').relative_to(ROOT).as_posix()]=PIN
    records=[]
    for path,pin in pins.items():
        r=rec(ROOT/path); assert r['sha256']==pin,path
        r['expected_sha256']=pin
        r['contact']='Direct P full packet; older dependencies only at reading-scope locators or mechanically hash-checked.'
        records.append(r)
    identity=first(JOB/'stdout.jsonl'); pid=first(P/'stdout.jsonl')
    assert identity['event']=={'type':'thread.started','thread_id':TASK}
    assert pid['event']=={'type':'thread.started','thread_id':PTASK}
    jwrite('input-locks.json',{
        'counter_reviewer_task_id':TASK,'role':'counter-reviewer','stage':'M3','accepted':False,
        'identity':identity,'producer_identity':pid,'direct_P_handoff':rec(P/'handoff-locks.json'),
        'reviewed_producer_dossier':rec(P/'producer.md'),'reviewed_production_subject':rec(P/'production-subject.json'),
        'source_critical_sha256':old['source_critical_sha256'],'m2_snapshot_sha256':old['m2_snapshot_sha256'],
        'chinese_projection_sha256':old['chinese_projection_sha256'],
        'projection_limit':'Snapshot declaration checked, no PROJECT projection recomputation.',
        'instructions':'AGENTS.md read; current execution entry supplied by host in this dispatch, continuation page/history not reopened.',
        'inputs':records,'external_contact':'Five live page passages documented in source-review.md with URLs, locators and access date; no raw webpage snapshot/hash claimed.',
        'host_files':'No full hash claimed for growing stdout/stderr/result; first identity events above are the only log content used.'})
    paras={x['paragraph_id']:x for x in rows(ROOT/'build/manifests/paragraphs.jsonl')}
    ranges=obj(P/'reading-scope.json')['new_continuous_reading_ranges']
    ranges['SU-000584']=[[14,22]]; ranges['SU-000772']=[[47,53]]
    continuous={a for a,p in paras.items() if any(lo<=p['ordinal']<=hi for lo,hi in ranges.get(p['source_unit_id'],[]))}
    inv=rows(P/'source-inventory.jsonl'); uses=rows(P/'uses.jsonl')
    hits={x['anchor'] for x in inv if not x['anchor'].endswith('#heading')}
    outside=hits-continuous
    nav=[]
    # These are this C's authored word-boundary judgments, not automatic semantic classification.
    false_notes={
        (29,32):'献上／仙符，动作与物件。',(33,33):'贴上／仙符，动作与物件。',
        (291,11):'谈不上／仙气结晶，不是称人。',(401,29):'献上／仙玉，动作与物件。',
        (425,43):'三次中阶以上／仙宝，界线一致。',(460,27):'中阶以上／仙宝。',
        (539,11):'无上／仙尊，仿佛所见的强大尊位，不拆上仙。',(676,33):'算不上／仙人，是自否认而非上仙称谓。',
        (719,62):'其上／仙力，方位与力量。',(791,46):'再加上／仙选族，连接与族名。',
        (798,12):'再加上／仙选族，且全句保有一定可能。',(799,30):'其上／仙力威压，物件上的力量。',
        (1012,2):'身体上／仙卫的烙印，处所与烙印。',(1327,38):'尸体上／仙气不在，所见尸体的力量消失。',
        (1652,42):'比的上／仙罡九阳，比较句与仙罡名称。',
        (1674,61):'无上／仙界，仙龙宣称去往之处。',(1675,33):'无上／仙界，同一宣称中的地界。',
        (1932,9):'其上／仙气的存在，药草与孩童伪装描述。',
        (1983,12):'其上／仙皇，仙祖头颅上的仙皇，不是上仙品阶。'}
    for x in inv:
        a=x['anchor']; relevant=[u['use_id'] for u in uses if u['anchor']==a]
        if relevant:
            note='逐次命名意见见use-review.md：'+','.join(relevant)+'；仅UI-003有R1，UI-020附非阻断N1。'
        else:
            _,su,para=a.split('-'); key=(int(su),int(para[1:]))
            if key in false_notes: note=false_notes[key]
            elif key==(796,32): note='同一族老改向青袍男子跪拜；奴符强制与805后证排除沿王林阶名赋值。保原包敬称。'
            elif key in {(509,54),(509,61)}: note='欧阳华称黄龙上仙，个人号及0080／bx接口留原链；不归王林八品称名。'
            elif key[0] in {1,2,3,5,89}: note='入门家人／少年／受害凡人的当场尊称或求告，无后期仙阶认证；保原包。'
            elif 508<=key[0]<=520: note='欧阳华／十三对外来王林的礼称及相关内心回指，敬畏、求援、招待各按原段；不是八品判阶。'
            elif key[0]==1125: note='收留者怕孩子受寒而颤声相求，断续敬称非品阶测定。'
            elif key[0]==1330: note='散灵自称下界之民而求息怒；保其臣服口吻，不凭上仙两字添等级。'
            elif key[0] in {1380,1381}: note='刘金彪的求饶、改口、辩说或自夸，重复称头有声气责任；留原包，不作品阶。'
            elif key[0]==1498: note='水道子请求远古上仙降临／赐宝，祈请和身份宣称不能变已降临或八品类别；留原接口。'
            else: raise AssertionError(('unreviewed navigation',a))
        nav.append({'anchor':a,'P_disposition':x['disposition'],'P_occurrences':x['substring_occurrences'],
                    'C_disposition':'support_scope_boundary','C_reason':note,
                    'source_read':'full heading' if a.endswith('#heading') else ('continuous range' if a in continuous else 'full hit paragraph only'),
                    'critical_sha256':x.get('critical_sha256'),'use_ids':relevant})
    write('navigation-review.jsonl',''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in nav))
    b='build/cli-construction/'
    scopes={
        'AGENTS.md':'full text', 'data/governance/schema.md':'full text',
        'docs/workflow/nomenclature-research.md':'N2–N4 lines83–120; other search hits navigation only',
        b+'m3-materials-species-complete-producer-20261007-ac/job-02/species-production.md':'relevant 181–195, especially 187–191; not whole file',
        b+'m3-materials-species-complete-producer-20261007-ac/job-02/naming-decisions.md':'1–12, NOM-000025 row',
        b+'m3-materials-species-complete-producer-20261007-ac/job-02/english-evidence.md':'1–26; E-XIAN/E-SEP used; other entries not adopted here',
        b+'m3-resume-natural-producers-20261007-ay/job-04/species-production.md':'inheritance 1–13 and exact lines19,51,57,59,61; no whole-file read claim after broad output truncated',
        b+'m3-resume-natural-producers-20261007-ay/job-04/naming-decisions-final.md':'1–26, specifically line21',
        b+'m3-persons-titles-complete-producer-20261007-ah/job-02/producer.md':'63–97 and156–157',
        b+'m3-persons-titles-complete-producer-20261007-ah/job-02/sources.md':'18–23 and contact header; SEP/grade/lord limits',
        b+'m3-resume-natural-producers-20261007-ay/job-07/producer.md':'3,5,7,159,362; additional search hits not whole343 reading',
        b+'m3-resume-natural-producers-20261007-ay/job-07/sources.md':'line30 qi contact and visible relevant search hits; inherited limits via bs source-review43',
        b+'m3-species-persons-counters-20261007-bh/job-01/counter-review.md':'identity/binding paragraphs and55–58',
        b+'m3-species-persons-counters-20261007-bh/job-01/source-review.md':'1–8',
        b+'m3-species-persons-counters-20261007-bh/job-01/reading-notes.md':'identity/inheritance and55',
        b+'m3-places-resume-titles-counter-20261007-bs/job-02/counter-review.md':'1–50 and129',
        b+'m3-places-resume-titles-counter-20261007-bs/job-02/sources-review.md':'contact header,25–26,43; other displayed entry not adopted',
        'data/nomenclature/batches/attempts/M3-species-20261007-complete/adjudication.md':'full29 lines, especially27 dispatch; no broader A research',
        'data/nomenclature/name-analysis.tsv':'NAME-000591,000895,000896',
        'data/nomenclature/chinese-origins.tsv':'ZHOR-009380,009381,012753',
        'data/nomenclature/items.tsv':'NOM-001694,001695,002287,003099',
        'data/nomenclature/forms.tsv':'hash dependency only, no full literary read',
    }
    jwrite('reading-scope.json',{'task_id':TASK,'context_policy':'isolated-context','stage':'M3',
        'direct_P':'All12 output files and handoff-locks read; package.py read before check-only. All33 use records and all13 old/new plus10 retained/outside entries read.',
        'continuous_ranges':dict(sorted(ranges.items())),'continuous_count':len(continuous),
        'additional_full_hit_paragraphs':sorted(outside),'additional_count':len(outside),
        'unique_source_paragraph_count':len(continuous|hits),'heading':'SU-000789#heading',
        'navigation_count':len(nav),'P_disposition_counts':dict(collections.Counter(x['disposition'] for x in inv)),
        'counts_limit':'108 navigation records !=108 naming uses. 30 body paragraphs contain32 reviewed uses; plus1 heading. Other hit paragraphs read without claiming their unshown neighbors.',
        'old_document_contact':scopes,
        'inherited_research':obj(P/'reading-scope.json')['inherited_reading_ownership'],
        'inherited_limit':'Original full106/343 readings and older C/A keep original identities and versions. Their supporting conclusions do not sign this P.',
        'not_read_or_not_done':['No whole-novel reread','No whole older106/343 dossier rereview','No fresh MOE/Columbia/lord visit','No0080 full chain or bx manuscript reread','No later Chinese patch installed','No M2/TP/N0 reopening','No source or official table mutation'],
        'truncation_policy':'Broad older-dossier searches and qi-phrase recall were navigation only; relevant truncated old/new passages were separately displayed completely. Only explicit ranges above count as continuous reading.',
        'outstanding':['R1 UI-003 adjacent qi adept/cultivator mismatch: local new P and eligible A handling required','N1 UI-020 nonblocking wording suggestion','Other packages Huanglong/0080/bx remain outside this local disposition']})

def check():
    checks=[]
    def ck(name,v,detail=None):
        checks.append({'check':name,'passed':bool(v),'detail':detail})
    ck('direct P handoff pin',sha(P/'handoff-locks.json')==PIN)
    locks=obj(JOB/'input-locks.json')
    ck('C actual first thread.started',first(JOB/'stdout.jsonl')['event']=={'type':'thread.started','thread_id':TASK})
    ck('P actual first thread.started and distinct identity',first(P/'stdout.jsonl')['event']=={'type':'thread.started','thread_id':PTASK} and TASK!=PTASK)
    for x in locks['inputs']:
        ck('unchanged '+x['path'],sha(ROOT/x['path'])==x['sha256']==x['expected_sha256'] and (ROOT/x['path']).stat().st_size==x['bytes'])
    for x in obj(P/'production-subject.json')['governed_artifacts']:
        ck('P governed '+x['path'],sha(ROOT/x['path'])==x['sha256'])
    ck('P subject declaration',re.findall(r'^subject_sha256: ([A-F0-9]{64})$',(P/'producer.md').read_text(encoding='utf-8'),re.M)==[sha(P/'production-subject.json')])
    ck('F0CA snapshot binding only',obj(ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json')['chinese_projection_sha256']==locks['chinese_projection_sha256'])
    # Execute the already-read upstream script only in its declared read-only mode.
    run=subprocess.run([sys.executable,str(P/'package.py'),'--check-only'],capture_output=True,text=True,encoding='utf-8')
    ck('upstream read-only70checks',run.returncode==0,json.loads(run.stdout) if run.returncode==0 else run.stdout+run.stderr)
    paras={x['paragraph_id']:x for x in rows(ROOT/'build/manifests/paragraphs.jsonl')}
    uses=rows(P/'uses.jsonl'); inv=rows(P/'source-inventory.jsonl'); nav=rows(JOB/'navigation-review.jsonl')
    srcuses=[x for x in uses if not x['anchor'].endswith('#heading')]
    spans=True; seen=set()
    for x in srcuses:
        p=paras[x['anchor']]; s=p['zh_critical']; a=x['start_char']; b=x['end_char']
        spans &= s[a:b]==x['source_phrase'] and p['critical_sha256']==x['source_critical_sha256']
        spans &= hashlib.sha256(s.encode()).hexdigest().upper()==p['critical_sha256']
        hits=[m.start() for m in re.finditer('上仙',s)]
        spans &= a<=hits[x['root_occurrence']-1]<b
        seen.add((x['anchor'],x['root_occurrence']))
    ck('32exact body spans and independently recomputed paragraph hashes',spans and len(seen)==32)
    ck('30body paragraphs plus1heading',len({x['anchor'] for x in srcuses})==30 and len(uses)==33)
    numeric=[x for x in srcuses if re.search('[四八九]品上仙',x['source_phrase'])]
    expected=['SU-000768-P0045','SU-000768-P0046','SU-000780-P0011','SU-000780-P0019','SU-000789-P0021']
    ck('5numeric uses exact',{x['anchor'] for x in numeric}==set(expected) and len(numeric)==5)
    allnum={a for a,p in paras.items() if re.search('[一二三四五六七八九十]+品上仙',p['zh_critical'])}
    ck('numeric recall equals listed uses',allnum==set(expected))
    ck('all108navigation records reviewed one-to-one',[x['anchor'] for x in inv]==[x['anchor'] for x in nav] and len(nav)==108)
    ck('107substring paragraph keys',{x['anchor'] for x in inv if not x['anchor'].endswith('#heading')}=={a for a,p in paras.items() if '上仙' in p['zh_critical']})
    ck('inventory paragraph hashes and multiplicities',all(x['critical_sha256']==paras[x['anchor']]['critical_sha256'] and x['substring_occurrences']==paras[x['anchor']]['zh_critical'].count('上仙') for x in inv if 'critical_sha256' in x))
    heads=rows(ROOT/'build/manifests/source-units.jsonl')
    head=next(x for x in heads if x['source_unit_id']=='SU-000789')
    ck('heading803 and only 上仙 heading',head['heading_critical']==uses[-1]['source_heading']=='第803章 上仙' and [x['source_unit_id'] for x in heads if '上仙' in x['heading_critical']]==['SU-000789'])
    ck('paratext zero substring hits',not any('上仙' in x.get('zh_critical','') for x in rows(ROOT/'build/manifests/paratext.jsonl')))
    dup=obj(P/'duplicate-coverage.json')
    for x in dup['changes']:
        p=ROOT/x['path']; lines=p.read_text(encoding='utf-8-sig').splitlines()
        ck('exact old/new reference '+x['delta_id'],sha(p)==x['file_sha256'] and lines[x['line_1based']-1].count(x['old'])==1)
    sc=obj(JOB/'reading-scope.json')
    ck('reading counts270+76=346 with heading separate',sc['continuous_count']==270 and sc['additional_count']==76 and sc['unique_source_paragraph_count']==346)
    ur=(JOB/'use-review.md').read_text(encoding='utf-8')
    ck('33 readable C rows',len(re.findall(r'^\|\d{3}／',ur,re.M))==33)
    ck('R1 old exact value',uses[2]['english']=='a cultivator of merely the High Immortal class' and uses[2]['source_phrase']=='区区上仙级别的炼气士')
    ck('C role only',locks['role']=='counter-reviewer' and locks['accepted'] is False)
    if (JOB/'handoff-locks.json').exists():
        for x in obj(JOB/'handoff-locks.json')['outputs']:
            ck('C frozen '+x['path'],sha(ROOT/x['path'])==x['sha256'])
    return {'task_id':TASK,'role':'counter-reviewer','stage':'M3','accepted':False,
            'all_checks_pass':all(x['passed'] for x in checks),'check_count':len(checks),'checks':checks,
            'literary_recommendation':'local_rework_R1; root supported; N1 optional',
            'limits':'Only identity, locked bytes, source anchors and coverage. No semantic pass inferred. No PROJECT or acceptance certification.'}

def freeze():
    assert not (JOB/'handoff-locks.json').exists()
    report=check(); assert report['all_checks_pass'],report
    jwrite('qa.json',report)
    names=['counter-review.md','use-review.md','source-review.md','navigation-review.jsonl','reading-scope.json','input-locks.json','qa.json','audit_packet.py']
    jwrite('review-subject.json',{'task_id':TASK,'role':'counter-reviewer','stage':'M3','status':'completed','accepted':False,
        'recommendation':'local_rework_R1; support High Immortal and other32 uses; N1 nonblocking',
        'direct_P_handoff':rec(P/'handoff-locks.json'),'reviewed_P_dossier':rec(P/'producer.md'),
        'reviewed_P_subject':rec(P/'production-subject.json'),'input_manifest':rec(JOB/'input-locks.json'),
        'governed_C_artifacts':[rec(JOB/n) for n in names],
        'limits':'Actual completed C bytes only; no A, receipt, installed payload or future P approved.'})
    subject=sha(JOB/'review-subject.json')
    write('handoff.md',f'''# 独立C冻结交接

C：{TASK}，首条thread.started核实；直接P：{PTASK}。

结论：High Immortal及四／八／九品grade结构支持。33处已逐处审，UI-003炼气士被扩span改成cultivator，建议R1局部返修；应承受锁qi adept接口或明确收窄span。UI-020询问去意另有非阻断措辞建议N1。其余32处命名处理支持。完整意见在counter-review.md与use-review.md。

已完整核直接P锁{PIN}。108导航各有处分；实读270个连续段，加76个其余完整命中段，去重346正文段及1题名，绝非整本重审。外源新访5页的实际范围、继承边界与选择代价见source-review.md。13条old/new及10个保留接口已审。所有有限QA通过仍不解除文学R1。

本C review-subject.json SHA256：{subject}

input-locks.json锁本次实际输入；handoff-locks.json锁本job输出。A须为适格真实第三任务，读锁P/C后明确处分；本C不签A/accepted，不预签返修后的未来字节。没有安装正式表、写收据、改P／旧史／源文／宿主文件。冻结后停止。
''')
    outputs=[rec(JOB/n) for n in names+['review-subject.json','handoff.md']]
    jwrite('handoff-locks.json',{'task_id':TASK,'counter_reviewer_task_id':TASK,'producer_task_id':PTASK,
        'identity_source':'own stdout.jsonl first thread.started.thread_id','role':'counter-reviewer','stage':'M3',
        'status':'completed','frozen':True,'accepted':False,'recommendation':'local_rework_R1','nonblocking_note':'N1 UI-020',
        'direct_P_handoff':rec(P/'handoff-locks.json'),'input_manifest':rec(JOB/'input-locks.json'),
        'review_subject':rec(JOB/'review-subject.json'),'outputs':outputs,
        'next':'Eligible distinct real A evaluates locked P/C; any new P bytes require applicable new independent review.',
        'freeze_rule':'No mutations after this lock; handoff has no self-hash; host-managed files excluded.'})
    print(json.dumps({'frozen':True,'task_id':TASK,'recommendation':'local_rework_R1','checks':len(report['checks']),
          'review_subject_sha256':subject,'handoff_sha256':sha(JOB/'handoff-locks.json')},ensure_ascii=False))

if __name__=='__main__':
    mode=sys.argv[1] if len(sys.argv)>1 else '--check-only'
    if mode=='--build':
        build(); report=check(); jwrite('qa.json',report)
        print(json.dumps({'built':True,'passed':report['all_checks_pass'],'checks':report['check_count'],
                          'failed':[x for x in report['checks'] if not x['passed']]},ensure_ascii=False))
        sys.exit(0 if report['all_checks_pass'] else 1)
    elif mode=='--check-only':
        report=check(); print(json.dumps({'passed':report['all_checks_pass'],'checks':report['check_count'],
                                         'failed':[x for x in report['checks'] if not x['passed']]},ensure_ascii=False))
        sys.exit(0 if report['all_checks_pass'] else 1)
    elif mode=='--freeze': freeze()
    else: raise SystemExit('Use --build, --check-only or --freeze (all writing confined to this C job).')
