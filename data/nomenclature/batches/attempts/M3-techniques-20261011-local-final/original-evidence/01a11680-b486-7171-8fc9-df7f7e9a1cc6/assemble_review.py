"""Assemble this C's human-authored review records; never install project data."""
import csv
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
import review_tools as t

ME = '01a11680-b486-7171-8fc9-df7f7e9a1cc6'
PRODUCER = '01a1166a-4658-7b00-a0fc-8cd9ed2be65a'
PHASH = '424A4C34E093AEB61AE3108BD8296B27A0C1A17424DEF6DD7C381B72367AAB58'
CG = t.ROOT/'build/cli-construction/m3-techniques-changzun-counters-20261007-cg/job-01'
CK = t.ROOT/'build/cli-construction/m3-counterwalker-bead-interface-20261007-ck/job-01'
ROOT_A = t.ROOT/'data/nomenclature/batches/attempts/M3-techniques-20261007-local-issues/adjudication.md'

# These dispositions are authored by this C after the displayed source readings.
# No deterministic rule is being used to decide literary acceptability.
NOTES = {
'R5-N232':('119P22–24;125P55–59,77–81;153P15–19,96–99;168P22–34','体系与一法分层，真法、末支及人物已会／设想未会仍由当地语句决定；不补五员。'),
'R5-N576':('551P11–16','九层炼体与删三传六有明文；stages表层级而非修者或施用次数。'),
'R5-N726':('735P13–25;740P16–26;1174P6–26;1209P16–22;1388–1389;1436;1684–1704（精确段见附卷）','四类、已会程度、局部组合及后期多次具现相分；不由复数中心推所有禁制只有四种。'),
'R5-N921':('1071–1095;1113P48–52;1142P29–33;1180P19–23（精确段见附卷）','第一变是成员；九图腾、九封、觉醒非同一计数；不凭名补外形变化，也不删后文真实化火／显形。'),
'R5-N1223':('1527P38–50','三印体系、第一施印及疯子忘第三令有别；回忆改口不变成可靠传授权限。'),
'R5-N1361':('1867P37–52;1875P26–30,34–38','同一枪黑白灰递变及后来再施均可消费；九枪只是假设，不改成三件常驻器物。'),
'R5-N1613':('1262P14–18;1306P13–17;1553P39–43;1572P18–24','Six Ways and Three Levels保两层而非九同级；识别／贬评／模仿分别保人物声源。'),
'R5-N1629':('1455P9–16','总称三道而当次只开星门，门光相撞后散；不推三门齐出或通行。'),
'R5-N1685':('1409P20–51;1410P7–11','共享语法与完整九灭呼令联结成立；九步一程、前三成员与整体回指分开。'),
'R5-N1723':('369#heading;371P5–14;374P9–13','上位三法与各自下属法层级不混；集合表层不另创三个体系。'),
'R5-N2666':('795P33–50','七符／七诀／七机会由原文明定一对一，实际六崩屈服；计数例外保留。'),
'R5-N2905':('740P1–18,22–26;741P8–12','第四改环境、第三蜃幻分别有声源与场面；不补其余六名。'),
'R5-N3011':('1534P13–20','第七仅疯子论哥哥的摸索程度，拒传和誓道不删；不转为王林习得。'),
'R5-N3134':('1069P37–57;1070P14–32','题序天地灵、实际灵地天分开；四宗变体和一宗单开第三重不数成十二同级式。'),
'R5-F92':('1262P14–18','Immortal Arts保完整表层；题名整体与真实成员数有明示中心和语境。'),
'R5-F93':('1262P16','Three-Level Arts保内部层级与水道子条件句；不补未知三重成员。'),
'R5-F94':('1262P16;1306P15–17','Six-Way Arts只本体系内部称形，不把雷之六道、本源六道等命中挂入。'),
'R5-F95':('1553P39–43;1572P18–24','白凡倒序长称保持Three Levels and Six Ways；清水识别与王林不娴熟各保原位。'),
'R5-F155':('371P7–10;374P9–13','Three Soul-Refinement Methods为同三法集合表层，复数成员规则不另造平行传承。'),
'R5-F540':('1072P7–9;1113P48–52','Art是单数中心，内嵌Transformations不改变主谓数；具体火遁效果沿原文。'),
'R5-F541':('1072P7–9及1077–1180相关段','Nine Mysterious Transformations是受限省称；不把九封、血脉九玄、土阵第二变纳入。'),
'R1-F131':('1409P42–50;1410P7–11','破空合呼全句、九步及末掌俱在；与破天同场表层竞争不校源，不新术。'),
'R2-N3172':('1512P8–34','三条完整英语保施者后人身份、祭自身生机、召术、各自受事与末令。'),
'R2-F507':('1512P18,22,24–29','sealing表过程，three seals表三个具现封印；不强造three sealings或改族名。'),
'R4-F77':('823P18–26','次序目耳息神念明证第四闭神，第五闭念；只修说明，不签元神根。'),
'R4-N1643':('1474P1–7','阵禁八方为第三外围封命，合出光幕不分别拆配全部层数。'),
'R4-F118':('25P30–33;26P1–8;1572P18–24;NOM-000065锁定表行','排除对象为NOM-000065 Earth-Splitting Art；白凡Earth-Rending Art当场模仿未悟，不能并术。'),
'R6-N743':('1252P25–42','明确当地单魂受纳的句法及对应完整口诀，主名不改；奉天术理仍不详。'),
'R5-M-profile':('上述14项及其forms','取消无条件固定单数；明示system/set与真实成员数分层；stages非次数，Method/Way仅实际有尾词时适用。'),
'R1-bl305':('1409P20–51','只替九灭片段并补实际消费，保同一旧行香火／一叶术；不再留步数待核。'),
'R2-bl331':('1512P8–34','只替三封片段，施者生机和受封元力／生机／肉身之力分明；同一行其它法不受签。'),
'R6-bl273':('1252P25–42','单数Soul、显化I及分宾语有当地依据且损失已说明；不覆盖同一行R3逆行旧案及其它术。'),
'local-call-routing':('P正文、usage-map全部9条完整引语及R5规则','指向实际已存完整呼令和共享例外，未新创章译；该路由不接受R3或其余整包。'),
}

def identity(path):
    line=path.read_bytes().splitlines()[0]
    return {'path':path.relative_to(t.ROOT).as_posix(),'selector':'first line, excluding CR/LF only','sha256':hashlib.sha256(line).hexdigest().upper(),'event':json.loads(line)}

def check_record(record):
    path=t.ROOT/record['path']
    assert t.digest(path)==record['sha256'],record['path']

def build():
    assert not (t.JOB/'handoff-locks.json').exists()
    now=datetime.now(timezone.utc).isoformat()
    own=identity(t.JOB/'stdout.jsonl');pi=identity(t.P/'stdout.jsonl')
    assert own['event']=={'type':'thread.started','thread_id':ME}
    assert pi['event']=={'type':'thread.started','thread_id':PRODUCER} and ME!=PRODUCER
    assert t.digest(t.P/'handoff-locks.json')==PHASH
    ph=t.readjson(t.P/'handoff-locks.json')
    for row in ph['outputs']:check_record(row)
    assert pi['sha256']==ph['identity_evidence']['sha256']
    check_record(ph['root_adjudication_input'])
    for path,sha in ph['source_binding'].items():assert t.digest(t.ROOT/path)==sha,path
    snap=t.readjson(t.ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json')
    assert snap['chinese_projection_sha256']==ph['chinese_projection_inherited']
    assert snap['source_critical_sha256']==ph['source_binding']['build/zh-critical.txt']
    for row in ph['parent_literary_chain'].values():check_record(row)
    pm=t.readjson(t.P/'input-manifest.json')
    # Only P's locked dependencies actually used here are rehashed below.
    relevant={str(t.BZ/n) for n in ['producer.md','use-rules.md','selections.tsv','forms.tsv','discovered-surfaces.tsv','n2-sources.md','resume-input-locks.json']}
    relevant|={str(t.BL/n) for n in ['producer.md','n2-sources.md']}
    relevant|={str(CG/'counter-review.md'),str(CK/'exact-deltas.json')}
    for row in pm['inputs']:
        if str(t.ROOT/row['path']) in relevant:check_record(row)
    blm=t.readjson(t.BZ/'resume-input-locks.json')
    nav_names={'candidate-passages.jsonl','supplement-passages.jsonl','supplement-overlaps.jsonl','supplement-queries.json'}
    for row in blm['inherited_outputs']:
        if Path(row['path']).name in nav_names:check_record(row)

    ds=t.readjson(t.P/'exact-deltas.json')['deltas']
    assert len(ds)==33 and {x['delta_id'] for x in ds}==set(NOTES)
    delta_checks=[]
    for d in ds:
        path=t.ROOT/d['input_path'];assert t.digest(path)==d['input_sha256']
        lines=path.read_text(encoding='utf-8').splitlines();line=lines[d['line']-1]
        assert line==d['before_line'] and line.count(d['old'])==1
        assert line.replace(d['old'],d['new'],1)==d['after_line']
        if 'field' in d['selector']:
            headers=lines[0].split('\t');index=headers.index(d['selector']['field'])
            before=line.split('\t');after=d['after_line'].split('\t')
            assert len(before)==len(after)==len(headers)
            assert before[index]==d['old'] and after[index]==d['new']
            assert all(a==b for i,(a,b) in enumerate(zip(before,after)) if i!=index)
            assert d['selector']['key']==before[0]
        delta_checks.append({'delta_id':d['delta_id'],'exact_locator':True,'unchanged_outside_declared_field_or_fragment':True})
    ck=t.readjson(CK/'exact-deltas.json')
    composition=[]
    for cd in ck['deltas']:
        shared=[d for d in ds if cd['input_path']==d['input_path']]
        if shared:
            origin=(t.ROOT/cd['input_path']).read_text(encoding='utf-8').splitlines()
            assert origin[cd['line']-1]==cd['before_line']
            assert cd['before_line'].replace(cd['before'],cd['after'],1)==cd['after_line']
            assert t.digest(t.ROOT/cd['input_path'])==cd['input_sha256']
            composition.append({'ck_delta':cd['delta_id'],'cr_deltas':[d['delta_id'] for d in shared],'path':cd['input_path'],'all_on_distinct_locked_original_lines':all(cd['line']!=d['line'] for d in shared),'method':'Original immutable line coordinates checked; no successor installed. No same-line overlaps found in these actual bytes.'})
        for d in ds:
            if cd['input_path']==d['input_path'] and cd['line']==d['line']:
                old=cd['before'];new=cd['after'];base=d['before_line']
                assert base.count(old)==1
                left=base.replace(old,new,1).replace(d['old'],d['new'],1)
                right=base.replace(d['old'],d['new'],1).replace(old,new,1)
                assert left==right and d['new'] in left and new in left
                composition.append({'ck_delta':cd['delta_id'],'cr_delta':d['delta_id'],'same_line_disjoint_fragments_commute':True})
    u=t.readjson(t.P/'usage-map.json');ptext=(t.P/'producer.md').read_text(encoding='utf-8')
    by=t.paragraphs();critical_lines=set((t.ROOT/'build/zh-critical.txt').read_text(encoding='utf-8').splitlines())
    utterances=u['R1']['utterances']+u['R2']['utterances']+u['R6']['utterances']
    assert len(utterances)==9 and len(u['R1']['components'])==9
    for x in utterances:
        assert x['zh_quote'] in by[x['anchor']]['zh_critical']
        assert x['english'] in ptext
    for x in u['R1']['components']:assert x['english'] in ptext
    assert {x['item_id'] for x in u['R5']['items']}==t.R5_IDS
    assert len(u['R5']['linked_forms'])==8

    base=t.readjson(t.P/'source-evidence.json')['paragraphs']
    for row in base:
        for key,value in row.items():assert by[row['paragraph_id']][key]==value
    nav=t.navigation();extra=t.extra_rows()
    allids={x['paragraph_id'] for x in base}|(set(nav)&set(by))|t.context_ids()
    evidence=[]
    for a in sorted(allids):
        x=by[a];assert x['zh_critical'] in critical_lines
        assert hashlib.sha256(x['zh_critical'].encode()).hexdigest().upper()==x['critical_sha256']
        evidence.append({k:x[k] for k in ['paragraph_id','source_unit_id','ordinal','source_line','zh_critical','critical_sha256','patch_ids']})
    headings=[x for a,x in nav.items() if a not in by]
    for x in headings:assert x['text'] in critical_lines
    t.writejson('source-evidence.json',{'counter_reviewer_task_id':ME,'source_binding':ph['source_binding'],'paragraph_count':len(evidence),'paragraphs':evidence,'headings':headings,'limits':'All displayed and read by C; includes contextual and outside-scope navigation paragraphs, not a count of naming uses.'})

    true_extra=set(t.CONTEXT_INDICES)-{86,122}|{21,201}
    true_extra_anchors={extra[i]['anchor'] for i in true_extra}
    baseids={x['paragraph_id'] for x in base}
    usage=[]
    for a,row in sorted(nav.items()):
        relevant_use=a in baseids or a in true_extra_anchors
        owners=set(i for h in row['hits'] for i in h['item_ids'] if i in t.R5_IDS) if relevant_use else set()
        if a.startswith('SU-001867-'):owners.discard('NOM-000921')
        if a in ['SU-001070-P0018','SU-001070-P0030']:owners={'NOM-003134'}
        if a=='SU-001389-P0003':owners.discard('NOM-001613')
        if relevant_use:
            reason='本处体系／成员／回指按C正文对应对象判断；不从原导航机器命中推身份。'
        elif a in ['SU-001194-P0041','SU-001363-P0035']:
            reason='泛朱雀第三／第四变不据序数字串改挂九玄；保继承身份边界，不作新中文归并。'
        elif '九玄' in row['text']:
            reason='九玄血脉／血力不是本次朱雀九玄变称名；保既有排除，不外推文化结论。'
        elif a=='SU-001720-P0038':
            reason='当地土阵第二变，不是朱雀九玄或七彩三变成员。'
        else:
            reason='六道／三重数词或其他系统的局部导航命中，不受本次白凡复数规则消费；不重开该对象研究。'
        usage.append({'anchor':a,'raw_hits':row['hits'],'c_r5_applicable_item_ids':sorted(owners),'disposition':'supports-CR-R5-with-existing-local-limits' if relevant_use else 'outside-this-R5-use-scope','reason':reason})
    t.writejson('usage-review.json',{'counter_reviewer_task_id':ME,'method':'C read all bounded inherited navigation matches and selected continuous source windows; memberships explicitly authored after reading, not mechanically accepted.','navigation_rows':len(usage),'r5_applicable_rows':sum(bool(x['c_r5_applicable_item_ids']) for x in usage),'r5_navigation_review':usage,'new_call_reviews':[{'use_id':x['use_id'],'anchor':x['anchor'],'english_exactly_reviewed':x['english'],'c_opinion':'support-as-submitted; see counter-review R1/R2/R6','accepted':False} for x in utterances],'scope_limit':'Source context includes additional member references and 168P30 local shortened reference; this navigation table is not a new formal forms registry or unlimited full-book census.'})
    with (t.JOB/'delta-review.tsv').open('w',encoding='utf-8',newline='') as f:
        w=csv.writer(f,delimiter='\t',lineterminator='\n')
        w.writerow(['delta_id','review_of_exact_deltas_sha256','c_opinion','source_or_dependency_scope','reason','task_id'])
        for d in ds:
            anchors,reason=NOTES[d['delta_id']]
            w.writerow([d['delta_id'],t.digest(t.P/'exact-deltas.json'),'support-as-submitted-not-A',anchors,reason,ME])

    def input_entry(path,scope):
        return {'path':path.relative_to(t.ROOT).as_posix(),'sha256':t.digest(path),'read_scope':scope}
    inputs=[input_entry(t.ROOT/'AGENTS.md','全文亲读；使用宿主给定当前执行入口，不重读continuation历史。'),input_entry(t.ROOT/'data/governance/schema.md','全文亲读身份和P/C/A契约。'),input_entry(ROOT_A,'全文亲读指定根局部裁定。')]
    for name in ['handoff-locks.json','producer.md','exact-deltas.json','usage-map.json','source-evidence.json','input-manifest.json','identity-evidence.json','qa-report.json']:
        scope='全文实质亲读。' if name in ['producer.md','exact-deltas.json','usage-map.json','source-evidence.json'] else '锁、元数据或QA完整解析核验；不把所引全部材料算亲读。'
        inputs.append(input_entry(t.P/name,scope))
    inputs.append(input_entry(t.P/'build_local.py','仅输出锁验证；未执行、未据此代理文学审读。'))
    for path in ph['source_binding']:
        inputs.append(input_entry(t.ROOT/path,'核全文件锁；仅source-evidence列出的段／题名亲读，M2只核源锁及projection字段并继承现行接受。'))
    for name in ['producer.md','use-rules.md','selections.tsv','forms.tsv','discovered-surfaces.tsv','n2-sources.md','resume-input-locks.json','handoff-locks.json']:
        scopes={'producer.md':'亲读1–28及39、47等有关有效层级、M画像、接口与完成边界；不全篇新审。','use-rules.md':'亲读1–28、40、58与本单相关命令、复数、接口规则。','selections.tsv':'逐差分对应17行及NOM-000065行；其余仅解析。','forms.tsv':'逐差分对应11行，其余仅解析。','discovered-surfaces.tsv':'本单三条成员／省称规则亲读，其余仅定位。','n2-sources.md':'全文本地记录亲读；没有新外访。','resume-input-locks.json':'继承输出的锁列表解析，导航文件核锁；不消费全包内容。','handoff-locks.json':'锁列表解析及直接依赖验证。'}
        inputs.append(input_entry(t.BZ/name,scopes[name]))
    inputs.append(input_entry(t.BL/'producer.md','本单确切相关行亲读：21,31,39,79,99,143,147,181,183,193,195,201,239,241,273,279,305,317,331,337,339,351,411,433,463,473,475,477,533,535,546,555；其余继承。'))
    inputs.append(input_entry(t.BL/'n2-sources.md','全文本地记录亲读；原访问日、接触层级和失败照录，不新外访。'))
    for name in sorted(nav_names):inputs.append(input_entry(t.BL/name,'只提取14项有限导航；candidate/supplement/overlap合计254去重条均展示亲读，queries仅核锁和定位。'))
    inputs.append(input_entry(CG/'counter-review.md','全文亲读旧C及其R1–R6；不当本轮P的审查。'))
    inputs.append(input_entry(CG/'handoff-locks.json','仅指定旧C交接锁验证，不重审旧附卷。'))
    inputs.append(input_entry(CK/'handoff-locks.json','仅未接受R3接口的指定锁验证；没有消费cq在途。'))
    inputs.append(input_entry(CK/'exact-deltas.json','仅结构解析和同文件／同一行局部差分只读组合验证，不是R3文学C。'))
    t.writejson('identity-evidence.json',own)
    t.writejson('input-manifest.json',{'counter_reviewer_task_id':ME,'producer_task_id':PRODUCER,'stage':'M3','created_at':now,'inputs':inputs,'identity':own,'producer_identity':pi,'source_binding':ph['source_binding'],'chinese_projection_inherited':ph['chinese_projection_inherited'],'host_entry':'User-supplied current execution section consumed verbatim; no continuation history read.','direct_read_counts':{'p_source_paragraphs':len(base),'r5_navigation_unique_rows':len(nav),'additional_navigation_paragraphs':len(set(nav)&set(by)-baseids),'additional_navigation_headings':len(headings),'context_additional_paragraphs':len(t.context_unread()),'total_unique_chinese_paragraphs':len(evidence)},'inherited_not_reread':'Original 445-wide bz→bl reasoning and cg positive findings outside these deltas, original identities and unaccepted whole-package state retained.','runtime_metadata':'Only thread.started first lines are locked. Own request was inspected for requested model metadata but is host-mutable and excluded from canonical input; stdout/stderr/result/prompt/request are never rewritten.','external_access':'No new external visit. bl/bz local N2 records read in full; original 2026-10-07 dates and direct/index/failed tiers retained.','no_new_chinese_root_or_form_registration':True})
    t.writejson('qa-report.json',{'counter_reviewer_task_id':ME,'checked_at':now,'status':'bounded-read-only-checks-pass','p_handoff_sha256':PHASH,'p_outputs_verified':len(ph['outputs']),'identity_pairwise_distinct':True,'source_bindings_verified':ph['source_binding'],'projection_check':'snapshot field only; not regenerated','deltas':delta_checks,'delta_counts':{'total':33,'selection_fields':17,'form_fields':11,'other_fragments':5},'r3_shared_file_composition_only':composition,'complete_utterances_verified':9,'nine_annihilation_components_verified':9,'r5_items_verified':14,'r5_forms_verified':8,'source_paragraphs_verified':len(evidence),'heading_texts_verified':len(headings),'canonical_input_files':len(inputs),'formal_pipeline_run':False,'formal_table_or_receipt_written':False,'literary_acceptance':False,'limitations':['Hashes and counts are not literary acceptance.','No installation or corpus transformation; no root pipeline generation.','R3, cultural root chains and the 445 whole package are not accepted here.','Old mutable runtime metadata discrepancies are not repaired.']})
    print(json.dumps({'paragraphs':len(evidence),'headings':len(headings),'navigation_rows':len(nav),'applicable_rows':sum(bool(x['c_r5_applicable_item_ids']) for x in usage),'context_extra':len(t.context_unread()),'inputs':len(inputs),'delta_checks':len(delta_checks),'composition':composition},ensure_ascii=False))

def freeze():
    assert not (t.JOB/'handoff-locks.json').exists()
    manifest=t.readjson(t.JOB/'input-manifest.json')
    for row in manifest['inputs']:check_record(row)
    for row in [manifest['identity'],manifest['producer_identity']]:
        assert identity(t.ROOT/row['path'])==row
    assert t.digest(t.P/'handoff-locks.json')==PHASH
    rows=list(csv.DictReader((t.JOB/'delta-review.tsv').open(encoding='utf-8'),delimiter='\t'))
    assert len(rows)==33 and {x['delta_id'] for x in rows}==set(NOTES)
    assert all(x['task_id']==ME and x['c_opinion']=='support-as-submitted-not-A' for x in rows)
    names=['counter-review.md','delta-review.tsv','reading-log.md','usage-review.json','source-evidence.json','input-manifest.json','identity-evidence.json','qa-report.json','review_tools.py','assemble_review.py']
    outputs=[]
    for name in names:
        path=t.JOB/name;assert path.exists() and path.stat().st_size>0
        outputs.append({'path':path.relative_to(t.ROOT).as_posix(),'sha256':t.digest(path),'bytes':path.stat().st_size})
    handoff={'artifact_type':'bounded-independent-bilingual-counter-review','counter_reviewer_task_id':ME,'producer_task_id':PRODUCER,'role':'counter-reviewer','stage':'M3','status':'completed','frozen':True,'accepted':False,'frozen_at':datetime.now(timezone.utc).isoformat(),'path_base':t.ROOT.as_posix(),'identity_evidence':manifest['identity'],'canonical_input_manifest':next(x for x in outputs if x['path'].endswith('/input-manifest.json')),'review_of':{'path':(t.P/'handoff-locks.json').relative_to(t.ROOT).as_posix(),'sha256':PHASH,'substantive_files':[x for x in t.readjson(t.P/'handoff-locks.json')['outputs'] if Path(x['path']).name in ['producer.md','exact-deltas.json','usage-map.json','source-evidence.json']]},'source_binding':manifest['source_binding'],'chinese_projection_inherited':manifest['chinese_projection_inherited'],'scope':{'repairs':['R1','R2','R4','R5','R6'],'exact_delta_ids':list(NOTES),'delta_count':33,'c_recommendation':'support-as-submitted-to-eligible-A; not accepted','R3':'Excluded from literary C; ck/cq separate unaccepted chain.','original_445':'Only valid inherited unaffected judgments; whole package not newly reviewed or accepted.','cultural_dependencies':'元神根与鬼魂幻人中文另链，未预签。'},'outputs':outputs,'required_next':'Eligible distinct A reads this locked C and locked P, records explicit disposition; main task alone installs and writes formal receipts/QA.','formal_subject_signed':False,'formal_receipt_written':False,'stop':'Frozen; no further edits by this C. No M4/TP5, pilot or full translation, publish or push.','self_hash':'Not embedded; actual handoff hash reported after file creation.'}
    t.writejson('handoff-locks.json',handoff)
    print('FROZEN handoff SHA256',t.digest(t.JOB/'handoff-locks.json'))

if __name__=='__main__':
    if sys.argv[1]=='build':build()
    elif sys.argv[1]=='freeze':freeze()
    else:raise ValueError('build or freeze required')
