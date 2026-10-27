import sys, json, hashlib
from pathlib import Path
sys.dont_write_bytecode=True
from work_support import ROOT, JOB, sha, write
from build_package import BP,BZ,BL,TASK

def verify(save=False):
    failures=[]
    def check(condition,description):
        if not condition:failures.append(description)
    lock=json.loads((JOB/'input-locks.json').read_text(encoding='utf-8'))
    for x in lock['files']:check(sha(ROOT/x['path'])==x['sha256'],'changed input '+x['path'])
    for name in ['input-verification.json','interface-verification.json']:
        for x in json.loads((JOB/name).read_text(encoding='utf-8'))['checks']:
            check(sha(ROOT/x['path'])==x['expected'],'upstream reference '+x['path'])
    d=json.loads((JOB/'precise-delta.json').read_text(encoding='utf-8'))
    intervals={}
    for x in d['operations']:
        lines=(ROOT/x['path']).read_text(encoding='utf-8-sig').splitlines()
        sel=x['selector']; line=lines[sel['line_number']-1]
        check(sha(ROOT/x['path'])==x['file_sha256'],'delta input '+x['operation_id'])
        check(line==sel['line_text'] and lines.count(line)==1,'unique line '+x['operation_id'])
        check(line.count(x['old'])==1,'unique old '+x['operation_id'])
        check(hashlib.sha256(x['old'].encode()).hexdigest().upper()==x['old_span_sha256'],'old hash '+x['operation_id'])
        check(hashlib.sha256(x['new'].encode()).hexdigest().upper()==x['new_span_sha256'],'new hash '+x['operation_id'])
        start=line.index(x['old']); end=start+len(x['old'])
        key=(x['path'],sel['line_number'])
        for a,b,oid in intervals.get(key,[]):check(end<=a or start>=b,'overlap '+x['operation_id']+' '+oid)
        intervals.setdefault(key,[]).append((start,end,x['operation_id']))
        for a in x.get('identical_archive_carriers',[]):check(sha(ROOT/a['path'])==a['sha256']==x['file_sha256'],'archive '+a['path'])
    previews=json.loads((JOB/'combined-preview.json').read_text(encoding='utf-8'))
    for x in previews:
        text=x['old_line']
        for oid in x['operations']:
            op=next(z for z in d['operations'] if z['operation_id']==oid)
            check(text.count(op['old'])==1,'composable '+oid)
            text=text.replace(op['old'],op['new'],1)
        check(text==x['new_line_preview'],'preview '+str((x['path'],x['line'])))
    sys.path.insert(0,str(ROOT))
    from scripts import novel_pipeline as pipeline
    _,_,_,_,corpus,critical=pipeline._current_corpus_for_assembly()
    check(critical==sha(ROOT/'build/zh-critical.txt')=='B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0','B571 standard pipeline reproduction')
    source={p.paragraph_id:p.zh_critical for p in corpus.paragraphs}
    source.update({p.paragraph_id:p.zh_critical for p in corpus.paratext_paragraphs})
    source.update({u.source_unit_id+'#heading':u.heading_critical for u in corpus.units})
    excerpts=[json.loads(x) for x in (JOB/'source-extracts.jsonl').read_text(encoding='utf-8').splitlines()]
    for x in excerpts:
        check(source.get(x['anchor'])==x['text'],'source excerpt '+x['anchor'])
        check(hashlib.sha256(x['text'].encode()).hexdigest().upper()==x['text_sha256'],'excerpt hash '+x['anchor'])
    routing=json.loads((JOB/'affected-use-routing.json').read_text(encoding='utf-8'))['uses_and_explicit_exclusions']
    source_checks=[]
    for a in sorted({x['anchor'] for x in routing}):
        check(a in source,'route anchor '+a)
        if a in source:source_checks.append({'anchor':a,'source_text_sha256':hashlib.sha256(source[a].encode()).hexdigest().upper()})
    check(len(excerpts)==450,'declared continuous reading count')
    check(all(not x['naming_use_in_this_scope'] for x in routing if x['group']=='B1'),'no B1 English adoption')
    check(all(x['disposition'].find('Tusi')<0 or x['anchor']!='SU-000192-P0177' or not x['naming_use_in_this_scope'] for x in routing),'Wang Lin fragments excluded')
    # Relevant unchanged controls are checked without creating wider literary judgments.
    table=(ROOT/BZ/'selections.tsv').read_text(encoding='utf-8-sig').splitlines()
    check(any(l.startswith('NOM-002742\t') and 'Ancient Yao Devours Heaven!' in l for l in table),'unchanged Yao 2742 wins over BL early Demon alternative')
    event=json.loads((JOB/'stdout.jsonl').read_text(encoding='utf-8-sig').splitlines()[0])
    check(event=={'type':'thread.started','thread_id':TASK},'own runtime identity')
    report={'producer_task_id':TASK,'status':'passed' if not failures else 'failed','failures':failures,
        'checks':{'input_files_unchanged':len(lock['files']),'old_new_operations':len(d['operations']),'unique_nonoverlapping_lines':len(intervals),'combined_previews':len(previews),'continuous_source_paragraphs':len(excerpts),'route_rows_including_exclusions':len(routing),'distinct_route_anchors':len(source_checks),'standard_pipeline_B571_reproduced':critical},
        'source_anchor_checks':source_checks,
        'limits':'read-only inputs and standard corpus reconstruction; no root writes, formal M3 validation, literary counter-review, adjudication, accepted state, or future subject signature'}
    if save:write('qa.json',report)
    print(json.dumps({k:v for k,v in report.items() if k!='source_anchor_checks'},ensure_ascii=False))
    if failures:raise SystemExit(1)
    return report
if __name__=='__main__': verify('--save' in sys.argv)
