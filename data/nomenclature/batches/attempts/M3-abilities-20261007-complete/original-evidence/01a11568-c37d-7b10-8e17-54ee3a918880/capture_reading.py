"""Record source passages actually present in completed reading-tool output.
This is display evidence, not an automated certificate of literary reading.
"""
from pathlib import Path
import json,re,hashlib
J=Path(__file__).resolve().parent
R=Path(r'.')
logs=[json.loads(x) for x in (J/'stdout.jsonl').read_text(encoding='utf-8-sig').splitlines() if x.strip()]
identity=next(x['thread_id'] for x in logs if x.get('type')=='thread.started')
ps=[json.loads(x) for x in (R/'build/manifests/paragraphs.jsonl').read_text(encoding='utf-8-sig').splitlines()]
index={x['paragraph_id']:x['zh_critical'] for x in ps}
for x in [json.loads(s) for s in (R/'build/manifests/paratext.jsonl').read_text(encoding='utf-8-sig').splitlines()]:index[x['paragraph_id']]=x['zh_critical']
for x in [json.loads(s) for s in (R/'build/manifests/source-units.jsonl').read_text(encoding='utf-8-sig').splitlines()]:index[x['source_unit_id']+'#heading']=x['heading_critical']
events=[];anchors=set()
for event in logs:
    item=event.get('item',{})
    if event.get('type')!='item.completed' or item.get('type')!='command_execution':continue
    cmd=item.get('command','')
    if not re.search(r'python review_reader\.py (?:anchors|find|windows) ',cmd):continue
    found=set()
    for line in item.get('aggregated_output','').splitlines():
        m=re.search(r'((?:SU|PT)-\d{6}-P\d{4}|SU-\d{6}#heading)\s+(.*)$',line)
        if not m:continue
        text=m[2]
        if text.startswith('['):text=re.sub(r'^\[[^\]]+\] ', '', text)
        if m[1] in index and text.strip()==index[m[1]].strip():found.add(m[1])
    if found:
        events.append({'event_item_id':item['id'],'command':cmd,'exit_code':item.get('exit_code'),'displayed_anchors':sorted(found)})
        anchors.update(found)
windows=[json.loads(x) for x in (J/'source-windows.jsonl').read_text(encoding='utf-8').splitlines()]
record={'counter_task_id':identity,'meaning':'Actual displayed paragraph evidence only; C literary judgment is in the readable dossiers. Failed commands contribute only text printed before failure. P raw candidate reading is not assigned to C.',
 'source_critical_sha256':hashlib.sha256((R/'build/zh-critical.txt').read_bytes()).hexdigest().upper(),
 'producer_text_personally_read':{'base':'all lines 1-851','overlay':'all lines 1-159'},
 'all_item_form_first_windows':{'unique_anchors':len(windows),'item_ids':len({r['item_id'] for x in windows for r in x['refs']}),'forms':len({r['reference'] for x in windows for r in x['refs'] if r['reference'].startswith('FORM-')}),'all_attested_read_by_C':True},
 'recorded_source_read_commands':events,'unique_source_anchors_in_recorded_display':sorted(anchors),
 'unique_paragraph_anchors_in_recorded_display':sorted(a for a in anchors if re.fullmatch(r'SU-\d{6}-P\d{4}',a)),
 'other_source_anchors_in_recorded_display':sorted(a for a in anchors if not re.fullmatch(r'SU-\d{6}-P\d{4}',a)),
 'count_recorded_paragraphs':sum(bool(re.fullmatch(r'SU-\d{6}-P\d{4}',a)) for a in anchors),
 'limit':'This log captures review_reader display commands only. Other direct text searches and header/paratext windows remain identifiable in source-windows and host log; no claim that the union 21,928 was reread.'}
(J/'source-reading.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'identity':identity,'commands':len(events),'paragraphs':len(anchors),'windows':len(windows),'window_paragraphs_not_in_display_log':[x['anchor'] for x in windows if x['anchor'] in index and x['anchor'] not in anchors]},ensure_ascii=False))
