"""Mechanical evidence checks only; literary judgments remain in judgments.tsv."""
import sys
sys.dont_write_bytecode = True
import json, collections
import review_reader as r

checks=[]
def check(path, expected=None, size=None, purpose='mechanical integrity only'):
    text=r.read(path,purpose,expected)
    b=(r.ROOT/path).read_bytes()
    if size is not None: assert len(b)==size,(path,len(b),size)
    checks.append({'path':path,'sha256':r.sha(b),'bytes':len(b),'expected_match':True})
    return text

p=r.pj()
assert len(p['item_records'])==106
assert p['input_manifest_sha256']=='0C339DE1C0227329DCDA0D432F6C6061A8732DEBC1061CE66E78D7BD5F98BA44'
assert p['subject_sha256']=='332C52B8680678350AF76D2B5FF61CB12BB72163BDC3894E13E58D98C62FBF96'
native='build/native-construction/m3-p-species-artifacts-20261013/final-standard-species-v10-20261013/'
locks=json.loads(check(native+'output-locks.json','6D7B4B86B1FA4E14A859E2F533EDFE75F2567E92BED725FBF2481940431B781F'))
for x in locks['files']:check(x['path'],x['sha256'],x['bytes'])
for a in p['attachments']:check(a['candidate_local_path'],a['sha256'],a['bytes'])
idxpath='build/native-construction/m3-final-combination-astra-20261013/evidence-archive-v9/installation-root/data/nomenclature/batches/attempts/M3-final-20261013-evidence/archive-index-v8.json'
idx=json.loads(check(idxpath,'3F55C063E5B91FCED21ED6D9D59F524B8C0D4C5264BC9564304E1DD4F596194D'))
inventory=json.loads(r.read('build/native-construction/m3-p-species-artifacts-20261013/final-standard-v7-check-20261013/direct-effective-local-chain-archive-check.json','relevant direct-bundle verification'))
entries=idx['files']
direct=[]
for x in inventory['rows']:
    if 'SPECIES' not in x['applicable_scope'] and 'U4' not in x['applicable_scope']:continue
    check(x['path'],x['sha256'],x['bytes'])
    hits=[a for a in entries if a['original_path']==x['path'] and a['sha256']==x['sha256']]
    assert hits,('missing exact archive',x['path'])
    a=hits[0];check(a['candidate_local_path'],a['sha256'],a['bytes'])
    direct.append({'original_path':x['path'],'sha256':x['sha256'],'archive_copy':a['candidate_local_path'],'role':x['required_role']})
# Formal full P/C/A entries already read; verify their archived copies by exact original path.
formal=[]
for directory in ['M3-species-20261007-complete','M3-species-20261007-local-final','M3-spirit-interfaces-20261011-final']:
    for path in sorted((r.ROOT/'data/nomenclature/batches/attempts'/directory).glob('*')):
        if not path.is_file() or path.suffix not in {'.md','.json'}:continue
        rel=path.relative_to(r.ROOT).as_posix();b=path.read_bytes();h=r.sha(b)
        # All actual formal entries are reachable, not every historical dependency recursively audited.
        hits=[a for a in entries if a['original_path']==rel and a['sha256']==h]
        if not hits:continue
        a=hits[0];check(rel,h,len(b));check(a['candidate_local_path'],h,len(b))
        formal.append({'path':rel,'sha256':h,'archive_copy':a['candidate_local_path']})

cur=next(a for a in p['attachments'] if a['formal_target_path'].endswith('/actual-use-current.jsonl'))
records=[json.loads(l) for l in (r.ROOT/cur['candidate_local_path']).read_text('utf-8-sig').splitlines()]
assert len(records)==19565
counts=collections.Counter()
local=[]
for no,row in enumerate(records,1):
    c=row['current_projection'];name=c['source_path'].rsplit('/',1)[-1];counts[name]+=1
    if 'local-A' in c['source_path']:local.append({'line':no,'payload':c['payload']})
assert len(local)==23
opinions=[]
for line in (r.JOB/'judgments.tsv').read_text('utf-8').splitlines()[1:]:
    num,why=line.split('\t',1);opinions.append('NOM-'+num.zfill(6))
assert len(opinions)==len(set(opinions))==106
assert set(opinions)=={x['item_id'] for x in p['item_records']}
report={'kind':'mechanical-only; no literary acceptance','P_sha256':r.sha((r.ROOT/r.P_PATH).read_bytes()),'P_manifest':p['input_manifest_sha256'],'P_subject':p['subject_sha256'],'native_final_P_output_files':len(locks['files']),'attachment_count':len(p['attachments']),'current_records':len(records),'current_record_sources':dict(counts),'local_literary_payloads':len(local),'relevant_direct_bundle_files':len(direct),'direct_bundle_archive_matches':direct,'formal_archive_matches':formal,'checks':checks,'errors':[]}
(r.JOB/'input-integrity-qa.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n','utf-8')
print(json.dumps({k:v for k,v in report.items() if k not in ['checks','direct_bundle_archive_matches','formal_archive_matches']},ensure_ascii=False))

# Bounded new reading of unchanged Chinese: concrete current-use checks, not whole-book rereading.
wins=[(1155,38,47),(243,12,18),(1440,12,21),(1440,40,49),(1630,15,25),(1217,27,46),(1218,1,48),(1237,40,49)]
paras=[json.loads(l) for l in r.read('build/manifests/paragraphs.jsonl','bounded Chinese new-reading source','EBE43470FE1D43775AB76999A4E1C69BE93487AC96F20287F88C80C5C70C9204').splitlines()]
selected=[]
for u,lo,hi in wins:
    for a in paras:
        if a['source_unit_id']==f'SU-{u:06}' and lo<=a['ordinal']<=hi:selected.append(a)
(r.JOB/'new-chinese-windows.jsonl').write_text(''.join(json.dumps(a,ensure_ascii=False)+'\n' for a in selected),'utf-8')
r.pages('new-chinese','\n'.join(a['paragraph_id']+' '+a['zh_critical'] for a in selected),11000)
