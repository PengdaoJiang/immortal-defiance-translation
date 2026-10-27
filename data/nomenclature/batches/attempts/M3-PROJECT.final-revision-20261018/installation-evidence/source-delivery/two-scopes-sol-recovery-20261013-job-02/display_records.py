from recovery_audit import *
pkg=sys.argv[1]; part=sys.argv[2] if len(sys.argv)>2 else 'sample'
d=obj('data/nomenclature/batches/attempts/M3-N2N4-20261011-'+pkg+'.final-20261013.producer.json')
if part=='item':
    iid=sys.argv[3];r=next(r for r in d['item_records'] if r['item_id']==iid)
    print(json.dumps({k:v for k,v in r.items() if k not in ('exact_current_projection','actual_uses')},ensure_ascii=False,indent=2))
    print(json.dumps(r['exact_current_projection'],ensure_ascii=False,indent=2))
elif part=='attachments':
    for a in d['attachments']:
        if Path(a['formal_target_path']).name in sys.argv[3:]:print(read(a['candidate_local_path']))
elif part=='sample':
    a=next(a for a in d['attachments'] if Path(a['formal_target_path']).name=='actual-use-current.jsonl')
    rr=[json.loads(s) for s in read(a['candidate_local_path']).splitlines() if s]
    if pkg in ('0079','SPECIES'):
        selected=[r for r in rr if 'current_literary_record' in r['current_projection'].get('payload',{})][:1]
    else:selected=rr[-1:]
    for r in selected:print(json.dumps(r['current_projection'],ensure_ascii=False,indent=2))
finish()
