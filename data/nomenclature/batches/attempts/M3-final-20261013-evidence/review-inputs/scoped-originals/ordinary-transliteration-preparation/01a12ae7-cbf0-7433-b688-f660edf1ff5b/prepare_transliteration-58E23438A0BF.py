"""Reproduce a local pinyin delta from reviewed static values; never install it.

Frozen invocation is read-only. No pinyin library is used by this generator.
"""
import copy
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import sys

from inspect_inputs import ROOT, UPSTREAM, OUT, jsonl, scope, sha

TASK_ID = '01a12ae7-cbf0-7433-b688-f660edf1ff5b'
PERSON_A = 'data/nomenclature/batches/attempts/M3-persons-20261007-complete/adjudication.md'
AH = 'build/cli-construction/m3-persons-titles-complete-producer-20261007-ah/job-01/'
AY = 'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-06/'
BH = 'build/cli-construction/m3-species-persons-counters-20261007-bh/job-02/'
EX = 'build/cli-construction/m3-effective-consumer-successor-20261011-ex/job-01/build/candidate-combination/'
LIMITED = ('NOM-001598', 'NOM-001913', 'NOM-002050')
STATIC = ('inspect_inputs.py', 'prepare_transliteration.py', 'transliteration-values.tsv',
          'reading-notes.json', 'preparation-notes.md')

EXPECTED = {
    'job-01/handoff.md': 'A357BFF2B4BA5DC3030AD844C734DA41E5BD2AE0C0044A174C6DE54E49F766C3',
    'job-01/output-locks.json': '0A9E95F1AE2FDBA2F1D84904138E8FFF2E3137D5BA1D02B182D4D0FE680AD574',
    'job-04/handoff.md': '5A20CE415C0710701A103CD58E0BA8F0331B9D1995A5200DD3E9270CBAEAD1F2',
    'job-04/output-locks.json': 'B82698E5B39352D1CAA594FB66C640DD652E0B215F0D76FBDF81454734A51DD8',
}

def dump(value):
    return json.dumps(value, ensure_ascii=False, indent=2) + '\n'

def load_json(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def load_tsv(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))

def rel(path):
    return path.relative_to(ROOT).as_posix()

def input_locks(rows):
    paths = {}

    def add(path, expected=None):
        path = Path(path)
        digest = sha(path)
        if expected:
            assert digest == expected.upper(), f'Input changed: {path}'
        paths[rel(path)] = {'path': rel(path), 'sha256': digest, 'bytes': path.stat().st_size}

    for key, expected in EXPECTED.items():
        job, name = key.split('/')
        add(UPSTREAM/job/'build'/name, expected)
    upstream_counts = {}
    for job in ('job-01','job-04'):
        base = UPSTREAM/job/'build'
        locks = load_json(base/'output-locks.json')
        upstream_counts[job] = len(locks['files'])
        for f in locks['files']:
            add(base/f['path'], f['sha256'])
        # Exact current generated Chinese witnesses were already bound upstream.
        for f in load_json(base/'input-locks.json')['files']:
            if f['path'] in ('build/manifests/paragraphs.jsonl', 'build/manifests/source-units.jsonl'):
                add(ROOT/f['path'], f['sha256'])
    extras = [
        'AGENTS.md', 'scripts/novel_pipeline.py',
        'build/cli-construction/m3-four-owner-representation-preparations-20261011-ey/job-02/build/preparation-notes.md',
        AH+'sources.md', AY+'sources.md', AY+'decisions.md',
        BH+'handoff.md', BH+'handoff-locks.json', BH+'item-review.md', BH+'sources-review.md',
        PERSON_A,
        'data/nomenclature/batches/attempts/M3-persons-20261007-complete/current-decisions.md',
        'data/nomenclature/batches/attempts/M3-organizations-20261007-complete/producer-inherited.md',
        EX+'nomenclature/name-analysis.tsv', EX+'termbase/entities.tsv', EX+'termbase/terms.tsv',
    ]
    for p in extras:
        add(ROOT/p)
    add(ROOT/(AH+'sources.md'), 'A0AB0B89DEAD62CF8CB48A389C670A4B50C346A6EE9161A17CFCB871D9268EB5')
    add(ROOT/(AY+'decisions.md'), '82C1E516B181FB5DE9019B432651E8E0DCE7ADAC38A5681C6E5FA19020E4E478')
    add(ROOT/PERSON_A, '3415B2C2D81753D6548150B3CB2C43CF9FA16E29CE108C437821808AE61DE2C1')
    # The A's abbreviated 'handoff lock' identifies handoff-locks.json, not the
    # readable handoff.md. Its own output list in turn locks the readable file.
    add(ROOT/(BH+'handoff-locks.json'), '2C35054E3E87F89A44365B8D79B93DDFAF4FD8F9030BAE9FB43988BA87861180')
    c_lock = load_json(ROOT/(BH+'handoff-locks.json'))
    for f in c_lock['outputs']:
        if Path(f['path']).name in ('item-review.md','sources-review.md','handoff.md','counter-review.md'):
            p = Path(f['path'])
            if not p.is_absolute():
                p = ROOT/BH/p
                if not p.exists():
                    p = ROOT/f['path']
            add(p, f['sha256'])
    # Hash exact P/A files already referenced in the carriers. This is linkage QA,
    # not a claim to reread all of those complete literary packages.
    for r in rows:
        for key in ('P','P_after','A'):
            references = r['provenance'].get(key, [])
            if isinstance(references,dict):
                references = [references]
            for p in references:
                add(ROOT/p['path'], p['sha256'])
    return {'limit': 'Exact bytes and linkage only; not full literary re-review or acceptance.',
            'upstream_output_files_checked': upstream_counts,
            'files': [paths[k] for k in sorted(paths)]}

def source_check(rows):
    wanted = {r['context_anchor'] for r in rows}
    found = {}
    for filename, key, text_field in (
        ('paragraphs.jsonl','paragraph_id','zh_critical'),
        ('source-units.jsonl','source_unit_id','heading_critical'),
    ):
        with (ROOT/'build/manifests'/filename).open(encoding='utf-8-sig') as f:
            for line in f:
                e = json.loads(line)
                anchor = e[key] + ('#heading' if filename == 'source-units.jsonl' else '')
                if anchor in wanted:
                    found[anchor] = e[text_field]
    assert set(found) == wanted
    for r in rows:
        text = found[r['context_anchor']]
        assert text == r['source_text'], r['item_id']
        assert hashlib.sha256(text.encode('utf-8')).hexdigest().upper() == r['source_text_sha256']
        assert r['zh'] in text, (r['item_id'], 'canonical form missing at inherited anchor')
    return {'item_anchors_checked': len(rows), 'distinct_anchors_checked': len(found),
            'heading_items': sum(r['context_anchor'].endswith('#heading') for r in rows)}

def mapping_check(rows):
    mappings = {r['item_id']:r for r in load_tsv(UPSTREAM/'job-01/build/local-row-map.tsv')}
    pinyin = {r['item_id']:r for r in load_tsv(UPSTREAM/'job-04/build/pinyin-evidence.tsv')}
    for r in rows:
        ref = mappings[r['item_id']] if r['source_job']=='job-01' else pinyin[r['item_id']]
        assert ref['local_owner_key'] == r['local_owner_key']
        if r['source_job']=='job-04':
            assert ref['pinyin']==''

def extra_evidence(item):
    if item in LIMITED:
        p_line = {'NOM-001598':156, 'NOM-001913':89, 'NOM-002050':60}[item]
        c_line = {'NOM-001598':110, 'NOM-001913':130, 'NOM-002050':134}[item]
        references = [
            {'path': AH+'sources.md', 'selector': 'line 18' if item=='NOM-001598' else 'line 15'},
            {'path': (AY if item=='NOM-002050' else AH)+'decisions.md', 'selector': f'line {p_line}'},
            {'path': BH+'item-review.md', 'selector': f'line {c_line}'},
            {'path': BH+'sources-review.md', 'selector': 'S4, S6 and inherited-only access limits'},
            {'path': PERSON_A, 'selector': '采用的文学判断；N2的有界支持'},
        ]
        if item=='NOM-001913':
            references.append({'path': AY+'decisions.md', 'selector':'line 105: explicit successor'})
        for ref in references:
            ref['sha256'] = sha(ROOT/ref['path'])
            if ref['path']==AH+'sources.md':
                ref['inherited_source_id']='UNI'
                ref['inherited_source_url']='https://www.unicode.org/Public/UCD/latest/ucd/Unihan.zip'
                ref['inherited_definition_url']='https://www.unicode.org/reports/tr38/#kMandarin'
                ref['original_accessed_at']='2026-10-07'
                ref['access_limit']='Inherited locked P record only; this task did not access either URL.'
        return references
    if item=='NOM-003166':
        path = ROOT/(EX+'termbase/entities.tsv')
        row = next(x for x in load_tsv(path) if x['entity_id']=='ENT-0358')
        assert row['pinyin']=='Zhangzunhui' and 'NOM-000831' in row['description']
        return [{'path':rel(path),'selector':'line 359 / ENT-0358 / NOM-000831',
                 'sha256':sha(path), 'pinyin_exact':'Zhangzunhui',
                 'limit':'Only the Chinese transcription of the existing organization component is reused.'}]
    return []

def basis(r, value, notes):
    if r['item_id'] in notes:
        return notes[r['item_id']]
    context = r['Chinese_notes'].split('；义界：')[0].split('；完整适用与裁差：')[0]
    phonetic = '；'.join(f'{ch}→{p}' for ch,p in zip(r['zh'], value.split()))
    result = f'逐字核对：{phonetic}。现有中文读义依据：{context}'
    if '行' in r['zh']:
        result += ' 行按该项既定五行、行走或执行等构件读xing，不作行业hang。'
    if '长老' in r['zh']:
        result += ' 长老为尊长职称，长读zhang。'
    if '脉' in r['zh']:
        result += ' 脉按支脉/血脉构件读mai，不作脉脉mo。'
    if '血' in r['zh']:
        result += ' 复合称名中的血用普通书面读音xue；不因拼音补血统或实际材质。'
    return result

def build_artifacts():
    rows = scope()
    static = load_tsv(OUT/'transliteration-values.tsv')
    assert [r['item_id'] for r in static] == [r['item_id'] for r in rows]
    assert len({r['local_owner_key'] for r in rows})==626
    notes = load_json(OUT/'reading-notes.json')
    assert set(notes) <= {r['item_id'] for r in rows}
    values = {r['item_id']:r['pinyin'] for r in static}
    for r,s in zip(rows,static):
        assert r['zh']==s['zh'] and r['before']==''
        value=s['pinyin']
        assert value and value==value.strip()
        if r['item_id']=='NOM-002869':
            assert value==r['zh']=='4876'
        else:
            assert re.fullmatch(r'[a-zü]+(?: [a-zü]+)*',value), (r['item_id'],value)
            assert len(value.split())==len(r['zh']), (r['item_id'],'syllable count')
    assert values['NOM-002127']=='zeng da ge'
    assert values['NOM-003166']=='zhang zun hui fu zhang'
    assert [values[i] for i in LIMITED]==['wu dong chan','ca gu','pu nan zi']
    locks = input_locks(rows)
    sources = source_check(rows)
    mapping_check(rows)
    totals = {}
    for job, filename in [('job-01','owner-carriers.jsonl'),('job-04','item-representations.jsonl')]:
        carriers = jsonl(UPSTREAM/job/'build'/filename)
        key = 'termbase_row' if job=='job-01' else 'carrier_values'
        known = 0
        changed = 0
        for old in carriers:
            proposed = copy.deepcopy(old)
            if old['item_id'] in values:
                assert old[key]['pinyin']==''
                proposed[key]['pinyin'] = values[old['item_id']]
                changed += 1
            else:
                assert old[key]['pinyin']
                known += 1
            # In-memory application is deliberately not emitted as a new carrier.
            proposed[key]['pinyin'] = old[key]['pinyin']
            assert proposed==old
        totals[job]={'original_carriers':len(carriers),'deltas':changed,'nonempty_values_untouched':known}
    assert totals['job-01']=={'original_carriers':426,'deltas':343,'nonempty_values_untouched':83}
    assert totals['job-04']=={'original_carriers':326,'deltas':283,'nonempty_values_untouched':43}

    table=io.StringIO(newline='')
    w=csv.writer(table,delimiter='\t',lineterminator='\n')
    w.writerow(['local_owner_key','item_id','zh','pinyin_before','pinyin_after'])
    evidence=[]
    review=['# 626项中文转写差分与逐项依据\n',
            '全为表示准备。空格仅隔音节，不裁分词/姓界。三个有限主读必须附reading-limits.md；4876为数字原形。\n',
            '| 局部键 | NOM | 中文 | before | after | 当前源锚 | 逐项依据 |',
            '|---|---|---|---|---|---|---|']
    for r in rows:
        value=values[r['item_id']]
        w.writerow([r['local_owner_key'],r['item_id'],r['zh'],'',value])
        reason=basis(r,value,notes)
        source=r['carrier_path']+':'+str(r['carrier_line'])
        e={
            'local_owner_key':r['local_owner_key'],'item_id':r['item_id'],'zh':r['zh'],
            'pinyin_before':'','pinyin_after':value,'basis':reason,
            'current_Chinese_notes_unchanged':r['Chinese_notes'],
            'source_anchor':{'context_anchor':r['context_anchor'],'critical_text':r['source_text'],
                             'sha256_utf8':r['source_text_sha256']},
            'frozen_carrier_locator':source,'frozen_P_A_references':r['provenance'],
            'additional_existing_evidence':extra_evidence(r['item_id']),
        }
        if r['source_job']=='job-01':
            e['full_inherited_item_locator']=str(Path(r['carrier_path']).parent/'evidence/items.jsonl').replace('\\','/')+':'+str(r['carrier']['evidence_record'])
        else:
            e['full_inherited_item_locator']=source
        evidence.append(e)
        cells=[r['local_owner_key'],r['item_id'],r['zh'],'空',value,r['context_anchor'],reason]
        review.append('| '+' | '.join(str(c).replace('|','\\|').replace('\n','<br>') for c in cells)+' |')

    limits=['# 有限主读及真实保留的异读\n',
            '本稿未判定这些人物的作者读音或汉式姓界；可承接的值与以下限制不可拆开消费。没有要求新外部研究或等待未来M2。\n']
    for item in LIMITED:
        r=next(r for r in rows if r['item_id']==item)
        limits += [f"## {item} {r['zh']} — {values[item]}\n",notes[item]+'\n',
                   f"局部锚 `{r['context_anchor']}`；段落SHA256 `{r['source_text_sha256']}`。\n",
                   '> '+r['source_text'].strip()+'\n',
                   '既有中文结构与适用限度：'+r['Chinese_notes']+'\n',
                   '现成补充证据：\n']
        for ref in extra_evidence(item):
            limits.append(f"- `{ref['path']}`，{ref['selector']}；SHA256 `{ref['sha256']}`。")
        limits.append('')
    limits += ['## 数字与组织根的局部承接\n',notes['NOM-002869']+'\n',notes['NOM-003166']+'\n',
               '上述两个接口未新增待定中文读音；4876未转换成中文口读。没有因一般汉字存在字典多音而批量虚构歧义。\n']
    checks={
        'status':'preparer self-check only; not independent review or acceptance',
        'preparation_task_id':TASK_ID,
        'identity_source':'host-maintained stdout.jsonl first thread.started (observed by preparer)',
        'scope':totals,'source_anchors':sources,
        'nonempty_after':626,'ordinary_transcription_drafts':622,
        'inherited_limited_primary_readings':list(LIMITED),
        'numeric_literal_preserved':['NOM-002869'],
        'retained_reading_limits':3,'blank_after':0,
        'input_files_hashed':len(locks['files']),
        'in_memory_changed_fields':['pinyin'],
        'original_carriers_written':False,'standard_ids_allocated':0,
        'formal_receipts_written':False,'formal_pipeline_run':False,
        'new_external_research':False,
        'reconstruction':'all generated content is recomputed and compared in memory after freeze; static values are inputs',
    }
    handoff=f'''# FA job-01 冻结交接

完成EY01的343项、EY04的283项，共626个原空pinyin的表示准备。622项普通转写、3项继承有限主读、1项数字原形4876；after空值0。武东禅、囃古、朴南子仍有真实异读和未定姓界，非无条件定音。当前M2版本后继未接受，本稿不是最终P/C/A或accepted，须最终真实P确认与独立C/A后方可接受。

- [pinyin-diff.tsv](pinyin-diff.tsv)：626行局部键/NOM/中文及before/after精确差分；before均空。
- [transliteration-review.md](transliteration-review.md)：626项可读实值、当前锚与逐项依据。
- [pinyin-evidence.jsonl](pinyin-evidence.jsonl)：逐项完整中文说明、原锚文本/散列、承载位置、原P/A回指及必要后补字音证据。
- [reading-limits.md](reading-limits.md)：三个有限主读的剩余异读、精确局部锚、姓界和声源限制；另列4876与长尊会副长。
- [preparation-notes.md](preparation-notes.md)：普通转写的适用范围、格式、逐项核对及未核范围。
- [input-locks.json](input-locks.json)、[output-locks.json](output-locks.json)、[self-check.json](self-check.json)：输入/输出锁及生成者自检。

原426/326承载稿及83/43已填值原样不改。英语preferred、中文kind、称名边界、owner路线和编号无变更，未分标准ID或正式写入；EY02的399项与EY03的521项未处理。普通音节空格不充当分词或姓界，数字4876不添“编号”。原稿英文和类别保留字段不因补拼音解除。

已核626项字形、普通读义与静态转写、局部键映射、{sources['distinct_anchors_checked']}个不同当前首锚、两包73个冻结输出文件及精确额外输入锁；仅在内存应用pinyin差分并回比，其余全部字段等值。没有重做全书实际用法或整包文学审裁，没有外访、独立核验或完整正式管线QA。全部异读限制已交付，没有留给本job继续生产的步骤；后续接受不由本稿宣称。

复核：`python -B build/prepare_transliteration.py --verify`（从本job运行）。锁已存在时只读校验并在内存重建比较，不覆写产物。获授权异地复现方法见preparation-notes.md，复现不依赖pypinyin。全部生成文件只在脚本所在build目录。

本次真实准备任务：`{TASK_ID}`，取宿主首条thread.started；不代签历史文学链或正式收据。
'''
    return {
        'input-locks.json':dump(locks), 'pinyin-diff.tsv':table.getvalue(),
        'pinyin-evidence.jsonl':''.join(json.dumps(e,ensure_ascii=False,separators=(',',':'))+'\n' for e in evidence),
        'transliteration-review.md':'\n'.join(review)+'\n',
        'reading-limits.md':'\n'.join(limits)+'\n','self-check.json':dump(checks),'handoff.md':handoff,
    }

def main():
    assert OUT.name=='build', 'Outputs must stay in the authorized job build directory.'
    lock_path=OUT/'output-locks.json'
    if '--verify' in sys.argv:
        assert lock_path.exists(), 'No frozen output lock.'
    if lock_path.exists():
        lock=load_json(lock_path)
        for f in lock['files']:
            assert sha(OUT/f['path'])==f['sha256'], f"Frozen output changed: {f['path']}"
        for f in load_json(OUT/'input-locks.json')['files']:
            assert sha(ROOT/f['path'])==f['sha256'], f"Input changed: {f['path']}"
        generated=build_artifacts()
        for filename,content in generated.items():
            assert (OUT/filename).read_bytes()==content.encode('utf-8'), f'Not reproducible: {filename}'
        print('READ-ONLY VERIFIED: 626 exact deltas; 126 prior values untouched; all output locks; deterministic reconstruction; not independent QA.')
        return
    generated=build_artifacts()
    for filename,content in generated.items():
        (OUT/filename).write_bytes(content.encode('utf-8'))
    if '--freeze' not in sys.argv:
        print('DRAFT: 626 exact deltas generated; no output lock yet. Inspect and use --freeze to seal.')
        return
    files=[]
    for filename in sorted(set(STATIC)|set(generated)):
        p=OUT/filename
        files.append({'path':filename,'sha256':sha(p),'bytes':p.stat().st_size})
    lock={'status':'frozen representation preparation only; not final P/C/A or accepted',
          'preparation_task_id':TASK_ID,'files':files}
    lock_path.write_bytes(dump(lock).encode('utf-8'))
    print('FROZEN: 626 exact deltas, 3 retained reading limits, 1 unchanged numeric form. Run --verify for read-only reconstruction.')

if __name__=='__main__':
    main()
