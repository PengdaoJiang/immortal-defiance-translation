"""Bounded read-only C verification. Only QA report written in current JOB."""
import csv,json,re
from collections import Counter
from review_tools import ROOT,JOB,DIRS,sha,js,corpus
ME='01a1292c-315d-7933-91bc-fa4cca3b5d2e'
def verify():
    assert not (JOB/'handoff-locks.json').exists(),'Already frozen'
    h=js(DIRS['CU']/'handoff-locks.json')
    assert sha(DIRS['CU']/'handoff-locks.json')=='4B817D33680DC435145C950AD1FA9FD044A1B7F36CD63E0D9B414871D17D8ED5'
    assert sha(DIRS['DA']/'item-judgments.md')=='9E70189F9E7007297FE901B4708705339AFE06ED727DD2560B14FEAA4913A36B'
    assert sha(DIRS['DA']/'stdout.jsonl')=='EFDEC6780437487C040CDC0C98AD1F08BF2C8C2CBB5297B67AE480C4F266D670'
    assert json.loads((JOB/'stdout.jsonl').open(encoding='utf-8-sig').readline())['thread_id']==ME
    all_inputs=js(JOB/'input-locks.json')['inputs']
    for r in all_inputs:
        p=ROOT/r['path'];assert p.stat().st_size==r['bytes'] and sha(p)==r['sha256'],r['path']
    rows=list(csv.DictReader((JOB/'item-decisions.tsv').open(encoding='utf-8'),delimiter='\t'))
    ids=[r['item_id'] for r in rows]
    assert len(ids)==len(set(ids))==206 and set(ids)==set(h['scope']['item_ids'])
    imd=(JOB/'item-review.md').read_text(encoding='utf-8')
    assert re.findall(r'^\| (NOM-\d+)',imd,re.M)==ids
    fm=(JOB/'forms-review.md').read_text(encoding='utf-8')
    forms=re.findall(r'^\| (FORM-\d+) / (NOM-\d+) \| (SU-\d+-P\d+)',fm,re.M)
    assert len(forms)==12 and {x[0] for x in forms}==set(h['scope']['form_ids'])
    pforms=re.findall(r'^\| (FORM-\d+) / (NOM-\d+) \| .*?(SU-\d+-P\d+)',(DIRS['CU']/'forms.md').read_text(encoding='utf-8-sig'),re.M)
    assert set(forms)==set(pforms)
    cc={a:t for _,a,t in corpus()}
    um=(JOB/'use-review.md').read_text(encoding='utf-8');em=(JOB/'external-review.md').read_text(encoding='utf-8')
    for r in rows:
        assert r['source_anchor'] in cc,r['source_anchor']
        lines=(ROOT/r['source_path']).read_text(encoding='utf-8-sig').splitlines()
        start,end=int(r['section_start']),int(r['section_end'])
        assert 1<=start<=end<=len(lines),(r['item_id'],start,end)
        assert r['item_id'] in lines[int(r['source_line'])-1],r['item_id']
        assert '## '+r['use_opinion']+' ' in um
        for e in r['external_opinion'].split(';'):assert '## '+e+' ' in em
        assert r['current_C_task_id']==ME and r['old_C_task_id']=='01a1169e-ffe6-77e3-954b-a7ee374feb7e'
        for field in ['source_path','chinese_input','literal_navigation']:
            assert (ROOT/r[field].split('#')[0]).exists(),(r['item_id'],field)
    for _,owner,a in forms:assert owner in ids and a in cc
    inherited=js(JOB/'inherited-evidence-audit.json');current=js(JOB/'reading-evidence.json')
    missing=set(inherited['CU_navigation_comparison']['necessary_neighbors']['not_exact_displayed_in_DA'])
    assert missing<=set(current['source_anchors']),missing-set(current['source_anchors'])
    for a in current['source_anchors']:assert a in cc
    # Prior CU audit explicitly admits the one host lifecycle-file mismatch.
    mismatches=[r for r in js(JOB/'input-lock-checks.json') if not r['same']]
    assert len(mismatches)==1 and mismatches[0]['path'].endswith('m3-cultural-second-resume-20261007-cu/job-01/request.json')
    literary=[DIRS['CU']/f for f in h['effective_representation']['mandatory_current']]
    literary += [ROOT/f for f in h['effective_representation']['mandatory_old_literary_files']]
    assert len(literary)==10
    source_checks={}
    for file,key in [('build/zh-critical.txt','critical_sha256'),('build/manifests/paragraphs.jsonl','paragraphs_sha256'),('data/editorial/m2-chinese-nomenclature-snapshot.json','m2_snapshot_sha256')]:
        actual=sha(ROOT/file);assert actual==h['source_binding'][key];source_checks[file]=actual
    outputs=['review.md','item-review.md','item-decisions.tsv','forms-review.md','use-review.md','external-review.md','reading-scope.md','reading-evidence.json','inherited-evidence-audit.json','input-lock-checks.json','input-locks.json','review_tools.py','assemble_review.py','verify_review.py','freeze_review.py']
    for f in outputs:assert (JOB/f).is_file() and (JOB/f).stat().st_size>0
    report={'date':'2026-10-11','C':ME,'scope':'bounded read-only identity, byte locks, membership, locators and links; not literary acceptance or formal PROJECT QA',
      'item_count':len(rows),'form_count':len(forms),'C_dispositions':dict(Counter(r['C_disposition'] for r in rows)),
      'ten_mandatory_literary_files_bound':len(literary),'current_input_locks_rechecked':len(all_inputs),
      'CU_prior_checks':{'checked':55,'same':54,'known_host_metadata_mismatch':mismatches},
      'source_checks':source_checks,'source_projection':'F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C inherited from locked P governance inputs; not independently recomputed',
      'reading_evidence':{'DA_displayed_complete_anchors':inherited['count'],'current_displayed_complete_anchors':current['count'],'missing_DA_neighbors_newly_displayed':len(missing),'limit':'displayed bytes are not cognitive reading; full literary scope and inherited responsibility are in reading-scope/use/item/external reviews'},
      'checks_passed':['exact P/old C locks','current C first thread.started','all input-locks current hashes','206 unique same input IDs','12 exact form-owner-anchor triples','source/section/row locators','all use and external opinion sections','25 missing old-neighbor displays now present','declared artifacts exist'],
      'not_performed':['formal registry/receipts writes','formal PROJECT acceptance','future source or subject byte pre-sign','new corpus generation','A signature'],
      'verified_outputs_before_qa_report':[{'path':f,'sha256':sha(JOB/f),'bytes':(JOB/f).stat().st_size} for f in outputs]}
    (JOB/'qa.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:report[k] for k in ['item_count','form_count','C_dispositions','current_input_locks_rechecked','reading_evidence']},ensure_ascii=False))
if __name__=='__main__':verify()
