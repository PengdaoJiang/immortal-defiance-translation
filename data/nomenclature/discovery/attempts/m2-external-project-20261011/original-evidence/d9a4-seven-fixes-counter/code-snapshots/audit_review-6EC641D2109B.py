from inspect_review import *
V=J/'build'; V.mkdir(exist_ok=True)
def save(name,v): (V/name).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
locks=js(B/'output-locks.json')
out({'lock_sample':locks['files'][0]})
checks=[]
for x in locks['files']:
    p=N/x['path']
    checks.append({'path':x['path'],'expected':x['sha256'],'actual':sha(p),'ok':sha(p)==x['sha256']})
save('candidate-lock-audit.json',checks)
old={g['group_id']:g for g in js(O/'nomenclature/input-dispositions.json')['dispositions']}
diffs=[]
for g in S['dispositions']:
    og=old.get(g['group_id'],{})
    if g!=og:
        diffs.append({'group_id':g['group_id'],'changed_fields':{k:{'old':og.get(k),'new':g.get(k)} for k in set(og)|set(g) if og.get(k)!=g.get(k)}})
save('group-differences.json',diffs)
tables={}
for f,key in [('items.tsv','item_id'),('chinese-origins.tsv','claim_id'),('name-analysis.tsv','name_analysis_id'),('forms.tsv','form_id'),('dossiers.tsv','dossier_id')]:
    before={x[key]:x for x in tab(O/'nomenclature'/f)}
    changed=[]
    for line,row in enumerate(tab(N/'nomenclature'/f),2):
        oldrow=before.get(row[key],{})
        if oldrow!=row:
            changed.append({'id':row[key],'line':line,'fields':{k:{'old':oldrow.get(k),'new':row[k]} for k in row if oldrow.get(k)!=row[k]}})
    tables[f]=changed
save('table-differences.json',tables)
deps=[]
for f,ids in A['active_old_project_dependencies'].items():
    key='claim_id' if f=='chinese-origins.tsv' else 'name_analysis_id'
    oldrows={x[key]:x for x in tab(O/'nomenclature'/f)}
    for line,row in enumerate(tab(N/'nomenclature'/f),2):
        if row[key] in ids:
            deps.append({'table':f,'id':row[key],'line':line,'row':row,'row_sha256':digest(row),'same_as_old_candidate':row==oldrows[row[key]],'field':'evidence_receipt_id' if f=='chinese-origins.tsv' else 'review_receipt_id'})
save('dependency-119-audit.json',deps)
out({'locks':len(checks),'lock_failures':[x for x in checks if not x['ok']],'changed_groups':len(diffs),'changed_tables':{k:[{'id':x['id'],'line':x['line'],'fields':list(x['fields'])} for x in v] for k,v in tables.items()},'dependencies':len(deps),'dependency_changed':[x['id'] for x in deps if not x['same_as_old_candidate']]})
