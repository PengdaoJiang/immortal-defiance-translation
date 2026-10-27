"""Read-only input audit; all generated reports are confined to this job.

Default writes QA/reading/input records. --check-only never writes.
--freeze verifies first, then writes the final handoff lock and stops.
This is bounded mechanical QA, not literary approval or the formal pipeline gate.
"""
import csv
import hashlib
import json
import re
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

sys.dont_write_bytecode = True
JOB = Path(__file__).resolve().parent
ROOT = Path('.')
P = ROOT / 'build/cli-construction/m3-final-natural-producers-20261007-bp/job-02'
PID = '01a115a4-fd20-7ed3-adef-4851dc6fbba5'
CID = '01a115fc-be34-7e60-bb59-a63f1206944a'
PLOCK = 'CF4F70DB810B847BA350EADF45F07E7F32EAD0E7D384F68A1EE5EFB4999620DF'

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()

def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def rows(path):
    return [json.loads(x) for x in path.read_text(encoding='utf-8-sig').splitlines() if x.strip()]

def dump(name, data):
    path = JOB / name
    assert path.parent == JOB and name not in ('prompt.txt','request.json','stdout.jsonl','stderr.log','result.md')
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')

def first_event(path, expected):
    with path.open(encoding='utf-8-sig') as f:
        event = json.loads(f.readline())
    assert event == {'type':'thread.started','thread_id':expected}, event
    return event

def main():
    check_only = '--check-only' in sys.argv
    freeze = '--freeze' in sys.argv
    assert not (check_only and freeze)
    assert not (JOB/'handoff-locks.json').exists() or check_only, 'Frozen outputs must not be rewritten'
    cevent = first_event(JOB/'stdout.jsonl', CID)
    pevent = first_event(P/'stdout.jsonl', PID)
    assert CID != PID and sha(P/'handoff-locks.json') == PLOCK
    lock = read(P/'handoff-locks.json')
    assert lock['producer_task_id'] == PID
    inputs = []
    for key, base in [('input_files_relative_to_repository',ROOT),('output_files_relative_to_job',P)]:
        for r in lock[key]:
            path = base/r['path']
            actual = sha(path)
            assert actual == r['sha256'], str(path)
            inputs.append({'path':path.relative_to(ROOT).as_posix(),'sha256':actual})
    assert len(inputs) == 41
    scope = read(P/'scope-inputs.json')
    items = scope['items']; forms = scope['forms']
    ids = {r['item_id'] for r in items}; fids = {r['form_id'] for r in forms}
    assert len(ids)==129 and len(fids)==24
    with (ROOT/'data/nomenclature/items.tsv').open(encoding='utf-8-sig',newline='') as f:
        active = [r for r in csv.DictReader(f,delimiter='\t') if r['research_status']!='deprecated' and r['kind'] in ('ordinary-noun','other')]
    assert active == items
    with (ROOT/'data/nomenclature/forms.tsv').open(encoding='utf-8-sig',newline='') as f:
        assert [r for r in csv.DictReader(f,delimiter='\t') if r['item_id'] in ids] == forms
    item_text = (JOB/'item-review.md').read_text(encoding='utf-8-sig')
    ir = re.findall(r'^\| (NOM-\d+) [^|]+\| (.+) \|$',item_text,re.M)
    assert len(ir)==129 and {i for i,_ in ir}==ids
    decisions = {i:('rework' if v.startswith('返修') else 'source_hold' if v.startswith('源字保留') else 'support' if v.startswith('支持') else 'UNKNOWN') for i,v in ir}
    assert Counter(decisions.values()) == {'support':123,'rework':5,'source_hold':1}, Counter(decisions.values())
    assert {i for i,d in decisions.items() if d=='rework'} == {'NOM-003033','NOM-003042','NOM-001088','NOM-001524','NOM-000936'}
    assert decisions['NOM-002145']=='source_hold'
    usage = (JOB/'usage-review.md').read_text(encoding='utf-8-sig')
    fr = re.findall(r'^\| (FORM-\d+) \|',usage,re.M)
    assert len(fr)==24 and set(fr)==fids
    assert re.findall(r'^([1-8])\. \*\*',usage,re.M)==list('12345678')
    urls = re.findall(r'\]\((https?://[^)]+)\)',(JOB/'n2-review.md').read_text(encoding='utf-8-sig'))
    assert len(urls)==len(set(urls))==19

    original,short,final = [rows(P/name) for name in ('recall.jsonl','short-recall.jsonl','final-short-recall.jsonl')]
    done = set(read(P/'read-progress.json')['full_paragraph_read_n'])
    assert len(original)==5002 and len(done)==3938
    assert [r['n'] for r in original]==list(range(1,5003))
    assert [r['s'] for r in short]==list(range(1,1673))
    assert [r['s'] for r in final]==list(range(1,432))
    sets = [{r['anchor'] for r in original if r['n'] in done},{r['anchor'] for r in short},{r['anchor'] for r in final}]
    assert not (sets[0]&sets[1] or sets[0]&sets[2] or sets[1]&sets[2])
    inherited = set.union(*sets)
    assert len(inherited)==6041
    boundaries=read(P/'scope_boundaries.json')
    def boundary(r,i):
        text=r['text']
        for longer in boundaries.get(i,[]): text=text.replace(longer,'\0')
        return not any(s in text for s in r['hits'][i])
    unread=[r for r in original if r['n'] not in done]
    assert len(unread)==1064 and all(all(boundary(r,i) for i in r['hits']) for r in unread)
    remaining={r['anchor'] for r in unread}-inherited
    assert len(remaining)==1048
    assert all(r['context_anchor'] in inherited for r in items+forms)
    nav=rows(P/'item-navigation.jsonl')
    plines=(P/'literary.md').read_text(encoding='utf-8').splitlines()
    assert len(nav)==129 and {r['item_id'] for r in nav}==ids
    for row in nav:
        i=row['item_id']
        assert plines[row['literary_line']-1].startswith('| '+i)
        assert row['forms']==[f['form_id'] for f in forms if f['item_id']==i]
        expected=[{'n':r['n'],'anchor':r['anchor'],'surfaces':r['hits'][i], 'paragraph_read':r['anchor'] in inherited,'lexical_exclusion':boundary(r,i)} for r in original if i in r['hits']]
        assert row['canonical_form_candidates']==expected
        for key,seq in [('S',short),('F',final)]:
            assert row['short_candidate_refs'][key]==[r['s'] for r in seq if any(i in t.split('/') for t in r['tags'])]

    sys.path.insert(0,str(ROOT))
    from scripts import novel_pipeline as pipeline
    _,_,_,_,corpus,critical_hash=pipeline._current_corpus_for_assembly()
    assert critical_hash==sha(ROOT/'build/zh-critical.txt')==lock['source_binding']['critical_sha256']
    assert sha(ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json')==lock['source_binding']['m2_snapshot_sha256']
    source={p.paragraph_id:p.zh_critical for p in corpus.paratext_paragraphs+corpus.paragraphs}
    source.update({u.source_unit_id+'#heading':u.heading_critical for u in corpus.units})
    for r in original+short+final: assert source[r['anchor']]==r['text'], r['anchor']
    extracts=rows(JOB/'context-extracts.jsonl')
    for r in extracts: assert source[r['anchor']]==r['text'],r['anchor']
    ca=sorted({r['anchor'] for r in extracts})
    for r in items+forms: assert r['context_anchor'] in source

    # These files were actually read only to the scope stated. Hashing is not reading.
    extra=[
      ('AGENTS.md','full'),
      ('docs/workflow/nomenclature-research.md','full; initial truncated output recovered'),
      ('data/nomenclature/schema.md','full'),
      ('data/governance/schema.md','full'),
      ('docs/editorial/codex-governance.md','full'),
      ('data/nomenclature/batches/attempts/M3-N2N4-0079-20261007-representation-local/adjudication.md','full'),
      ('data/nomenclature/batches/attempts/M3-N2N4-0079-20261007-three-route-final/adjudication.md','full'),
      ('data/nomenclature/batches/attempts/M3-species-20261007-complete/adjudication.md','full'),
      ('data/nomenclature/batches/attempts/M3-species-20261007-local-final/adjudication.md','full'),
      ('data/nomenclature/batches/attempts/M3-materials-20261007-final-will/adjudication.md','full'),
      ('build/cli-construction/m3-resume-natural-producers-20261007-ay/job-04/handoff-locks.json','full'),
      ('build/cli-construction/m3-resume-natural-producers-20261007-ay/job-04/production-subject.json','path and version navigation only'),
      ('build/cli-construction/m3-resume-natural-producers-20261007-ay/job-04/naming-decisions-final.md','relevant matching root excerpts only'),
      ('build/cli-construction/m3-resume-natural-producers-20261007-ay/job-04/species-production.md','relevant root excerpts and last 36 lines; not full package reread'),
      ('build/cli-construction/m3-materials-species-complete-producer-20261007-ac/job-02/naming-decisions.md','specific rows for 1523, yao, ancestral demon, yao spirit and Qiuhe; not full'),
      ('build/cli-construction/m3-materials-species-complete-producer-20261007-ac/job-01/choices.md','relevant matching rows for tree root, golden elixir and sacred vessel, plus interface statements; not full'),
      ('build/cli-construction/m3-materials-species-complete-producer-20261007-ac/job-01/usage-map.md','relevant matching excerpts only; not full')]
    added={'counter_reviewer_task_id':CID,'files':[{'path':p,'sha256':sha(ROOT/p),'read_scope':s} for p,s in extra],
      'current_entry':'Host-supplied current execution entry, all subsections; continuation page and its history not reread',
      'identity':{'counter_reviewer_first_event':cevent,'producer_first_event':pevent,'method':'First line of each host stdout.jsonl; evolving host logs are not whole-file locked'}}
    reading={'counter_reviewer_task_id':CID,'date':'2026-10-07',
      'producer_literary_full_read':['literary.md:1-204','usage.md:1-139','n2-sources.md:1-30','handoff.md'],
      'scope_read':'All 129 literary rows and 24 forms; scope-inputs collection/field structure, selected full item metadata, all 58 old English records in compact fields, seven referenced old SRC metadata records. Not a full reread of every source/dossier body inside scope-inputs.',
      'attachments_read':'scope_boundaries, short-scope and final-short-scope complete; read-progress declarations and coverage structure; navigation inspected and mechanically verified, not promoted to literary text.',
      'inherited_producer_read':{'original':3938,'short':1672,'final_short':431,'unique_indexed':6041,'remaining_boundary_only_not_full_read':1048,'unindexed_context':'SU336-337 and specified boundary context retain P actual separate record'},
      'counter_reviewer_continuous_source':{'printed_rows':len(extracts),'unique_paragraphs':len(ca),'anchors':ca,'overlap_with_inherited_index':len(set(ca)&inherited),'scope':'Complete continuous paragraphs actually displayed and read; exact bytes in context-extracts.jsonl. This counted ledger excludes additional scattered rg paragraph reads; no inflated count.'},
      'remaining_exclusions':'1048 remains the inherited P full-read exclusion count; not signed as P/C comprehensive reading or an exhaustive negative review.',
      'additional_read_scope_file':'additional-input-locks.json',
      'new_external_contacts':{'access_date':'2026-10-07','unique_urls':urls,'actual_locations_and_limits':'n2-review.md; 19 URLs with selected sections, dictionary entries, museum labels and partial PDF passages. No claim to have read complete PDF books.'},
      'old_external_contacts':'58 old English records and seven nonempty SRC records keep original date and access level; only Duke same URL also newly visited, with separate responsibility; all other old contact limits preserved in n2-review.md.',
      'truncation_handling':'Full literary and usage outputs split and completed; relevant governance and adopted web sections recovered. A large navigation-row output and broad filename listings were truncated, so no full prose-read claim rests on them. Navigation/sets were subsequently checked mechanically. Continuous source blocks in the counted ledger were read in full.',
      'unresolved':'R1-R4 five item repairs; B1 three local Chinese source occurrences; inherited primal/essence-spirit root interface remains bounded. No guessed source correction, new entity, new acceptance or title-package acceptance.'}
    qa={'status':'bounded_mechanical_checks_passed_not_literary_acceptance','counter_reviewer_task_id':CID,'producer_task_id':PID,
      'producer_handoff_sha256':PLOCK,'producer_references_matched':41,'source_binding':lock['source_binding'],
      'scope':dict(Counter(r['kind'] for r in items)),'items':129,'forms':24,'item_dispositions':dict(Counter(decisions.values())),
      'form_dispositions':{'support':23,'support_wording_rework_parent_usage':1},'shared_usage_groups':8,
      'p_recall_rows_anchor_and_text_checked':len(original)+len(short)+len(final),'p_indexed_full_read':6041,'p_unread_boundary_only_remaining':1048,
      'navigation_rows_checked':129,'c_source_unique_paragraphs_checked':len(ca),'external_urls_recorded':19,
      'checks':['P frozen handoff and 41 referenced bytes unchanged','actual first thread events, distinct P/C','current item/form rows equal P locked scope','129 C item rows, 24 form rows exact sets and no duplicates','P actual-read indexes and boundary masks consistent','all three P recall files match generated critical source anchors/text','C continuous excerpts match generated critical source anchors/text','P navigation references, literary lines and short indexes match','current critical and M2 bytes match P source lock'],
      'limits':'Mechanically visiting source text does not count as literary reading. No semantic proof, no fresh exhaustive recall, no formal M3 acceptance, no certification of unchanged future inputs. Chinese projection is the exact host/P declaration, not a newly assembled projection.'}
    if not check_only and not freeze:
        dump('additional-input-locks.json',added)
        dump('reading-record.json',reading)
        dump('qa.json',qa)
    else:
        assert read(JOB/'additional-input-locks.json')==added
        assert read(JOB/'reading-record.json')==reading
        assert read(JOB/'qa.json')==qa
    if check_only and (JOB/'handoff-locks.json').exists():
        frozen=read(JOB/'handoff-locks.json')
        for r in frozen['output_files_relative_to_job']: assert sha(JOB/r['path'])==r['sha256']
    if freeze:
        names=['counter-review.md','item-review.md','usage-review.md','n2-review.md','context-extracts.jsonl','reading-record.json','input-verification.json','additional-input-locks.json','qa.json','review_support.py','verify_review.py','handoff.md']
        dump('handoff-locks.json',{'counter_reviewer_task_id':CID,'producer_task_id':PID,'role':'counter-reviewer','context_policy':'isolated-context','status':'frozen_counter_review_requires_narrow_rework_not_accepted',
          'frozen_at_utc':datetime.now(timezone.utc).isoformat(),
          'reviewed_producer_handoff':{'path':(P/'handoff-locks.json').relative_to(ROOT).as_posix(),'sha256':PLOCK},
          'reviewed_producer_and_inherited_inputs':inputs,'additional_inputs_manifest':{'path':'additional-input-locks.json','sha256':sha(JOB/'additional-input-locks.json')},
          'source_binding':lock['source_binding'],'scope':{'item_ids':sorted(ids),'form_ids':sorted(fids)},
          'recommendation':'R1-R4: five item repairs; B1: three source occurrences remain unresolved; 123 other item judgments supported with locked usage conditions for A only.',
          'output_files_relative_to_job':[{'path':name,'sha256':sha(JOB/name)} for name in names],
          'external_evidence':'n2-review.md records actual URL/date/section contacts, preserved in host tool transcript; no assertion that live pages are local hash-locked copies.',
          'no_future_signature':'No future subject, projection, patch or accepted status is signed. Host-owned files are not modified. No A or formal receipt is written.',
          'stop_condition':'Frozen; stop task now.'})
    print(json.dumps({'checks':qa['status'],'items':129,'forms':24,'decisions':qa['item_dispositions'],'continuous_source_paragraphs':len(ca),'frozen':freeze,'handoff_sha256':sha(JOB/'handoff-locks.json') if (JOB/'handoff-locks.json').exists() else None},ensure_ascii=False))

if __name__=='__main__':
    main()
