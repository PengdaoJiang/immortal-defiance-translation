import json, hashlib, collections, sys
from pathlib import Path
sys.argv=['review_tools.py','noop']
from review_tools import ROOT, JOB, P, PP, read, att, sha

def dump(name,obj):
    (JOB/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
rows=[json.loads(s) for s in att('actual-use-current.jsonl').splitlines()]
shared=[json.loads(s) for s in att('shared-package-bounded-records.jsonl').splitlines()]
def key(x): return json.dumps(x,ensure_ascii=False,sort_keys=True)
payloads={key(x['current_projection']['payload']) for x in rows}
print('shared payload matches',sum(key(x['current_projection']['payload']) in payloads for x in shared),'/',len(shared))

ba='data/nomenclature/batches/attempts/M3-N2N4-0079-20261011-remaining/'
mapping=json.loads(read(ba+'P-BA-source-mapping.json'))
delta=json.loads(read(ba+'P-BA-literary-delta.json'))
bj='build/cli-construction/m3-owner-and-0079-closeout-20261007-bj/job-02/'
route_delta=json.loads(read(bj+'precise-delta.json'))
find=[]
for n,r in enumerate(rows,1):
    q=r['current_projection']['payload']; i=q.get('item_id')
    if 'current_literary_record' in q and i in mapping['correspondence_overrides']:
        expected=mapping['correspondence_overrides'][i]
        for prefix in ('current_literary_record/n2','n2_source_projection_after_A_mapping'):
            v=q
            for k in prefix.split('/'):v=v[k]
            find.append({'finding':'F01','item_id':i,'attachment_line_1_based':n,'pointer':'/current_projection/payload/'+prefix+'/correspondence','current':v['correspondence'],'required_locked_value':expected,'authority_path':ba+'P-BA-source-mapping.json','authority_pointer':'/correspondence_overrides/'+i})
    if q.get('overlay_id') in ('U04-GRADE-57','U04-GRADE-62','R06-ORD-001','M1-01','M1-02','M1-03'):
        find.append({'finding':'F02','attachment_line_1_based':n,'overlay_id':q['overlay_id'],'pointer':'/current_projection/payload','current_payload':q})
dump('finding-locations.json',find)
print('finding locations',len(find))
print('BA delta keys',list(delta));print('BJ keys',list(route_delta))
for k,v in delta.items():
    if 'bind' in k:print(k,json.dumps(v,ensure_ascii=False))

# Select only paragraphs needed to establish the identified live-field conflicts.
# Complete source file is hashed; only these extracted paragraphs are literary reading.
targets={'SU-000002-P0034','SU-000289-P0025','SU-000289-P0026','SU-000289-P0027',
         'SU-000169-P0096','SU-000169-P0097','SU-000169-P0098',
         'SU-000298-P0024','SU-000298-P0025','SU-000298-P0026',
         'SU-001178-P0049','SU-001178-P0050','SU-001178-P0051',
         'SU-001354-P0032','SU-001354-P0033','SU-001354-P0034'}
for x in find:
    if x['finding']=='F02':targets.add(x['current_payload']['source_anchor'])
source=read('build/manifests/paragraphs.jsonl');selected=[]
for s in source.splitlines():
    q=json.loads(s)
    if q['paragraph_id'] in targets:selected.append(q)
dump('targeted-source-reading.json',selected)
for q in selected:print(q['paragraph_id'],q['critical_sha256'],q['zh_critical'])
assert len(selected)==len(targets)

checks=[]
def check_file(path,digest,label,bytes_=None):
    f=ROOT/path
    if not f.exists():checks.append({'label':label,'path':path,'ok':False,'error':'missing'});return
    b=f.read_bytes();checks.append({'label':label,'path':path,'expected_sha256':digest.upper(),'actual_sha256':sha(b),'bytes':len(b),'ok':sha(b)==digest.upper() and (bytes_ is None or len(b)==bytes_)})
check_file(PP,'DC8C89035D48C4DE1107E95B412A09E0D01758DA34336B263D5B91BA1EADB557','exact P',2087220)
for a in P['attachments']:check_file(a['candidate_local_path'],a['sha256'],'P attachment',a['bytes'])
ar=P['complete_literary_evidence_archive'];check_file(ar['candidate_local_path'],ar['sha256'],'P archive index')
index=json.loads(read(ar['candidate_local_path']))
for a in index['files']:check_file(a['candidate_local_path'],a['sha256'],'archive bytes only',a.get('bytes'))
check_file('build/zh-critical.txt','D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A','dispatched critical text')
check_file('build/manifests/paragraphs.jsonl','EBE43470FE1D43775AB76999A4E1C69BE93487AC96F20287F88C80C5C70C9204','dispatched paragraph index')
# Same-content duplicate mirrors are accounted for explicitly, not extra reading.
g2=json.loads((JOB/'reading-views/group-2.json').read_text('utf-8'))
g3=json.loads((JOB/'reading-views/group-3.json').read_text('utf-8'))
g7=json.loads((JOB/'reading-views/group-7.json').read_text('utf-8'))
g8=json.loads((JOB/'reading-views/group-8.json').read_text('utf-8'))
dump('input-byte-qa.json',{'scope':'Exact P, its seven attachments, referenced archive bytes and two dispatched source files; archive equality is not literary reading or project acceptance.','checks':checks,'failure_count':sum(not c['ok'] for c in checks),'shared_payloads':{'total':len(shared),'match_current':sum(key(x['current_projection']['payload']) in payloads for x in shared)},'two_roots_mirror_equal':[x['payload'] for x in g2]==[x['payload'] for x in g3]})
print('input byte checks',len(checks),'failures',sum(not c['ok'] for c in checks))
for c in checks:
    if not c['ok']:print('FAIL',json.dumps(c,ensure_ascii=False))
