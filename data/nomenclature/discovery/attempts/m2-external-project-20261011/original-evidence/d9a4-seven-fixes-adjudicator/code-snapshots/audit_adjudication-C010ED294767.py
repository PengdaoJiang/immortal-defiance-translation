"""Read-only consistency evidence for this adjudication; writes only this job/build."""
import csv
import hashlib
import json
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
PJOB = ROOT / 'build/cli-construction/m2-d9a4-seven-fixes-producer-20261011-ew/job-01'
CJOB = ROOT / 'build/cli-construction/m2-d9a4-seven-fixes-counter-20261011-fc/job-01'
CAN = PJOB / 'build/candidate-root'
PREFIX = 'data/nomenclature/discovery/m2-d9a4-seven-fixes-20261011'
OLD = 'data/nomenclature/discovery/m2-d9a4-chinese-successor-20261011'

def read(p):
    return json.loads(Path(p).read_text(encoding='utf-8-sig'))

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest().upper()

def objsha(x):
    return hashlib.sha256(json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()).hexdigest().upper()

def table(p):
    with Path(p).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))

def save(name,x):
    p=JOB/'build'/name
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

if __name__ == '__main__':
    locked={}
    errors=[]
    def check(p,expected=None):
        p=Path(p)
        if not p.exists():
            errors.append({'missing':str(p)});return
        actual=sha(p)
        locked[p.relative_to(ROOT).as_posix()] = actual
        if expected and expected != actual:
            errors.append({'path':p.relative_to(ROOT).as_posix(),'expected':expected,'actual':actual})
    expected={
        PREFIX+'.producer.json':'2394EB29A5408C1571F95DD26812D300B9ABE217810B058A10EFE9F98ECFCB5F',
        PREFIX+'.producer.md':'7E23621085FC935F5BD53855B0A6295380F20C4B27610749206EA07615939ACC',
        PREFIX+'.counter-review.json':'2F3A86B4BAB6F76BB6B28CC8FD96EE2720F651536DA8943E3BC31A6766FBAE6A',
        PREFIX+'.counter-review.md':'22024BE2A8912EE7927EE1EF1A849A9571C59DFAB38C0FF288B03363C600F3FA',
        OLD+'.adjudication.json':'72CA3B68849C0675E7EBC3C3F2407F4CCB3765CE65DBCBDF2446AEA83101A66D',
        OLD+'.adjudication.md':'8951F7EDC0401AE4A612979BA79799663279CD3F2AD8519E88668707F4EF642C',
    }
    for p,h in expected.items():check(ROOT/p,h)
    manifests=[(CJOB/'build/input-locks.json',ROOT,'files','DEECB6A54627E7E3B208E1F8F3EB19514ADA156E9961608E90B71871C7337810'),
        (CJOB/'build/output-locks.json',CJOB,'files','9D1B3403301945E0AB2782D213422699A6701A4809D05126FAACD6420FD75723'),
        (PJOB/'build/output-locks.json',CAN,'files','7A1B827B3F17C73DE51B40715A02589E41F95B7351635B6B4D875BB5BBC9194A')]
    counts={}
    for path,base,key,h in manifests:
        check(path,h);d=read(path);counts[path.relative_to(ROOT).as_posix()]=len(d[key])
        for x in d[key]:check(base/x['path'],x['sha256'])
    check(CJOB/'build/handoff-locks.json','338853CCFED20282E472FFBCC7720E613EC86CE603F5BBE2CC8D6FC986715211')
    check(PJOB/'build/handoff-locks.json','9F2633E58DEA5EF9BDBD5DAF6AC223DFC416959BD03B0D88CEC0448977253C3B')
    check(PJOB/'build/input-locks.json')
    for role in ['producer','counter-review','adjudication']:
        check(ROOT/('data/nomenclature/discovery/m2-local-version-bind-20261007.'+role+'.md'))
        check(ROOT/('data/nomenclature/discovery/m2-local-version-bind-20261007.'+role+'.json'))
    c=read(ROOT/(PREFIX+'.counter-review.json'));oldc=read(ROOT/(OLD+'.counter-review.json'));olda=read(ROOT/(OLD+'.adjudication.json'))
    p=read(ROOT/(PREFIX+'.producer.json'))
    files=list(CAN.rglob('*'))
    screening_paths=[CAN/'nomenclature/input-dispositions.json']
    if not screening_paths:
        screening_paths=[x for x in files if x.is_file() and 'screening' in x.name and x.suffix=='.json']
    for x in screening_paths:
        d=read(x)
        if isinstance(d,dict) and 'dispositions' in d:
            screening=d;screen_path=x;break
    groups={g['group_id']:g for g in screening['dispositions']}
    group_checks=[]
    for i,g in enumerate(c['group_reviews']):
        now=groups[g['group_id']]
        result={'index':i,'group_id':g['group_id'],'record_matches':objsha(now)==g['record_sha256'],'checked_members_in_current':set(g['checked_input_ids'])<=set(now['input_ids']),'C_disposition':g['disposition'],'basis':g['review_basis_key']}
        if g['review_basis_key']=='inherit-unchanged-effective-judgment':
            b=g['inheritance_basis'];oc=oldc['group_reviews'][int(b['counter_review_pointer'].rsplit('/',1)[1])];oa=olda['group_adjudications'][int(b['adjudication_pointer'].rsplit('/',1)[1])]
            result['old_C_exact_group_match']=oc['group_id']==g['group_id'] and oc['record_sha256']==g['record_sha256'] and oc['checked_input_ids']==g['checked_input_ids']
            result['old_A_exact_group_match']=oa['group_id']==g['group_id'] and oa['record_sha256']==g['record_sha256']
            result['old_A_disposition']=oa['disposition']
        group_checks.append(result)
    deps=read(CJOB/'build/governance-119-continuation.json');oldcan=ROOT/read(ROOT/(OLD+'.producer.json'))['candidate_root']
    row_checks=[]
    for tn,key in [('chinese-origins.tsv','claim_id'),('name-analysis.tsv','name_analysis_id')]:
        current=table(CAN/'nomenclature'/tn);before={x[key]:x for x in table(oldcan/'nomenclature'/tn)}
        for d in deps['rows']:
            if d['table']!=tn:continue
            row=current[d['line']-2]
            row_checks.append({'id':d['id'],'table':tn,'line':d['line'],'row_sha256':objsha(row),'id_matches':row[key]==d['id'],'full_row_matches_C':row==d['row'],'hash_matches_C':objsha(row)==d['row_sha256'],'unchanged_from_old_candidate':row==before[d['id']],'field':d['field'],'old_value':row[d['field']]})
    vals=read(CJOB/'build/reviewed-values.json');items={x['item_id']:x for x in table(CAN/'nomenclature/items.tsv')}
    notes_checks=[{'item_id':x['item_id'],'current_matches_C':items[x['item_id']]['notes']==x['current_exact_notes'],'current_matches_locked_A':x['current_exact_notes']==x['locked_A']['current_exact_notes']} for x in vals['notes_26']]
    residual=read(CJOB/'build/C02-residuals.json')
    residual_checks=[]
    for x in residual['residuals']:
        row=items[x['item_id']]
        hits=[]
        for f in files:
            if f.is_file() and f.suffix in {'.tsv','.json','.jsonl','.md'}:
                for i,line in enumerate(f.read_text(encoding='utf-8-sig').splitlines(),1):
                    if x['conflicting_current_sentence'] in line:hits.append({'path':f.relative_to(CAN).as_posix(),'line':i})
        residual_checks.append({'item_id':x['item_id'],'full_current_notes_match_C':row['notes']==x['current_full_value'],'correct_context_anchor':row['context_anchor'],'conflicting_sentence_count':row['notes'].count(x['conflicting_current_sentence']),'literal_hits':hits})
    read_paras=read(CJOB/'build/source-paragraphs-read.json')
    wanted={x['paragraph_id'] for x in read_paras}|{f'SU-001633-P{i:04d}' for i in range(16,30)}
    paras=[json.loads(s) for s in (ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8-sig')]
    direct=[x for x in paras if x['paragraph_id'] in wanted]
    direct_map={x['paragraph_id']:x for x in direct}
    para_matches=all(direct_map[x['paragraph_id']]==x for x in read_paras)
    oldgroups={g['group_id']:g for g in read(oldcan/'nomenclature/input-dispositions.json')['dispositions']}
    extra={}
    extra['C_current_groups_equal_candidate']=all(x==groups[x['group_id']] for x in vals['changed_current_groups'])
    extra['C_9_current_org_rows_equal_candidate']=all(x==items[x['item_id']] for x in vals['org_current_rows_9'])
    origins={x['claim_id']:x for x in table(CAN/'nomenclature/chinese-origins.tsv')}
    oldorigins={x['claim_id']:x for x in table(oldcan/'nomenclature/chinese-origins.tsv')}
    extra['C_8_successor_rows_equal_candidate']=all(x==origins[x['claim_id']] for x in vals['origin_successor_rows_8'])
    extra['new8_still_proposed_empty_receipt']=all(x['status']=='proposed' and x['evidence_receipt_id']=='' for x in vals['origin_successor_rows_8'])
    b=olda['bounded_repair_evidence']
    n02=groups['M2-SCREEN-NEG-FIRST-N02']
    extra['N02_three_fields_exact']=all(n02[k]==v['new'] for k,v in b['C04_qianfeng']['exact_three_field_changes'].items())
    extra['N02_remaining_fields_unchanged']=all(n02.get(k)==v for k,v in oldgroups[n02['group_id']].items() if k not in b['C04_qianfeng']['exact_three_field_changes'])
    n07=groups['M2-SCREEN-NEG-FIRST-N07'];old07=oldgroups[n07['group_id']]
    extra['N07_remaining10_exact']=n07['input_ids']==[x for x in old07['input_ids'] if x!='item:NOM-000058'] and n07['item_ids']==[x for x in old07['item_ids'] if x!='NOM-000058'] and n07['local_anchors']==[x for x in old07['local_anchors'] if x['anchor']!='SU-000019-P0023']
    extra['N07_other_fields_unchanged']=all(n07[k]==v for k,v in old07.items() if k not in ['rationale','input_ids','item_ids','local_anchors'])
    h=groups['M2-SCREEN-LOCAL-HUALING-20261007'];hb=b['C04_hualing']['required_single_member_semantics']
    extra['hualing_semantics_exact']=all(h[k]==v for k,v in hb.items() if k!='evidence')
    extra['hualing_evidence_preserves_original_and_only_adds_EU']=h['evidence'][:len(hb['evidence'])]==hb['evidence'] and [x['sha256'] for x in h['evidence'][len(hb['evidence']):]]==[expected[OLD+'.adjudication.json'],expected[OLD+'.adjudication.md']]
    dos={x['dossier_id']:x for x in table(CAN/'nomenclature/dossiers.tsv')}
    ds=[json.loads(x) for x in (CAN/'chinese-successors/dossier-successors.jsonl').read_text(encoding='utf-8-sig').splitlines()]
    extra['DOS8004_exact_successor03']=dos['DOS-008004']['notes']==b['C05_correct_DOS']['selected_payload']['new'] and ds[2]['payload']==b['C05_correct_DOS']['selected_payload']
    extra['FORM_table_unchanged_from_EO']=sha(CAN/'nomenclature/forms.tsv')==sha(oldcan/'nomenclature/forms.tsv')
    extra['source_table_unchanged_from_EO']=sha(CAN/'research/sources.tsv')==sha(oldcan/'research/sources.tsv')
    extra['old6049_exact_unchanged']=origins['ZHOR-006049']==oldorigins['ZHOR-006049']
    extra['new20262_exact_locator_quote_date']=origins['ZHOR-020262']['locator']=='SU-001603-P0071' and origins['ZHOR-020262']['evidence_excerpt_or_fact']=='SU-001603-P0071：'+direct_map['SU-001603-P0071']['zh_critical'].strip() and origins['ZHOR-020262']['accessed_at']=='2026-10-11'
    oldreg={x['receipt_id']:x for x in table(oldcan/'task-receipts.tsv')};reg={x['receipt_id']:x for x in table(CAN/'task-receipts.tsv')}
    extra['4001_3_only_status_to_stale']=all(reg[rid]['status']=='stale' and all(v==reg[rid][k] for k,v in oldreg[rid].items() if k!='status') for rid in ['RCP-20261007-4001','RCP-20261007-4002','RCP-20261007-4003'])
    save('repair-consistency.json',extra)
    save('source-paragraphs-read.json',direct)
    save('group-consistency.json',group_checks)
    save('governance-119-consistency.json',row_checks)
    own_event=(JOB/'stdout.jsonl').open(encoding='utf-8').readline().strip()
    identities={}
    for label,j in [('P',PJOB),('C',CJOB),('A',JOB)]:
        ev=(j/'stdout.jsonl').open(encoding='utf-8').readline().strip();e=json.loads(ev)
        identities[label]={'path':(j/'stdout.jsonl').relative_to(ROOT).as_posix(),'event':e,'event_sha256_utf8_without_newline':hashlib.sha256(ev.encode()).hexdigest().upper()}
    save('identity-evidence.json',identities)
    result={'checked_at':datetime.now(timezone.utc).isoformat(timespec='seconds'),'lock_counts':counts,'file_lock_errors':errors,'identities_distinct':len({v['event']['thread_id'] for v in identities.values()})==3,'group_record_count':len(group_checks),'group_mismatches':[x for x in group_checks if not all(v for k,v in x.items() if isinstance(v,bool))],'governance_row_count':len(row_checks),'governance_mismatches':[x for x in row_checks if not all(v for k,v in x.items() if isinstance(v,bool))],'notes_checks':notes_checks,'residual_checks':residual_checks,'C_75_paragraphs_match_current_manifest':para_matches,'direct_paragraph_count':len(direct),'screening_path':screen_path.relative_to(ROOT).as_posix(),'screening_file_sha256':sha(screen_path),'screening_group_count':len(groups),'full_standard_QA_run':False,'stage_accepted':False}
    save('targeted-consistency-checks.json',result)
    save('input-locks.json',{'schema_version':1,'task_id':identities['A']['event']['thread_id'],'path_base':'repository-root','meaning':'Exact byte audit, not a claim of literary rereading of every locked file. See adjudication scope.','files':[{'path':k,'sha256':v} for k,v in sorted(locked.items())]})
    print(json.dumps({**{k:v for k,v in result.items() if k not in ['notes_checks','residual_checks']},'extra_checks':extra},ensure_ascii=False,indent=2))
