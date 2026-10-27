"""Bounded read-only QA of this proposed literary delta; no subject assembly or upstream writes."""
from pathlib import Path
import csv, hashlib, json, re, sys

JOB=Path(__file__).resolve().parent
CHECK_ONLY = '--check-only' in sys.argv[1:]

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest().upper()

def write_json(name, data):
    if CHECK_ONLY:
        assert json.loads((JOB/name).read_text(encoding='utf-8')) == data, name
        return
    (JOB/name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

def main():
    assert CHECK_ONLY or not (JOB/'handoff-locks.json').exists(), 'Frozen job: use --check-only'
    locks=json.loads((JOB/'input-locks.json').read_text(encoding='utf-8'))
    for r in locks['inputs']:
        p=Path(r['path'])
        assert digest(p)==r['sha256'],str(p)
        assert p.stat().st_size==r['bytes'],str(p)
    event=json.loads((JOB/'stdout.jsonl').open(encoding='utf-8').readline())
    assert event==locks['identity_event']
    delta=json.loads((JOB/'exact-delta.json').read_text(encoding='utf-8'))
    assert event['thread_id']==delta['producer_task_id']
    assert delta['accepted'] is False
    base=Path(delta['base_directory'])
    assert digest(base/'handoff-locks.json')==delta['base_handoff_sha256']
    audit=[]; virtual={}; touched={}
    for d in delta['changes']:
        key=(d['file'],d['line'])
        assert key not in touched, 'No overlapping multi-edit lines in this small delta'
        raw=(base/d['file']).read_text(encoding='utf-8').splitlines()[d['line']-1]
        assert raw.count(d['old'])==1,(key,'old span must occur exactly once')
        assert d['old']!=d['new']
        after=raw.replace(d['old'],d['new'],1)
        if d['file'].endswith('.tsv'):
            assert len(raw.split('\t'))==len(after.split('\t')),key
        virtual[key]=after  # transient verification only; no merged files are written.
        touched[key]=d['local_change']
        audit.append({'local_change':d['local_change'],'file':d['file'],'line':d['line'],'old_span_unique':True,'base_line_sha256':hashlib.sha256(raw.encode()).hexdigest().upper()})
    inventory=json.loads((JOB/'affected-field-inventory.json').read_text(encoding='utf-8'))
    retained={
        ('producer.md',79):'三月族ID等不合并的总体限制仍有效；新根不改变此句。',
        ('choices.tsv',53):'833 Immortal Clan／Primordial Immortal Clan主名正确；d11改关系构式，不改此主名索引。',
        ('choices.tsv',101):'1147 River Clan主名正确；其引用producer73受d12覆盖，原任务栏保历史归属。',
        ('choices.tsv',155):'1918 Rendaoxian School主名正确；d15—d17与主选一致，原任务栏保历史归属。',
        ('build/inherited/producer.md',128):'833单数上层主名及a branch of结构保留，为R2依据。',
        ('build/inherited/producer.md',229):'1918整体拼音主选及名词组不变；R4撤后出错误条件，不重选全名。',
        ('build/inherited/use-review.md',78):'川河族长处分、长老席位及上层接口既有边界不变；R3只补既有简称消费。',
        ('build/inherited/use-review.md',185):'旧批次范围与原阅读责任保留；此行没有需替换的旧英语构式。其月噬选择由d01/d02覆盖。',
        ('build/inherited/use-review.md',189):'奴役愿望、屈辱与禁地资格条件保留；无错误英语名需要逐字替换。',
        ('build/inherited/use-review.md',358):'Rendaoxian既有并列、门籍和领属正确；不受此次表层统一影响。'
    }
    dispositions=[]
    for row in inventory:
        key=(row['file'],row['line'])
        assert key in touched or key in retained,key
        dispositions.append({'file':key[0],'line':key[1],'disposition':'exact-overlay' if key in touched else 'retain','delta':touched.get(key),'reason':'Actual changed span and conditions are specified in exact-delta.json.' if key in touched else retained[key]})
    assert set(touched)=={(r['file'],r['line']) for r in inventory if (r['file'],r['line']) in touched}
    assert len(retained)==sum(r['disposition']=='retain' for r in dispositions)
    # Sweep the effective literary files. Unchanged rejection history in C/A is not active P English.
    sweep=['producer.md','use-review.md','use-decisions.tsv','choices.tsv','use-map.tsv','additional-surfaces.tsv','n2-sources.md','build/inherited/producer.md','build/inherited/use-review.md','build/inherited/use-decisions.tsv','build/inherited/additional-surfaces.tsv','build/inherited/n2-sources.md']
    wrong=re.compile(r'Moon[- ]Devouring|Moon[- ]Eater|Renxiandao|among the primordial immortal clans',re.I)
    old_hit_locations=[]; rejected_only=[]
    for f in sweep:
        for n,line in enumerate((base/f).read_text(encoding='utf-8').splitlines(),1):
            key=(f,n)
            if wrong.search(line):
                old_hit_locations.append({'file':f,'line':n})
                assert key in touched,(key,'uncovered old active/alternative field')
            new=virtual.get(key,line)
            if wrong.search(new):
                assert key in {('build/inherited/producer.md',132),('build/inherited/producer.md',366),('build/inherited/use-review.md',382),('build/inherited/use-review.md',604)},(key,'unexpected retained wrong name')
                assert ('淘汰' in new or '不再保Renxiandao' in new),key
                rejected_only.append({'file':f,'line':n,'status':'explicit-rejection-only'})
    use=list(csv.DictReader((JOB/'use-coverage.tsv').open(encoding='utf-8'),delimiter='\t'))
    assert len({r['anchor'] for r in use})==len(use)
    for r in use:
        assert not wrong.search(r['actual_english_name_or_construction']),r
        assert r['voice'] and r['disclosure_and_conditions']
    hits=json.loads((JOB/'source-hit-inventory.json').read_text(encoding='utf-8'))
    moon={r['anchor'] for r in hits if '月噬' in r['text']}
    ren={r['anchor'] for r in hits if '人仙道' in r['text']}
    assert moon=={r['anchor'] for r in use if 'R1' in r['issue']}
    assert ren=={r['anchor'] for r in use if r['issue']=='R4'}
    assert {r['anchor'] for r in use if r['issue']=='R3'}=={'SU-001313-P0005'}
    evidence=[json.loads(x) for x in (JOB/'source-evidence.jsonl').read_text(encoding='utf-8').splitlines()]
    by_anchor={r['paragraph_id']:r for r in evidence}
    assert len(evidence)==len(by_anchor)
    all_anchor_use={r['anchor'] for r in use}
    assert all_anchor_use<=set(by_anchor)
    raw_selected={}
    actual_hits=[]
    for line in (base/'build/inputs/paragraphs.jsonl').open(encoding='utf-8'):
        r=json.loads(line)
        if r['paragraph_id'] in by_anchor: raw_selected[r['paragraph_id']]=r
        if '月噬' in r['zh_critical'] or '人仙道' in r['zh_critical']:
            actual_hits.append({'anchor':r['paragraph_id'],'text':r['zh_critical']})
    assert raw_selected==by_anchor
    assert actual_hits==hits
    critical=Path('./build/zh-critical.txt').read_text(encoding='utf-8')
    for r in evidence:
        assert r['zh_critical'] in critical
        assert hashlib.sha256(r['zh_critical'].encode()).hexdigest().upper()==r['critical_sha256']
    forms={r['form_id']:r for r in csv.DictReader((base/'build/inputs/forms.tsv').open(encoding='utf-8'),delimiter='\t')}
    assert forms['FORM-000112']['item_id']=='NOM-001147'
    assert forms['FORM-000219']['item_id']=='NOM-001918'
    assert forms['FORM-000472']['item_id']=='NOM-000833'
    for d in delta['changes']:
        assert all(x in by_anchor or x in forms for x in d['evidence']),d['local_change']
    nav=list(csv.DictReader((base/'use-map.tsv').open(encoding='utf-8'),delimiter='\t'))
    s1678=[r for r in nav if r['reading_index']=='S1678']
    assert len(s1678)==1 and s1678[0]['anchor']=='SU-001194-P0026'
    i3755=[r for r in nav if r['reading_index']=='I3755']
    assert len(i3755)==1 and i3755[0]['anchor']=='SU-000874-P0015'
    write_json('coverage-dispositions.json',{'scope':'12 fixed effective literary/index files searched; source and metadata consulted separately; no full 211-item rereview','inventory_rows':len(inventory),'dispositions':dispositions,'scanned_files':sweep,'new_use_decisions':'No matching old wrong root or R3/R4 premise in current use-decisions.tsv; broad batch records retained.','use_map':'Navigation contains no old English root; retain original reading attribution and attach this job use-coverage.tsv for the listed anchors.'})
    write_json('mechanical-qa.json',{'task_id':event['thread_id'],'status':'bounded-mechanical-checks-passed-not-literary-acceptance','accepted':False,'input_hashes_rechecked':len(locks['inputs']),'inputs_bound_to_prior_handoff':sum(r['verified_against_prior_handoff'] for r in locks['inputs']),'delta_span_checks':audit,'delta_count':len(audit),'target_file_count':len({d['file'] for d in delta['changes']}),'field_inventory':{'total':len(inventory),'overlaid':len(touched),'retained_with_reason':len(retained)},'old_wrong_name_locations':old_hit_locations,'remaining_wrong_names_in_virtual_check':rejected_only,'use_rows':len(use),'moon_name_paragraphs':len(moon),'moon_root_substring_occurrences':sum(r['text'].count('月噬') for r in hits),'renxiandao_paragraphs':len(ren),'source_paragraphs_read':len(evidence),'source_units_read':len({r['source_unit_id'] for r in evidence}),'source_record_equality':True,'source_text_in_B571':True,'form_bindings_checked':['FORM-000112','FORM-000219','FORM-000472'],'specific_navigation_checks':{'S1678':'SU-001194-P0026','I3755':'SU-000874-P0015'},'fixed_versions':locks['fixed_versions'],'limits':['No official data, source, ID, FORM, receipt or gate writes.','In-memory span checking only; no merged P or formal English subject assembled.','F0CA projection inherited from locked snapshot, not recomputed.','No independent bilingual counter-review or adjudication in this job.']})
    print(json.dumps({'inputs':len(locks['inputs']),'delta_spans':len(audit),'changed_files':len({d['file'] for d in delta['changes']}),'use_rows':len(use),'moon_paragraphs':len(moon),'direct_source_paragraphs':len(evidence),'status':'bounded QA passed'},ensure_ascii=False))

if __name__=='__main__': main()
