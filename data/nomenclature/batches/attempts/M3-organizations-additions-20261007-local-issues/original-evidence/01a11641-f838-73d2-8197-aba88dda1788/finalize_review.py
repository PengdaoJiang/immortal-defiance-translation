"""Check exact C output and inputs; freeze once. No source or upstream writes."""
import csv, hashlib, json, pathlib, re, sys
from datetime import datetime, timezone
from read_scope import ROOT,P,AY,rows
JOB=pathlib.Path(__file__).resolve().parent
HOST_NAMES={'prompt.txt','request.json','request.json.tmp','stdout.jsonl','stderr.log','result.md'}
def sha(b):return hashlib.sha256(b).hexdigest().upper()
def file_rec(q,level,purpose):
    b=q.read_bytes()
    return {'path':q.as_posix(),'sha256':sha(b),'bytes':len(b),'read_level':level,'purpose':purpose}
def write(name,value):
    assert name not in HOST_NAMES and '/' not in name and '\\' not in name
    (JOB/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def validate():
    a=json.loads((JOB/'input-audit.json').read_text('utf-8'))
    drift=[]
    for r in a['direct_P_references']:
        q=pathlib.Path(r['path'])
        if sha(q.read_bytes())!=r['actual_sha256']:drift.append(q.as_posix())
    assert not drift,drift
    assert len(a['direct_P_references'])==32 and len(a['mismatches'])==1
    assert a['mismatches'][0]['path']==(P/'request.json').as_posix()
    assert a['metadata_change']['old_hash_matches']
    assert not a['paragraph_hash_failures'] and not a['critical_text_absent']
    keys=re.findall(r'^### ([REX]\d{3})\b',(JOB/'item-opinions.md').read_text('utf-8'),re.M)
    rr={r['行键（仅本job）']:r for r in rows()}
    pp={r['提案键']:r for r in map(json.loads,(P/'payload-proposals.jsonl').read_text('utf-8-sig').splitlines())}
    assert len(keys)==len(set(keys))==69 and set(keys)==set(rr)
    cc=[json.loads(s) for s in (JOB/'field-corrections.jsonl').read_text('utf-8').splitlines()]
    seen=set()
    for c in cc:
        q=pathlib.Path(c['source_file']); k=c['row_key']; f=c['field']
        assert q.parent==P
        if q.name=='screening.md':old=q.read_text('utf-8-sig').splitlines()[c['source_line']-1]
        else:
            data=pp if q.name=='payload-proposals.jsonl' else rr
            assert c['source_line']==list(data).index(k)+(1 if data is pp else 2)
            old=data[k] if f=='$record' else data[k][f]
        assert old==c['old'] and old!=c['new'],c['correction_key']
        loc=(q.name,k,f);assert loc not in seen,loc;seen.add(loc)
    assert len(cc)==111
    assert {c['row_key'] for c in cc if c['field']=='建议类别'}==set(pp)-{'R004','R021'}
    assert {c['row_key'] for c in cc if c['field']=='$record' and c['new'] is None}=={'R004','R021'}
    aylock=json.loads((AY/'handoff-locks.json').read_text('utf-8-sig'))
    map_expected=next(r['sha256'] for r in aylock['artifacts'] if r['path']=='use-map.tsv')
    assert sha((AY/'use-map.tsv').read_bytes())==map_expected
    event=json.loads((JOB/'stdout.jsonl').open(encoding='utf-8-sig').readline())
    pevent=json.loads((P/'stdout.jsonl').open(encoding='utf-8-sig').readline())
    assert event['thread_id']=='01a11641-f838-73d2-8197-aba88dda1788'
    assert pevent['thread_id']=='01a1161c-8c81-7593-ab63-c9ace63a7c94'
    return a,event,pevent,{'status':'passed-bounded-read-only-QA-not-literary-acceptance','P_references':32,'P_expected_hash_matches':31,'documented_host_metadata_mismatch':1,'substantive_input_drift_since_read':0,'opinion_sections':69,'P_proposals_reviewed':39,'exact_field_suggestions':111,'category_replacements_proposed':37,'independent_new_object_proposals_proposed_withdrawn':['R004','R021'],'independent_source_paragraphs':306,'paragraph_hash_failures':0,'critical_text_absent':0,'old_value_or_locator_failures':0,'duplicate_field_suggestions':0,'AY_use_map_hash_matches_its_lock':True,'scope_note':'C读全部直接P实质稿并逐项审69行；两代大稿只读指定问题相关部分，未继承为本C全书实读。测试只核本案字段、版本、锚和锁；不运行全项目接受。'}
def freeze(timestamp):
    assert not (JOB/'handoff-locks.json').exists(),'Already frozen; do not rewrite.'
    a,event,pevent,qa=validate()
    identity={'task_id':event['thread_id'],'role':'counter-reviewer','stage':'M3','identity_source':'本job宿主stdout.jsonl首条thread.started；不使用owner或继承环境ID','event':event,'producer_event':pevent,'date':'2026-10-07','status':'completed-independent-review-not-adjudicated','receipt_note':'仅交接身份资料；非正式治理收据，不分配receipt_id。'}
    write('identity-evidence.json',identity)
    reads=[]
    def r(q,level,purpose):reads.append(file_rec(q,level,purpose))
    r(ROOT/'AGENTS.md','全文实读','规则')
    r(ROOT/'data/governance/schema.md','全文实读','真实任务身份与C收据契约')
    for name in ['handoff-locks.json','screening.md','candidate-dispositions.tsv','payload-proposals.jsonl']:
        r(P/name,'全文实读（交接锁另逐引用算hash）','直接冻结P受审内容')
    r(P/'request.json','全文实读及按宿主代码逆还hash','仅元数据变更证明；不作身份首证')
    r(P/'stdout.jsonl','只读首事件及request.json相关具体事件定位，未全日志文学复读','身份与元数据时序')
    r(ROOT/'scripts/research/translation-preparation/cli_parallel.py','定点读取41—44、127—158、164—190、212—213（实际输出亦含30—45和122—214）','确认宿主元数据写入逻辑')
    r(AY/'handoff-locks.json','hash及结构／use-map锁值核验；不重演两代全读','上游锁与用法定位')
    r(AY/'use-map.tsv','有限定位I3046、S2580、S2594及相关索引行；全文件hash','将原P已报有限用法定位到306段中的实读锚')
    for name,level in [('producer.md','检索有限接口声明及有效稿边界，非全稿再研究'),('use-review.md','读第53、63行及有限候选相关命中，非全稿复审'),('build/inherited/producer.md','有限接口相关命中，非全稿复审'),('build/inherited/use-review.md','有限相关行；本案实用59、61、63、458、552、586等，非全稿复审')]:
        r(AY/name,level,'继承两代P明确报告范围与条件，不接受其英语')
    r(AY/'build/inputs/items.tsv','本案登记对照及相关冲突对象行','核真实名形／ID和既有范围，非211项重审')
    r(AY/'build/inputs/forms.tsv','FORM-000112、000219、000472完整行','继承既裁称形，不重开')
    r(AY/'build/inputs/paragraphs.jsonl','306个唯一段实读；全文件只机械装载与hash','逐段阅读清单在read-evidence.jsonl')
    r(AY/'build/inputs/zh-critical.txt','全文件hash及306段实字存在核验，未全书复读','B571生成读本字节绑定')
    r(AY/'build/inputs/m2-chinese-nomenclature-snapshot.json','只核原锁hash','不重新接受M2')
    r(ROOT/'data/nomenclature/chinese-origins.tsv','004302、004303、004812、004988、006211、006753、007255、007328、014383完整行','旧M2证据及共享背景的适用界限')
    r(ROOT/'build/translation-preparation/tp4-v2/materials-v2.json','TP-092、119、187、261、373完整条目','保原证据版本、声源和限制，未重读全部TP原稿')
    r(ROOT/'data/nomenclature/batches/attempts/M3-organizations-20261007-complete/adjudication.md','第37行定点实读','根明确有限新增范围派发依据')
    manifest={'task_id':event['thread_id'],'read_date':'2026-10-07','execution_entry':'仅用宿主摘录，未重新读continuation或历史','direct_read_inputs':reads,'other_P_locked_references':'input-audit.json中其余引用仅hash核验／继承P锁，不声称本C阅读全文；P原53／62上游引用计数未作为本C全复读证明。','external_reads':'source-checks.md列11个成功中文页面正文和1个403访问；P精确同名查询未由本C重复。','bounded_exclusion_samples':['X001:SU-000676-P0012—P0016','X002:SU-001638-P0044，与E022三个锚对照','X003:SU-001455-P0011/P0013/P0014，E022显化狼身兼核'],'additional_finite_reported_uses':'AY现P第53行S2580/S2594已明报，故只在R040下补1633P21/P44声源分层；不是从全书发现新候选。'}
    write('reading-manifest.json',manifest)
    write('qa.json',qa)
    inputs=[]
    for c in a['direct_P_references']:
        inputs.append({'path':c['path'],'sha256':c['actual_sha256'],'bytes':c['actual_bytes'],'P_expected_sha256':c['expected_sha256'],'matches_P_lock':c['match'],'read_only':True})
    seen={x['path'] for x in inputs}
    for c in reads:
        if c['path'] not in seen:
            inputs.append({**c,'read_only':True});seen.add(c['path'])
    rprompt=file_rec(JOB/'prompt.txt','宿主提供派单','现行入口摘录和授权边界')
    inputs.append({**rprompt,'read_only':True})
    owned=['counter-review.md','item-opinions.md','source-checks.md','field-corrections.jsonl','input-audit.json','read-evidence.jsonl','identity-evidence.json','reading-manifest.json','qa.json','read_scope.py','audit_inputs.py','make_corrections.py','finalize_review.py']
    artifacts=[]
    for n in owned:
        b=(JOB/n).read_bytes();artifacts.append({'path':n,'sha256':sha(b),'bytes':len(b)})
    lock={'task_id':event['thread_id'],'role':'counter-reviewer','stage':'M3','date':'2026-10-07','frozen_at':timestamp,'status':'frozen-completed-independent-chinese-counter-review-not-adjudicated','accepted':False,'identity_source':identity,
          'review_of':{'task_id':pevent['thread_id'],'job':P.as_posix(),'handoff_sha256':'F03D0D297B924800BA454EEC46C607C5EA2B0B1D32FB51978E1CF99238E1509F','screening_sha256':'CA6D48345BA72CDEB71688583F276D03F6CE7F1C022F74B052488E4D0CCD4943','dispositions_sha256':'6615820684FDBDA3FC42C04DDAC90605295906E0CA4176C3199BE3B8F23EFDDF','payload_sha256':'B86F958DBFC1DCE5905D1230428275482B9D137EA2FE7BECFA27B8CE811CFB8D'},
          'fixed_versions':json.loads((P/'handoff-locks.json').read_text('utf-8-sig'))['fixed_versions'],
          'scope':{'reported_or_unresolved_rows':44,'registered_comparator_rows':22,'bounded_exclusion_classes':3,'P_proposals_reviewed':39,'P_bounded_unresolved':5,'C_recommendation':'返修后再审；R004/R021建议撤独立对象提案，37候选按字段返修，原5未决保留；R040另补已報两种用法分层。数量不代替文学判断。','no_second_full_book_discovery':True,'no_english_candidates':True},
          'metadata_deviation':a['metadata_change'],'inputs':inputs,'artifacts':artifacts,'qa':qa,
          'governance_boundary':'仅C完成，不签A/accepted，不新增正式ID或收据。根读冻结P/C链明确裁定；必要返修形成新稿，不修改旧冻结P/C。',
          'excluded_dynamic_host_files':'不锁本C完整stdout/request/result为受审文学字节；身份仅锁已出现的首thread.started事件。宿主将自然回填完成元数据。',
          'no_upstream_mutation':'全部本人产物只在当前job；源文、patches、旧锁、正式表、收据、他人稿与宿主管理文件未改。',
          'freeze_rule':'此锁写成即停止本调用；未来返修须另起受派新版本，不追加或改写本锁定产物。'}
    write('handoff-locks.json',lock)
    print(json.dumps({'frozen':True,'task_id':event['thread_id'],'handoff_sha256':sha((JOB/'handoff-locks.json').read_bytes()),'qa':qa},ensure_ascii=False))
if __name__=='__main__':
    if sys.argv[1:] and sys.argv[1]=='freeze':
        freeze(sys.argv[2] if len(sys.argv)>2 else datetime.now(timezone.utc).isoformat())
    else:print(json.dumps(validate()[3],ensure_ascii=False))
