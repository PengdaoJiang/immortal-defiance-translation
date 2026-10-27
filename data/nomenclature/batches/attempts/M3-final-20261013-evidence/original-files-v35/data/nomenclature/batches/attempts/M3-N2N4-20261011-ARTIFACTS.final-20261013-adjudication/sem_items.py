import json,sys,re
from pathlib import Path
from review_reader import JOB
B=[json.loads(x) for x in (JOB/'lossless-review.jsonl').read_text(encoding='utf-8').splitlines()]
D=json.loads((JOB/'text-dictionary.json').read_text(encoding='utf-8'))
def mech(v):return isinstance(v,str) and (re.fullmatch('[A-F0-9]{64}',v) or v.startswith(('build/','data/')))
def trim(v):
    if isinstance(v,dict):
        if '$text' in v:return v['$text']
        return {k:trim(w) for k,w in v.items() if not (k.endswith('sha256') or k in ('reviewed_item_pointer','effective_history_boundary'))}
    if isinstance(v,list):return [trim(w) for w in v]
    return v
if sys.argv[1]=='header':
    print('Candidate columns: id,en,strategy,status,receipt,register,semantic,ecological,phonology,morphology,false-association,derivatives,notes. N2 columns: id,domain,en,scope,source,locator,type,assumptions,strengths,risks,status,notes. OWNER=all substantive owner fields; source hashes/path locators independently verified. Default N4=explicit selected main + displayed owner. Empty arrays omitted, not missing. ITEM variables apply to S-text substitutions; all unique substantive strings printed at first occurrence.');sys.exit()
for b in B[int(sys.argv[1]):int(sys.argv[2])]:
    p=b['record']['P'];q=p['exact_current_projection'];c=b['record']['C']
    text={k:v for k,v in b['new_text'].items() if not mech(v)}
    print('ITEM',b['i'],json.dumps(b['vars'],ensure_ascii=False,separators=(',',':')))
    for k,v in text.items():print(k+'='+v)
    sel=q['selection'];item=q['item'];prom=q['promotion']
    x={'main':[p['selected_rendering_id'],sel['english_main'],sel['raw_selected_expression'],sel['conditional_constructions'],sel['conditional_limit']],
    'item':[item[k] for k in ['kind','depth','cultural_density','recurrence_scope','mistranslation_risk','notes']],
    'candidates':[[v.get(k) for k in ['rendering_id','english_form','strategy','status','review_receipt_id','register','semantic_review','ecological_review','phonology_review','morphology_review','false_association_review','derivatives','notes']] for v in q['rendering_candidates']],
    'N2':[[v.get(k) for k in ['precedent_id','domain','english_form','sense_scope','source_id','locator','evidence_type','cultural_assumptions','strengths','risks','status','notes']] for v in q['english_precedents']],
    'OWNER':prom['owner_rows'],'C':[c['recommendation'],c['reason'],c['finding_ids']]}
    for k,v in [('sources',q['linked_sources']),('names',q['name_analysis']),('aliases',prom['matching_alias_rows']),('variants',prom['matching_variant_rows']),('relations',prom['entity_relation_rows']),('N2direct',p['n2_correspondence']),('condition',p['actual_uses']['conditional_carrier'])]:
        if v:x[k]=v
    n4=p['n4_system_review']
    if len(n4)>2 or n4['canonical_rendering']!=sel['english_main'] or n4['canonical_owner_id']!=item['canonical_owner_id']:x['N4']=n4
    print(json.dumps(trim(x),ensure_ascii=False,separators=(',',':')))
