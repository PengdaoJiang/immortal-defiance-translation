"""Serialize the A-authored dispositions and evidence locks inside this job only.

This is not a naming transformer or official pipeline. Literary reasons below
were decided by A and are also written in the readable adjudication.
"""
import hashlib
import json
from pathlib import Path

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
P = ROOT / 'build/cli-construction/m3-realm-counter-spirit-interfaces-20261011-du/job-02'
C = ROOT / 'build/cli-construction/m3-five-ready-adjudications-spirit-counter-20261011-dz/job-06'
AID = '01a129c6-47ae-7911-b856-a26e03219d9c'
PID = '01a129a3-ce10-7cb3-948a-9fa53f9308f3'
CID = '01a129b9-00ad-7991-bf02-e00e8fc263bb'

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest().upper()

def obj(p):
    return json.loads(p.read_text(encoding='utf-8'))

def put(name, data):
    assert not (JOB / 'handoff-locks.json').exists(), 'Already frozen'
    p = (JOB / name).resolve()
    assert p.parent == JOB
    p.write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n', encoding='utf-8', newline='\n')

SCOPES = {
    'agents': '全文实读当前AGENTS；旧版本仅沿C恢复副本核哈希及已读差分，不重读P日志。',
    'receipt_contract': '全文实读。',
    'governance': '全文实读。',
    'critical': '完整字节核验；正文新读由P锁窗和同版本段表供给，非全书。',
    'paragraphs': '完整字节核验；642锁窗全文新读后逐段原字/hash复核，其余只机械扫描定位。',
    'items': 'NOM-001246完整行实读；其余仅文件字节核验。',
    'm2': '字节及已裁版本继承，不重审M2。',
    'cultural_A': '全文实读，实际继承元神U4、身神魂、气力、外源及责任界限；不重裁206。',
    'CU_root_P': '1—13、30、50实读；最终元神、气力及组合责任。',
    'BZ_P': '31—57实读；魂神肉身及跨包提案。',
    'BZ_uses': '21、114、122、124、129、131、135、144、159、177、183完整实读；其余沿母根A。',
    'BZ_sources': '1—15实读；只读本地来源记录，未外访。',
    'DD_uses': '35—49实读；U4及气力。',
    'DD_sources': '1—27实读；E2实质及来源层级。',
    'species_AC': '177/185完整旧行在P精确载荷中实读，与旧文件行/span核同；不重审全稿。',
    'species_AY': '1—20、57—59、108—113实读；有效优先关系及相关场景。',
    'species_choices': '1—15、60—85实读；明确消费顺序、主选继承。',
    'species_base_choices': '30—37实读；631完整行及邻项界线。',
    'species_C': '29—35实读；631完整意见。',
    'species_C_main': '1—31、47—74实读；其余沿原A，未重审106。',
    'abilities_AY': '1—32实读；29为精确载体。',
    'abilities_AF': '250—259、455—463、675—690实读；定向查询P已报告的primal spirit又读704、807、827，末两行仅作范围外接口定位。',
    'abilities_C': '1—81全文实读；12—30首次截断后单独补读；不重新审171项。',
    'abilities_C_uses': '1—48实读；本案意识、融天地及用法继承意见。',
    'abilities_C_items': '74完整2293意见实读。',
    'artifacts_W': '619、623、632完整实读；632另随P载荷核同，不消费废弃第十一批。',
    'artifacts_AY': '87、105—109、136、179、304、334完整实读；本案四器与来源层级。',
    'artifacts_C': '1—7、54、66、69—79、82、102、114、122完整实读；本案器物组、U1及责任范围。',
    'artifacts_C_sources': '1—7、29—34实读；元神专业构件证据沿原实际访问，不外访。',
}
for key in ['species_A','species_local_A','species_zh_A','ji_A','abilities_A','abilities_local_A','artifacts_A','artifacts_local_A','counterwalker_A','artifacts_zh_partial_A','artifacts_zh_remaining_A','brush_A']:
    SCOPES[key] = '全文实读；仅确认本案继承/覆盖范围和未决，不重裁其已成立部分。力量complete第5—11行显示截断后单独补读。'

OP_REASONS = {
    'S1': '702肉身先毁而元神成龙携物逃；主体、形态、太古修饰及神识另根分别成立。',
    'S2': '753已非人形、754身体另坐、755散雷再聚和不同属主支持展开同位结构；now只限当地已变状态。',
    'F1': '756感受与实际元力融合分主语，775—778借体老者与王林各有元神；只更换AY29末槽，保初次成功、重试未成、代价及788撞壁。',
    'H1': '1457尸脂与诸尸元神融合成火，their和复数spirits均有先行对象；保corpse-fat和头顶火的位置与残酷物相。',
    'H2': '准确记录P提交时母根已裁而组合待C/A的状态；采用历史说明字节，不能充正式表状态或回写旧稿。',
    'R1': '1620裂缝出环、封王林及1621逐渐收服连续明确，旧仙妃眉心来处错误；当前中文首见notes正确无需随改。',
    'R2': '1620额头、元神、魂三层受事均王林，her错换人物，采用his；保回顾时态、三层及尚能行动的限度。',
}
I_REASONS = {
    'I1':'primordial指太古雷龙，保主名且不泛化其它雷形。',
    'I2':'器名及单复数继承；四、五、余二为各场明数，剑气与实剑不混。',
    'I3':'眼前四投影、凌天候领属明确，only/his/projections全留。',
    'I4':'器名继承而初识仍黄晶；晶与入晶分神不是同一人格。',
    'I5':'完整三线索及胡娟转述可承原节奏；本接口只承元神构件，不另裁地名人物根或保证已能开阵。',
    'I6':'器名、三层封印及单件环继承；仅R1/R2覆盖来处及所属错误。',
    'I7':'朴素小写通称与单复数、领属保尸体器化，不成活人灯或灯罩形制。',
    'I8':'In the vision保记忆画面时间，burned on不认证永远不灭或现实实耗同等岁月。',
    'I9':'保术名和动作构式，识名与未全掌握有当地声源，不收所有普通融天地。',
    'I10':'只保天地/身体前缀，末槽由F1采用新根，不整行恢复旧根或改world。',
}

def main():
    assert not (JOB / 'handoff-locks.json').exists(), 'Already frozen'
    payload = obj(P/'precise-deltas.json')
    opinions = obj(C/'operation-dispositions.json')
    assert [x['reviewed_operation'] for x in opinions['operations']] == payload['operations']
    assert [x['reviewed_record'] for x in opinions['inheritance']] == payload['same_byte_or_structural_inheritance']
    excluded = [
        {'id':'X1','scope':'太古雷龙primordial；702P50、756P25、788P53神识','disposition':'retain-outside-root-replacement','reason':'太古修饰与神识不同于元神，已有根保留。'},
        {'id':'X2','scope':'753、756、774、775—778窗内元力/元气/仙力及既裁仙元','disposition':'retain-distinct-roots','reason':'primal power、original qi、immortal power/essence不被spirit批换；实际转换保源。'},
        {'id':'X3','scope':'825/904/1260/1620身神魂与神念、剑气、兽魂','disposition':'retain-local-distinctions','reason':'三层效果分别；局部交称仍可，不建固定全书解剖学。'},
        {'id':'X4','scope':'普通融天地与道融天地2293；比拟/条件/人物声源','disposition':'no-extra-naming-use','reason':'F1限指定AY29名词槽，不把普通行为挂专术。'},
        {'id':'X5','scope':'SU-000457-P0005—P0007','disposition':'exclude-from-NOM-001633','reason':'花船灯火夜景的词界，不具尸油元神器物语境；保现字。'},
        {'id':'X6','scope':'SU-000944-P0033、SU-001045-P0014','disposition':'preserve-source-local-sword-reference-only','reason':'元神之间按连续剑指代读；不校字，不立FORM，不建立全局替换。'},
        {'id':'X7','scope':'另一雨晶3150、雨之仙剑、其它灯类、外围尸体','disposition':'do-not-merge','reason':'同晶/剑/灯字头不合身份；本案原有限排除沿原链，不另做穷尽检查。'},
        {'id':'X8','scope':'I5中的人物/地点总根及其它同线span','disposition':'interface-preview-only','reason':'按其独立有效裁定接合，不能用本预览整句恢复他包旧值。'},
        {'id':'X9','scope':'DP/DQ及未见的其它包后继；旧隔离载体','disposition':'outside-this-A','reason':'未读取/未代签；不借本案改全局根。'},
        {'id':'X10','scope':'H2交稿状态及source_line_exact内邻文/历史进度','disposition':'historical-context-not-installable-whole-row','reason':'仅七个精确span为操作；十继承无空改；历史待审字节保原状。'},
    ]
    af = ROOT/'build/cli-construction/m3-abilities-formations-complete-producer-20261007-af/job-01/producer.md'
    lines = af.read_text(encoding='utf-8').splitlines()
    refs=[]
    for number, anchor, phrase in [(827,'1478','a strand of consciousness drawn from her primal spirit'),(807,'1628','his consciousness condensed into the form of his primal spirit')]:
        line = lines[number-1]
        assert phrase in line
        refs.append({'source_path':af.relative_to(ROOT).as_posix(),'source_sha256':sha(af),'line_1based':number,'source_line_sha256_utf8_no_eol':hashlib.sha256(line.encode()).hexdigest().upper(),'source_line_exact':line,'exact_phrase':phrase,'chapter_reference':anchor,'A_disposition':'outside-scope-coordinate-existing-successor-not-adjudicated-here','reason':'若该构式原样作为最终英语消费，元神根将与文化A不同；本份不裁替换、不判断其它独立A完成状态、不创建新链。'})
    put('adoption-index.json',{
        'stage':'M3','adjudicator_task_id':AID,'producer_task_id':PID,'counter_reviewer_task_id':CID,
        'context_policy':'full-context','literary_disposition':'accepted-bounded-exact-current-bytes',
        'formal_receipt_or_installation':False,'PROJECT_or_M3_acceptance':False,
        'immediate_C_review_sha256':sha(C/'review.md'),'P_producer_sha256':sha(P/'producer.md'),
        'P_payload_path':(P/'precise-deltas.json').relative_to(ROOT).as_posix(),'P_payload_sha256':sha(P/'precise-deltas.json'),
        'C_dispositions_sha256':sha(C/'operation-dispositions.json'),
        'operations':[{'op_id':x['op_id'],'exact_P_operation':x,'C_disposition':y['C_recommendation'],'A_disposition':'adopt-exact-span-with-all-use-limits','A_reason':OP_REASONS[x['op_id']],'readable_reasoning':'adjudication.md; use-adjudication.md'} for x,y in zip(payload['operations'],opinions['operations'])],
        'inheritance':[{'id':x['id'],'exact_P_record':x,'C_disposition':y['C_recommendation'],'A_disposition':'inherit-exact-record-with-bounded-use','A_reason':I_REASONS[x['id']]} for x,y in zip(payload['same_byte_or_structural_inheritance'],opinions['inheritance'])],
        'exclusions':excluded,'outside_scope_interface_locations':refs,
        'not_a_residual':{'source_path':af.relative_to(ROOT).as_posix(),'line_1based':704,'exact_phrase':'primal spiritual power','reason':'整个名词为原始灵力；子串命中不能决定元神义。'},
        'new_operations':[],'rework_required_within_this_scope':[],
        'use_limits_binding':{'P_use_decisions_sha256':sha(P/'use-decisions.md'),'P_effective_previews_sha256':sha(P/'effective-previews.md'),'C_use_review_sha256':sha(C/'use-review.md')},
        'limits':'Only reviewed seven spans and ten bounded inheritances; no whole-word replacement, source patch, official IDs/receipts, future subject, or new English candidate.'})
    inputs={}
    for r in obj(C/'input-locks.json')['inputs']:
        path=ROOT/r['path']
        scope=SCOPES.get(r['key'],'只核引用/字节并继承原责任，未声称全文文学阅读。')
        if r['key'].startswith('direct_P:'):
            name=path.name
            if name in ['producer.md','use-decisions.md','effective-previews.md','precise-deltas.json','reading-scope.md','qa.json','handoff-locks.json']:
                scope='全文实读。'
            elif name=='source-windows.jsonl':
                scope='642段zh_critical全文按五组显示实读；元数据机械复核。'
            elif name=='input-locks.json':
                scope='全文显示并读取依赖清单；文学阅读只限本A各文件声明。'
        assert sha(path)==r['sha256'], r['path']
        inputs[r['path']]={'key':r['key'],'path':r['path'],'sha256':sha(path),'bytes':path.stat().st_size,'A_actual_access_scope':scope}
    direct_scopes={
        'review.md':'全文实读。','use-review.md':'全文实读；另单独重显以排除聚合截断。',
        'operation-dispositions.json':'全部七操作/十继承及所有字段实读，并核P嵌入记录一致。',
        'reading-scope.md':'全文实读。','handoff.md':'全文实读。','handoff-locks.json':'全文实读且核直接引用。',
        'source-windows.jsonl':'机械核与P已新读642窗及当前段表同一记录；未重复显示相同正文。',
        'input-locks.json':'字段/实际访问范围结构化显示及机械读取；不把C声明当A阅读。',
        'agents-change.diff':'全文实读，行政调度变化沿C既成证据。',
        'verify_review.py':'全文代码实读，确认无--write为只读再执行。',
        'qa.json':'解析及只读复算853检查；不作为文学接受依据。',
        'read_inputs.py':'全文代码实读；只读调用其source/read显示。',
    }
    for path in [C/'handoff-locks.json',C/'output-locks.json',*[ROOT/r['path'] for r in obj(C/'handoff-locks.json')['outputs']]]:
        rel=path.relative_to(ROOT).as_posix()
        inputs[rel]={'key':'direct_C:'+path.name,'path':rel,'sha256':sha(path),'bytes':path.stat().st_size,'A_actual_access_scope':direct_scopes.get(path.name,'只核冻结字节/引用；未声称全文文学阅读。')}
    identity=[]
    for folder,role,tid in [(P,'producer',PID),(C,'counter-reviewer',CID),(JOB,'adjudicator',AID)]:
        with (folder/'stdout.jsonl').open(encoding='utf-8') as f:
            event=json.loads(f.readline())
        assert event=={'type':'thread.started','thread_id':tid}
        identity.append({'role':role,'path':(folder/'stdout.jsonl').relative_to(ROOT).as_posix(),'first_event':event,'whole_live_log_hashed':False})
    put('input-locks.json',{
        'adjudicator_task_id':AID,'stage':'M3','context_policy':'full-context','identity_sources':identity,
        'immediate_C_review_sha256':sha(C/'review.md'),'reviewed_P_payload_sha256':sha(P/'precise-deltas.json'),
        'current_entry':'Only host-provided current section consumed; continuation page/history not reread.',
        'known_historical_drift':{'file':'AGENTS.md','P_locked_sha256':'B4B7989FB8779EFD3008A0B6DFD43093FEB78C8E7F6A5B01F3CF648EC6D4DB8E','current_sha256':sha(ROOT/'AGENTS.md'),'C_recovered_old_path':(C/'agents-at-producer.md').relative_to(ROOT).as_posix(),'disposition':'Dispatch-only update already recorded by C; preserve old lock, no new literary payload.'},
        'inputs':list(inputs.values()),
        'receipt_registry_query':'Read-only exact search for this P/C task IDs and C review hash; no matching row when searched. Live registry not frozen here; no receipt allocated.',
        'reading_credit':'Full-file locks only establish exact dependencies. Prior full-book/external reading remains with original tasks.'})
    rows=[json.loads(s) for s in (P/'source-windows.jsonl').read_text(encoding='utf-8').splitlines()]
    put('read-anchors.json',{'adjudicator_task_id':AID,'source_id':'SRC-LOCAL-CRITICAL','local_read_date':'2026-10-11','source_windows_path':(P/'source-windows.jsonl').relative_to(ROOT).as_posix(),'source_windows_sha256':sha(P/'source-windows.jsonl'),'distinct_paragraphs':len(rows),'display_batches':[[702,753,754,755,756],[774,775,776,777,778,788],[623,624,630,937,943,944,957,958,1042,1045],[1006,1015,1049,1096,1102,1457,1460,457],[1619,1620,1621,1625,825,904,1260]],'paragraphs':[{'paragraph_id':x['paragraph_id'],'source_line':x['source_line'],'critical_sha256':x['critical_sha256']} for x in rows],'limits':'These 642 texts were actually newly read by A; no entire-book or 756–788 full-chapter rereading claim.'})
    groups={}
    for r in rows:
        groups.setdefault(r['source_unit_id'],[]).append(r['ordinal'])
    lines=['# 本 A 的实际阅读范围','',f'A `{AID}`，2026-10-11。','',
        '直接P/C主稿、逐用途、精确操作/继承和全部组合完整实读。上游文件实际行范围逐件见input-locks.json；哈希整份不等全文再读。必要A全文用于继承范围核对，不重开206/106/171/316。','',
        '以下642个不同中文段由P锁定source-windows经只读工具分五组全文显示并实读，没有正文截断；随后与当前正式段表逐记录核同。read-anchors.json逐锚绑定source_line/critical_sha256，不重复抄正文。','']
    for unit,nums in sorted(groups.items()):
        nums=sorted(nums); start=prev=nums[0]; spans=[]
        for n in nums[1:]:
            if n!=prev+1:
                spans.append((start,prev)); start=n
            prev=n
        spans.append((start,prev))
        lines.append('- '+unit+': '+', '.join(f'P{a:04d}—P{b:04d}' for a,b in spans))
    lines.extend(['','文学前件合并显示曾截断的abilities complete A第5—11行及BF C第12—30行已单独补齐；本案C逐用法另单独完整显示。未把截断或查询计数当读毕。','',
        '另定向读items的1246完整行，以及P已报告的AF807/827两个范围外构式和AF704子串误命中。后两构式仅定位主任务接口，不全局替换、不代DP/DQ裁定。','',
        '身份只取本A与本P/C各自首thread.started；除此未读日志。现行入口仅消费宿主摘文。没有外访，未用英语小说或平台目录；旧访问日期、失败/摘要/节选/未读全著限度均继承原署。','',
        '文化与三包其余有效全量阅读继承原链；756—788其它未变用法不声称本A逐段新读。本案源窗数量只是可复算读域，不是文学质量门槛。',''])
    (JOB/'reading-scope.md').write_text('\n'.join(lines),encoding='utf-8',newline='\n')
    print(json.dumps({'prepared':True,'inputs':len(inputs),'operations':7,'inheritances':10,'source_paragraphs':len(rows),'frozen':False}))

if __name__=='__main__':
    main()
