from pathlib import Path
import json, hashlib, collections, datetime, re, sys

JOB=Path(__file__).resolve().parent
ROOT=Path('.')
P=ROOT/'build/cli-construction/m3-allusions-local-rework-20261007-cn/job-01'
BP=ROOT/'build/cli-construction/m3-final-natural-producers-20261007-bp/job-01'
BC=ROOT/'build/cli-construction/m3-ready-counters-species-local-20261007-by/job-02'
TP=ROOT/'build/cli-construction/m3-local-final-and-long-resume-20261007-bz/job-03'
TC=ROOT/'build/cli-construction/m3-techniques-changzun-counters-20261007-cg/job-01'
CID='01a11666-628e-7bc2-9b1a-ef2beb90fa39'
def sha(b): return hashlib.sha256(b).hexdigest().upper()
def j(p): return json.loads(p.read_text('utf-8-sig'))
def dump(n,o): (JOB/n).write_text(json.dumps(o,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def rec(p,base=ROOT):
    b=p.read_bytes(); return {'path':p.relative_to(base).as_posix(),'sha256':sha(b),'bytes':len(b)}

REASONS={
1:'674P56—69明确孙泰发问、王林谈睡着儿子。无受话者不定式题名可用，正文I/he/him保父亲决定；不保证未来命运。',
2:'1389P53—54深藏和湖心并存，hidden/heart保内深处与隐藏；不定藏月施事，似／或悬置仍在正文。',
3:'1868—1869为旧术在魂铠与修为助力下的新悟；Waning Night与实际相邻875一致，Change不建另一术。',
4:'2013—2023十一题头实为1—11。支持本次位项补充，主名及正文比喻未变部分不重签。',
5:'1471P24解释四条修行路后列五项；未逐释君亲师。Sovereign/Parents/Teachers语义可读，五项非五术。',
6:'858险散与1344死后残怨应入三分支，破形只作当前表层。支持局部说明，不批准中文挂接或form。',
7:'932童音、小童、黄牛实见；933P14为王林揣名。Do Not Walk the Way保辛酸推定歌题，非已证书目。',
8:'1230P26是心海与王平记忆中的升形，紧接流月命名；九生不吞给3283，waning night保旧术回声。',
9:'原跨包建议未被冒充全部已批；1363现接实际Waning Night，rises与born责任分明，owner更正另列新提案。',
10:'标题与674父亲决定同步；局部句I will never let him…保人称及终生力度，不把听者换成孩子。',
11:'新题回代N4同步，并明确as though/or所保的悬置，未将“摘月”坐实为术法。',
12:'1868P47—52接1869P1—16仍有魂铠与隐隐；既有术新悟，不建立新命名实体。',
13:'I—XI与十一题序逐一相符；2023不是Conclusion，不改其它真的完字。其余原正文意见继承。',
14:'四路解释与五项枚举不混层；句内五项英语可自然列举，不写王林逐项解释。',
15:'1344实际死亡与怨留、858受力近散、167险些、1478似乎、1077实毁、2030国师条件威胁分别成立。P2短语不能脱离P1毁阵条件及再造杀孽例外。原129其余判断继承。',
16:'717许立国黑雾加速消散必须与惊骇并保，未写已全灭；858和新增1344排除惊骇默认，条件关闭正确。',
17:'歌曲只有933P14给推定名，932小童是歌者；六段普通否定路线未变，属继承而非本C再读认证。',
18:'删除女子歌声，补黄牛小童及王林回味／猜题，保想必。933P12—14也是王林评论，不把整个10—15当新增歌词。',
19:'1230升照源；九生仍属875。保rises的直接代价已明确由973母海日婴、1059初阳诞生承担，不把born说成邻包主选。',
20:'独立本地提取44—48、目视44及46，证实44=104、45—48=123—126；仙人并列对应实见，限于构件与定位更正。',
21:'独立本地读PDF30与73，VI.2／XIV.6完整相关段仍足比较相忘。删VI.6采用，无须补34，不冒补读。',
22:'Owen PDF24—25、目视24证出生／残夜比较；小说九生一升由当前中文核得。应用收窄正确，不给功法旧失败倒填成功。',
23:'E18撤为检索线索并保原访问归属；普通警句及文书词义由文学判断承担，未造词条原页成功。',
24:'验证页／索引史不变，撤论文专业采用资格；南北死生仍照962P7传说与未定声源，不据外证校字。',
25:'两未核摘要比较撤出，词义责任转回已锁中文与P的文学选择，不伪造7—15精确引句页。',
26:'伦理勇气论文不承担魂体分义；省去旁证合理，保普通惊恐英语，不制造补源额度。',
27:'苏诗未核片段的否定关系不能立证；撤后当前中文墨云／雨珠／未遮／乱入仍可承担自拟句。',
28:'隔墙有耳题在1729尾兑现言语被玄罗听见，Walls Have Ears可读；撤词典资格不损普通文学英语，不提前揭听者。',
29:'1637落点与E22撤证同步，列举英语由P负责，未宣称摘要给出唯一译法。',
30:'2009落点与E23撤证同步，保1344怨留与858受力近散；存活本身不能证明只是受惊。',
31:'41P24—32有父母之恩与做不到的内心自省；devotion to one\'s parents保孝亲。filial piety的读者风险只是P判断，非专业词错误。',
32:'962P7原职司次序、古老传说与真假未定都保；Southern/Northern Dipper可作现有自拟构件，未认证未核论文。',
33:'解释的scale改horn恢复凤毛麟角图像，与已选phoenix feathers/qilin horns吻合；首用191P110是稀少比喻，不是器物材料。',
34:'3046落点与E24撤证同步；1580P47仅两句，not yet保未遮，少女误会另声源，不因撤证扩译全诗。',
35:'3283落点与E11总行收窄同步；1363／875残夜英语同根、九生一升异字与owner、出生叙述条件均在。',
36:'共享文书行的E18依赖已全部撤去；715传唤候选与806公告入池分别支持summons/proclamation。其余25组未变英语判断保旧责任。',
37:'1230整句是3283当地诗化用法而非875另一正式招名；与当前中文item解释一致。支持更正这一个相邻表层owner，不改旧C已支持875的历史。',
38:'相邻use-rules同处补九生一升归属及出生叙述，和037同步；只审本次新增部分，原Flowing Years／Dreaming／Cause-and-Effect等不变部分继承。'
}

def assemble():
    assert not (JOB/'handoff-locks.json').exists(), 'frozen'
    payload=j(P/'replacement-payload.json'); rows=[]
    for e in payload['changes']:
        n=int(e['change_id'].split('-')[1])
        rows.append({'change_id':e['change_id'],'issue':e['issue'],'kind':e['kind'],'counter_task_id':CID,'reviewed_payload_sha256':sha((P/'replacement-payload.json').read_bytes()),'source_path':e['source_path'],'source_sha256':e['source_sha256'],'locator':e['locator'],'old_sha256':sha(e['old'].encode()),'new_sha256':sha(e['new'].encode()),'anchors':e['anchors'],'recommendation':'support_with_recorded_scope','rationale':REASONS[n],'new_replacement_authored_by_counter':False,'formal_acceptance':False})
    dump('delta-review.json',{'counter_task_id':CID,'role':'counter-reviewer','stage':'M3','status':'completed','reviewed_payload':rec(P/'replacement-payload.json'),'decisions':rows,'interpretation':'recommendations only, not adjudicator dispositions or formal acceptance'})
    lines=['# 38 项差分逐项 C 意见','',f'C：`{CID}`。对精确载荷逐项支持；所有“支持”均受 counter-review.md 的事实、六测及接口范围限制，不是 accepted。','','| 差分 | 问题／范围 | C 意见与理由 |','|---|---|---|']
    for r in rows: lines.append(f"| {r['change_id']} | {r['issue']} / {r['kind']} | 支持；{r['rationale']} |")
    (JOB/'delta-review.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    audit=j(JOB/'input-audit.json'); seen={x['path'] for x in audit['files']}
    direct=[(BP,'B3CA4069DAE8939323421FA475A0D9CA5C947042B008BA750FEF2942BDBF8F5F',['literary-production.md','usage-decisions.md','n2-evidence.md','n2-contact/pregadio.pdf','n2-contact/legge-zhuangzi.pdf','n2-contact/owen-high-tang.pdf']),
            (BC,'E04A3DE78B17E953EBD6C6FF38639368376BB2BF0BFACDBACBEC642C3FEC5119',['external-review.md']),
            (TP,'A54706D15CFACE098A2CD5255BB5C853B21D4B34C3B6C95CCAE94210B64D50A3',['producer.md','n2-sources.md','selections.tsv','forms.tsv','discovered-surfaces.tsv','use-rules.md']),
            (TC,'8762E78C55E28278455D6D80978D7A603681E58974AA798CDE7FC1DA06D1383A',['counter-review.md','sources-review.md','item-review.tsv','form-review.tsv','surface-review.tsv'])]
    for d,expected,names in direct:
        hp=d/'handoff-locks.json'; assert sha(hp.read_bytes())==expected
        hl=j(hp)
        for name in ['handoff-locks.json']+names:
            p=d/name; actual=rec(p)
            if name!='handoff-locks.json':
                f=next(x for x in hl['outputs'] if x['path']==name or x['path']==p.relative_to(ROOT).as_posix())
                assert actual['sha256']==f['sha256'],str(p)
            if actual['path'] not in seen: audit['files'].append(actual);seen.add(actual['path'])
    for name in ['data/nomenclature/items.tsv','data/nomenclature/forms.tsv']:
        p=ROOT/name; actual=rec(p)
        if actual['path'] not in seen: audit['files'].append(actual);seen.add(actual['path'])
    dump('input-audit.json',audit)
    sr=j(JOB/'source-reading.json'); records=sr['records']
    windows=[]
    for issue in dict.fromkeys(r['issue'] for r in records):
        a=[r['anchor'] for r in records if r['issue']==issue];windows.append({'issue':issue,'anchors_actually_read':a,'count':len(a)})
    dump('reading-coverage.json',{'counter_task_id':CID,'source_locks':sr['source_locks'],'complete_records_actually_read':len(records),'unique_anchors':len({r['anchor'] for r in records}),'paragraphs':sum('#heading' not in r['anchor'] for r in records),'headings':sum('#heading' in r['anchor'] for r in records),'windows':windows,'not_whole_package_reading':True})
    print(json.dumps({'decisions':len(rows),'inputs_locked':len(audit['files']),'read_records':len(records)},ensure_ascii=False))

def verify():
    failures=[]
    def ck(ok,msg):
        if not ok: failures.append(msg)
    audit=j(JOB/'input-audit.json'); lock=j(P/'handoff-locks.json')
    for r in audit['files']:
        p=ROOT/r['path']; ck(p.exists() and sha(p.read_bytes())==r['sha256'],'input '+r['path'])
    event=json.loads((JOB/'stdout.jsonl').read_bytes().splitlines()[0]); pe=json.loads((P/'stdout.jsonl').read_bytes().splitlines()[0])
    ck(event=={'type':'thread.started','thread_id':CID},'counter runtime')
    ck(pe['thread_id']==lock['producer_task_id'] and CID!=pe['thread_id'],'distinct actual P/C')
    ck(sha((P/'handoff-locks.json').read_bytes())=='56D2739DD2F8FECB54B26142B4A720B19175EEB87C8CBF1FACE0DA769B53D982','requested P handoff')
    a=lock['direct_chain']['local_issue_adjudication']
    ck(sha((ROOT/a['path']).read_bytes())==a['sha256'],'exact prior local R1-R8 adjudication')
    for r in lock['outputs']: ck(sha((P/r['path']).read_bytes())==r['sha256'],'P output '+r['path'])
    ls=lock['source_locks']; critical=(ROOT/'build/zh-critical.txt').read_bytes()
    ck(sha(critical)==ls['critical_sha256'],'B571 critical')
    snap=ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json'
    ck(sha(snap.read_bytes())==ls['m2_snapshot_sha256'],'D82B snapshot')
    ck(j(snap)['chinese_projection_sha256']==ls['chinese_projection_sha256'],'F0CA source binding (not future projection computation)')
    payload=j(P/'replacement-payload.json'); changes=payload['changes']; dec=j(JOB/'delta-review.json')['decisions']
    ck([x['change_id'] for x in changes]==[x['change_id'] for x in dec]==[f'CN-{n:03}' for n in range(1,39)],'exact ordered delta coverage')
    ck(collections.Counter(x['kind'] for x in changes)=={'package-replacement':36,'adjacent-interface-proposal':2},'36 + 2')
    groups=collections.defaultdict(list); diff=(P/'payload-diff.md').read_text('utf-8')
    for e,d in zip(changes,dec):
        b=(ROOT/e['source_path']).read_bytes(); a=e['locator']['byte_start_0based']; z=e['locator']['byte_end_exclusive']
        ck(sha(b)==e['source_sha256'] and b[a:z].decode()==e['old'],'exact old '+e['change_id'])
        ck(b[:a].count(b'\n')+1==e['locator']['line_1based'] and b.decode().count(e['old'])==1,'locator '+e['change_id'])
        ck(e['old'] in diff and e['new'] in diff,'readable exact delta '+e['change_id'])
        ck(d['new_sha256']==sha(e['new'].encode()) and d['old_sha256']==sha(e['old'].encode()),'review binding '+e['change_id'])
        groups[e['source_path']].append(e)
    for v in j(P/'effective-views.json')['views']:
        b=(ROOT/v['source']['path']).read_bytes(); last=len(b)
        for e in sorted(groups[v['source']['path']],key=lambda x:x['locator']['byte_start_0based'],reverse=True):
            a=e['locator']['byte_start_0based']; z=e['locator']['byte_end_exclusive'];ck(z<=last,'nonoverlap');last=a
            b=b[:a]+e['new'].encode()+b[z:]
        ck(b==(P/v['path']).read_bytes() and sha(b)==v['sha256'],'effective view '+v['path'])
    paras={r['paragraph_id']:r for r in map(json.loads,(ROOT/'build/manifests/paragraphs.jsonl').read_text('utf-8-sig').splitlines())}
    heads={r['source_unit_id']+'#heading':r for r in map(json.loads,(ROOT/'build/manifests/source-units.jsonl').read_text('utf-8-sig').splitlines())}
    ev=j(JOB/'source-reading.json')['records']; ct=critical.decode('utf-8-sig')
    for r in ev:
        t=heads[r['anchor']]['heading_critical'] if '#heading' in r['anchor'] else paras[r['anchor']]['zh_critical']
        ck(t==r['text'] and sha(t.encode())==r['text_sha256'] and t in ct,'current source '+r['anchor'])
    hits=[r for r in paras.values() if '海日' in r['zh_critical']]
    ck(len(hits)==10 and sum('海日生残夜' in r['zh_critical'] for r in hits)==9 and sum('海日升残夜' in r['zh_critical'] for r in hits)==1,'nine 生 one 升')
    ck(all(r['paragraph_id'] in {x['anchor'] for x in ev} for r in hits),'all ten sea-sun paragraphs read')
    ck([heads[f'SU-{n:06}#heading']['heading_critical'].rsplit('（',1)[-1] for n in range(2013,2024)]==[f'{n}）' for n in range(1,12)],'eleven literal suffixes')
    coverage=j(JOB/'reading-coverage.json');ck(coverage['complete_records_actually_read']==len(ev)==388,'source coverage')
    if (JOB/'handoff-locks.json').exists():
        for r in j(JOB/'handoff-locks.json')['outputs']: ck(sha((JOB/r['path']).read_bytes())==r['sha256'],'frozen output '+r['path'])
    return {'status':'passed' if not failures else 'failed','counter_task_id':CID,'read_only':True,'scope':'bounded integrity, exact deltas, current source and review linkage only; not literary acceptance or formal novel_pipeline M3 QA','input_files_checked':len(audit['files']),'producer_outputs_checked':len(lock['outputs']),'package_replacements':36,'adjacent_interface_proposals':2,'source_records_checked':len(ev),'paragraphs':coverage['paragraphs'],'headings':coverage['headings'],'sea_sun_paragraphs':10,'new_online_accesses':0,'failures':failures}

def freeze():
    assert not (JOB/'handoff-locks.json').exists(),'frozen'
    qa=verify(); assert qa['status']=='passed',qa
    dump('qa.json',qa)
    first=(JOB/'stdout.jsonl').read_bytes().splitlines(keepends=True)[0]
    excluded={'prompt.txt','request.json','stdout.jsonl','stderr.log','result.md','handoff-locks.json'}
    output=[]
    for p in sorted(JOB.rglob('*')):
        if not p.is_file() or p.name in excluded or p.name.startswith('request.json.') or '__pycache__' in p.parts: continue
        output.append(rec(p,JOB))
    h={'artifact_type':'bounded independent M3 allusions successor counter-review','counter_task_id':CID,'role':'counter-reviewer','stage':'M3','context_policy':'full-context','status':'completed','recommendation':'support CN-001 through CN-038 within exact scope and recorded conditions; qualified A still required','frozen':True,'accepted':False,'formal_acceptance':False,'frozen_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'identity_source':{'path':'stdout.jsonl','selector':'first thread.started only','event':json.loads(first),'first_line_bytes_sha256':sha(first),'includes_line_terminator':True,'host_log_not_frozen':True},'repository_root':ROOT.as_posix(),'job_directory':JOB.as_posix(),'path_base':'outputs relative to current job; input-audit/source references relative to repository root','reviewed_producer':{'task_id':j(P/'handoff-locks.json')['producer_task_id'],'directory':P.relative_to(ROOT).as_posix(),'handoff':rec(P/'handoff-locks.json'),'rework':rec(P/'rework.md'),'payload':rec(P/'replacement-payload.json'),'readable_diff':rec(P/'payload-diff.md'),'effective_views':rec(P/'effective-views.json')},'direct_dependencies':{'local_issue_adjudication':rec(ROOT/'data/nomenclature/batches/attempts/M3-allusions-20261007-local-issues/adjudication.md'),'original_producer_handoff':rec(BP/'handoff-locks.json'),'original_counter_handoff':rec(BC/'handoff-locks.json'),'adjacent_producer_handoff':rec(TP/'handoff-locks.json'),'adjacent_counter_handoff':rec(TC/'handoff-locks.json')},'source_locks':j(P/'handoff-locks.json')['source_locks'],'input_manifest':rec(JOB/'input-audit.json',JOB),'scope':{'issues':['R1','R2','R3','R4','R5','R6','R7','R8'],'package_row_replacements':36,'adjacent_interface_row_proposals':2,'exact_delta_recommendations':38,'actual_chinese_read_records':388,'paragraphs':qa['paragraphs'],'headings':qa['headings'],'whole_174_or_445_package_reaudited':False,'original_129_soul_uses_reaudited':False,'new_forms_registered':0},'substantive_review':rec(JOB/'counter-review.md',JOB),'per_delta_review':rec(JOB/'delta-review.json',JOB),'reading_scope':rec(JOB/'reading-scope.md',JOB),'checks':rec(JOB/'qa.json',JOB),'outputs':output,'necessary_downstream_limits':['1344 Chinese attachment remains separate unaccepted co chain; no in-flight draft read','670 source doubt remains separate; not translated as book title','CN-037/038 apply only against actual frozen bz/cg dependencies, not future revisions','rises interface support includes preserving local birth narrative and separate nine 生/one 升 ownership','Root/qualified real A must examine these exact P/C bytes; no acceptance or future subject signed','Formal projection and receipt QA remains root responsibility'],'constraints':{'writes_only_current_job':True,'root_source_tables_receipts_changed':False,'old_or_others_drafts_changed':False,'host_owned_files_changed':False,'helpers_spawned':0,'adjudicator_signed':False,'future_bytes_signed':False,'existing_english_novel_or_platform_catalogue_used':False,'new_online_accesses':0,'pilot_or_full_translation':False},'excluded_from_freeze':['host-owned prompt.txt/request.json and tmp variants/stdout.jsonl/stderr.log/result.md','runtime __pycache__','handoff self hash returned separately'],'stop_after_freeze':True}
    dump('handoff-locks.json',h)
    print(json.dumps({'frozen':True,'counter_task_id':CID,'handoff_sha256':sha((JOB/'handoff-locks.json').read_bytes()),'counter_review_sha256':sha((JOB/'counter-review.md').read_bytes()),'outputs':len(output)},ensure_ascii=False))

if __name__=='__main__':
    mode=sys.argv[1] if len(sys.argv)>1 else 'verify'
    if mode=='assemble': assemble()
    elif mode=='freeze': freeze()
    else:
        report=verify();print(json.dumps(report,ensure_ascii=False,indent=2));sys.exit(report['status']!='passed')
