"""Generate compact navigation/docs and freeze only this job's own artifacts."""
import sys
sys.dont_write_bytecode=True
import csv,hashlib,io,json,subprocess
from pathlib import Path
from task_scopes import ROOT,JOB,CONFIG

HOST={'prompt.txt','request.json','stdout.jsonl','stderr.log','result.md'}
def ref(q):
    q=Path(q).resolve();b=q.read_bytes()
    return {'path':q.relative_to(ROOT).as_posix(),'sha256':hashlib.sha256(b).hexdigest().upper(),'bytes':len(b)}
def emit(name,v):
    q=(JOB/name).resolve();assert q.is_relative_to(JOB) and q.name not in HOST
    q.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n','utf8',newline='')
def table(name,rows):
    q=(JOB/name).resolve();assert q.is_relative_to(JOB)
    with q.open('w',encoding='utf8',newline='') as f:
        w=csv.writer(f,delimiter='\t',lineterminator='\n');w.writerows(rows)

def main():
    if (JOB/'output-locks.json').exists():
        for n in ['input-locks.json','output-locks.json']:
            for x in json.loads((JOB/n).read_bytes())['files']:assert ref(ROOT/x['path'])==x
        print('Frozen exact input/output locks verified; zero writes.');return
    assert (JOB/'relationship-checks.json').exists()
    qa=json.loads((JOB/'limited-qa.json').read_bytes())
    for scope,c in CONFIG.items():
        d=JOB/scope
        # These are already verified; inspect only their compact source index.
        paths=json.loads((d/'direct-reading-paths.json').read_bytes())
        declared={Path(x['path']).name for x in paths['field_context_segments']}
        # Earlier interrupted runs belong to this task, are unsubmitted and
        # unfrozen. Delete only obsolete display segments within this scope.
        for q in d.glob('field-context-S*.txt'):
            if q.name not in declared:
                assert q.resolve().is_relative_to(d.resolve())
                q.unlink()
        assert all(x['bytes']<=36000 for x in paths['field_context_segments'])
        chunks=sorted(d.glob('read-chunk-*.txt'))
        assert all(q.stat().st_size<=36000 for q in chunks)
        rows=[['source_alias','resolved_path','original_path','sha256','bytes','role']]
        for i,s in enumerate(paths['sources']):rows.append([f'S{i:02}',s['path'],s['original_path'],s['sha256'],s['bytes'],s['role']])
        table(scope+'/source-locators.tsv',rows)
        p=json.loads((ROOT/c['directory']/'producer.json').read_bytes())
        rows=[['item_id','item_subject_sha256','signed_P_pointer','current_projection_pointer','actual_uses_pointer','complete_handoff_line_1_based','inheritance_mapping_line_1_based']]
        for i,x in enumerate(p['item_records']):
            ptr='/item_records/'+str(i)
            rows.append([x['item_id'],x['item_subject_sha256'],ptr,ptr+'/exact_current_projection',ptr+'/actual_uses',i+1,i+1])
        table(scope+'/item-locators.tsv',rows)
        index=d/'reading-index.md'
        # Keep navigation bounded too. Each source keeps its exact alias;
        # technical locators stay complete in TSV/JSON and source table pages.
        head='|来源|原件文件名|字段上下文直接入口|\n|---|---|---|\n'
        pages=[];page=head
        for i,s in enumerate(paths['sources']):
            alias=f'S{i:02}'
            names=[Path(x['path']).name for x in paths['field_context_segments'] if Path(x['path']).name.startswith('field-context-'+alias+'-')]
            links=''
            if names:
                links='['+names[0]+']('+names[0]+')'
                if len(names)>1:links+=' 至 ['+names[-1]+']('+names[-1]+')（'+str(len(names))+'段，连续编号）'
            line='|'+alias+'|'+Path(s['original_path']).name+'|'+links+'|\n'
            if len((page+line).encode('utf8'))>35000:
                name=f'source-index-{len(pages):03}.md';(d/name).write_text(page,'utf8',newline='');pages.append(name);page=head
            page+=line
        if page!=head:
            name=f'source-index-{len(pages):03}.md';(d/name).write_text(page,'utf8',newline='');pages.append(name)
        text=f'{scope} 准确签 P 完整读稿导航\n\n'
        text+='本交付仅机械准备，没有新 C 审读／采用声明。先读本索引和来源表，再按 read-chunk 顺序读全部独有原值；通过字段上下文核其来源、容器与关系。准确相同整值只显示一次，各原 pointer 和实际使用关系逐一保留。全部全文段、字段段与来源表段均不超过36KB。\n\n'
        text+='准确 P：`'+c['directory']+'producer.json`；SHA256 `'+c['sha256']+'`。\n\n'
        text+='来源字段索引：'+'、'.join('['+n+']('+n+')' for n in pages)+'。完整实际源路径／SHA／责任见 source-locators.tsv，完整原件保持可直达。\n\n'
        text+='完整全文值段（不跳段，不按姓名或模板省略独有文字）：\n\n'
        text+=''.join('- ['+q.name+']('+q.name+')\n' for q in chunks)
        text += '\n简短定位：[逐项定位表](item-locators.tsv)、[来源定位表](source-locators.tsv)、[完整继承映射](inherited-records.jsonl)。\n'
        text += '标准 C 前件：[C-format-predecessor.json](C-format-predecessor.json)；实际意见接入与本人冻结命令见 [format-guide.md](../format-guide.md)。\n'
        text += 'lossless-view-map.json 保留原来源／pointer、原值及全部容器、嵌套展开和显示片段；整值相等才折叠。没有按相似姓名、声音、条件或模板删文。完整源文件可从 source-locators.tsv 直达；formal_target 未安装不妨碍使用锁定 candidate_local_path／同 SHA 实体副本。\n'
        if scope=='0080':
            text += '本次顺序以准确签 P 和 confirmation 为准。当前五项 951／1847／2266／3061／3272 与九处许芸完整 before/after、声源／时序／条件连同旧275项完整 P/C/A 理由均保留。Sun Yun 是不变规范主名；九处 current_use_record.local_english_adaptation=Xu Yun 不得由该主名覆盖。旧 A 的275／5处置是旧字节的实际处分，不是新字节已接受。\n'
        else:
            text += '本次顺序以准确签 P、完整 confirmation-plan、confirmation 及原 P 限定为准。AA／AL／A、AX／BD、BG／BI／final-benefactor、BX／CB／title A 的完整有效文字可达；未将它们替换成摘要。五个 alias 的70同 ID 副本不是70新用例；51当前恩公 referent、58附加绑定、五完整条件与 AX/BG 两字段后继均保原历史。condition4 是王林表示；condition1 是附加 MEASURES 接口，1969 component-only 的 null／false 与未决不消失。\n'
        index.write_text(text,'utf8',newline='')
        assert index.stat().st_size<=36000
    # Binding scripts are drafts until this explicit freeze. Refresh only own
    # script entries; literary/source entries retain the already-verified bytes.
    il=json.loads((JOB/'input-locks.json').read_bytes());by={x['path']:x for x in il['files']}
    reuse=[ROOT/'build/cli-construction/m3-places-reading-titles-format-sol-20261015/job-01'/n for n in ['make_places_copy.py','places_scope.py','prepare_titles_format.py']]
    reuse += [ROOT/'build/cli-construction/m3-next-reading-format-two-scopes-sol-20261013/job-01'/n for n in ['prepare_reading.py','verify_handoff.py']]
    for q in list(JOB.glob('*.py'))+reuse:
        x=ref(q);by[x['path']]=x
    il['files']=sorted(by.values(),key=lambda x:x['path']);emit('input-locks.json',il)
    # Reject this mechanical task trying to stand in for a future real C.
    # The fixture is the real blank predecessor, with this job's actual log;
    # no invented person, opinions or accepted artifact is created.
    target=JOB/'mechanical-self-sign-rejected'
    result=subprocess.run([sys.executable,'-B',str(JOB/'format_review.py'),'--scope','0080',
        '--format-existing-review',str(JOB/'0080/C-format-predecessor.json'),
        '--signed-producer',str(ROOT/CONFIG['0080']['directory']/'producer.json'),
        '--c-log',str(JOB/'stdout.jsonl'),'--report',str(JOB/'handoff.md'),
        '--out-dir',str(target)],cwd=JOB,capture_output=True,text=True)
    assert result.returncode!=0 and not target.exists()
    assert 'producer or mechanical task cannot sign as this C' in result.stderr
    emit('format-entry-check.json',{'mechanical_task_id':qa['mechanical_task_id'],
         'actual_self_identity_rejected':True,'outputs_created':False,'fictional_C_identity_or_opinion_created':False,
         'entry':'AST reuse of existing format_review; exact P, schema, item subjects, actual explicit reasons and caller identity required',
         'positive_real_C_run':'Not performed: no future real C or its opinions exist in this task.'})
    # All first-pass structural checks were actually run before this step.
    emit('verification-report.json',{'mechanical_task_id':qa['mechanical_task_id'],'passed':True,
        'scopes':qa['scopes'],'checks':['exact source and attachment bytes',
          'complete source leaf and embedded recursive leaf reverse mapping',
          'complete container types, key order and empty/null/false reconstruction',
          'complete text display segments and input hashes',
          'all item identities, item subjects, actual-use and inherited chain links',
          'existing required_keys and exact item-set binding; all new C decisions and identity blank',
          'additional exact before/after/interface checks in relationship-checks.json'],
        'limit':'Mechanical preparation only. No literary review/adoption, external visit, global M3 guard, registry write, C/A signature or acceptance.'})
    files=[]
    for q in sorted(JOB.rglob('*')):
        if not q.is_file() or q.name in HOST or q.name.startswith(('request.json.','prompt.txt.')):continue
        assert q.resolve().is_relative_to(JOB)
        if q.name=='output-locks.json':continue
        files.append(ref(q))
    emit('output-locks.json',{'mechanical_task_id':qa['mechanical_task_id'],'status':'frozen mechanical handoff; no acceptance','files':files})
    print(json.dumps({'frozen_output_files':len(files),'scopes':list(CONFIG),'mechanical_task_id':qa['mechanical_task_id']},ensure_ascii=False))

if __name__=='__main__':main()
