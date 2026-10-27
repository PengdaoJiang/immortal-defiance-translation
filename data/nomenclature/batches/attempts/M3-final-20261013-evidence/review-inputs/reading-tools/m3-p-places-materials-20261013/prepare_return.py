"""Materialize only this producer's explicit decisions; never edit candidates."""
import csv, hashlib, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
OUT = Path(__file__).resolve().parent
TASK = '/root/m3_p_places_materials'
BASE = ROOT / 'build/native-construction/m3-final-combination-astra-20261013'
V6 = BASE / 'standard-packages-unaffected-five-v6'
PK = V6 / 'installation-root/data/nomenclature/batches/attempts'
PROPOSALS = BASE / 'name-english-carrier-proposals-v1/exact-NAME-English-proposals.jsonl'
inputs = {}
def sha(b): return hashlib.sha256(b).hexdigest().upper()
def rel(p): return p.relative_to(ROOT).as_posix()
def lock(p):
    p = Path(p); b = p.read_bytes(); x = {'path':rel(p),'sha256':sha(b),'bytes':len(b)}
    inputs[x['path']] = x
    return x
def read(p): lock(p); return json.loads(p.read_text('utf-8-sig'))
def write(name, obj): (OUT/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
def lines(name, rows): (OUT/name).write_text(''.join(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n' for x in rows),encoding='utf-8',newline='\n')

assert lock(V6/'output-locks.json')['sha256']=='D0385B7A95580A613B3AF5013ACD56D0D8D78787033B5F59D638F5CED5830B78'
assert lock(PROPOSALS.parent/'output-locks.json')['sha256']=='C01F102E809E893B17BDBA11CC56E70EE2F37D7E85191F9AE51D67476ED684A2'
packages = {}; checked = []
expected = {'FORMATIONS':'850DF10C453E708AF22DD1D2AA6DDD6EB2198F65BBD05F1239CF3ECC5EA27314','MATERIALS':'127CB8CF9F4A3411764499546D97449CB62E02DC5537C64AC7EC6207D348C49D','MEASURES':'91D27DC24D36563595EF655681959DCB3EA082ACF461A0CC45F4C431CB6F32D2','PLACES':'4A1BF62BEC353D93D5DEEC0CC64D83A77FF1A53B215FA5EC438B5CFFB912051B'}
for pkg, digest in expected.items():
    pl = read(V6/f'M3-N2N4-20261011-{pkg}.output-locks.json')
    for f in pl['files']:
        actual=lock(ROOT/f['path']); assert actual['sha256']==f['sha256'] and actual['bytes']==f['bytes']; checked.append(actual)
    p=PK/f'M3-N2N4-20261011-{pkg}.final-20261013.producer.json'
    assert lock(p)['sha256']==digest
    packages[pkg]=(p,read(p))

# Every name and strategy below is an explicit producer choice, not classification.
names0078={101:'Situ Nan',356:'Sima Yunnan',508:'Murong Yun',561:'Ouyang Hua',706:'Shengong Hu',970:'Sima Mo',981:'Ouyang Long',1343:'Ouyang Hui',1646:'Donglin Tai',1836:'Shangguan Mo',1840:'Duanmu Ji',1893:'Sima Yun',2171:'Ouyang Tian',2307:'Ouyang Qun',2367:'Nangong Han',2606:'Shangguan Yun',2686:'Sima Rufeng',2966:'Murong Zhuo'}
nameswang={5:'Wang Lin',22:'Iron Pillar',429:'Zeng Niu',509:'Qingmu',652:'Xu Mu',956:'Lü Zihao',1431:'Lumo'}
formal=ROOT/'data/nomenclature/name-analysis.tsv'; lock(formal)
with formal.open(encoding='utf-8-sig',newline='') as f: name_rows={r['name_analysis_id']:r for r in csv.DictReader(f,delimiter='\t')}
lock(PROPOSALS); confirmations=[]
for n,line in enumerate(PROPOSALS.read_text('utf-8').splitlines(),1):
    r=json.loads(line)
    if r['package'] not in ('0078','wanglin'): continue
    number=int(r['item_id'][4:]); english=(names0078 if r['package']=='0078' else nameswang)[number]
    assert r['source_selection']['english_main']==english
    strategy='semantic-calque' if number==22 else 'pinyin'
    after = strategy if r['field']=='recommended_strategy' else english
    assert r['field'] in ('recommended_strategy','pinyin_form') and r['after']==after and r['before']==''
    assert not (number==22 and r['field']=='pinyin_form')
    current=name_rows[r['row_key']['name_analysis_id']]
    assert current['item_id']==r['item_id'] and current[r['field']]==r['before']
    confirmations.append({k:r[k] for k in ('item_id','package','table','row_key','field','before','after')} | {'producer_task_id':TASK,'decision':'confirm exact inherited English carrier; not final package signature','selected_english':english,'proposal_source':{'path':rel(PROPOSALS),'line_1_based':n,'line_sha256':sha(line.encode())},'literary_reason':'producer.md, 可立即消费的部分; original uses and limits retained','preserved':'all other NAME fields, Chinese fields, notes, status and receipts'})
assert len(confirmations)==31 and sum(x['package']=='0078' for x in confirmations)==18 and len({x['item_id'] for x in confirmations})==25
lines('name-field-confirmations.jsonl',confirmations)

choices={115:('FORMATIONS','Great Formless Dissolution Formation'),250:('FORMATIONS','Jiuli Bone Formation'),58:('MATERIALS','Spirit-Dissipating Herb'),288:('MATERIALS','chicken-blood stone'),1525:('MATERIALS','Mountain-and-Sea Tree Essence'),90:('MEASURES','incense-span'),275:('MEASURES','sixty-year cycle'),381:('MEASURES','tael'),434:('MEASURES','catty'),1042:('MEASURES','A Hundred Years per Breath'),119:('PLACES','Tianshui City'),1390:('PLACES','the grounds of the Heavenly Venerable’s Nie Trials')}
deltas=[]; observations=[]
def patch(pkg,i,item,pointer,before,after,target,reason):
    assert before!=after
    deltas.append({'producer_task_id':TASK,'item_id':item,'package':pkg.lower(),'candidate_path':rel(packages[pkg][0]),'json_pointer':f'/item_records/{i}'+pointer,'before':before,'after':after,'standard_target':target,'reason':reason,'status':'precise P instruction for successor only; not applied or accepted'})
for pkg,(p,o) in packages.items():
    for i,x in enumerate(o['item_records']):
        item=x['item_id']; number=int(item[4:]); projection=x['exact_current_projection']; selection=projection['selection']
        for j,owner in enumerate(projection['promotion']['owner_rows']):
            if owner['en_preferred']!=selection['english_main']:
                observations.append({'package':pkg.lower(),'item_id':item,'candidate_path':rel(p),'json_pointer':f'/item_records/{i}/exact_current_projection/promotion/owner_rows/{j}/en_preferred','owner_id':owner.get('term_id',owner.get('entity_id')),'owner_english':owner['en_preferred'],'main_english':selection['english_main'],'disposition':'diagnostic only, NOT a patch or blanket defect judgment','explicit_current_P_operation':number in choices})
        if number not in choices: continue
        assert choices[number][0]==pkg
        after=choices[number][1]
        owner=projection['promotion']['owner_rows'][0]
        key='term_id' if 'term_id' in owner else 'entity_id'; table='termbase/terms.tsv' if key=='term_id' else 'termbase/entities.tsv'
        patch(pkg,i,item,'/exact_current_projection/promotion/owner_rows/0/en_preferred',owner['en_preferred'],after,{'table':table,'row_key':{key:owner[key]},'field':'en_preferred'},'Explicit item-specific inheritance in producer.md; no owner identity/category change')
        if number in (381,434):
            old=owner['en_forbidden']; bad='tael' if number==381 else 'catty'; assert old.startswith(bad+'; ')
            patch(pkg,i,item,'/exact_current_projection/promotion/owner_rows/0/en_forbidden',old,old[len(bad)+2:],{'table':table,'row_key':{key:owner[key]},'field':'en_forbidden'},'Remove only the newly-current approved term from forbidden; retain other exclusions')
        if number==1525:
            for ptr,old,target in [('/exact_current_projection/selection/english_main',selection['english_main'],{'table':'materialization/english-main-selections.tsv','row_key':{'item_id':item},'field':'english_main'}),('/exact_current_projection/selection/raw_selected_expression',selection['raw_selected_expression'],{'role':'current raw selected expression'}),('/n4_system_review/canonical_rendering',x['n4_system_review']['canonical_rendering'],{'role':'current standard P canonical rendering'})]:
                patch(pkg,i,item,ptr,old,after,target,'CL D014–D017 / CT / other-local-final A §3 supersedes old material head')
            for j,r in enumerate(projection['rendering_candidates']):
                if r['rendering_id']==x['selected_rendering_id']:
                    patch(pkg,i,item,f'/exact_current_projection/rendering_candidates/{j}/english_form',r['english_form'],after,{'table':'nomenclature/rendering-candidates.tsv','row_key':{'rendering_id':r['rendering_id']},'field':'english_form'},'Current selected REND only; historical rejected rows unchanged')
lines('exact-carrier-delta.jsonl',deltas)
lines('owner-main-observations.jsonl',observations)

CL=ROOT/'build/cli-construction/m3-other-local-rework-20261007-cl/job-01/precise-delta.json'
ops=read(CL)['operations']; local=[x for x in ops if 10<=int(x['operation_id'][1:])<=21]
lines('inherited-tree-operations.jsonl',local)
materialdir=PK/'M3-N2N4-20261011-MATERIALS.final-20261013'
condition=materialdir/'complete-package-condition-carriers.jsonl'; lock(condition)
record=json.loads(condition.read_text('utf-8').splitlines()[1]); spans=[]
for opid in ['D014','D017']:
    op=next(x for x in local if x['operation_id']==opid); n=op['selector']['line_number']; line=record['content_utf8_exact'].splitlines()[n-1]
    assert line==op['selector']['line_text'] and line.count(op['old'])==1
    spans.append({'producer_task_id':TASK,'item_id':'NOM-001525','candidate_path':rel(condition),'record_1_based':2,'field':'content_utf8_exact','content_line_1_based':n,'before_line':line,'before_span':op['old'],'after_span':op['new'],'after_line':line.replace(op['old'],op['new'],1),'inherited_operation':opid,'source':rel(CL),'application':'Create an explicitly attributed effective successor overlay; preserve original locked content/source/hash as historical witness. Never mislabel changed content as original exact bytes.'})
lines('tree-current-carrier-spans.jsonl',spans)
use=materialdir/'actual-use-current.jsonl';lock(use); record=json.loads(use.read_text('utf-8').splitlines()[7])
assert record['current_projection']['payload']['operation_ids']==['D015']
assert 'Mountain-and-Sea Tree Essence' in record['current_projection']['payload']['after_line']
write('tree-retained-correct-use.json',{'path':rel(use),'line_1_based':8,'decision':'retain whole record, including historical before_line','record':record})

authority_paths=[
'AGENTS.md','data/governance/schema.md',
'build/cli-construction/m3-abilities-formations-complete-producer-20261007-af/job-02/formation-renderings.tsv',
'build/cli-construction/m3-resume-review-rework-20261007-ax/job-01/item-review.tsv',
'build/cli-construction/m3-resume-review-rework-20261007-ax/job-01/counter-review.md',
'data/nomenclature/batches/attempts/M3-formations-20261007-complete/adjudication.md',
'data/nomenclature/batches/attempts/M3-materials-20261007-complete/producer-choices.md',
'build/cli-construction/m3-materials-complete-counter-20261007-an/job-01/item-opinions.tsv',
'build/cli-construction/m3-materials-complete-counter-20261007-an/job-01/counter-review.md',
'data/nomenclature/batches/attempts/M3-materials-20261007-complete/adjudication.md',
'build/cli-construction/m3-wanglin-measures-complete-producer-20261007-aa/job-02/producer.md',
'build/cli-construction/m3-measures-complete-counter-20261007-aj/job-01/counter-review.md',
'data/nomenclature/batches/attempts/M3-measures-20261007-complete/adjudication.md',
'build/cli-construction/m3-three-natural-packages-producer-20261007-w/job-02/producer.md',
'data/nomenclature/batches/attempts/M3-places-20261011-delegated-final/adjudication.md',
'build/cli-construction/m3-other-local-rework-20261007-cl/job-01/producer.md',
'build/cli-construction/m3-other-allusions-chinese-counters-20261007-ct/job-01/counter-review.md',
'build/cli-construction/m3-other-allusions-chinese-counters-20261007-ct/job-01/delta-review.json',
'build/cli-construction/m3-other-allusions-chinese-counters-20261007-ct/job-01/delta-review.md',
'data/nomenclature/batches/attempts/M3-other-20261011-local-final/adjudication.md',
'build/cli-construction/m3-ready-literary-closures-20261007-bd/job-03/producer.md',
'build/cli-construction/m3-bounded-closeout-20261007-bg/job-05/counter-review.md',
'data/nomenclature/batches/attempts/M3-N2N4-0078-20261007-representation/adjudication.md',
'build/cli-construction/m3-wanglin-measures-complete-producer-20261007-aa/job-01/choices.md',
'build/cli-construction/m3-wanglin-complete-counter-20261007-al/job-01/counter-review.md',
'data/nomenclature/batches/attempts/M3-wanglin-20261007-complete/adjudication.md',
]
for path in authority_paths: lock(ROOT/path)
own=ROOT/'build/native-construction/m3-p-places-materials-20261013'
for sub in ['', 'supplement-rendering-fields-20261013','strategy-supplement-20261013','local-five-carrier-repairs-20261013']:
    for name in ['input-locks.json','output-locks.json']: lock(own/sub/name)
    for f in read(own/sub/'output-locks.json')['files']:
        target=ROOT/f['path'] if '/' in f['path'] else own/sub/f['path']
        actual=lock(target); assert actual['sha256']==f['sha256']

archive=BASE/'evidence-archive-v5/installation-root/data/nomenclature/batches/attempts/M3-final-20261013-evidence/archive-index-v4.json'
index=read(archive); mirrored=[]
for path in authority_paths:
    matches=[x for x in index['files'] if x['original_path']==path]
    if not matches: mirrored.append({'original_path':path,'result':'not directly indexed; original input locked separately'});continue
    for x in matches:
        p=ROOT/x['candidate_local_path']; a=lock(p); assert a['sha256']==x['sha256']==inputs[path]['sha256']
        mirrored.append({'original_path':path,'archive_path':rel(p),'sha256':a['sha256'],'result':'exact bytes; not a claim of full archive reading'})
write('archive-input-correspondence.json',mirrored)
write('current-priority-requirements.json',{'producer_task_id':TASK,'NOM-001525':{'current_head':'Mountain-and-Sea Tree Essence','effective_local_P':rel(CL),'operations':['D014','D015','D016','D017'],'effective_local_C':'build/cli-construction/m3-other-allusions-chinese-counters-20261007-ct/job-01/counter-review.md','effective_local_A':'data/nomenclature/batches/attempts/M3-other-20261011-local-final/adjudication.md','rule':'Preserve older effective_inherited_literary_chain as historical provenance; explicitly bind this local successor ahead of its old selected_english_main. Do not treat old material A as approving the uncoordinated Mountain-Sea root.'},'NOM-001390':{'current_head':'the grounds of the Heavenly Venerable’s Nie Trials','rule':'Current selection_locator BS producer:57 and inherited selected_english_main are historical antecedents, not the source of the final current full form. Bind places delegated-final A and the already-frozen same-P preparation while preserving earlier bytes.'}})
write('scope-check.json',{'producer_task_id':TASK,'name_field_operations':len(confirmations),'name_unique_items':25,'package_candidate_files_verified':len(checked),'candidate_item_counts':{k:len(v[1]['item_records']) for k,v in packages.items()},'explicit_carrier_field_operations':len(deltas),'explicit_carrier_items':len(choices),'current_tree_span_operations':len(spans),'unchanged_correct_D015':True,'owner_main_diagnostic_counts':{k.lower():sum(x['package']==k.lower() for x in observations) for k in packages},'final_standard_packages_signed':[],'no_acceptance_or_receipt':True,'literary_reading_boundary':'producer.md; hashes do not certify full reading'})
write('input-locks.json',{'producer_task_id':TASK,'files':sorted(inputs.values(),key=lambda x:x['path'])})
outputs=[]
for p in sorted(OUT.iterdir()):
    if p.is_file() and p.name!='output-locks.json':
        b=p.read_bytes();outputs.append({'path':rel(p),'sha256':sha(b),'bytes':len(b)})
write('output-locks.json',{'producer_task_id':TASK,'status':'frozen local P decisions; four standard final packages not signed','files':outputs})
print(json.dumps({'input_count':len(inputs),'output_count':len(outputs),'output_lock_sha256':sha((OUT/'output-locks.json').read_bytes()),'name_operations':len(confirmations),'field_operations':len(deltas),'diagnostic_counts':{k.lower():sum(x['package']==k.lower() for x in observations) for k in packages}},ensure_ascii=False))
