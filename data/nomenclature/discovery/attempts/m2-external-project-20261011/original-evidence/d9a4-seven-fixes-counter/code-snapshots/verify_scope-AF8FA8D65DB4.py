from inspect_review import *
from collections import Counter
V=J/'build'
G={g['group_id']:g for g in S['dispositions']}
OG={g['group_id']:g for g in js(O/'nomenclature/input-dispositions.json')['dispositions']}
I={r['item_id']:r for r in tab(N/'nomenclature/items.tsv')}
checks={}
checks['26_notes_equal_locked_A']={x['item_id']:I[x['item_id']]['notes']==x['current_exact_notes'] for x in A['changed_notes_adjudications']}
h=A['bounded_repair_evidence']['C04_hualing']['required_single_member_semantics']
gh=G[h['group_id']]
checks['hualing_selected_fields_differences']={k:{'expected':v,'actual':gh.get(k)} for k,v in h.items() if v!=gh.get(k)}
n7=G['M2-SCREEN-NEG-FIRST-N07']; o7=OG[n7['group_id']]
checks['N07_remaining10']={k:n7[k]==[v for v in o7[k] if v not in ('item:NOM-000058','NOM-000058') and not(isinstance(v,dict) and v.get('anchor')=='SU-000019-P0023')] for k in ['input_ids','item_ids','local_anchors']}
checks['N07_other_fields_changed']=[k for k in n7 if k not in ['input_ids','item_ids','local_anchors','rationale'] and n7[k]!=o7[k]]
n2=G['M2-SCREEN-NEG-FIRST-N02']; q=A['bounded_repair_evidence']['C04_qianfeng']
checks['N02_three_fields_match']={k:n2[k]==v['new'] for k,v in q['exact_three_field_changes'].items()}
checks['N02_preserve']={k:n2[k]==v for k,v in q['preserve'].items()}
checks['source_table_unchanged']=sha(N/'research/sources.tsv')==sha(O/'research/sources.tsv')
dos=next(x for x in tab(N/'nomenclature/dossiers.tsv') if x['dossier_id']=='DOS-008004')
checks['DOS_selected_notes']=dos['notes']==A['bounded_repair_evidence']['C05_correct_DOS']['selected_payload']['new']
orig={r['claim_id']:r for r in tab(N/'nomenclature/chinese-origins.tsv')}
oldorig={r['claim_id']:r for r in tab(O/'nomenclature/chinese-origins.tsv')}
checks['old6049_unchanged']=orig['ZHOR-006049']==oldorig['ZHOR-006049']
checks['20262']={k:orig['ZHOR-020262'][k] for k in ['locator','evidence_excerpt_or_fact','accessed_at']}
checks['forms_unchanged']=sha(N/'nomenclature/forms.tsv')==sha(O/'nomenclature/forms.tsv')
registry={r['receipt_id']:r for r in tab(N/'task-receipts.tsv')}
oregistry={r['receipt_id']:r for r in tab(O/'task-receipts.tsv')}
checks['old400x_registry_changes']={k:{f:{'old':oregistry[k][f],'new':v} for f,v in registry[k].items() if oregistry[k][f]!=v} for k in ['RCP-20261007-4001','RCP-20261007-4002','RCP-20261007-4003']}
delta=js(R/'build/cli-construction/m2-local-version-bind-counter-20261007-m/job-01/build/name106-review-receipt-delta.json')
deps=js(V/'dependency-119-audit.json')
checks['name106_delta_ids_match']=set(x['name_analysis_id'] for x in delta['changes'])==set(x['id'] for x in deps if x['table']=='name-analysis.tsv')
checks['name106_receipts_match']=all(x['row'][x['field']]=='RCP-20261007-4002' for x in deps if x['table']=='name-analysis.tsv')
checks['119_rows_unchanged']=all(x['same_as_old_candidate'] for x in deps)
checks['old_C_groups_match_old_candidate']=all(x['record_sha256']==digest(OG[x['group_id']]) for x in C['group_reviews'])
checks['old_A_groups_match_old_candidate']=all(x['record_sha256']==digest(OG[x['group_id']]) for x in A['group_adjudications'])
checks['old_CA_scope_match']=all(x['checked_input_ids']==next(y for y in C['group_reviews'] if y['group_id']==x['group_id'])['checked_input_ids'] for x in A['group_adjudications'])
checks['old_C_group_count']=len(C['group_reviews'])
checks['old_A_dispositions']=dict(Counter(x['disposition'] for x in A['group_adjudications']))
checks['unchanged_old_A_nonaccepted']=[{'group_id':x['group_id'],'disposition':x['disposition'],'checked_input_ids':x['checked_input_ids']} for x in A['group_adjudications'] if x['disposition']!='accepted' and G.get(x['group_id'])==OG[x['group_id']]]
checks['new_input_count']=sum(len(x['input_ids']) for x in G.values())
checks['new_group_count']=len(G)
checks['sidecar_changes']={}
for p in (N/'chinese-successors').glob('*.jsonl'):
    op=O/'chinese-successors'/p.name
    if op.exists() and sha(op)!=sha(p):
        nr,orr=jl(p),jl(op)
        checks['sidecar_changes'][p.name]={'old_count':len(orr),'new_count':len(nr),'changed_lines':[i+1 for i,(a,b) in enumerate(zip(orr,nr)) if a!=b]}
(V/'targeted-consistency-checks.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
out(checks)
