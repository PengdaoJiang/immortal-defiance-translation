"""Bounded read-only input/payload checks; writes reports only beside this script.
No table assembly, source regeneration, M2/M3 gate or receipt creation.
"""
import collections, csv, hashlib, json, re, sys
from pathlib import Path
sys.dont_write_bytecode = True
ROOT = Path('.')
JOB = Path(__file__).resolve().parent
B = ROOT/'build/cli-construction'
AP = B/'m3-0079-existing-fields-projection-20261007-ap/job-01'
N = B/'m3-reviewed-representation-20261007-n/job-02'
V = B/'m3-reviewed-formal-projection-20261007-v/job-01'
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as pipeline

def readj(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def lines(p): return [json.loads(s) for s in p.read_text(encoding='utf-8-sig').splitlines()]
def tab(p):
    with p.open(encoding='utf-8-sig', newline='') as f: return list(csv.DictReader(f, delimiter='\t'))
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def write(name, obj):
    (JOB/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

failures=[]; inputs={}; checks={}
def check(name, condition):
    checks[name]=bool(condition)
    if not condition: failures.append(name)
def lock(p, expected=None, role='dependency'):
    p=p.resolve(); actual=sha(p)
    if expected: check('lock:'+str(p.relative_to(ROOT)),actual==expected)
    inputs[str(p.relative_to(ROOT)).replace('\\','/')]=dict(path=str(p.relative_to(ROOT)).replace('\\','/'),sha256=actual,role=role)
    return actual

lock(AP/'handoff-locks.json','4912B202E6FE89D9FB5723C13472333D8E203BBD3888401BEB82C192FA669DD8','mechanical input; not literary acceptance')
aplocks=readj(AP/'handoff-locks.json')
for x in aplocks['input_artifacts']: lock(ROOT/x['path'], x['sha256'], x['role'])
for x in aplocks['outputs']: lock(AP/x['path'], x['sha256'], 'locked ap output')
def lineage(obj):
    if isinstance(obj,dict):
        path=obj.get('artifact') or obj.get('path')
        if path and obj.get('sha256') and isinstance(path,str): lock(ROOT/path,obj['sha256'],'inherited locked literary chain')
        for v in obj.values(): lineage(v)
    elif isinstance(obj,list):
        for v in obj: lineage(v)
lineage(aplocks['literary_lineage'])
for rel in ['docs/editorial/codex-governance.md','docs/editorial/termbase-policy.md',
 'data/nomenclature/items.tsv','data/research/sources.tsv','build/manifests/paragraphs.jsonl','build/zh-critical.txt',
 'build/cli-construction/m3-0079-literary-counter-20261006-r/job-01/counter-review.json',
 'build/cli-construction/m3-0079-literary-counter-20261006-r/job-01/external-source-review.md']:
    lock(ROOT/rel,role='current binding or read literary evidence')
choices=lines(N/'item-choices.jsonl'); byid={x['item_id']:x for x in choices}
routes=lines(N/'derived-use-routing.jsonl')
candidate=readj(AP/'packages/0079/producer-candidate.json')
render=tab(JOB/'rendering-decisions.tsv'); owners=tab(JOB/'owner-promotions.tsv')
delta=readj(JOB/'literary-delta.json'); source=readj(JOB/'source-mapping.json')
check('94 unique decisions',len(render)==len({x['item_id'] for x in render})==94 and set(byid)=={x['item_id'] for x in render})
check('all selected English unchanged',all(x['english_form']==byid[x['item_id']]['producer_choice'] for x in render))
check('formal strategy enumeration',all(x['strategy'] in pipeline.NOMENCLATURE_RENDERING_STRATEGIES for x in render))
check('ap literary records exactly n',all(x['locked_literary_record']==byid[x['item_id']] for x in candidate['item_records']))
currentitems={x['item_id']:x for x in tab(ROOT/'data/nomenclature/items.tsv')}
packages=pipeline.m3_n2n4_batches(currentitems,tab(ROOT/'data/nomenclature/dossiers.tsv'))
formal_members=next((x['item_ids'] for x in packages if x['batch_id']=='M3-N2N4-0079'),None)
check('standard package declaration not conflicting',formal_members is None or formal_members==sorted(byid))
check('candidate membership exact and active',set(byid)=={x['item_id'] for x in candidate['item_records']} and all(currentitems[k]['research_status']!='deprecated' for k in byid))
check('14 forms unchanged',sum(len(x['current_forms']) for x in choices)==14)
gaps=readj(AP/'packages/0079/remaining-fields.json')
check('exact 28 promotions',len(owners)==28 and {x['item_id'] for x in owners}=={x['item_id'] for x in gaps['canonical_owner_blanks']})
check('owner identity and anchor inherited',all(currentitems[x['item_id']]['canonical_owner_id']=='' and x['zh']==currentitems[x['item_id']]['zh_form'] and x['first_source_unit']==currentitems[x['item_id']]['first_source_unit'] and x['context_anchor']==currentitems[x['item_id']]['context_anchor'] for x in owners))
check('owner category compatible',all(x['category'] in pipeline.TERM_CATEGORIES and currentitems[x['item_id']]['kind'] in pipeline.CANDIDATE_CATEGORY_TO_NOMENCLATURE_KINDS[x['category']] for x in owners))
id_scans=[]
for rel,key,low,high in [('nomenclature/english-precedents.tsv','precedent_id',1801,2300),('nomenclature/rendering-candidates.tsv','rendering_id',3601,4100),('termbase/terms.tsv','term_id',801,1000),('termbase/entities.tsv','entity_id',801,850),('nomenclature/dossiers.tsv','dossier_id',8101,8300)]:
    for base in [ROOT/'data',V/'candidate']:
        p=base/rel
        if not p.exists(): continue
        found=[x[key] for x in tab(p) if re.search(r'-(\d+)$',x.get(key,'')) and low<=int(x[key].rsplit('-',1)[1])<=high]
        id_scans.append(dict(path=str(p.relative_to(ROOT)),occupied=found))
        check('reserved IDs clear:'+str(p.relative_to(ROOT)),not found)
check('ap only reserved rendering 3601',gaps['NOM-000053_remaining_fields']['proposed_rendering_id']=='REND-003601')
source_rows=source['proposed_source_rows']; existing_sources=tab(V/'candidate/research/sources.tsv')
existing_ids={x['source_id'] for x in existing_sources}
formal_source_ids={x['source_id'] for x in tab(ROOT/'data/research/sources.tsv')}
check('new source IDs distinct and unoccupied',len({x['source_id'] for x in source_rows})==5 and not ({x['source_id'] for x in source_rows}&(existing_ids|formal_source_ids)))
check('source schema and controlled values',all(set(x)==set(existing_sources[0]) and re.fullmatch(r'SRC-[A-Z0-9-]+',x['source_id']) and x['tier'] in pipeline.RESEARCH_SOURCE_TIERS and x['source_kind'] in pipeline.RESEARCH_SOURCE_KINDS and x['authority_level'] in pipeline.RESEARCH_SOURCE_AUTHORITIES and x['accessed_at']=='2026-10-06' for x in source_rows))
mapping={x['old']:x['new'] for x in source['package_reference_operations']}
check('all mapped current source references resolve',all(mapping.get(s,s) is None or mapping.get(s,s) in existing_ids|{x['source_id'] for x in source_rows} for x in choices for s in x['n2']['english_source_ids']))
check('five requested aliases disposed',all(x['source_id_alias'] in mapping for x in gaps['source_registry_gaps']))
check('17 precise item overrides unique',len(delta['item_field_overrides'])==17 and len({x['item_id'] for x in delta['item_field_overrides']})==17)
for o in delta['item_field_overrides']:
    check('override item exists:'+o['item_id'],o['item_id'] in byid)
    for field in o['set']:
        obj=byid[o['item_id']]
        parts=field.split('.')
        for part in parts[:-1]: obj=obj[part]
        check('override field exists:'+o['item_id']+':'+field,parts[-1] in obj or field=='current_source_binding_ref')
pars={x['paragraph_id']:x for x in lines(ROOT/'build/manifests/paragraphs.jsonl')}
current_hash='B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0'
check('B571 exact whole critical',sha(ROOT/'build/zh-critical.txt')==current_hash)
for d in delta['current_route_replacements']:
    matches=[x for x in routes if all(x.get(k)==v for k,v in d['selector'].items())]
    check('one exact replaced route:'+d['selector']['overlay_id'],len(matches)==1)
    x=d['replacement'];p=pars[x['source_anchor']];a,z=x['source_span']
    check('current span and hash:'+x['overlay_id'],p['zh_critical'][a:z]==x['source_surface'] and p['critical_sha256']==x['source_paragraph_sha256']==pipeline.sha256_text(p['zh_critical']) and p['patch_ids']==x['patch_ids'])
    check('replacement uses current chosen English:'+x['overlay_id'],x['english_unit']==byid[x['item_id']]['producer_choice'])
check('1638 base route records',len(routes)==1638)
check('d1 109+134 and d2 1034',sum(x.get('src')=='d1' for x in routes)==243 and sum(x.get('src')=='d2' for x in routes)==1034)
check('d2 route counts',collections.Counter(x['r'] for x in routes if x.get('src')=='d2')=={'S2':201,'S3':756,'X':77})
ov={x['overlay_id']:x for x in routes if 'overlay_id' in x}
check('probability phrase and span preserved',ov['U04-GRADE-40']['english_unit']=='may very well even be at the peak of secondary Void-Nie grade' and ov['U04-GRADE-40']['source_span']==[49,61] and ov['U04-GRADE-39']['source_span']==[38,47])
check('third step 42 plus 3',sum(bool(re.fullmatch(r'U03-THIRD-\d+',k)) for k in ov)==42 and sum(k.startswith('U03-THIRD-SUP-') for k in ov)==3)
check('13 reversed-Nie bounded records',sum(k.startswith('U03-NIE-') for k in ov)==13)
check('U06 nonreferential image retained',ov['U06-EMPTY-SPIRIT']['target_item_ids']==[] and ov['U06-EMPTY-SPIRIT']['english_unit']=='an aura of utter extinction')
check('jie remains unresolved',ov['M1-04']['record']=='bounded_local_uncertainty' and ov['M1-04']['english_unit'] is None and ov['M1-04']['target_item_ids']==[])
check('named One Step retained',all(ov['U05-HEAVEN-'+n]['english_unit']=='One Heaven-Treading Step' for n in ['47','48','53','59','69']))
check('fourth step apposition retained',all(ov['U05-HEAVEN-'+n]['english_unit']=='the Fourth Step, Heaven-Treading' for n in ['04','05']))
identity=json.loads((JOB/'stdout.jsonl').open(encoding='utf-8').readline())
check('own identity from first thread.started',identity=={'type':'thread.started','thread_id':'01a1154c-ca19-79f0-944d-ed06509bd22d'})
write('input-locks.json',dict(inputs=list(inputs.values()),identity_evidence=identity,identity_locator='this job stdout.jsonl first event; host maintained, not a stable whole-file input hash'))
write('verification.json',dict(status='pass' if not failures else 'fail',checks=checks,failures=failures,counts=dict(items=94,forms=14,base_routes=1638,route_replacements=3,owner_promotions=28,source_additions=5,source_aliases_requested=5),strategy_counts=dict(collections.Counter(x['strategy'] for x in render)),formal_0079_members=formal_members,formal_0079_installed=formal_members is not None,reserved_id_scans=id_scans,standard_functions=['m3_n2n4_batches','sha256_text'],limits='No full M2/M3 QA, no assembly, no new stage subject, no acceptance. Hash checks do not constitute fresh literary reading.'))
print(json.dumps(dict(status='pass' if not failures else 'fail',failure_count=len(failures),failures=failures,input_files=len(inputs),checks=len(checks)),ensure_ascii=False))
sys.exit(bool(failures))
