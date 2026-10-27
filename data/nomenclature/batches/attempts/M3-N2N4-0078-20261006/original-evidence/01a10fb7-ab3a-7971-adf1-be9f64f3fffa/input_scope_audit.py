import csv,json,pathlib
R=pathlib.Path(r'.')
def tab(n):
 with (R/'data'/'nomenclature'/f'{n}.tsv').open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f,delimiter='\t'))
items=tab('items'); forms=tab('forms'); ids=['NOM-002171','NOM-002307','NOM-002367','NOM-002606','NOM-002686','NOM-002966','NOM-001646','NOM-001836','NOM-001840','NOM-001893','NOM-000101','NOM-000356','NOM-000508','NOM-000561','NOM-000706','NOM-000970','NOM-000981','NOM-001343']
d=json.loads((R/'build/cli-construction/root-m2-combined-20261004-p/nomenclature/input-dispositions.json').read_text(encoding='utf-8'))
print('Disposition membership (only actual item_ids membership):')
for id in ids:
 hit=[x for x in d['dispositions'] if id in x.get('item_ids',[])]
 print(id,[(x.get('group_id'),x.get('disposition'),x.get('required_claim_ids')) for x in hit])
for term in ['黑衣魔君','八极魔君','司徒','南宫']:
 print('\nTERM',term)
 for x in items:
  if term in x['zh_form'] or term in x.get('notes',''):
   print('ITEM',x['item_id'],x['zh_form'],x['kind'],x['research_status'],x['canonical_owner_id'],x['context_anchor'])
 for x in forms:
  if term in x['zh_form'] or term in x.get('notes',''):
   print('FORM',x['form_id'],x['item_id'],x['zh_form'],x['relation_type'],x['context_anchor'])
