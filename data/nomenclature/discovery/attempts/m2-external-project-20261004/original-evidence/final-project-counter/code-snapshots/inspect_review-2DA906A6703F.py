"""Read-only examination helpers. Outputs, when requested, stay in this job.
Mechanical comparisons do not make literary dispositions.
"""
from pathlib import Path
import csv, json, hashlib, sys, collections, re
sys.dont_write_bytecode = True
ROOT = Path(r'.')
JOB = Path(__file__).resolve().parent
CAND = ROOT / 'build/cli-construction/root-m2-combined-20261004-p'
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as pipeline
def js(path):
    return json.loads(Path(path).read_text('utf-8-sig'))
def rows(path):
    with Path(path).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))
def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest().upper()
def emit(obj):
    print(json.dumps(obj, ensure_ascii=False, indent=2))
def save(name, obj):
    if (JOB/'handoff-locks.json').exists():
        raise RuntimeError('This job has been handed off; frozen artifacts may not be rewritten.')
    (JOB/name).write_text(json.dumps(obj, ensure_ascii=False, indent=2)+'\n',encoding='utf-8')
REPORT = js(CAND/'validation.json')
SCREEN = REPORT['external_screening']
GROUPS = {g['group_id']:g for g in SCREEN['groups']}
# Copied exactly from validate_m2_external_project_artifacts, lines 7460-7462.
REQUIRED = {gid for gid,g in GROUPS.items() if g['mode'] in {'reuse','new-research'} or g.get('identity_change')}
REQUIRED.update(SCREEN['identity_review_group_ids'])
SUMMARY = js(CAND/'assembly-summary.json')
TABLES = {n:rows(CAND/f'nomenclature/{n}.tsv') for n in ['items','forms','name-analysis','chinese-origins']}
INDEX = {n:{next(iter(row.values())):row for row in rr} for n,rr in TABLES.items()}
SOURCES = {x['source_id']:x for x in rows(CAND/'research/sources.tsv')}
NAMEFIELDS = ['structure_type','surname_zh','given_name_zh','literal_elements','allusion_or_resonance','relationship_scope','disclosure_constraint','notes']
NAMEC = ROOT/'build/cli-construction/resume-m2-current-name106-counter-20261004-o/job-01'
def locks():
    manifest = js(ROOT/'data/nomenclature/discovery/m2-external-project-20261004.inputs.json')
    all_locks = manifest['files'] + SUMMARY['input_locks']
    all_locks += [{'path':'data/nomenclature/discovery/m2-external-project-20261004.producer.json','sha256':'9997E9A82429F59FAB12F58B9B78E06B1353196927ED362A361AFDD0AE816BC4'},
        {'path':'data/nomenclature/discovery/m2-external-project-20261004.inputs.json','sha256':'97268C895ED0DC2CA90716B0807306DFF2A2B1477C447B4B874BA6162D7A3B0F'}]
    # Evidence files are hashed, not recursively ingested as reading context.
    for g in GROUPS.values():
        all_locks.extend(g.get('evidence',[]))
    unique = {(x['path'],x['sha256']):x for x in all_locks}
    out=[]
    for x in unique.values():
        p=ROOT/x['path']; actual=digest(p) if p.is_file() else None
        out.append(dict(x, actual_sha256=actual, matches=actual==x['sha256']))
    save('input-lock-verification.json',out)
    emit({'locks':len(out),'mismatches':[x for x in out if not x['matches']], 'required':len(REQUIRED), 'required_inputs':sum(len(GROUPS[g]['input_ids']) for g in REQUIRED), 'chinese_projection':REPORT['chinese_projection_sha256']})
def comparisons():
    parts=[]; selected={x for g in GROUPS.values() for x in g.get('required_claim_ids',[])}
    for part in SUMMARY['parts']:
        directory=ROOT/part['payload']; f=js(directory/'input-dispositions.fragment.json')
        oldgs=f.get('dispositions',f.get('groups',[]))
        changes=[]
        for old in oldgs:
            gid=old['group_id']; cur=GROUPS[gid]
            dif={k:{'old_sha256':pipeline.canonical_payload_sha256(old.get(k)),'current_sha256':pipeline.canonical_payload_sha256(cur.get(k))} for k in set(old)|set(cur) if old.get(k)!=cur.get(k)}
            if dif: changes.append({'group_id':gid,'fields':dif})
        claims=[]
        for old in rows(directory/'chinese-origins.tsv'):
            cid=old['claim_id']
            if cid not in selected: continue
            cur=INDEX['chinese-origins'].get(cid)
            dif={k:{'before':v,'after':cur.get(k) if cur else None} for k,v in old.items() if cur is None or cur.get(k)!=v}
            if dif: claims.append({'claim_id':cid,'changes':dif})
        sources=[]
        for old in rows(directory/'sources.tsv'):
            sid=old['source_id']; cur=SOURCES.get(sid)
            dif={k:{'before':v,'after':cur.get(k) if cur else None} for k,v in old.items() if cur is None or cur.get(k)!=v}
            if dif:sources.append({'source_id':sid,'changes':dif})
        parts.append({'payload':part['payload'],'group_count':len(oldgs),'group_changes':changes,'selected_claim_changes':claims,'source_changes':sources})
    after=rows(NAMEC/'name-fields-after.tsv')
    name_diffs=[{'id':x['name_analysis_id'],'field':k} for x in after for k in NAMEFIELDS if x[k]!=INDEX['name-analysis'][x['name_analysis_id']][k]]
    save('mechanical-comparison.json',{'parts':parts,'name106':{'rows':len(after),'fields':len(after)*8,'mismatches':name_diffs}})
    emit({'parts':[{'payload':p['payload'],'groups':p['group_count'],'group_changes':len(p['group_changes']),'changed_fields':dict(collections.Counter(k for ch in p['group_changes'] for k in ch['fields'])),'selected_claim_changes':len(p['selected_claim_changes']),'source_changes':len(p['source_changes'])} for p in parts],'name106_differences':name_diffs})
def reading(prefix, start, count):
    selected=[g for g in GROUPS.values() if g['group_id'] in REQUIRED and g['group_id'].startswith(prefix)]
    seen_limits={}
    for g in selected[start:start+count]:
        chain=g.get('inherited_chain',{}); chunks=[]
        for m in chain.get('members',[]):
            rs=m.get('reviewed_scope')
            if rs:
                text=(ROOT/rs['artifact']['path']).read_text('utf-8-sig').splitlines()
                chunks.append('\n'.join(text[rs['start_line']-1:rs['end_line']]))
        item=INDEX['items'].get(g['input_ids'][0].removeprefix('item:'),{})
        print(g['group_id'], '|', ','.join(g['input_ids']), '|',item.get('zh_form',''), '|',g['mode'])
        if chunks: print('原C定位：',' / '.join(chunks))
        else: print('当前：',g.get('in_book_interpretation',''),g.get('limits',''))
        # Show adopted current limitations, without duplicated original context/history.
        lim=g.get('limits','')
        duplicate_limit = lim.removeprefix('只在所锁A/C成员行的语义、声源、条件与披露范围内使用=')
        if not chunks or (not all(c in lim for c in chunks) and not any(duplicate_limit in c for c in chunks)):
            if lim not in seen_limits:
                seen_limits[lim]=len(seen_limits)+1
                print('现限L'+str(seen_limits[lim])+':',lim)
            else: print('现限同L'+str(seen_limits[lim]))
        if not chunks: print('所选：',','.join(g.get('required_claim_ids',[])))
    print('PAGE',start,len(selected[start:start+count]),'TOTAL',len(selected))
if __name__=='__main__':
    if sys.argv[1]=='locks':locks()
    elif sys.argv[1]=='compare':comparisons()
    elif sys.argv[1]=='read':reading(sys.argv[2],int(sys.argv[3]),int(sys.argv[4]))
