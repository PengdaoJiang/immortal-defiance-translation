import csv,pathlib,collections,json
R=pathlib.Path(r'.')
def tab(n):
 with (R/'data'/'nomenclature'/f'{n}.tsv').open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f,delimiter='\t'))
items=tab('items'); forms=tab('forms')
ids=['NOM-002171','NOM-002307','NOM-002367','NOM-002606','NOM-002686','NOM-002966','NOM-001646','NOM-001836','NOM-001840','NOM-001893','NOM-000101','NOM-000356','NOM-000508','NOM-000561','NOM-000706','NOM-000970','NOM-000981','NOM-001343']
byid={x['item_id']:x for x in items}
for id in ids:
 row=byid[id]; owner=row['canonical_owner_id']
 related=[x for x in items if owner and x['canonical_owner_id']==owner]
 print('\n',id,row['zh_form'],'OWNER',owner,'SHARED_ITEMS',[(x['item_id'],x['zh_form'],x['kind'],x['research_status']) for x in related])
 for x in related:
  fs=[y for y in forms if y['item_id']==x['item_id']]
  for y in fs:print(' FORM',y['form_id'],y['zh_form'],y['relation_type'],y['context_anchor'])
