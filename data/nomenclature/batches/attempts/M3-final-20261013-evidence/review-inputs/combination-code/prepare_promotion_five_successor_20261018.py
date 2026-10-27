"""Five unsigned N4-only successors; reuse existing serialization and local validator."""
import copy
import json
import shutil
import sys
from collections import Counter
from pathlib import Path
from prepare_use_association import sha, js, jl, tsv, save, savejl, rel, pointer
from prepare_abilities_rework_v8 import files_lock

ROOT = Path(__file__).resolve().parents[3]
W = Path(__file__).resolve().parent
TASK = '/root/m3_final_combination_astra'
AUTHOR = '/root/m3_p_places_materials'
SOURCE = ROOT/'build/native-construction/m3-p-places-materials-20261013/promotion-residual-53-20261018/v2'
OUT = W/'promotion-five-successor-20261018/prepared-standard'
INSTALL = OUT/'installation-root'
RESERVATIONS = W/'promotion-five-successor-20261018/receipt-id-reservations.json'
FINAL = W/'final-installation-candidate-20261018'
COMMON = 'data/nomenclature/batches/attempts/M3-places-materials-promotion-residual-53-20261018'
EXPECTED_CODE = '564C2A2EA6C7C198521B5E6A69D4FDF2150497AE17B03B18A2C1DBB767B77094'

def ref(path):
    return {'path': rel(path), 'sha256': sha(path), 'bytes': path.stat().st_size}

def main():
    assert not OUT.exists(), 'Never overwrite frozen/partial output'
    assert sha(RESERVATIONS) == '91FEA331C645285076176F65AD76B65A166D6C8574CE5D813E1665C7B60D476A'
    code = ROOT/'scripts/novel_pipeline.py'
    registry = ROOT/'data/governance/task-receipts.tsv'
    assert sha(code) == EXPECTED_CODE
    assert sha(registry) == 'C8EB5A5AD585C3C9D331E3851E5A832A65E5AF6C1838B31A5739202C0DF0B4A2'
    lock = SOURCE/'output-locks.json'
    assert sha(lock) == '338B2500172CD6C10176F175942D259B0F8EDB38F0364273207C6DDCAC00C4E7'
    source_files = js(lock)['files'] + [ref(lock)]
    direct_inputs = js(SOURCE/'input-locks.json')['files']
    for entry in direct_inputs:
        p = ROOT/entry['path']
        assert sha(p) == entry['sha256'] and p.stat().st_size == entry['bytes']
    # Keep the corrected predecessor and actual C return as raw historical
    # evidence, but only v2 supplies current after values.
    source_files += [e for e in direct_inputs if (ROOT/e['path']).parent == SOURCE.parent
                     or e['path'].endswith('/m3-promotion-five-counter-20261018/increment-review-return.md')]
    for entry in source_files:
        p = ROOT/entry['path']
        assert sha(p) == entry['sha256'] and p.stat().st_size == entry['bytes']
    delta_path = SOURCE/'exact-n4-delta.jsonl'
    assert sha(delta_path) == 'E9B0715C0C1BF8F480642C7B616B7E6D80183D31CEFBB0CD40AC2E4B0DF6510D'
    deltas = jl(delta_path)
    six_path = SOURCE/'exact-six-condition-delta.jsonl'
    assert sha(six_path) == '7D77B6D148155B6A29CA173FED8C80727439380115DB2EE3AAF125C7A2C453C5'
    six = {d['item_id']:d for d in jl(six_path)}
    assert len(six) == 6
    before_lines = (SOURCE.parent/'exact-n4-delta.jsonl').read_bytes().splitlines()
    current_lines = delta_path.read_bytes().splitlines()
    assert len(before_lines) == len(current_lines) == 53
    prior_prose = (SOURCE.parent/'producer.md').read_text(encoding='utf-8-sig')
    for old_line, current_line in zip(before_lines,current_lines):
        original, current = json.loads(old_line),json.loads(current_line)
        assert original['item_id'] == current['item_id']
        change = six.get(current['item_id'])
        if change is None:
            assert old_line == current_line
        else:
            assert original['after']['conditions_and_limits'] == change['before']
            assert current['after']['conditions_and_limits'] == change['after']
            original['after']['conditions_and_limits'] = change['after']
            assert original == current
            md = change['producer_md_change']
            assert prior_prose.count(md['before']) == 1
            prior_prose = prior_prose.replace(md['before'],md['after'],1)
    assert prior_prose == (SOURCE/'producer.md').read_text(encoding='utf-8-sig')
    assert len(deltas) == len({d['item_id'] for d in deltas}) == 53
    assert Counter(d['batch_id'].split('-')[-1] for d in deltas) == {'PLACES':40, 'FORMATIONS':7, 'MATERIALS':4, 'MEASURES':1, 'WANGLIN':1}
    assert all(d['operation'] == 'add' and d['producer_task_id'] == AUTHOR and not d['table_mutations'] and not d['actual_use_mutations'] for d in deltas)
    bindings_path = FINAL/'current18-P-C-A-bindings.json'
    assert sha(bindings_path) == 'B960C35DF79661E959D7B9218FAEC93F40102B220DEF977B2118BE5F4C080375'
    bindings = {d['batch_id']:d for d in js(bindings_path)['packages']}
    baseline_locks = {r['path']:r for r in js(FINAL/'output-locks.json')['files']}
    candidate = FINAL/'candidate-root'
    paths = {key:candidate/path for key,path in {'items':'nomenclature/items.tsv','renderings':'nomenclature/rendering-candidates.tsv','terms':'termbase/terms.tsv','entities':'termbase/entities.tsv'}.items()}
    inputs = [ref(code),ref(registry),ref(RESERVATIONS),ref(bindings_path),ref(lock)] + direct_inputs
    for p in paths.values():
        assert sha(p) == baseline_locks[rel(p)]['sha256']
        inputs.append(ref(p))
    # Read existing rows for the 53 exact local checks, not whole-pool QA.
    items = {r['item_id']:r for r in tsv(paths['items'])}
    rendering_by_item = {}
    for r in tsv(paths['renderings']):
        if r['status'] == 'approved':
            rendering_by_item.setdefault(r['item_id'], []).append(r)
    terms = {'terms':tsv(paths['terms']), 'entities':tsv(paths['entities'])}
    sys.path.insert(0,str(ROOT/'scripts'))
    import novel_pipeline as pipeline
    mappings, attachments = [], []
    for entry in source_files:
        src = ROOT/entry['path']
        if src.parent == SOURCE:
            target = COMMON+'/v2/'+src.name
        elif src.parent == SOURCE.parent:
            target = COMMON+'/predecessor/'+src.name
        else:
            target = COMMON+'/prestandard-counter/'+src.name
        dst = INSTALL/target
        dst.parent.mkdir(parents=True,exist_ok=True); shutil.copyfile(src,dst)
        assert sha(dst) == entry['sha256']
        formal = ROOT/target
        existing = sha(formal) if formal.is_file() else None
        assert existing in (None,entry['sha256'])
        evidence_scope = 'Actual original P current v2 locked 53-declaration increment; not confirmation of future standard P/C/A' if src.parent == SOURCE else 'Exact historical predecessor or actual prestandard C return; not the current 53 after-values or a future standard signature'
        mappings.append({'source_path':rel(src),'source_sha256':sha(src),'candidate_local_path':rel(dst),'formal_target_path':target,'candidate_sha256':sha(dst),'bytes':src.stat().st_size,'formal_existing_sha256':existing,'root_action':'already-identical-do-not-overwrite' if existing else 'new-exact-byte-archive','scope':evidence_scope})
        attachments.append({'formal_target_path':target,'candidate_local_path':rel(dst),'original_source_path':rel(src),'sha256':sha(src),'bytes':src.stat().st_size,'scope':evidence_scope})
    packages, templates, local_checks, metadata_changes = [], [], [], []
    for reservation in js(RESERVATIONS)['packages']:
        batch = reservation['batch_id']; name = batch.split('-')[-1]; b = bindings[batch]
        p = ROOT/b['producer']['output_path']; cp = ROOT/b['counter_reviewer']['output_path']; ap = ROOT/b['adjudicator']['output_path']
        for path,entry in [(p,b['producer']),(cp,b['counter_reviewer']),(ap,b['adjudicator'])]:
            assert sha(path) == entry['output_sha256']; inputs.append(ref(path))
        old, c, a = js(p),js(cp),js(ap)
        new = copy.deepcopy(old)
        assert old['producer_task_id'] == AUTHOR
        these = [d for d in deltas if d['batch_id'] == batch]
        changed = {d['item_id'] for d in these}
        for d in these:
            assert d['baseline_producer'] == {'path':rel(p),'sha256':sha(p)}
            parent,key = pointer(new,d['target_pointer'])
            assert key == 'promotion_representation' and key not in parent
            assert parent == d['precondition']['n4_system_review']
            index = int(d['target_pointer'].split('/')[2])
            record = new['item_records'][index]
            assert record['item_id'] == d['item_id']
            parent[key] = copy.deepcopy(d['after'])
            errors = pipeline._validate_m3_promotion_representation(
                parent[key],item=items[d['item_id']],approved_renderings=rendering_by_item[d['item_id']],
                termbase_tables=terms,producer_task_id=AUTHOR,label=batch+'/'+d['item_id'],item_record=record,
                producer_attachments=new['attachments'])
            assert not errors, errors
            local_checks.append({'batch_id':batch,'item_id':d['item_id'],'target_pointer':d['target_pointer'],'errors':errors,'check':'Existing exact-field and hash-lock local predicate only; not literary acceptance'})
        restored = copy.deepcopy(new['item_records'])
        for r in restored:
            if r['item_id'] in changed:
                del r['n4_system_review']['promotion_representation']
        assert restored == old['item_records'], 'Only authorized 53 N4 additions may change item records'
        assert new['subject_sha256'] == b['subject_sha256'] and new['input_manifest_sha256'] == b['input_manifest_sha256']
        manifest = ROOT/new['input_manifest']['formal_target_path']
        assert sha(manifest) == new['input_manifest']['sha256']; inputs.append(ref(manifest))
        # Preserve every old signature as historical data, never as new confirmation.
        retired = ['candidate_state','mechanical_preparation','producer_task_id','actual_producer_confirmation','reserved_receipts_only','final_binding_and_inheritance']
        new['historical_final_M2_predecessor_metadata_not_current_signature'] = {k:copy.deepcopy(old[k]) for k in retired if k in old}
        new.pop('producer_task_id',None)
        new.pop('actual_producer_confirmation',None)
        new['candidate_state'] = 'Unsigned exact original-P N4 promotion successor; actual P must confirm these bytes, followed by actual independent C/A. Original signatures remain historical only.'
        new['mechanical_preparation'] = {'task_id':TASK,'literary_authorship':False,'actual_P_pending':True,'final_producer_confirmed':False,'expected_original_P_task_id':AUTHOR,'only_N4_additions':len(these),'no_new_guard_or_manifest_rebinding':True}
        new['reserved_receipts_only'] = [{'batch_id':batch,'role':role,'reserved_receipt_id':rid,'future_output_path':reservation['formal_target'][{'producer':'producer','counter-reviewer':'counter_review','adjudicator':'adjudication'}[role]],'reservation_only':'true'} for role,rid in reservation['reserved_ids'].items()]
        new['final_binding_and_inheritance'] = {
            'mechanical_task_id':TASK,'actual_prior_P':ref(p),
            'actual_prior_receipts_not_new_signatures':[copy.deepcopy(b[k]) for k in ('producer','counter_reviewer','adjudicator')],
            'M3_subject_changed_item_ids':[],'M2_subject_changed_item_ids':[],
            'unchanged_valid_literary_reasoning_and_all_voice_conditions_directly_inherited':True,
            'current_confirmation_and_applicable_independent_responsibility_pending':True,
            'actual_original_P_increment':copy.deepcopy(attachments),
            'new_N4_declaration_item_ids':sorted(changed),
            'prior_guard_execution_is_historical_only':True,'no_guard_or_rebinding_executed_in_this_preparation':True,
            'same_input_manifest_and_subject_preserved_without_recomputation':True}
        new['attachments'].extend(copy.deepcopy(attachments))
        unsigned = INSTALL/reservation['formal_target']['producer']; save(unsigned,new)
        assert all(new[k] == old[k] for k in ('input_manifest_sha256','subject_sha256','input_manifest','complete_literary_evidence_archive'))
        assert new['attachments'][:-len(attachments)] == old['attachments']
        assert all(newr['actual_uses'] == oldr['actual_uses'] for oldr,newr in zip(old['item_records'],new['item_records']))
        metadata_changes.append({'batch_id':batch,'changed_top_level_fields':[k for k in set(old)|set(new) if old.get(k)!=new.get(k) and k!='item_records'],'item_record_changes':[d['target_pointer'] for d in these],'old_confirmation_only_historical':True,'no_changed_table_value_actual_use_subject_or_input':True})
        package={'batch_id':batch,'items':len(new['item_records']),'new_declarations':len(these),'unsigned_P':ref(unsigned),'future_formal_P_target':reservation['formal_target']['producer'],'subject_sha256':new['subject_sha256'],'input_manifest_sha256':new['input_manifest_sha256'],'actual_prior_P':ref(p),'actual_prior_C':ref(cp),'actual_prior_A':ref(ap),'reserved_ids_only':reservation['reserved_ids'],'author_confirmation_required':True}
        packages.append(package)
        cb = {r['item_id']:(n,r) for n,r in enumerate(c['item_reviews'])}
        ab = {r['item_id']:(n,r) for n,r in enumerate(a['item_adjudications'])}
        assert set(cb) == set(ab) == {r['item_id'] for r in new['item_records']}
        reviews=[]
        for n,r in enumerate(new['item_records']):
            ci,cr=cb[r['item_id']]; ai,ar=ab[r['item_id']]
            assert cr['item_subject_sha256']==ar['item_subject_sha256']==r['item_subject_sha256']
            reviews.append({'item_id':r['item_id'],'item_subject_sha256':r['item_subject_sha256'],'recommendation':None,'reason':None,'reading_claim':None,
                'current_P_pointer':'/item_records/'+str(n),'current_P_actual_uses_pointer':'/item_records/'+str(n)+'/actual_uses','current_selected_rendering_id':r['selected_rendering_id'],
                'bounded_new_N4_declaration':r['item_id'] in changed,
                'new_N4_pointer':('/item_records/'+str(n)+'/n4_system_review/promotion_representation') if r['item_id'] in changed else None,
                'inheritance_scope':'Only the new N4 declaration requires new bounded reasoning; all prior unchanged values/uses/limits retain actual old responsibility.' if r['item_id'] in changed else 'Unchanged entire item: exact full prior C/A below are inherited evidence, not this C signature or a claim of rereading.',
                'inherited_exact_C_reference':{**ref(cp),'pointer':'/item_reviews/'+str(ci)},'inherited_exact_A_reference':{**ref(ap),'pointer':'/item_adjudications/'+str(ai)},
                'inherited_complete_C_item_not_new_review':copy.deepcopy(cr),'inherited_complete_A_item_not_new_adjudication':copy.deepcopy(ar)})
        template={'schema_version':1,'dossier_type':'m3-n2-n4-naming-counter-review','stage':'M3','batch_id':batch,
            'producer_receipt_id':reservation['reserved_ids']['producer'],'producer_output_sha256':None,
            'subject_sha256':new['subject_sha256'],'input_manifest_sha256':new['input_manifest_sha256'],'item_reviews':reviews,
            'counter_reviewer_task_id':None,'context_policy':None,'recommendation':None,'reason':None,'reading_scope':None,
            'current_locked_P':None,'current_P_confirmation':None,'exact_unsigned_P_preparation':ref(unsigned),
            'current_input_manifest':copy.deepcopy(new['input_manifest']),'current_P_attachment_bindings':copy.deepcopy(new['attachments']),
            'complete_literary_evidence_archive':copy.deepcopy(new['complete_literary_evidence_archive']),
            'mechanical_template':{'task_id':TASK,'intended_actual_C_task_id':'/root/m3_final_four_repairs_c_20261018','reserved_counter_receipt_only':reservation['reserved_ids']['counter-reviewer'],
                'not_a_review_or_reading_claim':True,'actual_P_not_yet_confirmed':True,
                'instructions':'After the real P freezes exact successor bytes, bind its actual hash and confirmation here. This unsigned-preparation hash is NOT a signed P hash. Actual C supplies decisions/reasons/reading scope/context and freezes. The 53 new declarations require actual bounded independent review; 573 unchanged items keep full old judgments and conditions without new whole-package research. No future A or receipts.'}}
        tp=OUT/'C-mechanical-templates'/name.lower()/'counter-review.template.json'; save(tp,template)
        templates.append({'batch_id':batch,'template':ref(tp),'items':len(reviews),'new_N4_items':len(these),'unchanged_items':len(reviews)-len(these),'actual_P_binding_pending':True})
    assert len(local_checks)==53 and sum(p['items'] for p in packages)==626
    savejl(OUT/'exact-applied-N4-deltas.jsonl',deltas)
    savejl(OUT/'delivery-metadata-changes.jsonl',metadata_changes)
    savejl(OUT/'source-target-hash-manifest.jsonl',mappings)
    save(OUT/'local-promotion-check.json',{'code':ref(code),'local_calls':53,'errors':[],'governed_item_records_unchanged_except_53_additions':True,'all_626_subject_fingerprints_and_5_input_manifest_strings_unchanged':True,'actual_uses_and_existing_attachments_unchanged':True,'global_guard_or_batch_QA':False,'literary_acceptance':False,'checks':local_checks})
    save(OUT/'input-locks.json',{'files':inputs,'exact_original_P_output_lock':ref(lock),'scope':'Only assigned five current P/C/A, exact53 additions and four existing tables for local predicate; no whole-pool subject recomputation or archive rescan'})
    save(OUT/'C-mechanical-templates/handoff.json',{'packages':templates,'item_reviews':626,'bounded_new_items':53,'unchanged_items_with_complete_prior_C_A':573,'all_current_decisions_and_reading_claims_unfilled':True,'actual_signed_P_hashes_pending':True})
    files_lock(OUT/'C-mechanical-templates')
    save(OUT/'handoff.json',{'mechanical_task_id':TASK,'candidate_root_absolute':str(INSTALL),'packages':packages,'exact_P_increment':ref(lock),'archive_only_raw_author_increment_mapping':ref(OUT/'source-target-hash-manifest.jsonl'),'unsigned_P_files_must_not_be_archived_as_signed_P':True,'C_templates':ref(OUT/'C-mechanical-templates/output-locks.json'),'limited_check':ref(OUT/'local-promotion-check.json'),'no_table_or_current_use_mutations':True,'old_13_packages_and_final54_and_15_tables_untouched':True,'formal_registry':ref(registry),'historical86_already_formal_do_not_append_again':True,'no_receipts_lifecycle_guard_or_formal_writes':True,'next':'Root sends exact unsigned P files to same original P; after actual confirmation bind real P hashes into C templates. Final54 successor only after actual new independent C/A.','future_final_manifest_notes_only':'本表承载完整命名结构与英语组合；结构及命名组合的正式接受以真实 PROJECT 链与对应 M3 快照为准。完成布尔字段表示结构覆盖，不单独构成 M3 接受。','manifest_note_not_applied_now':True,'script':ref(Path(__file__).resolve())})
    assert sha(code)==EXPECTED_CODE and sha(registry)==inputs[1]['sha256']
    for row in source_files:
        assert sha(ROOT/row['path'])==row['sha256']
    files_lock(OUT)
    print(json.dumps({'root':rel(OUT),'output_lock_sha256':sha(OUT/'output-locks.json'),'handoff_sha256':sha(OUT/'handoff.json'),'C_templates_lock_sha256':sha(OUT/'C-mechanical-templates/output-locks.json'),'raw_archive_mapping_sha256':sha(OUT/'source-target-hash-manifest.jsonl'),'unsigned_P':[{'batch':p['batch_id'],'sha256':p['unsigned_P']['sha256']} for p in packages],'local_checks':53,'errors':0},ensure_ascii=False),flush=True)

if __name__ == '__main__':
    main()
