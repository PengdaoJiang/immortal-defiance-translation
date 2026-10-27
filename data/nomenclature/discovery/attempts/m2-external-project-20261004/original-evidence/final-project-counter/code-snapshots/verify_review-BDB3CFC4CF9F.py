"""Read-only checks of the frozen projection. No receipt/A/gate is fabricated.
Run: python -B -X utf8 verify_review.py
Default execution only checks and prints; --write-draft stores a result before
handoff freezing. It cannot rewrite an artifact after handoff-locks.json exists.
These assertions establish mapping and identity, not literary acceptance.
"""
from inspect_review import *

P_PATH = ROOT/'data/nomenclature/discovery/m2-external-project-20261004.producer.json'
P_HASH = '9997E9A82429F59FAB12F58B9B78E06B1353196927ED362A361AFDD0AE816BC4'
TASK = '01a105f1-b039-72b0-9eb6-d05cacd23d40'
checks = []
def check(name, condition, detail=None):
    checks.append({'check':name, 'matches':bool(condition), 'detail':detail})
def htext(value):
    return hashlib.sha256(value.encode('utf-8')).hexdigest().upper()
def rel(path):
    return Path(path).relative_to(ROOT).as_posix()

def main():
    first = json.loads((JOB/'stdout.jsonl').open(encoding='utf-8-sig').readline())
    check('real_thread_started',first.get('type')=='thread.started' and first.get('thread_id')==TASK)
    check('producer_lock',digest(P_PATH)==P_HASH)
    check('all_declared_input_locks',all(digest(ROOT/x['path'])==x['sha256'] for x in js(JOB/'input-lock-verification.json')),286)
    check('required_rule',len(REQUIRED)==1511 and all(len(GROUPS[g]['input_ids'])==1 for g in REQUIRED))
    check('frozen_projection',REPORT['chinese_projection_sha256']=='56072854BB15CEA239D9CB3F9671E4F62B0CACD1DFDD9838F4A3DD4F44238247')
    after106=rows(NAMEC/'name-fields-after.tsv')
    check('name106_all_eight_fields',len(after106)==106 and all(INDEX['name-analysis'][x['name_analysis_id']][k]==x[k] for x in after106 for k in NAMEFIELDS),{'rows':106,'cells':848})
    after323=rows(ROOT/'build/cli-construction/resume-m2-name-structure-counter-20261004-f/job-01/name-analysis.corrected.append.tsv')
    later={ (x['id'],x['field']):x['after'] for x in SUMMARY['adjudicated_middle329_table_changes'] if x['table']=='name-analysis'}
    dif=[]
    for r in after323:
        for k in NAMEFIELDS:
            expect=later.get((r['name_analysis_id'],k),r[k])
            if INDEX['name-analysis'][r['name_analysis_id']][k]!=expect:
                dif.append([r['name_analysis_id'],k])
    check('name323_with_explicit_later_M329',len(after323)==323 and not dif,{'differences':dif,'later_overridden_cells':len([1 for r in after323 for k in NAMEFIELDS if (r['name_analysis_id'],k) in later])})
    sync=[]
    for x in SUMMARY['adjudicated_name106_interface_synchronizations']:
        table=Path(x['table']).stem
        current=GROUPS[x['row_id']] if table=='input-dispositions' else INDEX[table][x['row_id']]
        sync.append({'row':x['row_id'],'field':x['field'],'matches':current[x['field']]==x['after']})
    check('name106_nine_interface_updates',len(sync)==9 and all(x['matches'] for x in sync),sync)
    notechecks=[]
    for x in SUMMARY['selected_current_note_synchronizations']:
        current=INDEX['chinese-origins'][x['claim_id']]['notes'] if 'claim_id' in x else GROUPS[x['group_id']]['in_book_interpretation']
        notechecks.append({'id':x.get('claim_id',x.get('group_id')),'matches':htext(current)==x['after_sha256']})
    check('sixteen_selected_note_updates',len(notechecks)==16 and all(x['matches'] for x in notechecks),notechecks)
    lit=ROOT/next(x['payload'] for x in SUMMARY['parts'] if 'literary115' in x['payload'])
    oldlit={name:{next(iter(r.values())):r for r in rows(lit/f'{name}.tsv')} for name in ['chinese-origins','sources']}
    storage=[]
    for x in SUMMARY['storage_linebreak_projections']:
        before=oldlit[x['table']][x['id']][x['field']]
        after=before.replace('\r\n',' ').replace('\r',' ').replace('\n',' ')
        current=(SOURCES if x['table']=='sources' else INDEX[x['table']])[x['id']][x['field']]
        storage.append({'id':x['id'],'field':x['field'],'matches':htext(before)==x['before_sha256'] and htext(after)==x['after_sha256'] and current==after})
    check('L115_seventy_separator_only_cells',len(storage)==70 and all(x['matches'] for x in storage),storage)
    oldsources=rows(ROOT/'build/cli-construction/resume-m2-fullpool-source-fields-counter-20261004-k/job-01/sources.counter-proposed.tsv')
    excluded=set(SUMMARY['unselected_appended_sources_excluded'])
    check('source_C_after_minus_eighteen',len(SOURCES)==822 and {r['source_id']:r for r in oldsources if r['source_id'] not in excluded}==SOURCES,{'excluded_ids':sorted(excluded)})
    formal=(ROOT/'data/research/sources.tsv').read_bytes()
    check('formal_source_prefix', (CAND/'research/sources.tsv').read_bytes().startswith(formal),{'formal_rows':len(rows(ROOT/'data/research/sources.tsv'))})
    selected={c for g in GROUPS.values() for c in g.get('required_claim_ids',[])}
    selected_sources={INDEX['chinese-origins'][c]['source_id'] for c in selected}
    selected_sources.update(s for g in GROUPS.values() for m in g.get('inherited_chain',{}).get('members',[]) for s in m.get('source_ids',[]))
    check('no_retired_source_selected',not excluded & selected_sources)
    csource={r['source_id']:r for r in oldsources}
    check('source_field_updates90_and_groups141',len(SUMMARY['adjudicated_source_field_changes'])==90 and len(SUMMARY['source_field_review_attached_group_ids'])==141 and all((SOURCES.get(x['source_id']) or csource[x['source_id']])[k]==v['after'] for x in SUMMARY['adjudicated_source_field_changes'] for k,v in x['fields'].items()),{'excluded_after_correction':[x['source_id'] for x in SUMMARY['adjudicated_source_field_changes'] if x['source_id'] not in SOURCES]})
    tp=[g for g in GROUPS.values() if g['group_id'].startswith('M2-SCREEN-TP96-')]
    tpclaims={c for g in tp for c in g.get('required_claim_ids',[])}
    tponly=[g for g in tp if not g.get('item_ids')]
    check('TP96_selection',len(tp)==96 and len(tpclaims)==13 and len({INDEX['chinese-origins'][c]['item_id'] for c in tpclaims})==9 and len(tponly)==88 and sum(len(m.get('external_claims',[])) for g in tponly for m in g['inherited_chain']['members'])==141)
    check('four_retained_reuse',all(next(g for g in GROUPS.values() if g['input_ids']==['item:NOM-'+str(n).zfill(6)])['mode']=='reuse' for n in [459,640,3191,1309]))
    check('3053_only_current_source030',next(g for g in GROUPS.values() if g['input_ids']==['item:NOM-003053'])['required_claim_ids']==['ZHOR-012903'] and INDEX['chinese-origins']['ZHOR-012903']['source_id']=='SRC-M2-L499B-030')
    check('dream_current_distinction_and_new_owner_proposal',INDEX['items']['NOM-000781']['kind']=='other' and INDEX['items']['NOM-001169']['kind']=='technique' and INDEX['items']['NOM-000781']['canonical_owner_id']=='' and all(INDEX['forms'][f]['item_id']=='NOM-001169' for f in ['FORM-000532','FORM-000537','FORM-000551']) and INDEX['chinese-origins']['ZHOR-006719']['status']=='superseded')
    beforeforms={r['form_id']:r for r in rows(ROOT/'build/staging/m2-external-20261004-current-candidate/nomenclature/forms.tsv')}
    check('duplicate_FORM545_removed_FORM214_unchanged','FORM-000545' not in INDEX['forms'] and INDEX['forms']['FORM-000214']==beforeforms['FORM-000214'] and (beforeforms['FORM-000545']['item_id'],beforeforms['FORM-000545']['zh_form'],beforeforms['FORM-000545']['relation_type'])==('NOM-001921','茶境','abbreviation'))
    precise_items={927:('SU-001697','SU-001697-P0047'),1497:('SU-001900','SU-001900-P0004')}
    check('corrected_name_anchors',all((INDEX['items'][f'NOM-{n:06d}']['first_source_unit'],INDEX['items'][f'NOM-{n:06d}']['context_anchor'])==v for n,v in precise_items.items()))
    check('1413_surname_and1498_uncertainty',all(any(r['item_id']==f'NOM-{n:06d}' and r['structure_type']==typ and r['surname_zh']==surname and r['given_name_zh']==given for r in TABLES['name-analysis']) for n,typ,surname,given in [(1413,'han-surname-given','连','云决'),(1498,'non-han-or-uncertain','','')]))
    check('813_retirement_exact_fields',all(INDEX['items']['NOM-000813'][k]==v for k,v in {'zh_form':'叶无忧','source_status':'resolved','alignment_issue_ids':'ISSUE-M1-R1-NTL3-813-M1','research_status':'deprecated','canonical_owner_id':''}.items()))
    check('retirement_destinations',all(INDEX['items'][g['input_ids'][0].removeprefix('item:')]['research_status']=='deprecated' for g in GROUPS.values() if g['mode']=='historical-exit'))
    kinds={'place':[35,104,257,303,527,528,532,533,655,700,909,1331],
           'ordinary-noun':[87,326],'cultural-concept':[144,401,422,461,501,536,538,589,604,919,974,1074,1263],
           'realm':[151,1078],'other':[572,1161,1200,1362],'artifact':[619,844,1190],
           'allusion':[890],'technique':[920,932],'title':[929],'measure':[993],
           'poetic-compound':[1002,1020,1021,1109,1356,1363],'ability':[1060,1061,1150]}
    kept={303:'ENT-0101',890:'TERM-0484',1362:'TERM-0701'}
    check('fifty_kind_and_47_owner_changes_from_read_C_A',sum(map(len,kinds.values()))==50 and all(INDEX['items'][f'NOM-{n:06d}']['kind']==kind and INDEX['items'][f'NOM-{n:06d}']['canonical_owner_id']==kept.get(n,'') for kind,nn in kinds.items() for n in nn))
    material=[61,69,242,263,270,271,272,273,281,335,337,338,339,340,343,344,345,349,352,353,449,453,493,579,657,658,659,914,963,988]
    check('thirty_material_three_artifact_and_owner_boundaries',all(INDEX['items'][f'NOM-{n:06d}']['kind']=='material' and INDEX['items'][f'NOM-{n:06d}']['canonical_owner_id']=='' for n in material) and all(INDEX['items'][f'NOM-{n:06d}']['kind']=='artifact' and INDEX['items'][f'NOM-{n:06d}']['canonical_owner_id']==owner for n,owner in [(267,''),(568,'ENT-0217'),(1129,'ENT-0527')]))
    check('267_source_issue_unresolved',INDEX['items']['NOM-000267']['source_status']=='unresolvable-source' and INDEX['items']['NOM-000267']['alignment_issue_ids']=='ISSUE-M1-FOR-U002')
    exits={147:1758,222:235,223:215,227:233,277:'retained-history',289:'retained-history',560:188,620:530,683:682,746:1062,968:952,1004:1005,1052:431,1082:969,1084:1051,813:514,1729:878,1189:1289,1199:1289,1240:1062}
    check('twenty_exact_exit_routes_from_read_C_A',all(next(g for g in GROUPS.values() if g['input_ids']==[f'item:NOM-{n:06d}'])['destination']==(f'NOM-{v:06d}' if isinstance(v,int) else v) for n,v in exits.items()))
    before_history=ROOT/'build/cli-construction/root-m2-combined-20261004-m/nomenclature/chinese-origins.tsv'
    old_h=[r for r in rows(before_history) if r['source_id'] in excluded]
    check('unselected_history_not_deleted_or_promoted',all(INDEX['chinese-origins'].get(r['claim_id'])==r for r in old_h),{'path':rel(before_history),'sha256':digest(before_history),'unselected_claim_ids':[r['claim_id'] for r in old_h]})
    rs=js(JOB/'reproduction/assembly-summary.json')
    different=[k for k in SUMMARY if SUMMARY[k]!=rs[k]]
    check('reproduction_summary_only_list_order',different==['adjudicated_name106_field_changes'] and sorted(SUMMARY[different[0]],key=lambda x:(x['name_analysis_id'],x['field']))==sorted(rs[different[0]],key=lambda x:(x['name_analysis_id'],x['field'])),different)
    rep=js(JOB/'reproduction-comparison.json')
    check('reproduction_current_data_byte_equal',all(x['equal_bytes'] for x in rep['files'] if x['path'] not in ['assembly-summary.json','nomenclature\\manifest.json']) and rep['equal_groups'] and rep['equal_chinese_projection'])
    anchors=['SU-000359-P0058','SU-000379-P0048','SU-000831-P0033','SU-000831-P0035','SU-001281-P0020']
    pp=[json.loads(line) for line in (ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8')]
    # Content was actually read during the review; here only verify its stored locks.
    ap={x['paragraph_id']:x for x in pp if x['paragraph_id'] in anchors}
    anchor_locks=[{'paragraph_id':k,'critical_sha256':ap[k]['critical_sha256'],'matches':htext(ap[k]['zh_critical'])==ap[k]['critical_sha256']} for k in anchors]
    check('five_directly_read_paragraphs_current_D758',all(x['matches'] for x in anchor_locks) and digest(ROOT/'build/zh-critical.txt')=='D7587CC49EF6DF29944F00F8FA821E2333D02A842CB28B13CF98A38037958D00',anchor_locks)
    review_path=JOB/'counter-review.json'
    if review_path.exists():
        review=js(review_path); judgments=review['group_reviews']; gids=[x['group_id'] for x in judgments]
        check('review_real_identity',review['task_id']==TASK and review['producer_output_sha256']==P_HASH)
        check('review_required_and_only_one_extra',len(gids)==len(set(gids)) and set(gids)==REQUIRED|{'M2-SCREEN-M329-0310'})
        check('review_full_record_hash_and_actual_inputs',all(x['record_sha256']==pipeline.canonical_payload_sha256(GROUPS[x['group_id']]) and x['checked_input_ids']==GROUPS[x['group_id']]['input_ids'] for x in judgments))
        check('readable_editorial_dispositions',all(x['disposition'] in ['pass','rework-required'] and len(x.get('reason',''))>40 and x.get('inheritance_basis') for x in judgments))
    out={'schema_version':1,'task_id':TASK,'checks':checks,'all_mechanical_checks_match':all(x['matches'] for x in checks),'not_stage_acceptance':True,'no_receipts_fabricated':True}
    if '--write-draft' in sys.argv:save('verification.json',out)
    existing=js(JOB/'verification.json') if (JOB/'verification.json').exists() else None
    emit({'checks':len(checks),'all_match':out['all_mechanical_checks_match'],'matches_stored_result':existing==out,'failed':[x for x in checks if not x['matches']]})
if __name__=='__main__':main()
