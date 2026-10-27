"""Serialize this A's written decisions; preserve every inherited old A record verbatim.

This is not an automated literary decision rule. The actual decisions and reasons
are authored in adjudication.md and the three explicit reason strings below.
"""
import sys
sys.dont_write_bytecode = True
import json
from datetime import datetime, timezone
from audit_read import ROOT, JOB, NEW, OLD, OA, OC, NC, read, sha

TASK = '01a1349a-163e-7e12-b1e2-22fbeb21460c'
REASONS = {
    'NOM-000036': '接受准确返修，保 spell(s)/REND-004371。TERM-0034现仅禁Fa Shu，解除旧字段对magic arts的无条件禁止。单项／单次用可数a spell/spells、cast a spell；体系或集合仍可magic arts/learn magic arts，不能拿旧被弃主名史封死合法用法。spell不要求口咒，明确未施法不能增成施法。原P owner、N3、完整条件及current[18]传递一致，采用当前C对F01解决的意见；其余有效共用／声源限制继续生效。',
    'NOM-000066': '接受准确返修，保 spiritual power/REND-004384。TERM-0053现仅禁Ling Li; Spirit Force，质量名词保来源、领属、存储、流转、补充和消耗。句首Spiritual power与常规标题Spiritual Power是句法或排版形式，不另禁裸词，也不无据升成术名；不授权全局casefold或替换。NOM-003175同英文表层但独立所指不并项。原P owner、N3、条件及current[19]一致，采用当前C对F02解决的意见，旧候选比较保史。',
    'NOM-002695': '接受准确返修，保 Golden Immortal power/REND-006350。已实读44段：478四师姐记录中师尊说明仿法可九转、仿九威力仅抵真三；478王林当次一二三转、首次命名及锐感／痛感／左手凝聚各依阶段，未释放的左手与另施大挪移的右手分开。484王林释五转，陈涛控制同一漩涡加至六九并返送，次数不认证换真诀；十丈斧芒只使九转漩涡略缓，移送目标为漩涡而非王林，漩涡临身一丈消失及收斧后结印点射神车喝令魂兽现的接续保留。新owner定义/notes、N3、完整条件与current[20]准确承载仿九／真三／当次进度区别；M2旧notes仅保史不作N3上限。采用当前C对新字节的接受，维持旧A驳回旧C错误字段accepted的历史，不外推金仙宗教阶位。',
}

def write(name, value):
    (JOB/name).write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')

if __name__ == '__main__':
    if (JOB/'output-locks.json').exists():
        raise RuntimeError('Output is frozen')
    p=read(NEW); c=read(NC/'counter-review.json'); old=read(OA/'adjudication.json')
    iq=read(JOB/'input-qa.json'); assert not iq['errors']
    identity=read(JOB/'identity-witness.json'); assert identity['adjudicator_task_id']==TASK
    oldmap={x['item_id']:x for x in old['item_adjudications']}
    cmap={x['item_id']:x for x in c['item_reviews']}
    bindings={x['item_id']:x for x in iq['new_source_bindings']}
    ap=(OA/'adjudication.json').relative_to(ROOT).as_posix()
    cp=(NC/'counter-review.json').relative_to(ROOT).as_posix()
    pp=NEW.relative_to(ROOT).as_posix()
    entries=[]
    for i,record in enumerate(p['item_records']):
        item=record['item_id']; prior=oldmap[item]; opinion=cmap[item]
        entry={
            'item_id':item,'item_subject_sha256':record['item_subject_sha256'],
            'disposition':'accepted','selected_rendering_id':record['selected_rendering_id'],
            'zh_form':record['exact_current_projection']['item']['zh_form'],
            'selected_english_main':prior['selected_english_main'],
            'selected_strategy':prior['selected_strategy'],
            'counter_recommendation':opinion['recommendation'],
            'reason':REASONS.get(item, '本A明确承接未变完整记录的有效旧A处分及全部共同／特殊条件，不重新裁定本项。原A '+old['adjudicator_task_id']+' 的逐项完整理由：'+prior['reason']),
            'counter_opinion_disposition':('adopt current C recommendation after actual independent adjudication of exact rework; old rework remains historical' if item in REASONS else 'adopt current C unchanged-inheritance recommendation by this A explicit decision; complete actual old A record and limits retained'),
            'adjudication_basis':('actual new bilingual adjudication of three-item rework, full fields and effective uses' if item in REASONS else 'inherit unchanged complete prior A disposition without reopening literary choice'),
            'scope':'Only this exact current item with the complete effective common, specific, speaker, grammatical, temporal and actual-use conditions; no package-external or future-byte acceptance.',
            'evidence_refs':[pp+f'#/item_records/{i}',cp+f'#/item_reviews/{i}',ap+f'#/item_adjudications/{i}','adjudication.md','inheritance.md','reading-scope.md'],
            'inherited_common_and_special_limits_ref':'inheritance.md',
            'prior_actual_adjudicator_task_id':old['adjudicator_task_id'],
            'prior_adjudication_sha256':sha(OA/'adjudication.json'),
        }
        if item in REASONS:
            entry['prior_rework_record']=prior
            entry['prior_finding_resolved']={'NOM-000036':'F01','NOM-000066':'F02','NOM-002695':'A03'}[item]
            entry['actual_consuming_current']=opinion['actual_consuming_current']
            entry['source_binding_verified']=bindings[item]
            entry['complete_current_condition']=record['actual_uses']['conditional_carrier']
            entry['complete_n3_scope']=record['n3_rendering_design']['current_use_scope']
        else:
            entry['inherited_adjudication_record']=prior
            entry['inheritance_evidence']={
                'exact_old_item_record_equals_current':True,
                'prior_producer_sha256':sha(OLD),
                'complete_prior_A_readable_ruling_path':(OA/'adjudication.md').relative_to(ROOT).as_posix(),
                'complete_prior_A_readable_ruling_sha256':sha(OA/'adjudication.md'),
                'original_relative_reference_base':OA.relative_to(ROOT).as_posix(),
                'literary_reasoning_identity_not_reattributed':True,
            }
        entries.append(entry)
    out={
        'schema_version':1,'dossier_type':'m3-n2-n4-naming-adjudication','stage':'M3',
        'batch_id':p['batch_id'],'attempt':'rework-01-20261013',
        'producer_receipt_id':'RCP-20261013-6101','review_receipt_id':'RCP-20261013-6102',
        'review_output_sha256':sha(NC/'counter-review.json'),
        'subject_sha256':p['subject_sha256'],'disposition':'accepted',
        'adjudicator_task_id':TASK,'producer_task_id':p['producer_task_id'],
        'counter_reviewer_task_id':c['counter_reviewer_task_id'],'context_policy':'full-context',
        'producer_output_sha256':sha(NEW),'input_manifest_sha256':p['input_manifest_sha256'],
        'candidate_receipt_id':'RCP-20261013-6103','registry_receipt_written':False,
        'created_at':datetime.now(timezone.utc).isoformat(),
        'counts':{'items':171,'accepted':171,'rework-required':0,'unresolved':0,'new_actual_rework_adjudications':3,'inherited_unchanged_prior_A':168},
        'readable_adjudication':'adjudication.md','item_adjudication_table':'item-adjudications.md',
        'reading_scope':'reading-scope.md','inheritance':'inheritance.md','identity_witness':'identity-witness.json',
        'input_locks':'input-locks.json','qa':'qa.json',
        'prior_attempt':{'producer_sha256':sha(OLD),'counter_sha256':sha(OC/'counter-review.json'),'adjudication_sha256':sha(OA/'adjudication.json'),'actual_adjudicator_task_id':old['adjudicator_task_id'],'disposition':'rework-required','disposition_unchanged':True,'adopted_unchanged_item_count':168,'historical_required_rework_item_count':3},
        'limits':[
            'Only exact E8AD producer / 52A0 counter-review and the complete bound conditions are adjudicated.',
            'The actual previous A reasons, identities and complete common/special limits for 168 unchanged items are inherited, not re-authored or reopened.',
            'The three actual reworks resolve old F01, F02 and A03 at exact current fields and full use carriers; historical before/raw/M2 input remains unchanged.',
            'No formal receipt, installation, M2 guard, project/M3 acceptance, M4, pilot/full translation, publication or future-byte signature.',
            'Local QA is structural and byte/subject/identity verification. Literary adjudication is in this A readable and itemwise reasons.',
        ],
        'item_adjudications':entries,
    }
    write('adjudication.json',out)
    intro=('本文件由真实A `'+TASK+'` 生成本次171项可读处分。3项为新实审，168项理由明确引自真实旧A `'+old['adjudicator_task_id']+'`；不转署旧审读，不重开选择。全部共同／特殊条件同时见adjudication.md与inheritance.md。\n\n')
    table=['# ABILITIES rework-01 逐项处分\n',intro,'| item | 中文 | 当前主名 / REND / 策略 | 本次基础 | 处分及完整理由 |','|---|---|---|---|---|']
    def cell(x):return str(x).replace('|','\\|').replace('\n','<br>')
    for x in entries:
        table.append('| '+' | '.join(map(cell,[x['item_id'],x['zh_form'],x['selected_english_main']+' / '+x['selected_rendering_id']+' / '+x['selected_strategy'],'三项返修实审' if x['item_id'] in REASONS else '旧A原处分继承','accepted：'+x['reason']]))+' |')
    (JOB/'item-adjudications.md').write_text('\n'.join(table)+'\n',encoding='utf-8')
    oldtext=(OA/'adjudication.md').read_text('utf-8-sig')
    inheritance=f'''# 未变168项的明确继承与旧链原文

本次A `{TASK}` 在完整读过有效 E397 P / F2D2 C / 206E A 及当前 E8AD P / 52A0 C 后，明确承接168项未变完整记录的有效旧A处分、逐项理由和全部共同／特殊条件。旧A真实身份是 `{old['adjudicator_task_id']}`，不是本A。本次逐项 JSON 中的 inherited_adjudication_record 保留其完整原记录，每一旧相对引用均按 original_relative_reference_base 解析。

旧A原件：`{ap}`，SHA256 `{sha(OA/'adjudication.json')}`。其完整 readable ruling 原件为 `{(OA/'adjudication.md').relative_to(ROOT).as_posix()}`，SHA256 `{sha(OA/'adjudication.md')}`。

以下原文完整保留而非抽取摘要。它记载的旧171项尝试、旧收据、168采用3返修、旧读域及旧QA都仍是旧A事实。三项旧返修仅由本次adjudication.md对准确新字节关闭；旧尝试本身仍rework-required。不得因复制此文而宣称本A重读了旧A全部源文，或把旧日期、原文第一人称、旧模型/隔离表述转为本次身份声明。本次 full-context 及新读范围见reading-scope.md。

<!-- BEGIN COMPLETE VERBATIM PRIOR A READABLE RULING -->
'''
    (JOB/'inheritance.md').write_text(inheritance+oldtext+'\n<!-- END COMPLETE VERBATIM PRIOR A READABLE RULING -->\n',encoding='utf-8')
    print(json.dumps({'items':len(entries),'new_adjudications':len(REASONS),'inherited':len(entries)-len(REASONS),'adjudication_sha256':sha(JOB/'adjudication.json')},ensure_ascii=False))
