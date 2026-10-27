"""Independent finite C QA. Default is read-only; --write only writes this job."""
import collections
import csv
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT=Path('.')
JOB=Path(__file__).resolve().parent
P=ROOT/'build/cli-construction/m3-artifact-counter-daomo-titles-20261011-dy/job-02'
TASK='01a129ba-f0d8-7003-9fe6-722162ed9352'
PRODUCER='01a129ab-2e6b-7341-8a82-d662ff7a9061'
EXPECTED={
    'handoff-locks.json':'F76C74A7B60AC4504DDB3388DB1926B40D6C906FC28CEF4EAA075D8163431CBB',
    'producer.md':'6D49504683C6601D6E2292B7B2067174D920DEA890B14BB12EC3C286D02F9C2F',
    'precise-delta.json':'56015C7D128AFC086C03D658738F18949377D5DB440B87CEDFB6AE28F7D7A797',
}
def sha(b):return hashlib.sha256(b).hexdigest().upper()
def get(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def rows(p):return [json.loads(s) for s in p.read_text(encoding='utf-8').splitlines()]
def canon(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode('utf-8')
def pointer(v,path):
    for k in path.strip('/').split('/'):
        v=v[int(k)] if isinstance(v,list) else v[k]
    return v

def main():
    checks=[]
    def check(ok,label):
        checks.append({'check':label,'pass':bool(ok)})
    for name,h in EXPECTED.items():check(sha((P/name).read_bytes())==h,'specified P '+name)
    identity=json.loads((JOB/'stdout.jsonl').open(encoding='utf-8').readline())
    pidentity=json.loads((P/'stdout.jsonl').open(encoding='utf-8').readline())
    check(identity=={'type':'thread.started','thread_id':TASK},'own real first thread.started')
    check(pidentity.get('type')=='thread.started' and pidentity['thread_id']==PRODUCER and TASK!=PRODUCER,'P runtime identity distinct from C')
    inp=get(JOB/'input-locks.json')
    for x in inp['locks']:
        b=(ROOT/x['path']).read_bytes();check(sha(b)==x['sha256'] and len(b)==x['bytes'],'input '+x['path'])
    for x in get(P/'input-locks.json')['locks']:
        check(sha((ROOT/x['path']).read_bytes())==x['sha256'],'P locked dependency '+x['path'])
    for x in get(P/'handoff-locks.json')['outputs']:
        check(sha((ROOT/x['path']).read_bytes())==x['sha256'],'P frozen output '+x['path'])
    for rel,expected in [
        ('build/cli-construction/m3-org-chinese-titles-local-counter-20261007-cb/job-01/handoff-locks.json','CD92EA28129D3B2145FB562F68518F357F3FA365692CE5FF809CB51904E82E1E'),
        ('build/cli-construction/m3-six-ready-counters-20261007-cc/job-05/handoff-locks.json','A3B7AF633FD9A9EB2BA45317384022D7C57F98D883D260B1863126969A63A1A4')]:
        f=ROOT/rel;check(sha(f.read_bytes())==expected,'Chinese predecessor handoff '+rel)
        for x in get(f)['artifacts']:
            check(sha((f.parent/x['path']).read_bytes())==x['sha256'],'Chinese predecessor artifact '+rel+' / '+x['path'])
    d=get(P/'precise-delta.json');comb=get(P/'combinations.json')['combinations'];pu=rows(P/'use-dispositions.jsonl')
    f=get(JOB/'field-review.json');c=get(JOB/'combination-review.json');cu=rows(JOB/'use-review.jsonl')
    check(len(d['operations'])==len(f['operations'])==3,'three reviewed fields')
    check(len(comb)==len(c['combinations'])==18 and sum(x['new']==x['old'] for x in comb)==9,'18 combinations including nine unchanged')
    for i,op in enumerate(d['operations']):
        p=ROOT/op['source']['path'];sel=op['selector']
        old=p.read_text('utf-8-sig').splitlines()[sel['line_1_based']-1] if 'line_1_based' in sel else pointer(get(p),sel['json_pointer'])
        check(old==op['old'] and sha(old.encode())==op['old_value_sha256'] and sha(op['new'].encode())==op['new_value_sha256'],'old selector and exact field hashes '+str(i))
        x=f['operations'][i];check(x['index_zero_based']==i and x['reviewed_operation']==op and x['reviewed_record_sha256']==sha(canon(op)) and bool(x['C_reason']),'C exact field coverage '+str(i))
    for i,x in enumerate(c['combinations']):
        check(x['index_zero_based']==i and x['reviewed_combination']==comb[i] and x['reviewed_record_sha256']==sha(canon(comb[i])) and bool(x['C_reason']),'C exact combination '+str(i))
    for v in [inp,f,c]:check(v['input_sha256']==EXPECTED['producer.md'] and v['reviewed_subject_sha256']==EXPECTED['precise-delta.json'] and not v['formal_acceptance'],'review chain and non-acceptance metadata')
    check(re.findall(r'^subject_sha256: ([A-F0-9]{64})$',(P/'producer.md').read_text('utf-8'),re.M)==[EXPECTED['precise-delta.json']],'P single subject binds exact delta')
    for x in d['governed_companions']:check(sha((ROOT/x['path']).read_bytes())==x['sha256'],'governed companion '+x['path'])
    ps={p['paragraph_id']:p for p in rows(ROOT/'build/manifests/paragraphs.jsonl')}
    units={p['source_unit_id']:p for p in rows(ROOT/'build/manifests/source-units.jsonl')}
    check(len(pu)==len(cu)==260,'260 one-to-one P/C uses')
    seen=set()
    for i,(u,x) in enumerate(zip(pu,cu)):
        pid=u['paragraph_id'];a,b=u['span_codepoints_zero_based'];key=(pid,a,b)
        txt=units[pid.split('#')[0]]['heading_critical'] if '#heading' in pid else ps[pid]['zh_critical']
        check(txt[a:b]==u['old_zh'] and sha(txt.encode())==u['paragraph_sha256'] and key not in seen,'original span/hash/uniqueness '+str(i));seen.add(key)
        check(u['source_sha256']==d['formal_input_source_sha256'],'current source binding '+str(i))
        check(x['counter_task_id']==TASK and x['producer_record_index_zero_based']==i and x['reviewed_producer_record']==u and x['reviewed_record_sha256']==sha(canon(u)) and x['C_replacement_english'] is None and bool(x['C_reason']),'full C record equality and own opinion '+str(i))
        if 'organization_subspan' in u:
            z=u['organization_subspan'];aa,bb=z['span_codepoints_zero_based']
            check(a<=aa<bb<=b and txt[aa:bb]==z['zh']=='道魔宗' and z['english']=='Daomo School','unresolved organization subspan '+str(i))
    for pid in {k[0] for k in seen}:
        spans=sorted((a,b) for q,a,b in seen if q==pid)
        check(all(spans[i][1]<=spans[i+1][0] for i in range(len(spans)-1)),'no duplicated internal title emission '+pid)
    pattern=re.compile(r'道魔宗(?:的|那位)?(?:天尊老祖|天族老祖|天尊老者|宗主|宗族|老祖)|道魔宗主|绿魔宗的天尊老祖')
    full={(pid,m.start(),m.end()) for pid,p in ps.items() for m in pattern.finditer(p['zh_critical'])}
    check(full<=seen,'bounded complete/variant title recall all disposed')
    exc=[i for i,u in enumerate(pu) if u['disposition']=='exclude-from-two-title-successor']
    unr=[i for i,u in enumerate(pu) if u['disposition']=='inherit-bounded-unresolved']
    deps=[i for i,u in enumerate(pu) if 'source_successor_dependency' in u]
    check(len(exc)==39 and all(cu[i]['C_disposition']=='support-exclusion' and pu[i]['english_naming_fragment'] is None for i in exc),'all 39 exclusions retained')
    check(unr==[178,190,218,224] and all(cu[i]['C_disposition']=='support-inherited-bounded-unresolved' and pu[i]['english_naming_fragment'] is None for i in unr),'four actual unresolved forms retained')
    check(deps==[159,214] and all(cu[i]['C_disposition']=='support-with-uninstalled-source-dependency' for i in deps),'exact two source dependencies')
    baseline=(ROOT/'仙逆.txt').read_text('utf-8-sig').splitlines()
    patch_payload=get(ROOT/'build/cli-construction/m3-org-chinese-titles-local-counter-20261007-cb/job-01/patch-proposals.json')
    ledger_text=(ROOT/'data/editorial/patches.json').read_text('utf-8-sig')
    for i in deps:
        u=pu[i];dep=u['source_successor_dependency'];patch=next(z for z in patch_payload['patches'] if z['patch_id']==dep['patch_id'])
        check(dep['expected_current_line']==ps[u['paragraph_id']]['zh_critical']==baseline[patch['source_line']-1]==patch['expected'],'patch old baseline/current line '+str(i))
        check(dep['candidate_line']==patch['replacement'][0] and sha(dep['candidate_line'].encode())==dep['candidate_paragraph_sha256'],'exact candidate line '+str(i))
        check(not dep['installed'] and dep['new_whole_source_sha256'] is None and dep['patch_id'] not in ledger_text,'source successor uninstalled '+str(i))
    check(pu[214]['item_id']=='NOM-001386' and pu[214]['english_naming_fragment']=='the Ancestor of the Daomo School','1911 keeps short ancestor, no rank added')
    check(all(pu[i]['english_naming_fragment']=='the elderly Heavenly Venerable of the Daomo School' for i in [198,202,210,211]),'four elderly descriptive forms')
    check(all(pu[i]['english_naming_fragment']=='Sect Leader' for i in [9,10]) and [pu[i]['english_naming_fragment'] for i in [17,18,34,69]]==['I','me','I','I'],'addresses and personal self-reference')
    reg=get(JOB/'source-reading-register.json');pw=rows(P/'source-windows.jsonl');sp=rows(JOB/'supplemental-source-windows.jsonl')
    for q in pw+sp:
        check(q['zh_critical']==ps[q['paragraph_id']]['zh_critical'] and q['critical_sha256']==sha(q['zh_critical'].encode()),'source evidence '+q['paragraph_id'])
    expected_read={q['paragraph_id'] for q in pw+sp}
    check(len(pw)==437 and len(sp)==78 and len(expected_read)==506 and len(reg['paragraphs'])==506 and {x['paragraph_id'] for x in reg['paragraphs']}==expected_read,'506 distinct actually displayed source paragraphs')
    for q in reg['paragraphs']:check(q['paragraph_sha256']==ps[q['paragraph_id']]['critical_sha256'],'reading register hash '+q['paragraph_id'])
    check(len(reg['headings'])==2 and all(sha(units[h['source_unit_id']]['heading_critical'].encode())==h['heading_sha256'] for h in reg['headings']),'two heading contexts')
    recall=get(JOB/'recall-review.json');broad=re.compile(recall['pattern']);pids={q['paragraph_id'] for q in pw}
    extra_hits={pid for pid,p in ps.items() if broad.search(p['zh_critical']) and pid not in pids}
    check(extra_hits=={x['paragraph_id'] for x in recall['extra_hits']} and extra_hits<=expected_read,'four independent broad recall hits read and disposed')
    tsv=list(csv.DictReader((JOB/'use-review.tsv').open(encoding='utf-8',newline=''),delimiter='\t'))
    check(len(tsv)==260 and all(int(t['P_index_zero_based'])==i and t['C_reason']==cu[i]['C_reason'] and t['reviewed_record_sha256']==cu[i]['reviewed_record_sha256'] for i,t in enumerate(tsv)),'readable use TSV equals full JSONL')
    snapshot=get(ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json')
    check(snapshot['source_critical_sha256']==d['formal_input_source_sha256'] and snapshot['chinese_projection_sha256']=='F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C','inherited M2 source/projection binding only')
    if (JOB/'handoff-locks.json').exists():
        for x in get(JOB/'handoff-locks.json')['outputs']:
            check(sha((ROOT/x['path']).read_bytes())==x['sha256'],'frozen C output '+x['path'])
    failures=[x for x in checks if not x['pass']]
    report={'counter_task_id':TASK,'role':'counter-reviewer','result':'pass' if not failures else 'fail','check_count':len(checks),
        'failures':failures,'checks':checks,'counts':{'fields':3,'combinations':18,'uses':260,'excluded':39,'unresolved':4,'source_dependencies':2,
        'concrete_P_fragments':sum(u['english_naming_fragment'] is not None for u in pu),'source_paragraphs':506,'heading_contexts':2,'extended_full_title_pattern_spans':len(full),'broad_extra_hits':4},
        'limits':'Finite mechanical QA only; no literary acceptance, M3 gate, whole-book negative proof, source installation, future version certification, or formal receipt.'}
    if '--write' in sys.argv:
        assert not (JOB/'handoff-locks.json').exists(),'Frozen report cannot be overwritten'
        (JOB/'qa-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps({k:v for k,v in report.items() if k!='checks'},ensure_ascii=False,indent=2))
    if failures:raise SystemExit(1)

if __name__=='__main__':main()
