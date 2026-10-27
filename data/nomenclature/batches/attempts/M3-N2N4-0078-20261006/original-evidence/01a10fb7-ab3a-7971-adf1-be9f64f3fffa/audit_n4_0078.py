import csv, json, pathlib
R=pathlib.Path(r'.')
ids=['NOM-002171','NOM-002307','NOM-002367','NOM-002606','NOM-002686','NOM-002966','NOM-001646','NOM-001836','NOM-001840','NOM-001893','NOM-000101','NOM-000356','NOM-000508','NOM-000561','NOM-000706','NOM-000970','NOM-000981','NOM-001343']
expected={'NOM-002171':'欧阳天','NOM-002307':'欧阳群','NOM-002367':'南宫寒','NOM-002606':'上官云','NOM-002686':'司马如风','NOM-002966':'慕容卓','NOM-001646':'东临泰','NOM-001836':'上官墨','NOM-001840':'端木极','NOM-001893':'司马云','NOM-000101':'司徒南','NOM-000356':'司马云南','NOM-000508':'慕容云','NOM-000561':'欧阳华','NOM-000706':'申公虎','NOM-000970':'司马墨','NOM-000981':'欧阳隆','NOM-001343':'欧阳慧'}
def table(n):
 with (R/'data'/'nomenclature'/f'{n}.tsv').open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f,delimiter='\t'))
items=table('items'); forms=table('forms'); names=table('name-analysis')
for id in ids:
 ir=[x for x in items if x['item_id']==id]
 nr=[x for x in names if x['item_id']==id]
 fr=[x for x in forms if x['item_id']==id]
 print('\n##',id,'expected=',expected[id],'item_rows=',len(ir),'name_rows=',len(nr))
 for x in ir: print('ITEM',x['zh_form'],x['kind'],x['research_status'],x['source_status'],x['canonical_owner_id'],x['first_source_unit'],x['context_anchor'],x['notes'])
 for x in nr: print('NAME',x['structure_type'],x['surname_zh'],x['given_name_zh'],x['status'],x['relationship_scope'],x['disclosure_constraint'],x['notes'])
 for x in fr: print('FORM',x['form_id'],repr(x['zh_form']),x['relation_type'],x['context_anchor'],x['notes'])
 if len(ir)!=1 or ir[0]['zh_form']!=expected[id]: print('SCOPE ERROR ITEM')
 if len(nr)!=1 or nr[0]['structure_type']!='compound-surname-given' and nr[0]['structure_type']!='compound-surname-given-name': print('CHECK STRUCTURE')
print('\nPARAGRAPH SAMPLE:')
p=R/'build'/'manifests'/'paragraphs.jsonl'
with p.open(encoding='utf-8') as f:
 x=json.loads(next(f)); print(x.keys()); print(json.dumps(x,ensure_ascii=False)[:2500])
print('\nDISPOSITION KEYS:')
d=json.loads((R/'build'/'cli-construction'/'root-m2-combined-20261004-p'/'nomenclature'/'input-dispositions.json').read_text(encoding='utf-8'))
print(type(d), (list(d.keys()) if isinstance(d,dict) else len(d)))
