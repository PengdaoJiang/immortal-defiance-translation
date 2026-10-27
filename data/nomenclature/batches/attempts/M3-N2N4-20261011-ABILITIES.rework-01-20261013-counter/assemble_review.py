import sys
sys.dont_write_bytecode=True
import json
from datetime import datetime, timezone
from inspect_inputs import ROOT, JOB, NEW, OLD, A_DIR, C_DIR, digest, read

def write(name,x):
    (JOB/name).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

if (JOB/'output-locks.json').exists():raise SystemExit('Frozen output exists; do not rewrite.')
p=read(NEW);a=read(A_DIR/'adjudication.json');identity=read(JOB/'identity-witness.json')['reviewer_task_id']
newpath=NEW.relative_to(ROOT).as_posix();apath=(A_DIR/'adjudication.json').relative_to(ROOT).as_posix()
ampath=(A_DIR/'adjudication.md').relative_to(ROOT).as_posix()
oldcommon=(A_DIR/'adjudication.md').read_text(encoding='utf-8')
intro=f'''本 C明确继承真实旧 A `{a['adjudicator_task_id']}` 对168个未变条目的具体采用及其全部共同／特殊限制；三项返修旧处分作为本次挑战依据，是否解决由本次review.md说明。旧尝试依然是rework-required，本文件不改它的顶层状态，不构成新A。

原A JSON：`{apath}`，SHA256 `{digest(A_DIR/'adjudication.json')}`。
完整共同限制原稿：`{ampath}`，SHA256 `{digest(A_DIR/'adjudication.md')}`。

下方是该旧A主稿的完整原文读取副本。“本A”、它的当前版本、168采用/3返修与阅读行为均属于原任务；不是本C新裁、本人新读范围或本次新包状态。原文及所附原JSON条目的全部相对引用，均按原A目录 `{A_DIR.relative_to(ROOT).as_posix()}/` 解析，不按本job解析；原路径不因副本改变。168项原JSON条目逐个无改动附在counter-review.json各相应item_reviews的inherited_adjudication_record，全部共同与特别限制在此明确引用。本人已核其依赖未变，因此不制造平行文学分支。

<!-- BEGIN EXACT OLD A TEXT -->
'''
(JOB/'inheritance.md').write_text(intro+oldcommon+'\n<!-- END EXACT OLD A TEXT -->\n',encoding='utf-8')
reasons={
'NOM-000036':'建议采用本次准确返修。Fa Shu为唯一剩余禁词，spell(s)／REND-004371不变；可数a spell/spells、cast a spell与体系或集合magic arts/learn magic arts分工有原AF363/396、BF10及完整用途链支持。现N3、条件和实际current均保这一区别，无口咒必要、明确未施法不可改成cast等否定也在。旧REND-000092被弃的是主选史，不能继续封死合法总称；新稿没有以删用法或全局换词迁就旧禁令。F01在准确当前字段及消费绑定中解决。',
'NOM-000066':'建议采用本次准确返修。en_forbidden仅Ling Li; Spirit Force，spiritual power／REND-004384不变。质量名词保来源、领属与消耗等关系；句首或标题所需大小写没有新增词义，许可正常书写同时禁止无据专名化。当前N3、条件及current一致，未授权全局casefold或替换。NOM-003175的高阶所指与来源仍独立，未借同表层合owner。旧REND-000169比较史保持，F02的裸词禁用冲突已消除。',
'NOM-002695':'建议采用本次准确返修；不继承旧C对错误字段的accepted。44段中文确认478P39—41是四师姐记录中师尊说明的仿法可九转、仿九威力仅抵真三；478P50—59是王林当次一二三转，P52一转后已称名，锐感、痛楚和左手凝聚依各自进程。484P43—48王林释五转，陈涛控制同一漩涡加至六九并返送；次数不认证已换原诀。新owner定义/notes、N3、条件和current都区分这些事实，旧M2 notes仅存历史。保后续斧击仅略缓、移漩涡而非自身及继发动作，保记录声源，不外推传统金仙阶位；A03在真正当前范围中解决，Golden Immortal power／REND-006350及策略不变。'
}
indices={x['item_id']:i for i,x in enumerate(p['item_records'])}
bindings={x['item_id']:x for x in read(JOB/'input-qa.json')['new_source_bindings']}
rows=[]
table=['本 C的171项意见。accepted仅为C建议。三项是本轮独立反审；168项明确继承实际旧A，并保[完整共同及特殊限制](inheritance.md)，不是新的平行文学裁定。原A理由中的“支持C”指旧C。标准JSON保存每项准确subject与完整原A条目。','', '|对象|现主名／REND|C建议／依据|完整逐项理由|','|---|---|---|---|']
admap={x['item_id']:x for x in a['item_adjudications']}
for x in p['item_records']:
    item=x['item_id'];i=indices[item];prior=admap[item];new=item in reasons
    if new:
        reason=reasons[item]
        basis='new independent bilingual review of exact rework and actual consuming carriers'
    else:
        reason='建议继承旧A对本项的accepted处分。完整记录、item subject、所选REND、实际条件及锁定依赖未变；不重开文学判断。原A逐项理由（原身份保留）：'+prior['reason']+' 全部共同／特殊条件同时依inheritance.md的完整旧A原文生效。'
        basis='inherit actual prior A disposition at unchanged full item record, conditions and dependencies'
    refs=[newpath+f'#/item_records/{i}',apath+f'#/item_adjudications/{i}','inheritance.md','review.md#'+item if new else 'review.md','reading-scope.md']
    row={'item_id':item,'item_subject_sha256':x['item_subject_sha256'],'recommendation':'accepted','reason':reason,'selected_rendering_id':x['selected_rendering_id'],'review_basis':basis,'evidence_refs':refs,'current_scope':'This exact item with all effective use, speaker, grammatical, source/disclosure and conditional limits; no unrelated homographs, future bytes or package-external acceptance.'}
    if new:
        b=bindings[item]
        row['prior_rework_disposition']={'actual_adjudicator_task_id':a['adjudicator_task_id'],'adjudication_sha256':digest(A_DIR/'adjudication.json'),'record':prior,'finding':{'NOM-000036':'F01 adopted by old A','NOM-000066':'F02 adopted by old A','NOM-002695':'A03; old C positive recommendation rejected by old A'}[item],'this_counter_finding':'resolved in exact E8AD current fields and full directly bound current payload'}
        row['actual_consuming_current']={'asset':x['actual_uses']['current_use_asset'],'record_zero_based':b['current_record_zero_based'],'source_key_sha256':b['source_key_sha256'],'original_source_tuple':b['source_tuple'],'additional_asset':x['actual_uses']['additional_current_source_asset'],'condition_pointer':f'/item_records/{i}/actual_uses/conditional_carrier','n3_pointer':f'/item_records/{i}/n3_rendering_design/current_use_scope'}
    else:
        row['inherited_adjudication_record']=prior
        row['inherited_adjudicator_task_id']=a['adjudicator_task_id']
        row['inheritance_evidence']={'exact_prior_record':apath+f'#/item_adjudications/{i}','adjudication_sha256':digest(A_DIR/'adjudication.json'),'complete_common_and_special_limits_path':ampath,'complete_common_and_special_limits_sha256':digest(A_DIR/'adjudication.md'),'this_C_contribution':'verified unchanged inheritance and current binding; no reattribution of old literary reading or new literary branch'}
    row['readable_review_ref']=f'item-assessment.md:{len(table)+1}'
    table.append(f"|{item} {x['exact_current_projection']['item']['zh_form']}|{x['exact_current_projection']['selection']['english_main']} / {x['selected_rendering_id']}|accepted；{'本次独立反审' if new else '继承实际旧A'}|{reason.replace('|','&#124;')}|")
    rows.append(row)
(JOB/'item-assessment.md').write_text('\n'.join(table)+'\n',encoding='utf-8')
review={'schema_version':1,'dossier_type':'m3-n2-n4-naming-counter-review','stage':'M3','batch_id':p['batch_id'],'producer_receipt_id':'RCP-20261013-6101','producer_output_sha256':digest(NEW),'subject_sha256':p['subject_sha256'],'input_manifest_sha256':p['input_manifest_sha256'],'reviewer_task_id':identity,'counter_reviewer_task_id':identity,'producer_task_id':p['producer_task_id'],'context_policy':'isolated-context','candidate_receipt_id':'RCP-20261013-6102','status':'completed','package_recommendation':'accepted','recommendation':'accepted','created_at':datetime.now(timezone.utc).isoformat(timespec='seconds').replace('+00:00','Z'),'item_reviews':rows,'counts':{'items':171,'accepted_recommendations':171,'rework_required_recommendations':0,'unresolved_recommendations':0,'new_independent_rework_reviews':3,'unchanged_actual_A_dispositions_inherited':168},'prior_adjudication':{'path':apath,'sha256':digest(A_DIR/'adjudication.json'),'actual_adjudicator_task_id':a['adjudicator_task_id'],'old_attempt_disposition':'rework-required','old_counter_reviewer_task_id':a['counter_reviewer_task_id'],'common_and_special_limits_path':ampath,'common_and_special_limits_sha256':digest(A_DIR/'adjudication.md'),'complete_readable_local_inheritance':'inheritance.md'},'readable_review':'review.md','item_review_table':'item-assessment.md','reading_scope':'reading-scope.md','identity_witness':'identity-witness.json','input_locks':'input-locks.json','input_qa':'input-qa.json','qa':'qa.json','limits':['C recommendations only; no current A, no formal receipt or registry write, no formal promotion/M3 acceptance.','Three new exact items independently reviewed; remaining 168 inherit the actual prior A at unchanged full records/conditions/dependencies and retain its identity and qualifications.','Current source keys and complete payloads are checked; aggregate counts are not unique use counts.','No new external access; unchanged professional evidence retains its original access dates and bounds.','No full M2 guard or whole acceptance validator was run by this C; only applicable C-local existing-pipeline checks.','Only the exact E8AD P and this frozen C output are covered; no future bytes, M4/pilot/full translation or publication.']}
write('counter-review.json',review)
print('Prepared 171 C item reviews; no receipt or adjudication created.')
