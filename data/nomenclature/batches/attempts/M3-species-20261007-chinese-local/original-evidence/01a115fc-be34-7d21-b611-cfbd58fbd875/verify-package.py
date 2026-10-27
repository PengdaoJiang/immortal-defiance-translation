"""只读核对锚、字节、提案格式和责任；写报告须明确--write-report，冻结后禁写。"""
from pathlib import Path
import copy
import csv
import hashlib
import io
import json
import sys
from unittest.mock import patch

sys.dont_write_bytecode = True
ROOT = Path('.')
JOB = Path(__file__).resolve().parent

def sha(b):
    return hashlib.sha256(b.encode('utf-8') if isinstance(b,str) else b).hexdigest().upper()

def j(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def main():
    checks = []
    def check(name, condition):
        if not condition:
            raise AssertionError(name)
        checks.append(name)
    manifest = j(JOB/'input-locks.json')
    for entry in manifest['inputs']:
        data = (ROOT/entry['path']).read_bytes()
        check('输入字节锁：'+entry['path'], sha(data)==entry['sha256'] and len(data)==entry['bytes'])
    identity = j(JOB/'identity-evidence.json')
    with (JOB/'stdout.jsonl').open(encoding='utf-8') as f:
        first = f.readline().rstrip('\r\n')
    check('真实执行身份首事件', j(JOB/'decisions.authored.json')['producer_task_id']==json.loads(first)['thread_id']==identity['producer_task_id'])
    check('首事件逐字哈希', sha(first)==identity['event_line_utf8_without_newline_sha256'])
    rows = [json.loads(l) for l in (ROOT/'build/manifests/paragraphs.jsonl').read_text(encoding='utf-8').splitlines()]
    by_anchor = {x['paragraph_id']:x for x in rows}
    evidence = [json.loads(l) for l in (JOB/'direct-evidence.jsonl').read_text(encoding='utf-8').splitlines()]
    check('证据无重复段锚', len(evidence)==len({x['paragraph_id'] for x in evidence}))
    check('255段证据逐字等于现行段落表', len(evidence)==255 and all(x==by_anchor[x['paragraph_id']] for x in evidence))
    check('证据段落内容哈希', all(sha(x['zh_critical'])==x['critical_sha256'] and sha(x['zh_diplomatic'])==x['diplomatic_sha256'] for x in evidence))
    evidence_md = (JOB/'direct-evidence.md').read_text(encoding='utf-8')
    check('可读证据包含全部逐段原文', all(x['paragraph_id'] in evidence_md and x['zh_critical'].lstrip() in evidence_md for x in evidence))
    scope = j(JOB/'reading-scope.json')
    selected = [r['paragraph_id'] for r in rows if any(r['source_unit_id']==s['source_unit_id'] and s['first_ordinal']<=r['ordinal']<=s['last_ordinal'] for s in scope['continuous_ranges'])]
    check('实际连续范围精确闭合', selected==[x['paragraph_id'] for x in evidence] and scope['actual_evidence_paragraphs']==len(evidence))
    baseline = (ROOT/'仙逆.txt').read_text(encoding='utf-8-sig').splitlines()
    ledger = j(ROOT/'data/editorial/patches.json')
    proposals = j(JOB/'source-patches.proposed.json')
    anchors = j(JOB/'source-anchors.json')['anchors']
    check('五源锚与四补丁边界', len(anchors)==5 and len(proposals['patches'])==4)
    expected_anchors = ['SU-000124-P0056','SU-000382-P0047','SU-000619-P0060','SU-000798-P0036','SU-001181-P0050']
    check('确切顺序锚', [a['anchor'] for a in anchors]==expected_anchors)
    p_by_id = {p['patch_id']:p for p in proposals['patches']}
    for a in anchors:
        old = baseline[a['source_line']-1]
        check(a['anchor']+'底本整行及当前段落', old==a['baseline_entire_line']==a['critical_before']==by_anchor[a['anchor']]['zh_critical'])
        check(a['anchor']+'底本哈希及无同源补丁', sha(old)==a['baseline_line_utf8_without_newline_sha256'] and not a['existing_same_source_line_patches'] and not a['existing_paragraph_patch_ids'] and not any(p.get('source_line')==a['source_line'] for p in ledger['patches']))
        if a['patch_id'] is None:
            check('798保字不生成补丁', a['anchor']=='SU-000798-P0036' and a['new'] is None)
            continue
        start,end = a['old_start_codepoint_0'],a['old_end_codepoint_0_exclusive']
        new = old[:start]+a['new']+old[end:]
        p = p_by_id[a['patch_id']]
        check(a['anchor']+'精确差分', old[start:end]==a['old'] and new==a['critical_after_proposed']==a['new_baseline_layer_entire_line'] and p['expected']==old and p['replacement']==[new] and sha(new)==a['critical_after_proposed_sha256'])
        check(a['anchor']+'字符坐标约定', a['start_column_1']==start+1 and a['new_start_codepoint_0']==start and a['new_end_codepoint_0_exclusive']==start+len(a['new']))
        check(a['anchor']+'不改变现行全局补丁匹配数', all(old.count(g['expected'])==new.count(g['expected']) for g in ledger['patches'] if g['kind']=='replace_global'))
    check('四项均仅proposed', all(p['status']=='proposed' and p['depends_on']==[] for p in proposals['patches']))
    a124 = anchors[0]
    check('124只改第一魔头保其余四处', a124['baseline_entire_line'].count('魔头')==5 and a124['critical_after_proposed'].count('魔头')==4)
    check('382保不用老祖出面引语', '今日不用老祖出面' in anchors[1]['critical_after_proposed'] and '说着，老者一拍储物袋' in anchors[1]['critical_after_proposed'])
    # 使用标准管线原函数；唯一的输入投影是内存中旧issues全文加本job拟增的四行。
    # 不改管线、根文件或状态；提案仍为proposed，不会进入approved集合。
    sys.path.insert(0,str(ROOT))
    from scripts import novel_pipeline as pipeline
    config = {'expected_source': {'sha256': proposals['baseline_sha256'], 'crlf_count': len(baseline)}}
    approved_before = pipeline.validate_patch_ledger(ledger,config)
    issue_path = ROOT/'data/editorial/issues.tsv'
    old_issue_text = issue_path.read_text(encoding='utf-8-sig')
    proposal_issue_lines = (JOB/'source-issues.proposed.tsv').read_text(encoding='utf-8').splitlines()
    check('拟增问题行沿用现行表头', proposal_issue_lines[0]==old_issue_text.splitlines()[0])
    projected_issues = old_issue_text.rstrip('\r\n')+'\n'+'\n'.join(proposal_issue_lines[1:])+'\n'
    original_open = Path.open
    def projected_open(path,*args,**kwargs):
        if path.resolve()==issue_path.resolve():
            return io.StringIO(projected_issues)
        return original_open(path,*args,**kwargs)
    combined = copy.deepcopy(ledger)
    combined['patches'].extend(proposals['patches'])
    with patch.object(Path,'open',projected_open):
        approved_after = pipeline.validate_patch_ledger(combined,config)
    check('标准管线校验补丁与问题行格式', approved_before==approved_after)
    successors = j(JOB/'nomenclature-successors.proposed.json')
    with (ROOT/'data/nomenclature/items.tsv').open(encoding='utf-8-sig',newline='') as f:
        items = {r['item_id']:r for r in csv.DictReader(f,delimiter='\t')}
    with (ROOT/'data/nomenclature/chinese-origins.tsv').open(encoding='utf-8-sig',newline='') as f:
        origins = list(csv.DictReader(f,delimiter='\t'))
    with (ROOT/'data/nomenclature/dossiers.tsv').open(encoding='utf-8-sig',newline='') as f:
        dossiers = list(csv.DictReader(f,delimiter='\t'))
    check('两项后继确切范围', [x['item_id'] for x in successors['successors']]==['NOM-000117','NOM-002314'])
    for x in successors['successors']:
        check(x['item_id']+'旧记录未漂移', x['item_old']==items[x['item_id']] and x['origin_rows_observed']==[r for r in origins if r['item_id']==x['item_id']] and x['dossier_rows_observed']==[r for r in dossiers if r['item_id']==x['item_id']])
        check(x['item_id']+'只拟改notes字段', set(x['item_changes'])=={'notes'} and x['item_changes']['notes']['old']==items[x['item_id']]['notes'] and x['status']=='proposed')
        doc = j(ROOT/x['active_dossier_path'])
        rec = next(r for r in doc['item_records'] if r['item_id']==x['item_id'])
        check(x['item_id']+'有效档案旧条目', rec==x['active_dossier_item_old'] and all(rec[k]==v['old'] for k,v in x['dossier_passage_successor'].items()))
    check('117保正确支持claim', successors['successors'][0]['claim_successor'] is None and successors['successors'][0]['retained_supported_claim_ids']==['ZHOR-006200'])
    c2314 = successors['successors'][1]['claim_successor']
    check('2314后继不冒旧收据或正式claim编号', c2314['supersedes_claim_id_if_adopted']=='ZHOR-004197' and c2314['claim_id'] is None and c2314['evidence_receipt_id'] is None and c2314['status']=='proposed' and 'evidence_receipt_id' not in c2314['new_fields'])
    check('生产稿存在且声明责任', '01a115fc-be34-7d21-b611-cfbd58fbd875' in (JOB/'local-chinese-production.md').read_text(encoding='utf-8'))
    subject_path = JOB/'production-subject.json'
    if subject_path.exists():
        subject = j(subject_path)
        for e in subject['payload']:
            check('文学载荷锁：'+e['path'], sha((ROOT/e['path']).read_bytes())==e['sha256'])
        line = 'subject_sha256: '+sha(subject_path.read_bytes())
        check('可读P绑定本地载荷subject', (JOB/'local-chinese-production.md').read_text(encoding='utf-8').count(line)==1)
    frozen = JOB/'handoff-locks.json'
    if frozen.exists():
        for e in j(frozen)['outputs']:
            b = (ROOT/e['path']).read_bytes()
            check('冻结输出：'+e['path'],sha(b)==e['sha256'] and len(b)==e['bytes'])
    report = {'producer_task_id': identity['producer_task_id'], 'accepted': False, 'all_checks_passed': True, 'checks': checks, 'counts': {'checks': len(checks), 'direct_evidence_paragraphs': len(evidence), 'patch_proposals': len(proposals['patches']), 'bounded_source_retention': 1, 'note_successors': 2, 'claim_successors': 1}, 'standard_pipeline_check': '调用novel_pipeline.validate_patch_ledger原函数；issues输入在内存投影为现行全文加四个拟增行。四补丁始终proposed，approved集合未变，未生成或安装新读本。', 'limits': '机械检验不裁指称、施受、源字或命名意义；不是文学接受。正式登记及后继版本须另C/A后由主任务完成。'}
    if '--write-report' in sys.argv:
        assert not frozen.exists(), '已冻结，禁止改写报告'
        (JOB/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps({'all_checks_passed': True, 'counts': report['counts'], 'accepted':False},ensure_ascii=False))

if __name__=='__main__':
    main()
