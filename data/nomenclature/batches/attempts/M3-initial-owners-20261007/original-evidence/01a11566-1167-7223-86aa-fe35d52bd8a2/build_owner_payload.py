"""Serialize the P-authored bounded owner decisions; writes only this job, before freeze."""
import csv, hashlib, json
from pathlib import Path

R = Path('.')
J = Path(__file__).resolve().parent
V = 'build/cli-construction/m3-reviewed-formal-projection-20261007-v/job-01'
AO = 'build/cli-construction/m3-projected-producer-confirmation-20261007-ao'
AT = 'build/cli-construction/m3-0078-confirmed-delta-materialization-20261007-at/job-01'
AZ = 'build/cli-construction/m3-resume-0078-handoff-20261007-az/job-01'
AX = 'build/cli-construction/m3-resume-review-rework-20261007-ax/job-04'
N = 'build/cli-construction/m3-reviewed-representation-20261007-n/job-03'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def rowsha(x): return hashlib.sha256(json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()).hexdigest().upper()
def rows(p): return list(csv.DictReader((R/p).open(encoding='utf-8-sig'), delimiter='\t'))
def read(p): return json.loads((R/p).read_text('utf-8'))
def save(name, value): (J/name).write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
def jsonlines(name, xs): (J/name).write_text(''.join(json.dumps(x, ensure_ascii=False)+'\n' for x in xs), encoding='utf-8')
if (J/'handoff-locks.json').exists(): raise SystemExit('Frozen job: no regeneration permitted.')
identity = json.loads((J/'stdout.jsonl').open(encoding='utf-8').readline())
assert identity == {'type':'thread.started','thread_id':'01a11566-1167-7223-86aa-fe35d52bd8a2'}
expected = {
    'build/zh-critical.txt':'B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0',
    'build/manifests/paragraphs.jsonl':'4D6960D72CB039F5C23557820204448EAB82B8301E06C9F21AC8B3FEB40328BD',
    'data/editorial/m2-chinese-nomenclature-snapshot.json':'D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA',
    'scripts/novel_pipeline.py':'B614575A80AB01119019D0C228A26513F5DC1909D8489F4886DADA2D937E761A',
    f'{AO}/job-01/producer.md':'1C1EBC424A62A441F9A35C4ACCFA748ECED16DB43B2BA112FD7B98B26E76D49F',
    f'{AO}/job-01/precise-delta.json':'48F5D60193BA58A1E8D9254A2E84AF2351C2AC0966845B414FA2C5EBE28F7300',
    f'{AO}/job-01/handoff-locks.json':'3B108B110981F711EFB07BAAB580D990FED991E5FA53DACAEA1DC6EE41FD411C',
    f'{AO}/job-02/producer.md':'82BC8DC70922DBFE9E9B7BAF9FBD2EC77310AC0143CF0E4F0487BFD5DC05A2A2',
    f'{AO}/job-02/precise-delta.json':'59DA73D0628E842A4AD56FEEF444FC01BDAD40209AB532CAA1475784F5CDAC00',
    f'{AO}/job-02/handoff-locks.json':'3018ACD2EEFE9DADB16E49586C0A57C91221052630D2C901BB8105580787DD11',
    f'{V}/packages/0080/producer-candidate.json':'872A87D7D8EB460E7061EAF42D18E4F80032D8EA05AC951FE7BBB805A444EC41',
    f'{AT}/packages/0078/producer-candidate.json':'738DF06A912C091D7776A6FCD513954F4A2940F92050C812FB4324534D685F57',
    f'{AT}/packages/0078/row-diff.jsonl':'E4F88F3F1F89576956E68CA6547C6F237651DB6992AF7F9F56837885F933777F',
    f'{AT}/packages/0078/effective-uses.jsonl':'4A15326CE0C142B1F749CC2BCC08A20B3B27EC73E32E2BF6D77310846EFBFDEA',
    f'{AZ}/handoff-locks.json':'1D15C43EDFCA1E6130E5FA813FD5723FC2E5CFA9DFD4CC65DCE37AD9F849E5EC',
    f'{AZ}/recovery-handoff.md':'A448D202098BA24402A5BFFC36AC06F41B8AC347FAF01B0CC2771D53A2EBFB60',
    f'{AX}/counter-review.md':'07F060EAB439F9E6B1A6870D1B39FC00A82B4FF417CF1F6C6C20448FCC7D8D29',
    f'{AX}/handoff-locks.json':'0508725CBF40776961DABB6D8C7DD2DED5136F425D71B6FDFF468959AECE9563',
    f'{N}/item-decisions.jsonl':'53F5ED65DA6BCFA8D7851CF03729618A5D5BA942E4C52A661AD78F7B0660B13A',
    f'{N}/use-delta.jsonl':'69C5918C451591B4592E964FD49FC8E03295A296DEED8F930B66EDB874FA0CB5',
    f'{N}/coverage-map.jsonl':'9B91AC79CF2A581E3FE5FD69C52B7121B7FDA27A5829FE7F4DB5CF00457E4014',
}
extra = ['AGENTS.md','docs/editorial/termbase-policy.md','data/governance/schema.md','data/nomenclature/schema.md','scripts/m3_m2_validation_reuse.py',
 'data/nomenclature/batches/attempts/M3-N2N4-0080-20261007-representation/adjudication.md',
 f'{V}/owner-projection-inventory.jsonl', f'{V}/candidate/termbase/entities.tsv', f'{V}/candidate/termbase/aliases.tsv']
extra += [f'data/nomenclature/{x}.tsv' for x in ['items','name-analysis','forms','chinese-origins']]
extra += [f'data/termbase/{x}.tsv' for x in ['entities','aliases','terms','term-variants']]
for p, h in expected.items(): assert sha(R/p) == h, p
save('input-locks.json', {'identity_first_event':identity, 'files':[{'path':p,'sha256':sha(R/p)} for p in [*expected,*extra]]})
items = {x['item_id']:x for x in rows('data/nomenclature/items.tsv')}
names = {x['item_id']:x for x in rows('data/nomenclature/name-analysis.tsv')}
forms = rows('data/nomenclature/forms.tsv')
ents = {x['entity_id']:x for x in rows(f'{V}/candidate/termbase/entities.tsv')}
official_ents = {x['entity_id']:x for x in rows('data/termbase/entities.tsv')}
candidate_paths = {'0078':f'{AT}/packages/0078/producer-candidate.json','0080':f'{V}/packages/0080/producer-candidate.json'}
records = {x['item_id']:x for p in candidate_paths.values() for x in read(p)['item_records']}
inventory = [json.loads(s) for s in (R/f'{V}/owner-projection-inventory.jsonl').read_text('utf-8').splitlines()]
inventory = {x['item_id']:x for x in inventory if x['package'] in ['0078','0080']}
decisions = [s.split('|') for s in (J/'identity-decisions.txt').read_text('utf-8').splitlines() if s]
assert len(decisions)==len(inventory)==171 and {x[0] for x in decisions}==set(inventory)
updates, operations, evidence, index = [], [], [], []
next_ent = 851
for iid, action, eid, reason in decisions:
    item, rec, inv = items[iid], records[iid], inventory[iid]
    assert item['canonical_owner_id']==inv['current_value']==''
    assert rec['owner_projection']['canonical_owner_id']==(eid if action=='reuse' else None)
    if action == 'append':
        eid = f'ENT-{next_ent:04d}'; next_ent += 1
        assert eid not in ents and eid not in official_ents
        pin = 'Qiming' if iid=='NOM-002807' else rec['selected_english']
        row = dict(entity_id=eid, zh_canonical=item['zh_form'], pinyin=pin, category='person', en_preferred=rec['selected_english'], status='freeze-candidate', first_source_unit=item['first_source_unit'], description=reason, notes=f"M3 owner提升提案：{iid}；本名表层首锚{item['context_anchor']}。既有概念，不新增小说对象；forms及局部称呼/披露限制随原锁定表示，不作全书字符串替换。")
        if iid=='NOM-002807': row['notes'] += ' pinyin=Qiming对应当前中文表层；en_preferred=Gao Qiming沿已审完整主选，早期实际用法仍Qiming；FORM-000544承接后揭全名。'
        operations.append({'operation':'append','table':'termbase/entities.tsv','key':{'entity_id':eid},'old':None,'new':row,'item_id':iid})
    else:
        assert action=='reuse' and eid in ents and eid not in official_ents
        row=ents[eid]; assert iid in row['description'] and item['context_anchor'] in row['description']
        operations.append({'operation':'ensure_locked_candidate_row','table':'termbase/entities.tsv','key':{'entity_id':eid},'old_in_official':None,'old_in_0078_candidate':row,'new':row,'item_id':iid,'source':f'{V}/candidate/termbase/entities.tsv','row_sha256':rowsha(row),'instruction':'Reuse these exact existing candidate bytes; if absent from the later combined table, carry this row once from 0078; if present, assert equality. Its approved label is inherited candidate metadata, not this task accepting it.'})
    updates.append({'table':'nomenclature/items.tsv','key':{'item_id':iid},'field':'canonical_owner_id','old':'','new':eid,'before_row_sha256':rowsha(item),'package':inv['package'],'candidate_owner_precondition':rec['owner_projection']['canonical_owner_id'],'candidate_effect':'assert existing pointer; no candidate owner change' if action=='reuse' else 'set blank candidate pointer in successor representation','first_source_unit':item['first_source_unit'],'context_anchor':item['context_anchor'],'identity_reason':reason,'evidence_selector':{'file':'owner-evidence.jsonl','item_id':iid}})
    evidence.append({'inventory':inv,'item':item,'name_analysis':names[iid],'forms':[f for f in forms if f['item_id']==iid],'candidate_record':rec})
assert next_ent==1012
anchors={x['context_anchor'] for x in updates}
with (R/'build/manifests/paragraphs.jsonl').open(encoding='utf-8') as f:
    paragraphs={x['paragraph_id']:x for s in f if (x:=json.loads(s))['paragraph_id'] in anchors}
for x in updates:
    item=items[x['key']['item_id']]; p=paragraphs[item['context_anchor']]
    assert item['zh_form'] in p['zh_critical']
    index.append({'item_id':item['item_id'],'context_anchor':item['context_anchor'],'first_source_unit':item['first_source_unit'],'paragraph_sha256':p['critical_sha256'],'canonical_surface':item['zh_form'],'paragraph_zh_critical':p['zh_critical'],'scope':'Mechanical anchor retrieval from B571; not a claim of fresh literary passage reading.'})
guard_ids=['NOM-001026','NOM-001032','NOM-001407','NOM-001451','NOM-001452','NOM-000955','NOM-000956','NOM-000224','NOM-000226','NOM-000650','NOM-000085','NOM-000915','NOM-000972','NOM-001091']
save('owner-promotion.json', {'schema_version':1,'artifact':'0078/0080 bounded canonical-owner P payload','producer_task_id':identity['thread_id'],'date':'2026-10-07','status':'completed producer proposal; requires independent C and A; not accepted',
 'application':'Apply only these item field updates and entity operations to a NEW combined candidate after review. Assert input locks and old values. before_row_sha256 binds the current formal input row; it is not an instruction to reset later reviewed English-stage fields. The formal TSV old value is the empty string for all 171 items. In the locked 0078 candidate the ten pointers already equal new: assert those same values, do not overwrite or duplicate them. The locked 0080 candidate uses JSON null for the 161 absent pointers. Do not alter the locked inputs. No English choice/form/category/Chinese meaning changes. New entity rows remain freeze-candidate in this proposal. Formal status changes and recomputed M3 subjects belong to the later controlled merge and its actual review chain.',
 'base_representations':{'0078':{'path':candidate_paths['0078'],'subject_sha256':read(candidate_paths['0078'])['subject_sha256'],'limit':'Existing at bytes recovered by az; this task does not sign bd in-progress P/C or repair generator reproducibility.'},'0080':{'path':candidate_paths['0080'],'overlay':f'{AO}/job-02/precise-delta.json','adjudicated_subject_sha256':'388BE984E11C03BEA777D296FA5791F8673E02EC6782FB0071629484C65147A2'}},
 'item_field_updates':updates,'entity_operations':operations,'alias_operations':[],'term_operations':[],'variant_operations':[],'relation_operations':[],
 'alias_disposition':'Every changed item uses its existing canonical zh_form as the entity canonical surface. Existing forms and local use selectors retain short forms/titles/competing surfaces. No new unconditional alias or relation row is needed for this pointer-only scope.',
 'unchanged_owner_guards':[{'item_id':i,'zh_form':items[i]['zh_form'],'canonical_owner_id':items[i]['canonical_owner_id'],'context_anchor':items[i]['context_anchor'],'notes':items[i]['notes']} for i in guard_ids], 'unresolved_items':[], 'new_english_selections':[]})
jsonlines('owner-evidence.jsonl', evidence)
jsonlines('source-index.jsonl', index)
with (J/'owner-map.tsv').open('w',encoding='utf-8',newline='') as f:
    w=csv.writer(f,delimiter='\t',lineterminator='\n'); w.writerow(['item_id','package','zh_form','old','new','entity_operation','en_preferred','context_anchor','identity_reason'])
    for u,o in zip(updates,operations): w.writerow([u['key']['item_id'],u['package'],o['new']['zh_canonical'],'',u['new'],o['operation'],o['new']['en_preferred'],u['context_anchor'],u['identity_reason']])
print(json.dumps({'items':len(updates),'reused_0078':10,'new_0080':161,'new_ids':['ENT-0851','ENT-1011'],'payload_sha256':sha(J/'owner-promotion.json')},ensure_ascii=False))
