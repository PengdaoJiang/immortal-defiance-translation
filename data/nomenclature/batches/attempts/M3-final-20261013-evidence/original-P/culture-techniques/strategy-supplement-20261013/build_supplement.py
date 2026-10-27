"""Read exact locked scope; serialize explicit P choices. No lexical strategy inference."""
import csv
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
OUT = Path(__file__).resolve().parent
PREP = OUT.parent
BASE = ROOT / 'build/cli-construction/m3-final-candidate-and-independent-channel-20261013-fs/job-01/build/candidate-combination'
LEDGER = ROOT / 'build/native-construction/m3-final-single-combination-20261013/strategy-gap-ledger.tsv'

def tsv(p):
    with p.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))

def jlines(p):
    return [json.loads(x) for x in p.read_text(encoding='utf-8-sig').splitlines() if x.strip()]

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest().upper()

def jbytes(obj):
    return (json.dumps(obj, ensure_ascii=False, sort_keys=True, indent=2)+'\n').encode('utf-8')

def linebytes(rows):
    return ''.join(json.dumps(r, ensure_ascii=False, sort_keys=True)+'\n' for r in rows).encode('utf-8')

def rel(p):
    return p.relative_to(ROOT).as_posix()

scope = {x['item_id']:x for x in jlines(PREP/'scope-inheritance.jsonl')}
sel = {x['item_id']:x for x in tsv(BASE/'nomenclature/english-main-selections.tsv')}
rend = {x['rendering_id']:x for x in tsv(BASE/'nomenclature/rendering-candidates.tsv')}
items = {x['item_id']:x for x in tsv(ROOT/'data/nomenclature/items.tsv')}
terms = {x['term_id']:x for x in tsv(BASE/'termbase/terms.tsv')}
ledger = {x['item_id']:x for x in tsv(LEDGER) if x['P_scope']=='culture-techniques'}
author = json.loads((OUT/'author-selections.json').read_text(encoding='utf-8'))
chosen = {}
for family, nums in author['groups'].items():
    for n in nums.split():
        iid = f'NOM-{int(n):06d}'
        assert iid not in chosen, (iid, family, chosen.get(iid))
        chosen[iid] = family
missing = sorted(set(ledger)-set(chosen))
extra = sorted(set(chosen)-set(ledger))
if missing or extra:
    print('MISSING', [(i,items[i]['zh_form'],sel[i]['english_main']) for i in missing])
    print('EXTRA',extra)
    sys.exit(2)
assert len(scope)==954 and len(ledger)==898
assert digest(LEDGER)=='F8F2DCE5D680020262DBC2F2C8410ED5142D72F49561091CD95B87A40966F323'
for iid,l in ledger.items():
    s=sel[iid]; r=rend[s['rendering_id']]
    assert l['selected_REND']==r['rendering_id'] and r['item_id']==iid
    assert r['strategy']==l['selected_REND_strategy']==''
    assert s['english_main']==r['english_form']==l['current_english']
    assert scope[iid]['group']==l['package']
if '--audit' in sys.argv:
    print(json.dumps({'scope':len(scope),'explicit_blank_field_choices':len(chosen),'families':Counter(chosen.values())},ensure_ascii=False))
    sys.exit(0)

policy=json.loads((OUT/'carrier-and-root-choices.json').read_text(encoding='utf-8'))
heads={}
field_deltas=[]
def delta(iid, table, key, field, before, after, why):
    assert before!=after
    field_deltas.append({'item_id':iid,'table':table,'row_key':key,'field':field,'before':before,'after':after,'producer_task_id':author['producer_task_id'],'basis':why})
for change in policy['changes']:
    iid=change['item_id']; s=sel[iid]; r=rend[s['rendering_id']]
    assert s['english_main']==r['english_form']==change['before'],iid
    heads[iid]=change['after']
    delta(iid,'nomenclature/english-main-selections.tsv',{'item_id':iid},'english_main',change['before'],change['after'],change['basis'])
    delta(iid,'nomenclature/rendering-candidates.tsv',{'rendering_id':r['rendering_id'],'item_id':iid},'english_form',change['before'],change['after'],change['basis'])
    owner=s['standard_owner_id']
    assert owner in terms
    if terms[owner]['en_preferred'] != change['after']:
        delta(iid,'termbase/terms.tsv',{'term_id':owner},'en_preferred',terms[owner]['en_preferred'],change['after'],change['basis'])
    if change.get('retained_condition'):
        suffix=change['retained_condition']
        delta(iid,'nomenclature/english-main-selections.tsv',{'item_id':iid},'conditional_limit',s['conditional_limit'],s['conditional_limit']+' | '+suffix,change['basis'])
        delta(iid,'nomenclature/rendering-candidates.tsv',{'rendering_id':r['rendering_id'],'item_id':iid},'notes',r['notes'],r['notes']+' | '+suffix,change['basis'])

enum={'S':'semantic-calque','D':'descriptive-compound','H':'hybrid','E':'established-term','P':'pinyin','L':'literary-neologism'}
strategies=[]; retained=[]
for iid,sc in sorted(scope.items()):
    s=sel[iid]; r=rend[s['rendering_id']]
    assert r['item_id']==iid
    common={'item_id':iid,'rendering_id':r['rendering_id'],'standard_owner_id':s['standard_owner_id'],'package':sc['group'],'zh_form_read_only':items[iid]['zh_form'],'current_english':s['english_main'],'english_for_strategy':heads.get(iid,s['english_main']),'selection_locator':s['selection_locator'],'selection_source_sha256':s['selection_source_sha256'],'effective_A_path':s['effective_A_path'],'effective_A_sha256':s['effective_A_sha256'],'original_scope_reference':rel(PREP/'scope-inheritance.jsonl')+'#'+iid,'producer_task_id':author['producer_task_id']}
    if iid in chosen:
        family=chosen[iid]
        strategies.append(dict(common,table='nomenclature/rendering-candidates.tsv',field='strategy',before=r['strategy'],after=enum[family[-1]],basis_family=family,basis_document=rel(OUT/'producer-strategy-supplement.md')+'#'+family.lower(),legacy_evidence=ledger[iid]['locked_P_C_basis_locators'],adoption='explicit current P field choice; unchanged literary choice and limits inherited'))
    else:
        assert r['strategy']
        retained.append(dict(common,strategy=r['strategy'],disposition='unchanged existing selected strategy; not reclassified'))
assert len(strategies)==898 and len(retained)==56

inputs={PREP/'scope-inheritance.jsonl',PREP/'output-locks.json',PREP/'producer-preparation.md',LEDGER,LEDGER.parent/'strategy-gap-ledger.freeze.json',LEDGER.parent/'current-field-exceptions.tsv',BASE/'output-locks.json',ROOT/'data/nomenclature/items.tsv',ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json',BASE/'nomenclature/english-main-selections.tsv',BASE/'nomenclature/rendering-candidates.tsv',BASE/'termbase/terms.tsv',BASE/'nomenclature/name-analysis.tsv',BASE/'materialization/m3-name-proposal-overlay.jsonl',BASE/'materialization/standard-field-confirmations.tsv'}
projection_deltas=[]
usefile=BASE/'materialization/actual-use-payloads.jsonl'
inputs.add(usefile)
by_change={x['item_id']:x for x in policy['changes']}
with usefile.open(encoding='utf-8') as f:
    for line_no,line in enumerate(f,1):
        rec=json.loads(line)
        iid=rec.get('item_id')
        record_lock=hashlib.sha256(line.rstrip('\r\n').encode('utf-8')).hexdigest().upper()
        def add_projection(item, pointer, old, new):
            projection_deltas.append({'item_id':item,'table':'materialization/actual-use-payloads.jsonl','line_1_based':line_no,'record_sha256':record_lock,'route':rec.get('route'),'record_number':rec.get('record_number'),'json_pointer':pointer,'before':old,'after':new,'basis':by_change[item]['basis'],'limit':'current selection projection only; historical payload, Chinese anchors, source hashes and P/C/A testimony unchanged'})
        if iid in heads and rec.get('selected_english_main')==by_change[iid]['before']:
            add_projection(iid,'/selected_english_main',rec['selected_english_main'],heads[iid])
        ais=rec.get('associated_item_ids',[]); aen=rec.get('associated_english_mains',[])
        if len(ais)==len(aen):
            for ix,ai in enumerate(ais):
                if ai in heads and aen[ix]==by_change[ai]['before']:
                    add_projection(ai,'/associated_english_mains/'+str(ix),aen[ix],heads[ai])
for iid in scope:
    s=sel[iid]
    p=ROOT/s['effective_A_path']; inputs.add(p)
    assert digest(p)==s['effective_A_sha256']
    locator=s['selection_locator']
    p=ROOT/locator.rsplit(':',1)[0]
    if p.exists():
        inputs.add(p)
        assert digest(p)==s['selection_source_sha256'],str(p)
for path in policy['supporting_paths']:
    inputs.add(ROOT/path)
manifest={'producer_task_id':author['producer_task_id'],'base_output_lock_sha256':digest(BASE/'output-locks.json'),'files':[{'path':rel(p),'bytes':p.stat().st_size,'sha256':digest(p)} for p in sorted(inputs)]}
assert manifest['base_output_lock_sha256']=='A51D3C849C3670B37E3AB725FCA1532E5BE13B086E76AB5B9D0E74FCB2182911'
checks={'scope':954,'strategy_deltas':898,'existing_strategy_retained':56,'strategy_counts':dict(Counter(x['after'] for x in strategies)),'package_counts':dict(Counter(x['package'] for x in strategies)),'english_head_changes':len(heads),'field_deltas':len(field_deltas),'current_use_head_projection_deltas':len(projection_deltas),'changed_chinese_fields':0,'created_standard_ids':0,'final_combination_confirmed':False,'formal_acceptance_declared':False,'strategy_assignment':'explicit P enumeration, no default or English-character heuristic','carrier_conditions_preserved':True}
payloads={'input-locks.json':jbytes(manifest),'strategy-deltas.jsonl':linebytes(strategies),'existing-strategy-preservation.jsonl':linebytes(retained),'carrier-and-root-deltas.jsonl':linebytes(field_deltas),'current-use-head-projection-deltas.jsonl':linebytes(projection_deltas),'checks.json':jbytes(checks)}
for filename,data in payloads.items():
    p=OUT/filename
    if p.exists(): assert p.read_bytes()==data, f'frozen output differs: {p}'
    else: p.write_bytes(data)
lockfiles=['author-selections.json','carrier-and-root-choices.json','producer-strategy-supplement.md','build_supplement.py',*payloads]
locks={'producer_task_id':author['producer_task_id'],'status':'field-supplement-frozen; not final package or acceptance','files':[{'path':rel(OUT/f),'bytes':(OUT/f).stat().st_size,'sha256':digest(OUT/f)} for f in sorted(lockfiles)]}
p=OUT/'output-locks.json'; data=jbytes(locks)
if p.exists(): assert p.read_bytes()==data
else:p.write_bytes(data)
print(json.dumps(checks,ensure_ascii=False)); print('OUTPUT_LOCK_SHA256',digest(p))
