"""Independent read-only checks, not literary acceptance or a candidate writer."""
import collections, json, re, sys
import audit_read as a
sys.dont_write_bytecode=True
sys.path.insert(0,str(a.ROOT))
from scripts import novel_pipeline as np

def dump(name,obj):
    (a.JOB/'build'/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

p=a.js('data/nomenclature/discovery/m2-d9a4-chinese-successor-20261011.producer.json')
cur=a.js(a.CAND/'nomenclature/input-dispositions.json')
old=a.js('build/cli-construction/m2-local-version-bind-producer-20261007-g/job-01/build/candidate-root/nomenclature/input-dispositions.json')
oldg={g['group_id']:g for g in old['dispositions']}; newg={g['group_id']:g for g in cur['dispositions']}
def changes(x,y,path=''):
    if type(x)!=type(y): return [{'pointer':path,'old':x,'new':y}]
    if isinstance(x,dict):
        out=[]
        for k in sorted(set(x)|set(y)):
            if k not in x or k not in y: out.append({'pointer':path+'/'+k,'old':x.get(k),'new':y.get(k)})
            else: out.extend(changes(x[k],y[k],path+'/'+k))
        return out
    if isinstance(x,list):
        if len(x)!=len(y):return [{'pointer':path,'old':x,'new':y}]
        return [z for i,(xx,yy) in enumerate(zip(x,y)) for z in changes(xx,yy,path+'/'+str(i))]
    return [] if x==y else [{'pointer':path,'old':x,'new':y}]
deltas={gid:changes(g,newg[gid]) for gid,g in oldg.items()}
dump('screening-group-deltas.json',deltas)
pc=a.js('data/nomenclature/discovery/m2-local-version-bind-20261007.counter-review.json')
pa=a.js('data/nomenclature/discovery/m2-local-version-bind-20261007.adjudication.json')
ac={g['group_id']:g for g in pa['group_adjudications']}
inherit=[]
for i,g in enumerate(pc['group_reviews']):
    gid=g['group_id']; ag=ac[gid]
    inherit.append({'group_id':gid,'C_pointer':f'/group_reviews/{i}',
       'old_group_hash_match':g['record_sha256']==np.canonical_payload_sha256(oldg[gid]),
       'C_A_checked_match':g.get('checked_input_ids',oldg[gid]['input_ids'])==ag.get('checked_input_ids',oldg[gid]['input_ids']),
       'A_hash_match':ag['record_sha256']==g['record_sha256'],
       'C_disposition':g['disposition'],'A_disposition':ag['disposition'],
       'current_record_sha256':np.canonical_payload_sha256(newg[gid]),
       'delta_pointers':[d['pointer'] for d in deltas[gid]]})
dump('inherited-group-linkage.json',inherit)
orig={r['claim_id']:r for r in a.rows(a.CAND/'nomenclature/chinese-origins.tsv')}
items={r['item_id']:r for r in a.rows(a.CAND/'nomenclature/items.tsv')}
pm=a.para_map(); org=[]
for d in p['chinese_production_decisions']:
    row=orig[d['local_claim_id']]; anchors=[x['anchor'] for x in d['local_anchor_locks']]
    expected='；'.join(f'{anchor}：{pm[anchor]["zh_critical"].strip()}' for anchor in anchors)
    check={'item_id':d['item_id'],'claim_id':row['claim_id'],
       'local_anchor_count':len(anchors),'paragraph_hashes_match':all(pm[x['anchor']]['critical_sha256']==x['sha256'] for x in d['local_anchor_locks']),
       'claim_quotes_exact_trimmed_paragraphs':row['evidence_excerpt_or_fact']==expected,
       'locator_matches_all_anchors':row['locator']=='；'.join(anchors),
       'all_required_fields_nonempty':all(items[d['item_id']].get(k) for k in ['zh_form','kind','depth','cultural_density','recurrence_scope','mistranslation_risk','first_source_unit','context_anchor']),
       'earlier_literal_hits':[k for k,v in pm.items() if k<d['first_literal_anchor'] and d['canonical_zh'] in v['zh_critical']]}
    org.append(check)
dump('organization-mechanical-checks.json',org)
rr=a.rows(a.CAND/'task-receipts.tsv'); official=a.rows('data/governance/task-receipts.tsv')
receiptdelta=[]
for x,y in zip(official,rr):
    if x!=y: receiptdelta.append({'receipt_id':x['receipt_id'],'changes':changes(x,y)})
ids={'RCP-20261007-4001','RCP-20261007-4002','RCP-20261007-4003'}
deps={t:[r for r in a.rows(a.CAND/'nomenclature'/t) if any(v in ids for v in r.values())] for t in ['chinese-origins.tsv','name-analysis.tsv','dossiers.tsv']}
dump('old-project-lifecycle-audit.json',{'registry_deltas':receiptdelta,'dependencies':deps})
f=a.lines(a.CAND/'chinese-successors/field-diff.jsonl')
z=a.lines(a.CAND/'chinese-successors/origin-successors-sidecar-only.jsonl')[0]['candidate_row']['evidence_excerpt_or_fact']
try: decoded=json.loads('"'+orig['ZHOR-020256']['evidence_excerpt_or_fact']+'"')
except json.JSONDecodeError: decoded=None
summary={'old_group_count':len(oldg),'current_group_count':len(newg),'new_groups':len(set(newg)-set(oldg)),
    'input_total':sum(len(g['input_ids']) for g in newg.values()),'group_modes':dict(collections.Counter(g['mode'] for g in newg.values())),
    'old_group_changes':dict(collections.Counter(d['pointer'].split('/')[1] for dd in deltas.values() for d in dd)),
    'old_C_records':len(inherit),'inheritance_mismatches':[x for x in inherit if not(x['old_group_hash_match'] and x['C_A_checked_match'] and x['A_hash_match'])],
    'org_checks':len(org),'org_quote_mismatches':[x['claim_id'] for x in org if not x['claim_quotes_exact_trimmed_paragraphs']],
    'org_anchor_mismatches':[x['item_id'] for x in org if not x['paragraph_hashes_match']],
    'Z20256_decoded_equals_locked_payload':decoded==z,'Z20256_anchor_segments':len(re.findall(r'SU-\d{6}-P\d{4}',decoded or '')),
    'receipt_deltas':len(receiptdelta),'old_project_dependent_rows':{k:len(v) for k,v in deps.items()}}
dump('mechanical-summary.json',summary); a.emit(summary)
