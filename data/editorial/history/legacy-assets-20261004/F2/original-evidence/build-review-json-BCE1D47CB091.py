"""Package this C's dispositions, not an English consumption view or a production edit."""
import hashlib
import json
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = Path('.')
P_PATH = ROOT / 'build/cli-construction/legacy-assets-F2-screen-20261004-a/job-01/edits.json'
P = json.loads(P_PATH.read_text(encoding='utf-8-sig'))
AUDIT = json.loads((JOB / 'audit-evidence.json').read_text(encoding='utf-8'))
TECH = json.loads((JOB / 'technical-checks.json').read_text(encoding='utf-8'))

def lock(name):
    return {'path': name, 'sha256': hashlib.sha256((JOB / name).read_bytes()).hexdigest().upper()}

def expand(value):
    prefix, spans = value.split(':')
    result = []
    for span in spans.split(','):
        ends = [int(x) for x in span.split('-')]
        result += [f'{prefix}-{i:06}' for i in range(ends[0], ends[-1] + 1)]
    return result

groups = []

def add(gid, pointer, disposition, reason, members, count, old=None, proposed=None, fields=None):
    groups.append({
        'group_id': gid, 'producer_pointer': pointer, 'disposition': disposition,
        'reason_zh': reason, 'record_ids': members, 'member_count': count,
        'columns': fields, 'old_value': old, 'producer_proposed_value': proposed,
        'final_action': 'retain_exact_frozen_history; no new read view; no new work obligation',
        'implementation_target': None, 'current_payload_rows_available': 0,
        'actual_changed_rows': 0, 'conditionally_adoptable_text_rows': 0,
        'new_value': old,
    })

ds = P['english_precedents']['dispositions']
add('F2-E01', '/english_precedents/dispositions/0', 'modify',
    '542是旧status=verified且source_id非空的记录数（395 analytical-equivalent、147 attested），不是本C重认证的学术事实。接受保持原记录、定位及来源日期；不接受把旧verified作为当前来源有效性或英文批准。50条负控包含在此数内。',
    ds[0]['record_ids'], 542, proposed=ds[0]['new_template'])
add('F2-E02', '/english_precedents/dispositions/1', 'modify',
    '1169条均无source_id，跨表同item_id+exact english_form全部一对一且目标均shortlisted。不能充当现行N2完成或阴性检索证明；无需为此搬表、另造视图或强制新N2批次。确切代码计数依赖另见F2-T01。',
    ds[1]['record_ids'], 1169, proposed=ds[1]['new_template'])
add('F2-E03', '/english_precedents/dispositions/2', 'reject',
    '拒绝将占位词清空并重新表述为本次已证无精确对应。50行属于30个历史对象、15个source_id，旧notes均标2026-08-26，locator含仅出版说明而无具体词条者；本C未外查也未重新确认检索范围。完整旧值、具体风险及日期留在历史；无现行写入目标。',
    ds[2]['record_ids'], 50, old='bounded professional negative control', proposed=ds[2]['new_template'], fields=['english_form'])
add('F2-E04', '/english_precedents/dispositions/3', 'modify',
    '此176处通用strengths没有逐项比较信息，可退出现行默认读写义务；但没有实际新写载荷可改，不造视图，不回写冻结表，不报176实际删改。',
    ds[3]['record_ids'], 176, old=ds[3]['old_selector']['strengths'], proposed=None, fields=['strengths'])

reason_overrides = {
    2: '仍保留逐次Check every use命令，不是消除旧任务负担；历史大小写提示不构成当前译名选择。',
    3: 'still controlled的旧族名认证与every occurrence命令不能带入当前；局部血脉/广义族力区别仅保历史。',
    4: 'controlled Tianniu owner string与词源表述不可在未重认证下成为现行约束。',
    5: 'adult-source是实际条件，保旧文字及其归属；此C不确认当下适用性，不另转写英文候选。',
    6: '有数字分组/听觉歧义提示，但controlled Seven-Hued family是旧名称权威；不转当前命令。',
    7: '保留的no longer in doubt仍重申旧根名权威；两旧候选的比较也不是本C新定名，拒绝改作现行指令。',
    8: '基础术法与特定显化区别有内容，原历史保留；不因清理批准当前身份断言。',
    9: '稀少复现/弱证据是历史证据限制，不能全称无内容；anchor-focused review旧追加义务退役，原限制不擦除。',
    10: '单例/稀少证据与强制审查混写；可退义务但不把旧观察删作无用流程。',
    11: '删去了稀疏证据条件而保留selected route评价，不能借文本精简转成现行认可。',
    13: '别称有效时段有意义，但N4 must test仍是旧具体指令；披露风险留历史，不新造分派。',
    19: '保同形不同对象NOM-000537及尊称/境界区别的历史指向，不在本次认可身份或批准全局替换。',
    20: '新值仍只命令按旧M2披露注复查，没有说明具体危险；无须转写为新待办。',
    21: '新值仍要求family-level counter-review；不应以删除前缀重建一个族级任务。',
    24: '尊称/境界提示可保历史；N4必须测试与旧M2断言不能自动变为现行任务。',
    25: '保阵法/地形两对象边界的旧具体提示，不据此重做或新裁身份。',
    26: '保望月生物解剖与月意象的历史区别，不批准现行译法。',
    27: '保资格过程、称号及组件境界/物件的历史区别，不重开关系网。',
    28: '保本体、死魂及衍生资源边界的历史提示，不扩对象史。',
    29: '保机构/交换材料的历史错并说明，不当作当前新修正。',
    30: '56行新值仍是通用Verify capitalization and exact owner linkage命令，不是56条有独立细节的研究成果；不建立待办。',
    39: '旧unresolved不能在M1已accepted时重新认定当前未决；也不能凭此C说历史问题已解决。原记录保留。',
    46: '旧中文词形未决状态与depth D义务混写；保历史，不重新开启M1/N0。',
    47: '删除了direct Chinese-source lineage这一有内容的旧来源性质声称，仅余泛称；不能当纯流程删除获准，也不在此C重新证实该声称。',
    51: '单例可用证据是历史限制；保七彩族/普通虹象的条件，不把旧确认任务当新义务。',
    52: '保历史单例限制及不可从复合词推多人组织的歧义；不新增身份核查。',
    53: '22处原值含当次只有一个表面词形用例的证据限制；即便压力测试义务过时，不能宣称全无信息。',
    54: '删除单例证据限制而只保旧selected route评价，不能作为当前精简获准。',
    55: '删掉单例限制，且新句Check whether the Luotian family binding and the cadence...不完整；本C保原历史而不重写英文表达。',
    58: 'ENPR-001078的四族交叉风险在对应REND-002147生态栏列出四个FAM，不能统称纯流程；可以不维持旧配额，具体碰撞提示留原历史。',
    61: '同形异义有历史内容；不以删除旧M2/depth标签确认新的当前身份。',
}
risk_templates = []
for n, t in enumerate(P['english_precedents']['risk_rewrites']['templates'], 1):
    reason = reason_overrides.get(n)
    if reason is None:
        if t['new_value'] is None:
            reason = '原值为等级/旧审查状态或通用任务话术；不继续产生现行义务。历史不改，当前无消费载荷，不为清退另造读视图。'
        else:
            reason = '该原值及具体范围可在历史定位；改写缺少真实现行消费目标，也不等于当前意义/命名接受。拒绝转写或追加任务。'
    risk_templates.append({
        'template_number': n, 'disposition': 'reject',
        'object_of_rejection': 'P current read-view transformation, not retention of historical evidence',
        'source_record_ids': t['source_record_ids'], 'member_count': t['count'],
        'old_value': t['old_value'], 'producer_new_value': t['new_value'],
        'new_value': t['old_value'], 'reason_zh': reason,
        'implementation_target': None, 'actual_changed_rows': 0, 'conditionally_adoptable_text_rows': 0,
    })
add('F2-E05', '/english_precedents/risk_rewrites', 'reject',
    '全部67原值模板、1169精确成员及ENPR→REND映射已核；52模板288条拟留新值已逐条核所属对象、义域和目标，另15模板881条拟清空也全核原值/成员。拒绝整体新读视图：无消费目标，部分新值保留旧定名权威/任务，部分删除有内容的限制；不是抽样代表288条。',
    ds[1]['record_ids'], 1169, fields=['risks'])

rc = P['rendering_candidates']
add('F2-R01', '/rendering_candidates/all_candidate_forms_and_strategies', 'accept',
    '保全部旧词形、策略、反例、status及77个旧receipt历史；shortlisted/rejected均不晋升approved，不恢复77批或每项2—5候选配额。',
    'REND:1-3451', 3451, proposed=rc['all_candidate_forms_and_strategies'], fields=['english_form', 'strategy', 'status', 'review_receipt_id'])
add('F2-R02', '/rendering_candidates/invariant_field_projection', 'reject',
    '7列逐item相同的机械事实已全核（1526组、10682组列检查），但不批准无消费目标的共享层/phonology重新挂接。文本复制相同也不证明1526个shortlisted各有真实独立声音审查。',
    'REND:1-3451', 3451, proposed=rc['invariant_field_projection']['new_template'], fields=rc['invariant_field_projection']['columns'])
for n, t in enumerate(rc['false_association_templates'], 1):
    add(f'F2-R03.{n}', f'/rendering_candidates/false_association_templates/{n-1}', 'modify',
        '确为逐字通用控制话术；可退出默认执行义务，但没有新写载荷可删除，不建立共享视图；非模板具体风险不变。',
        t['record_ids'], t['count'], t['old_value'], t['new_value'], [t['column']])
t = rc['derivative_boilerplate']
add('F2-R04', '/rendering_candidates/derivative_boilerplate', 'modify',
    '662处完全同值且本句无具体派生列表，退出空泛许可/额外审查义务；当前实际改字0，其余742种非模板值及明确形态边界不删。',
    t['record_ids'], t['count'], t['old_value'], t['new_value'], [t['column']])
for n, t in enumerate(rc['note_templates'], 1):
    reason = ('477处语义承诺与识别/回响之间的比较留作历史；删前缀并共享显示无现行目标，不能把此比较变成本C新证判断。'
              if n == 1 else '通用“符合锁M2/综合最佳”断言及重复流程可退默认读写义务，不承接为当前批准；无新写载荷，0实际删除，不重开中文审查。')
    add(f'F2-R05.{n}', f'/rendering_candidates/note_templates/{n-1}', 'reject' if n == 1 else 'modify',
        reason, t['record_ids'], t['count'], t['old_value'], t['new_value'], [t['column']])
add('F2-HISTORY', '/english_precedents/all_other_text + /rendering_candidates/other_notes', 'modify',
    '原值的来源定位、语义、声源、条件、歧义、非模板反例留原历史；拒绝顺手建立“其余重复文字共享显示”的全表抽象层。不要求新任务默认重读所有历史。',
    ['ENPR:1-1711', 'REND:1-3451'], 5162)

out = {
    'schema_version': 1, 'artifact_kind': 'F2 independent counter-review corrected dispositions; not accepted',
    'producer_task_id': '01a10450-bd42-7e61-b100-923f2da80c5f',
    'counter_reviewer_task_id': '01a10479-afd8-7ff0-abbb-f0087ffd1938',
    'identity_evidence': 'This job stdout.jsonl thread.started; no owner/environment identity used.',
    'adjudicator_task_id': None, 'implementation_authority': 'root main A only; this job makes no formal write',
    'input_locks': AUDIT['locks'],
    'scope_counts': {**AUDIT['counts'], 'path_record_occurrences': 10324, 'risk_nonempty_templates': 52, 'risk_empty_templates': 15},
    'numeric_correction': 'P and snapshots both say 1169, not 1179; 288+881=1169. All quantities overlap across fields and must not be summed as edited rows.',
    'outcome': 'close read-view proposal; preserve history; retire historical quotas/default commands; submit only concrete F2 counter dependency for root A',
    'actual_change_totals': {'formal_files': 0, 'historical_table_rows': 0, 'historical_table_characters': 0, 'mainline_code_lines': 0,
                             'approved_english_names': 0, 'new_N2_batches': 0, 'new_views': 0},
    'conditional_adoption_totals': {'text_rows': 0, 'text_characters': 0, 'code_patch_candidates': 1, 'code_replacement_groups': 5,
                                  'code_deleted_lines': 6, 'code_added_lines': 1},
    'group_dispositions': groups,
    'risk_template_dispositions': risk_templates,
    'risk_member_bindings': AUDIT['risk_bindings'],
    'all_288_explicit_members': sorted(pid for t in risk_templates if t['producer_new_value'] is not None for pid in expand(t['source_record_ids'])),
    'technical_dependency': {
        'group_id': 'F2-T01', 'disposition': 'modify',
        'target': 'scripts/novel_pipeline.py::validate_nomenclature',
        'initial_sha256': AUDIT['initial_pipeline_sha256'], 'candidate_base_sha256': TECH['base_sha256'],
        'original_locations_at_initial_sha': [9009, 9037, 9076, 9332],
        'locations_at_candidate_base_sha': [9049, 9077, 9116, 9372, 9433],
        'finding_zh': '旧verified与excluded均累加precedent_decisions，并以每active至少一行作english_rows_complete的额外条件；无source excluded可以满足该子条件，不能单独满足M3。v2中文阶段先清空英语工作表，当前M2不受该计数控制。',
        'correction_zh': '撤掉此原始行数子条件及无用计数，修正诊断句；保现行可读M3 P/C/A对N2实际判断的责任。n2_correspondence/disposition在代码中可选，合同不要求固定文本槽；不另设强制字段/新N2批次，不声称可由该字段直接获得已接受判断。',
        'exact_replacements': TECH['exact_replacements'],
        'patch': lock('pipeline-f2-candidate.patch'), 'checks': lock('technical-checks.json'),
        'actual_changes': 0, 'requires_root_A_before_implementation': True,
        'preserved_zh': 'M1/M2先行与v2英语隔离、current input/output哈希、全active包归属、真实三任务P/C/A、来源ID/候选ID/selected rendering与完整canonical晋升、QA及标准装配；G的termbase计数/相等约束不在本候选修改内。',
        'bounded_validation': '编译通过；实际完整性表达式108组合+空集/缺一个active dossier两例=110例；其余所有函数AST原样。没有全build或正式装配，不宣称M3文学接受。',
    },
    'supporting_audit': lock('audit-evidence.json'),
    'no_open_cleanup_backlog': True,
}
assert len(out['all_288_explicit_members']) == len(set(out['all_288_explicit_members'])) == 288
assert sum(t['member_count'] for t in risk_templates) == 1169
assert len(out['risk_member_bindings']) == 1169
(JOB / 'corrected-edits.json').write_text(json.dumps(out, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps({'groups': len(groups), 'risk_templates': len(risk_templates), 'explicit_288_members': 288,
                  'actual_table_or_mainline_changes': 0, 'conditional_text_rows': 0, 'conditional_code_patch': 1}, ensure_ascii=False))
