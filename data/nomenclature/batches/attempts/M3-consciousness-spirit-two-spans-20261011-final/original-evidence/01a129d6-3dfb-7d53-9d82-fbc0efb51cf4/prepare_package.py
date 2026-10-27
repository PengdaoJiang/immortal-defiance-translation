"""Prepare this job's reviewable bytes; never modify a source or locked input."""
from pathlib import Path
import hashlib
import json

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
REL = JOB.relative_to(ROOT).as_posix()
AF = 'build/cli-construction/m3-abilities-formations-complete-producer-20261007-af/job-01/producer.md'
EC = 'build/cli-construction/m3-spirit-three-packages-adjudication-20261011-ec/job-01/'
AY = 'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-05/'
BF = 'build/cli-construction/m3-ready-independent-counters-20261007-bf/job-02/'
CULT = 'data/nomenclature/batches/attempts/M3-cultural-20261011-complete/'

def sha(b):
    return hashlib.sha256(b).hexdigest().upper()

def write_json(name, value):
    (JOB / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')

def main():
    assert not (JOB / 'handoff-locks.json').exists(), 'Frozen: do not rewrite.'
    first = json.loads((JOB / 'stdout.jsonl').open(encoding='utf-8').readline())
    assert first['type'] == 'thread.started'
    task = first['thread_id']
    assert task == '01a129d6-3dfb-7d53-9d82-fbc0efb51cf4'
    entries = [
        ('AGENTS.md', None, '全文实读当前规则。'),
        ('data/governance/schema.md', None, '全文实读；不预签正式receipt或subject。'),
        ('build/zh-critical.txt', 'B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0', '整文件核字节；文学阅读用同版本段表的指定窗，不声称全书。'),
        ('build/manifests/paragraphs.jsonl', '4D6960D72CB039F5C23557820204448EAB82B8301E06C9F21AC8B3FEB40328BD', '按reading-scope.md及source-windows.jsonl记录实读；其它仅定位扫描。'),
        ('data/editorial/m2-chinese-nomenclature-snapshot.json', 'D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA', '全文版本字段实读；不重审M2。'),
        (EC+'adjudication.md', '1DDB0EC4B60A58C8B3E47358CCA166E4CC6EC60A75F04C177ED6DC69AAC6A7A5', '全文实读；只继承七项/十项边界，两个接口尚未裁替换。'),
        (EC+'adoption-index.json', 'B98C76C919EED00CC2F1217E3D2DF2623BF9A0DB38A203E98E74592564468E07', '只需并完整重显outside_scope_interface_locations及not_a_residual；其余七操作/十继承不重审。'),
        (AF, 'F35FCD4EBC0F38B5C35CC8CBA3C3E227B3B21CFF455596BAB977A848B81F2412', '365、397、700—704、801—809、823—829完整实读；两个目标旧行/片段核字节。'),
        (AY+'producer.md', 'FF1676B5E246CAF82DBC198D16F3F83872D0CBC91B3CF613ED7DE26B7D984186', '必要范围1—15、69—95、145—159完整读取；69—95补显无截断。定位全文件检索1478/1628及两个旧短语无命中；未重审171。'),
        (AY+'handoff-locks.json', 'A125A1C2A82E5BD4D9690CB40AF840CD02FEBEDDFA8540AA1A9C11E1620F572F', '结构化读取effective_literary_output及producer输出引用、核字节。'),
        (BF+'counter-review.md', '6E5D2D9776D1986E026CF0F469D5087AB011DA038962D7A03C0779698920809E', '仅神识/灵识定向命中段30、46、66、70、72；不冒全文重反审。'),
        (BF+'use-review.md', 'BEC7E7E59F88A13FF4894DA81B160786C3545B97EE6677F2EC8A7A7FA13A66D2', '7—10、39—44、49—55完整实读，另定向命中33、38、48、67。'),
        (BF+'handoff-locks.json', 'E84F45E6A5DE6B3E987D4AA05037B69E473F74296ECA893BE6350E9815E86626', '结构化核反审主稿/用法稿输出引用。'),
        ('data/nomenclature/batches/attempts/M3-abilities-20261007-complete/adjudication.md', 'EE41A1A0801614C8FC8BD24418438E0DDC6FF74037C39421050DAD884F79C9FD', '全文实读继承。'),
        ('data/nomenclature/batches/attempts/M3-abilities-20261007-local-final/adjudication.md', None, '全文实读；末七行单独补显。'),
        (CULT+'adjudication.md', '0C955D9F32300971225CB56BFA9E8208F5C65E215AD555D58B334A9341FDA2C3', '全文实读，仅继承母根、专业对应、声源和跨包限度；不重审206。'),
        (CULT+'P-CU-producer.md', 'C4D09FD0F5D411F001B0F19E45D7F4A5B149F3E74870E6E00C1805C38A25E623', '1—13、30、50完整实读。'),
        (CULT+'P-BL-producer.md', None, '269完整实读识海条；其余仅针对两个落点检索。'),
        (CULT+'P-BZ-producer.md', '16596B0CB965E5DC203183CBB178064FB729C4FE20CE4A480D69A80D00E2AAD9', '32—46实读；33—45单独补显。'),
        (CULT+'P-BZ-use-decisions.md', '9FD09E47B3944C5E8ADE80B95B073A8CD84864362771A6B4E5F3D1D146DADC9D', '174—183完整实读，177—183补显；其它神识/元神定向匹配仅诊断，聚合截断不记全文完成。'),
        (CULT+'P-BZ-n2-sources.md', '1239E1F9BAE95F61368465C6120F9B900F732B940EA107D4E6532FD2AEC714AD', '1—15完整实读旧访问记录；本任务无外访。'),
        (CULT+'C-DD-use-review.md', '3E4F3180D557975684D17EAE9B33DB21EAEC4A7FD53B7800605D15F1F25A6461', '35—42完整实读U4。'),
        (CULT+'C-DD-external-review.md', 'EC8950E3F04A0619F5A2C0DF4232C57224776DFAB2F687C52213BE103BE5A4E9', '17—27完整实读E2；原访问日不刷新。'),
    ]
    locks = []
    for path, expected, scope in entries:
        b = (ROOT / path).read_bytes()
        digest = sha(b)
        assert expected is None or digest == expected, path
        locks.append(dict(path=path, sha256=digest, bytes=len(b), actual_access_scope=scope))
    windows = [(1477,45,60),(1478,1,60),(1626,1,45),(1627,20,29),(1628,1,46),(1629,1,50),(1630,1,10)]
    diagnostics = {1477:[13,31],1627:[3,9,14,16],1630:[11,13,19,22,24,28,29,30,32,34,36,38,39,40,43,44,45,46]}
    rows = []
    with (ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8') as f:
        for line in f:
            d = json.loads(line)
            unit = int(d['source_unit_id'][3:]); ordinal = d['ordinal']
            if any(unit == u and lo <= ordinal <= hi for u,lo,hi in windows) or ordinal in diagnostics.get(unit,[]):
                assert sha(d['zh_critical'].encode()) == d['critical_sha256']
                rows.append(d)
    with (JOB/'source-windows.jsonl').open('w',encoding='utf-8',newline='\n') as f:
        for d in rows:
            f.write(json.dumps(d,ensure_ascii=False)+'\n')
    write_json('input-locks.json', dict(stage='M3', producer_task_id=task, context_policy='full-context',
        identity_source=dict(path=REL+'/stdout.jsonl',first_event=first,whole_live_log_hashed=False),
        current_entry='Consumed host-provided current section only; continuation page and history not reread.',
        inputs=locks, source_windows=windows, diagnostic_source_ordinals=diagnostics,
        copied_source_paragraphs=len(rows), formal_subject_or_receipt_allocated=False))
    index = json.loads((ROOT/(EC+'adoption-index.json')).read_text(encoding='utf-8'))
    af = (ROOT/AF).read_bytes(); lines = af.decode('utf-8').splitlines()
    choices = [
        ('C1',827,'a strand of consciousness drawn from her primal spirit','a strand of spiritual consciousness formed from a wisp of her original spirit',
         ['SU-001477-P0051','SU-001477-P0053','SU-001477-P0054','SU-001478-P0003','SU-001478-P0004','SU-001478-P0007','SU-001478-P0008','SU-001478-P0010','SU-001478-P0029']),
        ('C2',807,'his consciousness condensed into the form of his primal spirit','his spiritual consciousness condensed into his original spirit',
         ['SU-001628-P0001','SU-001628-P0007','SU-001628-P0017','SU-001628-P0019','SU-001628-P0020','SU-001628-P0021','SU-001629-P0004','SU-001629-P0036','SU-001629-P0037','SU-001630-P0006','SU-001630-P0009'])
    ]
    ops=[]; previews=[]
    for opid,num,engold,engnew,anchors in choices:
        loc=next(x for x in index['outside_scope_interface_locations'] if x['line_1based']==num)
        line=lines[num-1]
        assert line==loc['source_line_exact'] and sha(line.encode())==loc['source_line_sha256_utf8_no_eol']
        assert engold==loc['exact_phrase']
        old,new=engold,engnew
        if opid=='C2':
            old='1628神识凝作元神进入他识海，保**'+engold+'**两术语，不静把原文混用删成sense。'
            new='1628王林神识先入老者识海，再凝聚化作元神，保**'+engnew+'**两术语，不静把原文混用删成sense。'
        assert af.count(old.encode())==1 and line.count(old)==1
        start=af.index(old.encode()); engstart=af.index(engold.encode())
        op=dict(op_id=opid,type='replace-exact-span-in-effective-literary-carrier',
            scope_items=['NOM-000048','NOM-000221'],source_path=AF,source_sha256=sha(af),
            line_1based=num,source_line_exact=line,source_line_sha256_utf8_no_eol=sha(line.encode()),
            old=old,new=new,old_english=engold,new_english=engnew,
            span_start_utf8_byte_0based=start,span_end_utf8_byte_0based=start+len(old.encode()),
            old_english_span_start_utf8_byte_0based=engstart,old_english_span_end_utf8_byte_0based=engstart+len(engold.encode()),
            zh_anchor_ids=anchors,reason_file='use-decisions.md',
            installation='Proposal only. Keep the locked carrier unchanged; apply only these exact spans to a future representation after new independent C/A.')
        ops.append(op)
        previews.append(dict(op_id=opid,effective_line_preview=line.replace(old,new),
            warning='Context preview only; other text and historical progress in this old line are not installation instructions.'))
    write_json('precise-deltas.json',dict(stage='M3',producer_task_id=task,status='producer-completed-awaiting-independent-C-A',
        formal_acceptance=False,source_carrier_sha256=sha(af),operations=ops,
        exclusions=[dict(path=AF,line_1based=704,exact_phrase='primal spiritual power',operation=None,reason='原始灵力，非元神。')],
        preserved_accepted_interfaces=['S1','S2','F1','H1','H2','R1','R2','I1','I2','I3','I4','I5','I6','I7','I8','I9','I10'],
        no_global_substitution=True,no_chinese_source_or_nomenclature_notes_change=True))
    write_json('effective-previews.json',dict(producer_task_id=task,previews=previews,
        construction_previews=[
            dict(op_id='C1',exact_new_phrase=choices[0][3],
                 grammar_preview='A wisp of her original spirit slowly drifted out and became a strand of spiritual consciousness.',
                 participant='her = 西子凤；受作用对象为已搬空的修真星。',
                 binding_limits='先分一丝再化识；似连接不是无条件同一。两次反震及第二次神返体分别，西子凤仍存活。'),
            dict(op_id='C2',exact_new_phrase=choices[1][3],
                 grammar_preview="Inside the old man's sea of consciousness, Wang Lin's spiritual consciousness condensed into his original spirit, which appeared outside the mist.",
                 participant="his = 王林；the old man's = 干瘦老者；王林肉身仍在外界。",
                 binding_limits='先入识海，后凝神；位于识海内、雾气外。此处非虚假外形，仿有实体仅1629后出程度；不添第二元神/分身。')],
        preview_scope='Two local M3 nomenclature grammar checks only; no chapter translation, corpus installation, or independent approval.'))
    print(json.dumps({'inputs':len(locks),'source_paragraphs':len(rows),'operations':len(ops),
        'precise_deltas_sha256':sha((JOB/'precise-deltas.json').read_bytes()),
        'input_locks_sha256':sha((JOB/'input-locks.json').read_bytes())},indent=2))

if __name__=='__main__':
    main()
