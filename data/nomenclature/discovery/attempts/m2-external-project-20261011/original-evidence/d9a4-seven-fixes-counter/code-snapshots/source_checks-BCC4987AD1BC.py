from inspect_review import *
orgids=['NOM-003362','NOM-003381','NOM-003382','NOM-003386','NOM-003390','NOM-003392','NOM-003393','NOM-003394','NOM-003395']
anchors=set()
for g in S['dispositions']:
    if set(g['item_ids'])&set(orgids) or g['group_id']=='M2-SCREEN-LOCAL-HUALING-20261007':
        anchors.update(x['anchor'] for x in g['local_anchors'])
q=A['bounded_repair_evidence']['C04_qianfeng']['exact_three_field_changes']['local_anchors']
anchors.update(x['anchor'] for x in q['new'] if x not in q['old'])
anchors.update(['SU-000196-P0080','SU-001603-P0071','SU-000247-P0039'])
# Risk spot check: early parallel family surnames and a previously excluded ordinary house.
anchors.update(f'SU-000676-P{x:04d}' for x in range(12,17))
rows=[x for x in jl(R/'build/manifests/paragraphs.jsonl') if x['paragraph_id'] in anchors]
(J/'build/source-paragraphs-read.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('paragraphs',len(rows),'missing',sorted(anchors-{x['paragraph_id'] for x in rows}))
start=int(sys.argv[1]) if len(sys.argv)>1 else 0
for x in rows[start:start+35]: print(x['paragraph_id'],x['zh_critical'])
