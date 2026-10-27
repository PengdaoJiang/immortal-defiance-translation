"""Final bounded validation and one-time local C handoff; no upstream writes."""
import csv
import hashlib
import io
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

JOB=Path(__file__).resolve().parent
ROOT=Path('.')
assert not (JOB/'handoff-locks.json').exists(), 'Already frozen; stop'
def read(p):return p.read_text(encoding='utf-8-sig')
def js(p):return json.loads(read(p))
def jl(p):return [json.loads(s) for s in read(p).splitlines() if s]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def dump(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
with (JOB/'stdout.jsonl').open(encoding='utf-8') as f:event=json.loads(f.readline())
assert event['type']=='thread.started'
identity=event['thread_id']
assert identity==js(JOB/'identity-evidence.json')['event']['thread_id']
manifest=js(JOB/'input-manifest.json')
assert identity==manifest['task_id']
input_changes=[x['path'] for x in manifest['inputs'] if sha(ROOT/x['path'])!=x['sha256']]
assert not input_changes,input_changes
ci=ROOT/'build/cli-construction/m3-four-ready-local-counters-20261007-ci/job-03'
used={str((ROOT/x['path']).resolve()):x for x in manifest['inputs']}
inherited_checks=[]
for x in js(ci/'handoff-locks.json')['inputs']:
    path=Path(x['path'])
    if not path.is_absolute():path=ROOT/path
    if str(path.resolve()) in used:
        inherited_checks.append({'path':path.relative_to(ROOT).as_posix(),'expected_CI_sha256':x['sha256'],'actual':sha(path),'matches':sha(path)==x['sha256']})
assert all(x['matches'] for x in inherited_checks),inherited_checks
corrections=jl(JOB/'field-corrections.jsonl')
for c in corrections:
    p=ROOT/c['source_file'];assert sha(p)==c['source_sha256']
    if 'json_path' in c:
        v=js(p)
        for k in c['json_path']:v=v[k]
    else:
        rows={r['行键（仅本job）']:r for r in csv.DictReader(io.StringIO(read(p)),delimiter='\t')}
        v=rows[c['row_key']][c['field']]
    assert v==c['old'],c['correction_key']
assert len(corrections)==14
diff=jl(JOB/'diff-review.jsonl')
assert [r['diff_line'] for r in diff]==list(range(1,143))
direct_P=ROOT/'build/cli-construction/m3-organizations-additions-local-rework-20261007-cx/job-01'
assert sha(direct_P/'handoff-locks.json')==manifest['direct_P_handoff_sha256']
assert len(jl(direct_P/'payload-proposals.jsonl'))==37
assert all(x['diff_source_sha256']==sha(direct_P/'exact-diff.jsonl') for x in diff)
evidence=jl(JOB/'read-evidence.jsonl')
assert len(evidence)==len({x['paragraph_id'] for x in evidence})==192
assert all(x['paragraph_hash_ok'] and x['critical_line_positions'] for x in evidence)
qa=js(JOB/'qa.json')
assert not qa['lock_mismatches']
assert not qa['structured_diff']['missing'] and not qa['structured_diff']['extra']
assert qa['row_counts']=={'R':44,'E':22,'X':3}
qa['status']='completed-bounded-audit-with-identified-defects-not-acceptance'
qa['final_checks']={'input_files_unchanged':len(manifest['inputs']),'correction_exact_old_values_match':14,'diff_opinions_unique_and_complete':142,'read_evidence_unique':192,'no_formal_acceptance':True,'scope':'仅本任务集合；文学判断在可读C，不认证PROJECT'}
qa['inherited_CI_shared_input_locks']=inherited_checks
dump(JOB/'qa.json',qa)

ARTIFACTS=[
('counter-review.md','可读独立中文C主稿与限定缺陷'),
('item-opinions.md','完整69行意见及R040两用法'),
('source-checks.md','10个本次中文页面正文核验及旧来源、TP继承边界'),
('field-corrections.jsonl','7行11字段＋3元数据字段的精确建议；不是新P载荷'),
('diff-review.jsonl','142条实际旧新差分逐项C意见'),
('read-evidence.jsonl','192个实读生成中文段及稳定锚／hash'),
('identity-evidence.json','仅复制本job首thread.started事件'),
('input-manifest.json','31个实际输入文件完整字节锁与阅读层级'),
('qa.json','有限只读机械QA与已发现缺陷；不是文学接受'),
('review_qa.py','只读输入／生成本job审计附件的脚本'),
('assemble_review.py','将C已写判断渲染为逐差分意见、原值建议和清单'),
('freeze_review.py','冻结前核验与一次性交接写入脚本')]
assert all((JOB/f).is_file() and (JOB/f).stat().st_size for f,_ in ARTIFACTS)
if '--freeze' not in sys.argv:
    print(json.dumps({'ready_to_freeze':True,'artifacts':len(ARTIFACTS),'identity':identity,'input_files_unchanged':31,'remaining_editorial_issues':'7行11字段；3处哈希；screening差分重叠说明','accepted':False},ensure_ascii=False))
    sys.exit(0)

handoff={
 'task_id':identity,'role':'counter-reviewer','stage':'M3','date':'2026-10-11','frozen_at':datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace('+00:00','Z'),
 'status':'completed','package_status':'frozen-independent-chinese-counter-review-for-root-adjudication','accepted':False,
 'identity_source':{'path':'本job宿主stdout.jsonl首thread.started','event':event,'artifact':'identity-evidence.json','owner_or_inherited_environment_used':False},
 'review_of':{'task_id':'01a11683-a07b-77e0-a839-9eb8f69698dd','job_path':direct_P.relative_to(ROOT).as_posix(),'handoff_sha256':sha(direct_P/'handoff-locks.json'),'literary_files':[x for x in js(direct_P/'handoff-locks.json')['artifacts']]},
 'inherited_chain':{'old_P_task_id':'01a1161c-8c81-7593-ab63-c9ace63a7c94','old_P_handoff_sha256':'F03D0D297B924800BA454EEC46C607C5EA2B0B1D32FB51978E1CF99238E1509F','old_C_task_id':'01a11641-f838-73d2-8197-aba88dda1788','old_C_handoff_sha256':'70F70E6592839CF3C5CB83D4956506A6542EB858571E2B5A5DC5B34E1BE5DD7D','prior_scope_adjudicator':'01a0b8cd-4168-7bb2-a7fd-afa33b150d85','prior_adjudication_sha256':'87D63F86C23CFC510F0DFF1E42AB3497807BC69337BCD370F3EFF5C4B0889D1D','prior_adjudication_is_not_acceptance_of_this_P_C':True},
 'recommendation':{'disposition':'限定返修／分项裁定，不直接整包采用','core_boundary_repairs_supported':['R004撤独立载荷而保实字及关系未决','R021撤独立载荷而保同一计划称形疑点','R035父层宋家与匿名远支分开','R040三层分记及两用法保留'],'substantive_field_fixes':11,'affected_rows':['R006','R009','R016','E006','R037','E018','R043'],'metadata_hash_fixes':3,'diff_bookkeeping':'130为136替代的中间摘要，133又被140细化；不称142为顺序可重放终稿补丁','unaffected_findings':'见69行逐项意见；支持候选或受限处分不等采用'},
 'scope':{'R_rows':44,'E_rows':22,'X_classes':3,'payloads_still_pending':37,'withdrawn_payload_keys':['R004','R021'],'bounded_unresolved_rows':['R004','R021','R036','R037','R042','R043','R044'],'R040_use_addenda':2,'diff_records_reviewed':142,'formal_IDs_assigned':0,'accepted_211_reopened':False,'whole_book_negative_review':False},
 'fixed_versions':{'critical_actual_sha256':sha(ROOT/'build/zh-critical.txt'),'paragraphs_actual_sha256':sha(ROOT/'build/manifests/paragraphs.jsonl'),'m2_snapshot_actual_sha256':sha(ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json'),'chinese_projection_inherited':'F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C','projection_recomputed':False,'source_changes_installed':False,'P_wrong_F6F3_hash_locations':['handoff-locks.json:fixed_versions.critical_sha256','handoff-locks.json:evidence_boundary.new_direct_read.sha256','qa.json:fixed_versions.critical_sha256'],'disposition':'actual F6E3 input bytes match correct P input locks; preserve old mistaken declarations, clarify only in successor'},
 'input_manifest':{'path':'input-manifest.json','sha256':sha(JOB/'input-manifest.json'),'files':31},
 'inputs':manifest['inputs'],
 'read_boundary':{'direct_P':'screening、69行、37载荷、两用法、142差分及QA／handoff完整读','old_C':'主稿、69行意见、source-checks全文；111建议原值核对，重复载荷不冒另次全文文学审读','novel_unique_paragraphs_direct':192,'reread_of_CI_ids':172,'new_adjacent_local_paragraphs':20,'novel_full_book_read':False,'CI_306_paragraph_read_reperformed':False,'fixed_comparator_name_kind_rows':38,'fixed_forms_full_rows':['FORM-000112','FORM-000219','FORM-000472'],'TP_current_entries_full':['TP-092','TP-119','TP-187','TP-261','TP-373'],'TP_original_long_dossiers_reread':False,'origins_full_rows':['ZHOR-004302','ZHOR-004303','ZHOR-004812','ZHOR-004988','ZHOR-006211','ZHOR-006753','ZHOR-007255','ZHOR-007328','ZHOR-014383'],'AY_selected_sections':'current use-review 53/63; inherited 63/458; map S2580/S2594/S2625/I3046；旧工作英语未作本案设计','exclusion_checks':'原样本676P12—16、1638P44、1455P11/P13/P14及1451P2/P3对照；非全类负面证明'},
 'external_sources':{'direct_page_bodies':10,'accessed_at':'2026-10-11','source_check_artifact':'source-checks.md','ctext':'未本次访问；CI 2026-10-07 HTTP403仅继承；旧M2日期2026-08-28保留','xiuzhen_jiuyao':'未本次访问；继承CI成功正文及旧M2语域限制；无新家族制度挂接','negative_query':'R003旧P有限发现记录，不重搜、不作全站无源证明','old_access_dates_preserved':True},
 'qa':{'path':'qa.json','sha256':sha(JOB/'qa.json'),'status':qa['status'],'structured_changes_exact':129,'read_evidence_verified':192,'input_files_unchanged':31,'formal_project_acceptance':False},
 'metadata_lifecycle':{'old_CD_request':'1558 bytes / 24EE6A77ACF57E3C5011B51B7C34CB67057176E32BE1ED021F5789BF418C4921','completed_CD_request':'1989 bytes / A0E095BE70728B1A2191C8D6F06C4CA1F84D75F21CC871B0366045A3F55E5040','boundary':'沿CI及根A宿主回填原因继承；本C未重读宿主代码或重构旧request'},
 'artifacts':[{'path':name,'sha256':sha(JOB/name),'bytes':(JOB/name).stat().st_size,'description':description} for name,description in ARTIFACTS],
 'governance_boundary':{'A_signed':False,'accepted':False,'formal_receipt_written':False,'formal_tables_changed':False,'source_or_patches_changed':False,'old_locks_changed':False,'future_bytes_presigned':False,'English_candidates_created':False,'M3_passed':False,'M4_TP5_or_translation_performed':False,'subtasks_dispatched':False,'remote_publication_or_push':False},
 'excluded_host_managed_files':['prompt.txt','request.json','request.json.tmp','stdout.jsonl','stderr.log','result.md'],
 'freeze_rule':'本handoff写入后产物冻结，本调用立即停止；后继根读锁定P/C明确裁范围，不代签未来字节。'
}
dump(JOB/'handoff-locks.json',handoff)
print(json.dumps({'frozen':True,'task_id':identity,'handoff_sha256':sha(JOB/'handoff-locks.json'),'accepted':False},ensure_ascii=False))
