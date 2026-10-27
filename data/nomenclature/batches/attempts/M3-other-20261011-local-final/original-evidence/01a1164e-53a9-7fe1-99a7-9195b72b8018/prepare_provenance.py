import csv, json, hashlib, sys
from pathlib import Path
from work_support import ROOT, JOB, sha, write, register
from build_package import BP,BY,AC1,AC2,AY4,BZ,BL,CG,BX,CB,ATT,TASK
sys.dont_write_bytecode=True
assert not (JOB/'handoff-locks.json').exists(), 'frozen submission; no mutation'
expected={BP+'handoff-locks.json':'CF4F70DB810B847BA350EADF45F07E7F32EAD0E7D384F68A1EE5EFB4999620DF',BY+'handoff-locks.json':'114AED14DE35ABDEE7EAA1A5DF37C14E04ED1F35FD638690A08CCFB667FF910D',ATT+'M3-other-20261007-complete/adjudication.md':'88BE5C33E5D969608D411F2DAE71A19CBFC3ECAA7BCBF1190AE13BF646FA4375',BZ+'handoff-locks.json':'A54706D15CFACE098A2CD5255BB5C853B21D4B34C3B6C95CCAE94210B64D50A3'}
checks=[]
for path,h in expected.items():
    p=register(path,'dispatch exact lock; contents/metadata read')
    checks.append({'path':path,'expected':h,'actual':sha(p),'equal':sha(p)==h})
assert all(x['equal'] for x in checks)
# Complete direct P/C reference integrity; hashing is explicitly not literary reading.
for base,sections in [(BP,[('input_files_relative_to_repository',''),('output_files_relative_to_job',BP)]),(BY,[('reviewed_producer_and_inherited_inputs',''),('output_files_relative_to_job',BY)]),(BZ,[('outputs','')])]:
    d=json.loads((ROOT/base/'handoff-locks.json').read_text(encoding='utf-8-sig'))
    for field,prefix in sections:
        for row in d[field]:
            path=prefix+row['path']; p=ROOT/path
            checks.append({'path':path,'expected':row['sha256'],'actual':sha(p),'equal':sha(p)==row['sha256'],'literary_read_claim':False})
assert all(x['equal'] for x in checks),[x for x in checks if not x['equal']]
write('input-verification.json',{'checks':checks,'all_equal':True,'limit':'byte/reference integrity only; read ranges separately recorded'})

for f in ['counter-review.md','item-review.md','usage-review.md','n2-review.md']:register(BY+f,'full four-file direct counter-review read')
for f in ['literary.md','usage.md','handoff.md']:register(BP+f,'specified repairs and interface lines with surrounding local usage; not 129-item reread')
register(BP+'n2-sources.md','full; inherited contact layers, no new visits')
for f in ['AGENTS.md','data/governance/schema.md']:register(f,'AGENTS full; receipt schema through registry discipline read')
for f in ['data/editorial/m2-chinese-nomenclature-snapshot.json','data/editorial/patches.json','仙逆.txt']:
    register(f,'hash/source binding only; not a new full literary read; immutable')
for f in ['M3-species-20261007-complete','M3-species-20261007-local-final','M3-artifacts-20261007-complete','M3-persons-20261007-complete','M3-titles-20261007-local-issues','M3-N2N4-0080-20261007-representation','M3-materials-20261007-complete']:
    register(ATT+f+'/adjudication.md','specific dependency: responsibility/effective version and applicable root/limits; species complete/local-final full; no other history search')
deps={
'build/cli-construction/m3-species-persons-counters-20261007-bh/job-01/':['item-review.md'],
'build/cli-construction/m3-materials-complete-counter-20261007-an/job-01/':['item-opinions.tsv'],
'build/cli-construction/m3-three-natural-packages-producer-20261007-w/job-03/':['artifact-naming.md'],
'build/cli-construction/m3-three-local-and-artifacts-counters-20261007-br/job-04/':['review.md','n2-review.md'],
'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-06/':['decisions.md'],
'build/cli-construction/m3-species-persons-counters-20261007-bh/job-02/':['use-review.md','item-review.md','counter-review.md','form-review.md'],
'build/cli-construction/m3-places-resume-titles-counter-20261007-bs/job-01/':['producer.md','use-review.md','handoff.md','handoff-locks.json'],
BX:['producer.md','heading-heads.json','handoff-locks.json'],CB:['counter-review.md','handoff-locks.json'],CG:['counter-review.md','handoff-locks.json'],
BZ:['discovered-surfaces.tsv','resume-input-locks.json'],AC1:['n2-sources.md']}
for base,files in deps.items():
    for f in files:register(base+f,'only relevant interface/metadata; no full-package acceptance or inherited reading transfer')
# Check referenced bytes of direct interface subjects without reading other scopes.
def walk(x):
    if isinstance(x,dict):
        if isinstance(x.get('path'),str) and isinstance(x.get('sha256'),str):yield x
        for v in x.values():yield from walk(v)
    elif isinstance(x,list):
        for v in x:yield from walk(v)
read_paths={r['path'] for r in json.loads((JOB/'read-inputs.json').read_text(encoding='utf-8'))}
binding_checks=[]
for lockpath in [CG+'handoff-locks.json',BX+'handoff-locks.json',CB+'handoff-locks.json',BZ+'resume-input-locks.json',AY4+'handoff-locks.json',AC1+'handoff-locks.json',
'build/cli-construction/m3-species-persons-counters-20261007-bh/job-01/handoff-locks.json',
'build/cli-construction/m3-materials-complete-counter-20261007-an/job-01/handoff-locks.json',
'build/cli-construction/m3-three-local-and-artifacts-counters-20261007-br/job-04/handoff-locks.json',
'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-06/handoff-locks.json',
'build/cli-construction/m3-species-persons-counters-20261007-bh/job-02/handoff-locks.json']:
    p=register(lockpath,'direct dependency lock metadata; only relevant referenced literary bytes verified')
    for row in walk(json.loads(p.read_text(encoding='utf-8-sig'))):
        raw=Path(row['path']); candidates=[raw] if raw.is_absolute() else [ROOT/raw,p.parent/raw]
        target=next((q for q in candidates if q.is_file() and q.is_relative_to(ROOT) and q.relative_to(ROOT).as_posix() in read_paths),None)
        if target:
            binding_checks.append({'lock':lockpath,'path':target.relative_to(ROOT).as_posix(),'expected':row['sha256'],'actual':sha(target),'equal':sha(target)==row['sha256']})
assert all(x['equal'] for x in binding_checks),[x for x in binding_checks if not x['equal']]
write('interface-verification.json',{'checks':binding_checks,'all_equal':True,'limit':'limited to read dependency files; not exhaustive verification of each adjacent package'})

ids={'NOM-000936':'R4','NOM-001088':'R2','NOM-001437':'I2','NOM-001524':'R3','NOM-001765':'I3','NOM-002662':'I1','NOM-003033':'R1','NOM-003042':'R1'}
local={x['anchor'] for x in map(json.loads,(JOB/'source-extracts.jsonl').read_text(encoding='utf-8').splitlines())}
for f in ['item-navigation.jsonl','recall.jsonl','short-recall.jsonl','final-short-recall.jsonl']:
    register(BP+f,'affected item navigation/anchor extraction only; inherited P/C semantic routes remain authority')
recall={x['anchor']:x for x in map(json.loads,(ROOT/BP/'recall.jsonl').read_text(encoding='utf-8').splitlines())}
shorts={p:{x['s']:x for x in map(json.loads,(ROOT/BP/f).read_text(encoding='utf-8').splitlines())} for p,f in [('S','short-recall.jsonl'),('F','final-short-recall.jsonl')]}
routes=[]
def add(item,group,anchor,surfaces,route,origin,real=True):
    routes.append({'item_id':item,'group':group,'anchor':anchor,'surfaces':surfaces,'disposition':route,'naming_use_in_this_scope':real,'origin':origin,'reading':'new continuous B571 context' if anchor in local else 'inherited locked P/C judgment; this index is not new full reading'})
for row in map(json.loads,(ROOT/BP/'item-navigation.jsonl').read_text(encoding='utf-8').splitlines()):
    iid=row['item_id']
    if iid not in ids:continue
    base={'NOM-000936':'Ancient Demon star marks; number/visibility/holder/stage as locked usage; not astronomical stars',
    'NOM-001088':'projected double only under original speaker or narratorial conditions; R2 overrides self-identification',
    'NOM-001437':"sun of a Great Heavenly Venerable; his sun/the sun and outline condition retained",
    'NOM-001524':"soul of the Mountain-and-Sea Tree; sealed/dead soul, no extraction intent",
    'NOM-001765':"fragments of Tusi's consciousness; no full soul/person identity merge",'NOM-002662':'spirit of the Mystic Yin Cauldron; late naming and cauldron spirit short form',
    'NOM-003033':"the Primordial Starfield's universal kill order; the kill order/the order",'NOM-003042':'oath of clan allegiance in the Primordial Starfield; the oath of allegiance/the oath'}[iid]
    for c in row['canonical_form_candidates']:
        route=base
        if iid=='NOM-001437' and c['anchor'].endswith('#heading'):route="a Great Heavenly Venerable's sun; exact BX heading naming fragment; no complete heading translation"
        if iid=='NOM-001088':
            if c['anchor']=='SU-001313-P0027':route="Lan Fei's projected double = golden thread, hosted in the woman; narratorial disclosure here"
            elif not c['anchor'].endswith('#heading'):route='projected double within Wang Lin speech/thought, retaining doubt/blood challenge; not an unconditional narrator classification'
            else:route='Projected Double as inherited naming fragment only; no speaker or body fact added'
        add(iid,ids[iid],c['anchor'],c['surfaces'],route,BP+'item-navigation.jsonl canonical '+str(c['n']),not c.get('lexical_exclusion',False))
    for prefix,nums in row['short_candidate_refs'].items():
        for n in nums:
            c=shorts[prefix][n]; route=base; real=True
            if iid=='NOM-000936':
                if n in {19,187,189,192,197,199}:route='exclude: 巨魔星 geographic name; no demon-star replacement';real=False
                else:route='demon star(s) / Ancient Demon star(s) only this ocular chain; keep local numbers, recipient/holder, hypothetical and temporal conditions'
            if iid=='NOM-001088':
                route={492:'exclude: Ancient Yao double/statue, not Lan Fei host',497:'double in Wang Lin speech, no projected adjective',498:'double in narration, no projected adjective',511:"one of Lan Fei's doubles in self-assertion only; no projected adjective",514:'your body versus my projected double, within remembered speech; host and resident distinct'}[n]
                real=n!=492
            if iid=='NOM-001765':route="exclude ownership: Wang Lin's own consciousness fragments; never insert Tusi";real=False
            add(iid,ids[iid],c['anchor'],c.get('tags',[]),route,BP+('short-recall.jsonl' if prefix=='S' else 'final-short-recall.jsonl')+' '+prefix+str(n),real)
for anchor in ['SU-001253-P0016','SU-001265-P0037','SU-001406-P0024']:
    add('NOM-002145','B1',anchor,['苍龙'],'unadjudicated Chinese locus; no new English rendering; 2146 old A not applicable',BY+'counter-review.md + direct root A',False)
register(AC1+'item-use-index.tsv','1525 row and existing 22 anchor list')
index=list(csv.DictReader((ROOT/AC1/'item-use-index.tsv').read_text(encoding='utf-8-sig').splitlines(),delimiter='\t'))
row=next(x for x in index if x['item_id']=='NOM-001525')
for anchor in row['anchors'].split(';'):
    add('NOM-001525','R3',anchor,['山海树灵'],'Mountain-and-Sea Tree Essence; tree essence/the essence; count orbs, retain local absorbed/remaining numbers, not dead soul',AC1+'item-use-index.tsv')
for a,s in [('SU-001921-P0039','树灵'),('SU-001929-P0008','树灵'),('SU-001929-P0009','木灵')]:
    add('NOM-001525','R3',a,[s],'tree essence / orbs of Tree Essence; same resource in this local chain, not early Five-Phase wood spirit',AC1+'usage-map.md S245/S246; BP usage.md SU1923—29')
register(AC1+'supplement-paragraphs.jsonl','S245/S246 read; no general supplement reread')
tech={'NOM-000937','NOM-001601','NOM-001602','NOM-001603','NOM-002558','NOM-002559','NOM-002560','NOM-002743'}
seen=set()
for filename in ['candidate-passages.jsonl','supplement-passages.jsonl','supplement-overlaps.jsonl']:
    register(BL+filename,'eight affected items index only; local real uses and inherited exclusions separated')
    for x in map(json.loads,(ROOT/BL/filename).read_text(encoding='utf-8').splitlines()):
        for h in x.get('hits',[]):
            for iid in tech.intersection(h['item_ids']):
                key=(iid,x['anchor'],h['form'])
                if key in seen:continue
                seen.add(key)
                genuine=(iid not in {'NOM-001601','NOM-001602'} or x['anchor'].startswith('SU-001103-'))
                route='use corresponding exact revised Ancient Demon/Demon form in precise-delta; unchanged bare Boundary/Heaven-Devouring/Four-Desire/Nine-Desire short forms retain their original boundaries' if genuine else 'no new assignment: inherited ordinary boundary/devouring or other-owner exclusion; do not replace by an Ancient Demon spell'
                add(iid,'R4',x['anchor'],[h['form']],route,BL+filename+' '+str(x['n']),genuine)
for a in ['SU-001459-P0027','SU-001466-P0051','SU-001769-P0030','SU-001820-P0024','SU-001849-P0047','SU-001880-P0018','SU-001922-P0030']:
    add('inherited-technique-interface','R4',a,['魔道，生死逆动'],'Demon Dao—Life and Death Move in Reverse!; only the established ancient three-clan transmission, no global ordinary 魔道 change',BL+'producer.md:319')
write('affected-use-routing.json',{'producer_task_id':TASK,'route_authority':'producer.md + usage-routing.md + exact inherited P/C/A; navigation does not prove a new reading','uses_and_explicit_exclusions':routes})
inputs=json.loads((JOB/'read-inputs.json').read_text(encoding='utf-8'))
grouped={}
for x in inputs:
    y=grouped.setdefault(x['path'],{'path':x['path'],'sha256':x['sha256'],'read_scopes':[]})
    assert y['sha256']==x['sha256']
    if x['read_scope'] not in y['read_scopes']:y['read_scopes'].append(x['read_scope'])
write('input-locks.json',{'producer_task_id':TASK,'identity':json.loads((JOB/'stdout.jsonl').read_text(encoding='utf-8-sig').splitlines()[0]),'files':sorted(grouped.values(),key=lambda x:x['path']),'current_entry':'host-provided current section only; continuation page/history not reread','projection_sha256_declared_by_host':'F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C'})
print(json.dumps({'dispatch_checks':len(expected),'direct_reference_checks':len(checks)-len(expected),'interface_reference_checks':len(binding_checks),'locked_input_files':len(grouped),'route_rows':len(routes),'new_continuous_paragraphs':len(local)},ensure_ascii=False))
