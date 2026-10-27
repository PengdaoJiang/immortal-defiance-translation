"""Pin only the named inputs used for this local P; do not write upstream."""
from pathlib import Path
import hashlib
import json
from datetime import datetime, timezone

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
PREFIX = 'build/cli-construction/'
W = PREFIX + 'm3-three-natural-packages-producer-20261007-w/job-03/'
AY = PREFIX + 'm3-resume-natural-producers-20261007-ay/job-03/'
BR = PREFIX + 'm3-three-local-and-artifacts-counters-20261007-br/job-04/'
PERSON = PREFIX + 'm3-resume-natural-producers-20261007-ay/job-06/'
AH = PREFIX + 'm3-persons-titles-complete-producer-20261007-ah/job-01/'
BH = PREFIX + 'm3-species-persons-counters-20261007-bh/job-02/'
BZ = PREFIX + 'm3-local-final-and-long-resume-20261007-bz/job-03/'
BL = PREFIX + 'm3-techniques-cultural-producers-20261007-bl/job-01/'
CG = PREFIX + 'm3-techniques-changzun-counters-20261007-cg/job-01/'
ART_A = 'data/nomenclature/batches/attempts/M3-artifacts-20261007-complete/adjudication.md'
PER_A = 'data/nomenclature/batches/attempts/M3-persons-20261007-complete/adjudication.md'

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()

def save(name, value):
    assert not (JOB / 'handoff-locks.json').exists(), 'Frozen'
    (JOB / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

def main():
    fixed = {
        ART_A: 'B97E6888523DBF6D60B1280D069FF2EB9371D8CF78C63A47F2FB42FD632A560B',
        W+'artifact-naming.md': 'E2F8873E0B71A12959B5545343580273CFA3BAEEFF70793A8539AD7958EEA8E7',
        AY+'handoff-locks.json': '27D8E4BC6373151667F887FEF7E374591346F46E5B741AD9905682FA975F9950',
        BR+'handoff-locks.json': 'E98D895B0F970ABA04F647CDC78AD6AF30BF840E2D18F674A56FBA752D76A626',
        BZ+'handoff-locks.json': 'A54706D15CFACE098A2CD5255BB5C853B21D4B34C3B6C95CCAE94210B64D50A3',
        PERSON+'handoff-locks.json': '9107B054DA09D7BBCAC305B2EB636C5C3C45841BF1FD86612870B053FA67AF2A',
        BH+'handoff-locks.json': '2C35054E3E87F89A44365B8D79B93DDFAF4FD8F9030BAE9FB43988BA87861180',
        CG+'handoff-locks.json': '8762E78C55E28278455D6D80978D7A603681E58974AA798CDE7FC1DA06D1383A',
    }
    expected = dict(fixed)
    provenance = {p: ['dispatch or read root adjudication'] for p in fixed}
    def collect_records(value, origin):
        if isinstance(value, dict):
            if isinstance(value.get('path'), str) and isinstance(value.get('sha256'), str) and not value.get('selector'):
                path = value['path']; sha = value['sha256']
                if path in expected:
                    assert expected[path] == sha, (path, 'competing input locks')
                expected[path] = sha
                provenance.setdefault(path, []).append(origin)
            for v in value.values(): collect_records(v, origin)
        elif isinstance(value, list):
            for v in value: collect_records(v, origin)
    for p in [AY+'handoff-locks.json', BR+'handoff-locks.json', PERSON+'handoff-locks.json', BH+'handoff-locks.json', BZ+'handoff-locks.json', CG+'handoff-locks.json']:
        assert digest(ROOT/p) == fixed[p], p
        collect_records(json.loads((ROOT/p).read_text(encoding='utf-8-sig')), p)
    assert digest(ROOT/(BZ+'resume-input-locks.json')) == expected[BZ+'resume-input-locks.json']
    collect_records(json.loads((ROOT/(BZ+'resume-input-locks.json')).read_text(encoding='utf-8-sig')), BZ+'resume-input-locks.json')
    plan = {
        'AGENTS.md': '全文实读；现行入口使用宿主摘入文本，不重读continuation历史',
        'data/governance/schema.md': '全文实读身份、receipt和锁定契约；本job不签正式receipt',
        ART_A: '全文实读；限定3004接口返修依据',
        PER_A: '全文实读；继承2469已裁Counterwalkers，不重审整包',
        'data/editorial/m2-chinese-nomenclature-snapshot.json': '全文实读版本元数据；projection值继承快照，不宣称本job重算中文投影',
        'build/zh-critical.txt': '只计算整文件hash；段落通过同锁paragraphs读取',
        'build/manifests/paragraphs.jsonl': '全文件字面召回逆行者23段；实读source-evidence所列167去重段及指定连续窗口；余段仅机械扫描',
        'data/nomenclature/items.tsv': '仅2469/3003/3004三个完整行及表头实读',
        'data/nomenclature/forms.tsv': '三个ID定向查无行；不是全表实读',
        'data/nomenclature/english-precedents.tsv': '三个ID定向查无行；不是全表实读',
        W+'artifact-naming.md': '第三批150–218全文实读，包括14珠/盘/门项的共同边界；其余未重审',
        W+'artifact-inputs.json': '3004完整item、navigation与NEG-LATE-N06关联处置实读；未重开组内其余成员；其它字段只检查形状',
        AY+'artifact-naming.md': '507–541有效补读与末节全文实读；整稿定向接口检索无另一个Defier/Counterwalker载体',
        BR+'review.md': '第三批19–23完整实读；相邻17仅界定组边界',
        BR+'coverage.tsv': '3004行42及表头实读；只导航，旧C不能当新P的C',
        BR+'literary-tradeoffs.md': '珠盘门组行9及珠相关行38实读；其余未重审',
        BR+'forms-review.md': '珠相关FORM268/437及搜索命中行实读；3004无登记form行',
        BR+'n2-review.md': '总限度行3与夜明珠行14实读；该外证不用于3004整名',
        PERSON+'producer.md': '逆行者相关43/45/75/79及显式覆盖说明实读',
        PERSON+'decisions.md': '104逆行者完整覆盖条实读',
        PERSON+'sources.md': '33文学自拟与有限外证说明实读',
        PERSON+'handoff.md': '逆行者阅读/最终消费相关16/22实读',
        AH+'decisions.md': '50逆行者旧Regressors行实读；仅被覆盖历史，不消费旧名',
        BH+'counter-review.md': '45六试与50显式改选意见实读',
        BH+'item-review.md': '165的2469完整行实读',
        BH+'use-review.md': '37逆行者用法全文实读',
        BH+'sources-review.md': '20文学整名非现成术语限制实读',
        BH+'review-notes.md': '9/11/21/25逆行者阅读与判断部分实读；不冒认其913段重读',
        BH+'handoff.md': '19本词结论实读',
        BZ+'producer.md': '39的3003直接判断及相关命中上下行实读；其它对象不裁',
        BZ+'selections.tsv': '397的3003完整行与表头实读',
        BZ+'use-rules.md': '1–30通用消费规则及54直接接口条实读；元神措辞不属于本件',
        BZ+'n2-sources.md': '26文学自拟声明实读',
        BZ+'forms.tsv': '定向3003/逆行/Counterwalker查无匹配；未逐项读134forms',
        BZ+'discovered-surfaces.tsv': '同样定向查无匹配；未重审其它表层',
        BZ+'resume-input-locks.json': '解析有效bl继承锁与版本；只读依赖定位，不消费日志',
        BL+'producer.md': '273/535/546/564/567/570中逆行术直接证据、排除边界及上下行实读；273旧候选由bz覆盖',
        CG+'counter-review.md': '23–27完整R3及99直接接口；显示的21、97、101仅邻界；不承接元神链或其它R项',
        CG+'item-review.tsv': '397的3003完整行实读',
        CG+'sources-review.md': '9的L自拟边界及45的Counterwalkers接口实读；邻接外证不作为本件新访证据',
        CG+'review-decisions.json': '3003→R3精确映射；其余未重新评判',
        CG+'form-review.tsv': '只定向查本词；无匹配，不重审整表',
        CG+'surface-review.tsv': '只定向查本词；无匹配，不重审整表',
    }
    for p in fixed:
        plan.setdefault(p, '解析交接身份、状态、有效消费层级、相关输入/输出hash；不以整锁解析冒认整包阅读')
    # This manifest was inspected only to locate the already named BZ interface.
    plan[BZ+'interface-locks.json'] = '解析接口依赖定位；没有据此打开其它包，无文学继承主张'
    records = []
    for p, scope in plan.items():
        sha = digest(ROOT/p)
        if p in expected: assert sha == expected[p], (p, 'hash mismatch')
        records.append({'path': p, 'sha256': sha, 'bytes': (ROOT/p).stat().st_size,
                        'reading_scope': scope, 'expected_sha256': expected.get(p),
                        'lock_sources': provenance.get(p, ['current local read; not supplied as locked P/C output'])})
    save('input-manifest.json', {'captured_at': datetime.now(timezone.utc).isoformat(),
                                'inputs': records, 'limits': 'Hashes establish exact bytes, not literary reading or acceptance.'})
    first = (JOB/'stdout.jsonl').read_bytes().splitlines()[0]
    event = json.loads(first)
    assert event['type'] == 'thread.started'
    assert event['thread_id'] == '01a11647-9138-7592-b036-506a981d0130'
    save('identity-evidence.json', {'source': 'this job stdout.jsonl first thread.started, host maintained',
                                 'event': event, 'line_sha256_without_line_ending': hashlib.sha256(first).hexdigest().upper()})
    cg_exists = (ROOT/(CG+'handoff-locks.json')).exists()
    cg = json.loads((ROOT/(CG+'handoff-locks.json')).read_text(encoding='utf-8-sig'))
    assert cg['frozen'] and cg['status'] == 'completed'
    assert cg['reviewed_handoff_sha256'] == fixed[BZ+'handoff-locks.json']
    save('technique-counter-status.json', {'observed_at': datetime.now(timezone.utc).isoformat(),
        'path': CG+'handoff-locks.json', 'exists': cg_exists,
        'sha256': fixed[CG+'handoff-locks.json'], 'consumed': True,
        'frozen_at': cg['frozen_at'], 'counter_task_id': cg['counter_task_id'],
        'read_scope': 'R3 and NOM-003003 only, plus the stated source/interface limits',
        'basis': 'Absent on first existence check. Frozen-complete handoff appeared during this task; verified binding to dispatched BZ bytes before reading relevant C. No in-flight cg content read.',
        'acceptance': 'C recommendation only; this new P still requires a new distinct independent C and eligible A.'})
    print(json.dumps({'input_files': len(records), 'verified_against_upstream_lock': sum(x['expected_sha256'] is not None for x in records), 'cg_frozen_handoff_exists': cg_exists, 'identity': event['thread_id']}))

if __name__ == '__main__': main()
