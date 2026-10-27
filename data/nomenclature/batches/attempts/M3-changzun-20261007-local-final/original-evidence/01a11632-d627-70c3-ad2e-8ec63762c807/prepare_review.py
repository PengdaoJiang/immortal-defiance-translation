"""Finite C dossier assembly. No source/formal payload transformation or upstream writes."""
import sys
sys.dont_write_bytecode = True
import json, hashlib, collections, re, csv
from review_tools import ROOT, JOB, P, CB, WINDOWS, read, sha, paragraphs

TASK='01a11632-d627-70c3-ad2e-8ec63762c807'
PTASK='01a1161c-b448-7dc0-a222-1cd94c6b4898'
PHASH='F0DE84CC346584C15F0F65AC05FE033E956E170034BE26EB5ED1B9F46AB83C9F'
CBHASH='D2B970F0BE61EA56A914DB066E39E8B76B9C93D0CD797CF6487B5CA509F994BC'
BX=ROOT/'build/cli-construction/m3-artifacts-titles-local-producers-20261007-bx/job-02'
AY=ROOT/'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-01'

def digest(value):
    return hashlib.sha256(json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest().upper()

def dump(name,value):
    (JOB/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

def run():
    if (JOB/'handoff-locks.json').exists():
        raise SystemExit('Frozen job: refuse output mutation')
    checks=[]; manifest={}
    def check(label,ok,detail=None):
        checks.append({'check':label,'pass':bool(ok),'detail':detail})
    def input_file(path,expected=None,kind='mechanical-dependency'):
        path=path.resolve(); rel=path.relative_to(ROOT).as_posix(); actual=sha(path)
        check('input bytes',expected is None or actual==expected,rel)
        if rel not in manifest:manifest[rel]={'path':rel,'sha256':actual,'bytes':path.stat().st_size,'roles':[]}
        if kind not in manifest[rel]['roles']:manifest[rel]['roles'].append(kind)
        return actual
    own=json.loads((JOB/'stdout.jsonl').open(encoding='utf-8-sig').readline())
    check('C actual first thread.started',own=={'type':'thread.started','thread_id':TASK})
    for d,lockhash,rolekey,task in [(P,PHASH,'producer_task_id',PTASK),(CB,CBHASH,'reviewer_task_id','01a11607-50b7-7f92-8895-d5b36e00b858')]:
        input_file(d/'handoff-locks.json',lockhash,'direct-frozen-handoff')
        lock=read(d/'handoff-locks.json')
        event=json.loads((d/'stdout.jsonl').open(encoding='utf-8-sig').readline())
        check('upstream real identity',event.get('type')=='thread.started' and event.get('thread_id')==task and lock[rolekey]==task,str(d.relative_to(ROOT)))
        for entry in lock.get('artifacts',lock.get('outputs',[])):
            p=ROOT/entry['path'] if entry['path'].startswith('build/') else d/entry['path']
            input_file(p,entry['sha256'],'frozen-P-artifact' if d==P else 'frozen-CB-artifact')
    check('C independent of relevant P/C',len({TASK,PTASK,'01a11607-50b7-7f92-8895-d5b36e00b858'})==3)
    for e in read(P/'input-locks.json')['inputs']:
        input_file(ROOT/e['path'],e['sha256'],'CE-locked-dependency; hash validation not literary reread')
    lock=read(P/'handoff-locks.json')
    for path,key in [('build/zh-critical.txt','critical_sha256'),('build/manifests/paragraphs.jsonl','paragraphs_sha256'),('data/editorial/m2-chinese-nomenclature-snapshot.json','m2_snapshot_sha256')]:
        input_file(ROOT/path,lock['fixed_versions'][key],'current-version')
    input_file(ROOT/'AGENTS.md',kind='instructions-read-full')
    input_file(ROOT/'data/governance/schema.md',kind='receipt-contract-read-full')
    snapshot=read(ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json')
    check('M2 projection bound only, not recomputed',snapshot['chinese_projection_sha256']==lock['fixed_versions']['chinese_projection_snapshot_binding'])
    ps=paragraphs(); official=[json.loads(l) for l in (ROOT/'build/manifests/paragraphs.jsonl').read_text('utf-8-sig').splitlines()]
    check('read manifest is current manifest',ps==official)
    pm={p['paragraph_id']:p for p in ps}
    u=read(P/'use-bindings.json'); delta=read(P/'precise-delta.json'); cv=read(P/'coverage.json'); carrier=read(P/'carrier-inventory.json')
    check('scope sizes',len(u)==212 and len(delta['operations'])==8 and len(carrier)==28)
    delta_notes=[
      '采用新主根、短式、席位及相应理由；原备选保历史，不再是第二活跃主选。',
      '只改1214依附构式中的机构短根；殿名、天罚语域及机构/阁楼边界保持。',
      '主选镜像可随新文学主行；原两ID为祖先溯源，新判断必须署CE，不能让旧作者代签。',
      '副职机构根及1506P44全称改接；短云落大司不补机构。同段火噬、侍剑、封灭不变。',
      '职衔属格及1387P70全形可采用；王林讥斥的声源、传承与不论修为保持。',
      '命令与1351P24完整组合可采用；落生会十三席、暗蝎数量和胁迫不变。',
      '1195P1定位与831对照值可采用；掌尊会未决不并。只能消费change_spans，不恢复月噬等祖行旧措辞。',
      '修正不存在的1194P56；NOM831列仅为疑点关联，不是掌尊会的已接受同指。']
    dr=[]
    for i,o in enumerate(delta['operations']):
        original=(ROOT/o['path']).read_text('utf-8-sig').splitlines()[o['selector']['line_1_based']-1]
        check('operation original locked file',sha(ROOT/o['path'])==o['file_sha256'],i)
        check('operation original line',original==o['old'] and hashlib.sha256(original.encode()).hexdigest().upper()==o['selector']['line_sha256'],i)
        rebuilt=original; spans=o['change_spans']; last=0
        for s in spans:
            a,b=s['span_0_based'];check('ordered disjoint original-coordinate edits',last<=a<=b and original[a:b]==s['old'],[i,a,b]);last=b
        for s in reversed(spans):
            a,b=s['span_0_based'];rebuilt=rebuilt[:a]+s['new']+rebuilt[b:]
        check('operation exact reconstruction',rebuilt==o['new'],i)
        check('operation CE provenance/action',o['action']=='overlay-only-listed-change-spans' and o['new_judgment_producer_task_id']==PTASK,i)
        dr.append({'operation_index':i,'producer_operation_sha256':digest(o),'path':o['path'],'selector':o['selector'],'change_spans':spans,'old':o['old'],'new':o['new'],'C_recommendation':'adopt-limited-substrings','C_reason':delta_notes[i],'reviewer_task_id':TASK})
    # Static, non-published composition exercise: protected moon replacement in ancestor coordinates.
    o=delta['operations'][6]; old=o['old']; token='Moon-Devouring Clan'; replacement='Devouring Moon Clan'; a=old.index(token);b=a+len(token)
    check('CE op6 excludes Moon component',all(z['span_0_based'][1]<=a or z['span_0_based'][0]>=b for z in o['change_spans']))
    edits=o['change_spans']+[{'span_0_based':[a,b],'old':token,'new':replacement}]; composed=old
    for s in sorted(edits,key=lambda x:x['span_0_based'][0],reverse=True):
        l,h=s['span_0_based'];composed=composed[:l]+s['new']+composed[h:]
    check('CE plus protected Moon substring composition',composed==o['new'].replace(token,replacement,1))
    bxd=read(BX/'precise-delta.json'); refs=delta['bx_operations_retained']
    check('54 BX operations retained',len(refs)==len(bxd['operations'])==54)
    for i,ref in enumerate(refs):
        check('BX exact retained operation',ref['pointer']==f'/operations/{i}' and ref['record_sha256']==digest(bxd['operations'][i]),i)
    for n,c in enumerate(carrier):
        if 'file_sha256' in c:check('carrier file bytes',sha(ROOT/c['path'])==c['file_sha256'],n)
        if 'old' in c:check('carrier original line', (ROOT/c['path']).read_text('utf-8-sig').splitlines()[c['line']-1]==c['old'],n)
    bucket=collections.defaultdict(list)
    for i,x in enumerate(u):
        src=pm[x['anchor']];a,b=x['span_0_based'];bucket[x['anchor']].append((a,b,i))
        check('use exact source/span',src['critical_sha256']==x['source_sha256'] and src['zh_critical'][a:b]==x['surface'],i)
    for an,spans in bucket.items():
        spans=sorted(spans);check('nonoverlapping effective spans',all(x[1]<=y[0] for x,y in zip(spans,spans[1:])),an)
    counts={}
    for token,want in [('长尊会',92),('掌尊会',2),('大司',106),('云落',124),('长尊',93)]:
        count=0
        for src in ps:
            for m in re.finditer(re.escape(token),src['zh_critical']):
                count+=1; routes=[i for a,b,i in bucket[src['paragraph_id']] if a<=m.start() and m.end()<=b]
                check('bounded literal match one disposition',len(routes)==1,[token,src['paragraph_id'],m.start()])
        counts[token]=count;check('bounded literal census',count==want,[token,count])
    check('1194 ends P52',max(x['ordinal'] for x in ps if x['source_unit_id']=='SU-001194')==52)
    check('1195P1 holds palm spelling','掌尊会' in pm['SU-001195-P0001']['zh_critical'])
    ayrows=list(csv.DictReader((AY/'use-map.tsv').open(encoding='utf-8-sig'),delimiter='\t'))
    # AY file header is inspected before choosing these keys; all routes are separately checked.
    ay831=[x for x in ayrows if 'NOM-000831' in x.values() or any('NOM-000831' in str(v) for v in x.values())]
    check('87 AY route entries',len(cv['AY_831_anchor_routes'])==87)
    ay_route_keys=[]
    for x in cv['AY_831_anchor_routes']:
        an=x['AY_use_map_anchor']; inds=x['CE_use_binding_indices'];ay_route_keys.append(an)
        check('AY route reaches actual root or bounded exception',bool(inds) and all(u[i]['anchor']==an and u[i]['AY_reading_index']==x['AY_reading_index'] and (u[i]['surface'].startswith('长尊') or u[i]['surface']=='掌尊会') for i in inds),an)
        check('AY route exists in locked use-map',any(an in v.values() and x['AY_reading_index'] in v.values() for v in ay831),an)
    check('AY route unique and exactly 87 locked rows',len(set(ay_route_keys))==len(ay831)==87)
    bxb=read(BX/'dasi-use-bindings.json');seen=[]
    for row in cv['BX_106_span_routes']:
        bi=row['BX_index'];ci=row['CE_index'];seen.append(bi);oldrow=bxb[bi];newrow=u[ci]
        refs2=newrow['bx_exact_inputs'];check('BX route one reference',len(refs2)==1 and refs2[0]['array_index']==bi,[bi,ci])
        if not refs2:continue
        ref=refs2[0]
        check('BX route locked prior value',ref['old_english']==oldrow['new'] and ref['old_surface']==oldrow['surface'] and ref['old_span']==oldrow['span_0_based'] and newrow['anchor']==oldrow['anchor'],bi)
        check('BX retained or exact two expansions',newrow['new']==oldrow['new'] or (bi in [3,9] and newrow['surface']=='长尊会的云落大司' and newrow['new']=='Grand Diviner Yunluo of the Changzun Council'),bi)
    check('BX all106 once',sorted(seen)==list(range(106)))
    expected={'replace institution naming component':83,'retain BX English with complete shared-institution span':9,'inherit unchanged BX title/name phrase':97,'inherit bare personal name/self-reference policy':19,'local interrupted institution invocation':1,'retain local unresolved surface':2,'exclude cross-word false positive':1}
    check('212 use disposition classes',dict(collections.Counter(x['disposition'] for x in u))==expected)
    for x in u:
        if x['disposition']=='inherit unchanged BX title/name phrase':check('short title no extra institution',x['new']=='Grand Diviner Yunluo',x['anchor'])
        if x['surface']=='掌尊会':check('palm spelling remains unresolved',x['item_ids']==[] and x['new']=='the Assembly of the Presiding Venerable',x['anchor'])
    # P context files checked for integrity, NOT claimed as all newly read by C.
    for name in ['source-context.json','source-context-supplement.json','bare-name-read-paragraphs.json']:
        for x in read(P/name):
            src=pm[x['anchor']];check('P source extract exact; no C reading claim',src['zh_critical']==x['text'] and src['critical_sha256']==x['source_sha256'],[name,x['anchor']])
    # Human-written local C reasons below; numerical routing merely makes their scope explicit.
    groups=[
      (1,1,'跨词排除：慕容云＋落下，不生成云落身份或英语称名。'),
      (2,5,'首见与席次：机构威慑、条件占席及预想称雄；a seat on可用，不授已任职或新境界。'),
      (6,6,'保掌尊会原字和字面工作接口，仅疑点关联831；1195P1定位有据。'),
      (7,19,'追缉、推算定位与报告的机构/职名分层；机构证实仍依说者，首见不增神授或分身说明。'),
      (20,35,'机构控制、禁令、协商和长老席位各依本句；落生会十三席不搬到长尊会。'),
      (36,50,'宾礼、研究、职衔传承及问名风险；机构与具名者分层，代传不加血缘或修为规则。'),
      (51,63,'机构威势、现场冲突及受制退让；伤势/治疗/借势不改姓名职衔或夸机构能力。'),
      (64,91,'推衍、失败判断、受阻、虚幻画面和畏惧均保当地信息；Diviner不保证必准或本场死亡。'),
      (92,99,'离开/闭关/追缉重启和动员各随声源；不误作免职、已死或新的大司。'),
      (100,110,'调兵、主持和战事中枢分开；副长不增唯一席，职头不吞临战指挥。'),
      (111,117,'机构/天罚殿/阁楼及护殿族关系分开；Hall名头保原，只有机构属格改Council。'),
      (118,127,'战争中发令、失算及封灭三人被收养各保事实层；不把职头变神谕来源。'),
      (128,141,'独段宣号、持续推衍及实际分兵指挥并存；仿若与人物夸称不升为必知一切。'),
      (142,158,'追杀和惧退仍用原具名职衔；不预告布偶，不取消职衔或强定固定实力。'),
      (159,175,'布偶/分身逐段揭示后转本尊受袭；同名回指不产生第二持衔人，师尊骸骨不变神授。'),
      (176,188,'死亡宣告、战场军心、分身已斩/本尊未知和战功叙述各保声源；不全线late。'),
      (189,192,'天兆副职、战争之约、退惧和机构承诺按发话者；不合东迪子、不排继任。'),
      (193,195,'殿主再现保源张力；机构奖惩可用Council，不补复活或宗教法庭。'),
      (196,201,'本尊出现、对推衍真假忧虑和保命玉简逃生；不改为另一任、亡者或新神谕。'),
      (202,212,'掌尊命令、组织/报到/宝库/战车归属成立；可受个人支配的Council，不添加平权或新城。')]
    special={
      9:'完整三层称名输出一次，保报告声源。',13:'本条完整三层；同段U014仍短称。',14:'不因前一全称再添机构。',
      15:'扩入长尊会的；BX3原子span只作证据，不重复输出。',17:'本人向使者下令，云落自称用I。',
      44:'公开自报保Yunluo，源无大司不增衔。',46:'请求知名的自称用me；保伪柔和口气，不擅添威胁。',
      47:'纯职头，the Grand Diviner of the Changzun Council；王林谈代代承职，不插Yunluo。',
      48:'纯职头接the arts of；问名术有真名条件，不宣天运子同职。',
      49:'扩入长尊会的；BX9原子span只作证据，司墨子仍在组合外并列。',50:'完整称名指所在人物，不生成组织身份。',
      55:'长尊是机构话语截断：我＋Changzun—按our Changzun—承接；不补Council或新FORM。',
      106:'东迪子deputy head of the Changzun Council；不加sole。',107:'完整宣号仅此战中枢，不改所有大司军阶。',
      119:'同段前长尊会用Changzun Council，后掌尊会继续未决。',120:'同段掌尊会保旧字面工作接口；不悄悄消费为831别名。',
      128:'独段呼出Grand Diviner Yunluo，节奏成立。',130:'领属Grand Diviner Yunluo\'s接推衍；仿若必须保。',
      137:'她云落为带强调的自视/叙述，保名不升级头衔。',159:'这里只显示身体化云布，不改前文为doll。',
      160:'P19布偶形已明，具名回指仍是云落。',161:'P20王林已明说分身；裸名仍Yunluo，不沿CB晚一段的定位概括。',
      163:'此处才明三大禁地与祖传地，不提前塞入初见称名。',164:'先祖/传承与具名职衔相接，不虚造每代血缘家传规则。',
      176:'王林已死宣告完整保留，不能改doll消解宣告或加late固化旁白事实。',
      180:'具名属格接分身，此分身已斩。',181:'具名属格接本尊及所在岛，不是另一位云落。',182:'同段第三称明生死未知，保未知。',
      189:'副会天兆上师的局部副职义可承a deputy head，源字副会保留。',190:'同副職而不同说者；不补唯一副手或继任关系。',
      193:'与1524P4的殿主死讯不自洽沿原链保留，不造reborn。',
      202:'机构呼告按句法；stem不是每句强塞the的替换指令。',203:'去会受令可report to the Council，不命名新地点。',204:'受迫报到与空傀秘炼不由命名抹去胁迫。'}
    ur=[]
    for n,x in enumerate(u,1):
        reason=next(msg for a,b,msg in groups if a<=n<=b)
        if n in special:reason+=' '+special[n]
        decision='support-local-rendering'
        if x['surface']=='掌尊会':decision='retain-unresolved-interface-only'
        if n==1:decision='support-cross-word-exclusion'
        ur.append({'C_id':f'U{n:03d}','producer_array_index':n-1,'producer_record_sha256':digest(x),'anchor':x['anchor'],'span_0_based':x['span_0_based'],'surface':x['surface'],'source_sha256':x['source_sha256'],'producer_old':x['old'],'producer_new':x['new'],'producer_disposition':x['disposition'],'item_ids':x['item_ids'],'related_issue_item':x.get('related_issue_item'),'form_id':x.get('form_id'),'AY_reading_index':x['AY_reading_index'],'BX_indices':[z['array_index'] for z in x['bx_exact_inputs']],'C_reading':'complete matching Chinese paragraph displayed/read; extra continuous windows recorded separately','C_recommendation':decision,'C_reason':reason,'inherited_limit_to_retain':x['limit'],'reviewer_task_id':TASK})
    read_ids=set(x['anchor'] for x in u);win_ids=set();actual_windows=[]
    for unit,lo,hi in WINDOWS:
        ids=[x['paragraph_id'] for x in ps if x['source_unit_id']==f'SU-{unit:06d}' and lo<=x['ordinal']<=hi]
        actual_windows.append({'requested':[unit,lo,hi],'actual_anchors':ids});win_ids.update(ids)
    union=read_ids|win_ids
    reg={'reviewer_task_id':TASK,'current_critical_sha256':lock['fixed_versions']['critical_sha256'],'paragraph_manifest_sha256':lock['fixed_versions']['paragraphs_sha256'],'matching_paragraphs':len(read_ids),'continuous_windows':actual_windows,'window_paragraphs':len(win_ids),'additional_to_matching':len(win_ids-read_ids),'unique_paragraphs':len(union),'reading_method':'All212 use rows and complete matching paragraphs displayed in batches1-55/56-110/111-165/166-212; all22 windows displayed separately; no ellipsis in counted source text.','paragraphs':[{'anchor':an,'source_sha256':pm[an]['critical_sha256'],'text':pm[an]['zh_critical'],'basis':(['matching-use-paragraph'] if an in read_ids else [])+(['continuous-window'] if an in win_ids else [])} for an in sorted(union)]}
    # Ensure readable dossiers and every per-use verdict exist before freeze.
    for name in ['counter-review.md','sources-review.md']:check('readable C artifact exists',(JOB/name).is_file(),name)
    report={'reviewer_task_id':TASK,'stage':'M3','status':'finite mechanical report, not literary acceptance','counts':{'checks':len(checks),'failures':sum(not x['pass'] for x in checks),'input_files':len(manifest),'CE_operations':8,'BX_operations_unchanged':54,'carrier_records':28,'use_rows':212,'AY_anchor_routes':87,'BX_span_routes':106,'source_read_unique_paragraphs':len(union)},'literal_census':counts,'checks':checks,'limits':['No upstream writes; this script writes review artifacts only in this job.','Mechanical discovery is limited to the five declared strings; not a 211/343 package rescan or new full-book literary reading.','P source extracts are integrity checks only where not included in the C reading register.','Protected Moon exercise is a static disjoint-substring check, not a formally merged payload.','No source patches/formal tables/receipt issuance, no future subject or M3 gate certification.']}
    dump('identity-evidence.json',{'event':own,'source':'own host stdout.jsonl first line','role':'counter-reviewer','task_id':TASK})
    dump('input-locks.json',{'reviewer_task_id':TASK,'direct_P_handoff_sha256':PHASH,'supplemental_CB_handoff_sha256':CBHASH,'fixed_versions':lock['fixed_versions'],'reading_scope':'See reading-scope.md for actual literary reading; manifest inclusion alone is not a claim of rereading.','inputs':list(manifest.values())})
    dump('delta-review.json',{'reviewer_task_id':TASK,'direct_payload_sha256':sha(P/'precise-delta.json'),'status':'C recommendation only','operations':dr,'BX_54_exact_retention':refs,'composition_limit':'Only original-coordinate change_spans; preserve/rebase separately adjudicated substrings; never restore the complete ancestor comparison line.'})
    dump('use-review.json',{'reviewer_task_id':TASK,'direct_uses_sha256':sha(P/'use-bindings.json'),'status':'C recommendations, not accepted','index_base':'C_id is one based; producer/BX array indices are zero based','uses':ur,'coverage_review':cv})
    dump('reading-register.json',reg)
    dump('qa-report.json',report)
    dump('findings.json',{'reviewer_task_id':TASK,'role':'counter-reviewer','stage':'M3','main_recommendation':'adopt all eight limited CE operations and proposed naming uses with their stated source/voice/grammar limits','mandatory_rework':[],'unresolved_uses':[{'C_id':'U006','anchor':'SU-001195-P0001'},{'C_id':'U120','anchor':'SU-001509-P0053'}],'exclusion':{'C_id':'U001','anchor':'SU-000431-P0055'},'informational_note':{'id':'I01','detail':'CB C03 locates the explicit 分身 recognition at1517P21; current B571 has it atP20. CE correctly statesP18-20; this C usesP20. No expansion into CB unrelated issues.'},'adjudication_status':'not-issued; qualified distinct A required'})
    print(json.dumps(report['counts'],ensure_ascii=False))
    print('READING',reg['matching_paragraphs'],reg['window_paragraphs'],reg['additional_to_matching'],reg['unique_paragraphs'])
    for x in checks:
        if not x['pass']:print(json.dumps(x,ensure_ascii=False))
    if report['counts']['failures']:raise SystemExit(1)

if __name__=='__main__':run()
