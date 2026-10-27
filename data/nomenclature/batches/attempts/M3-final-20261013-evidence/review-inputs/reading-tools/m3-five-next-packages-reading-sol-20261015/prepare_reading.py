"""Reuse frozen two-scope reader in memory; only narrow scope/binding compatibility."""
import sys
sys.dont_write_bytecode=True
import difflib
from pathlib import Path
from five_scope import ROOT, JOB, READER, spec_data

original=(ROOT/READER).read_text('utf8');s=original
a=s.index('SPECS = {');b=s.index('def file_ref',a)
s=s[:a]+"from five_scope import prepare_scope, scoped_checks, inherit\nSPECS = {k:(v['version'],v['prepared_producer_sha256']) for k,v in __import__('five_scope').spec_data().items()}\n\n"+s[b:]
a=s.index('def scoped_checks(');b=s.index('def verify():',a);s=s[:a]+s[b:]
a=s.index('    for scope, (version, expected) in SPECS.items():',s.index('def main():'));b=s.index('        # Pure add()',a)
s=s[:a]+"""    for scope, (version, expected) in SPECS.items():
        (JOB / scope).mkdir(exist_ok=True)
        pref,p,prefix,archive_ref,sources,chains,technical,exceptions=prepare_scope(scope,lock,read_object,file_ref)
        pp=pref['path']
"""+s[b:]
a=s.index("        handoff = read_object(prefix+'/exact-P-scope-handoffs.jsonl')");b=s.index("        emit(scope+'/inherited-records.jsonl'",a)
s=s[:a]+"        inherited=inherit(scope,p,sources,chains,read_object)\n"+s[b:]
# Pure paths only: prose starting with a path must still be displayed.
s=s.replace("value.startswith(('build/', 'data/', 'scripts/', 'C:/', 'C:\\\\', '/root/'))", "(value.startswith(('build/', 'data/', 'docs/', 'scripts/', 'C:/', 'C:\\\\', '/root/')) and bool(re.fullmatch(r'[^\\s|<>]+',value)))")
s=s.replace('field-context-S\\d{2}-\\d{3}', 'field-context-S\\d{2,}-\\d{3}')
s=s.replace("'exact_attachment_files':p['attachments'],", "'exact_attachment_files':p['attachments'], 'complete_unsigned_metadata':{k:v for k,v in p.items() if k not in {'item_records','attachments'}},")
s=s.replace("'preparation_limit':'Unsigned-P", "'reserved_receipts_only_exact':p['reserved_receipts_only'],\n            'preparation_limit':'Unsigned-P")
s=s.replace("        (JOB/scope/'reading-index.md').write_text", """        lines += ['\\n原有效责任（不是当前 unsigned 签名）：\\n\\n', '|原P|原C|原A|准确处分来源|\\n|---|---|---|---|\\n']
        for chain in chains:
            lines.append('|'+chain['original_producer_task_id']+'|'+chain['original_counter_reviewer_task_id']+'|'+chain['original_adjudicator_task_id']+'|'+chain['disposition_source']+'|\\n')
        lines += ['\\n完整来源绑定见 [selected-source-bindings.json](selected-source-bindings.json)；逐项旧意见和当前用法关系见 [inherited-records.jsonl](inherited-records.jsonl)；字节等值见 [unchanged-equivalence.json](unchanged-equivalence.json)。新 C 的 [C-format-predecessor.json](C-format-predecessor.json) 全部新决定为空，不能当成完成稿。\\n']
        (JOB/scope/'reading-index.md').write_text""")
# Original frozen walker has unescaped pointer keys; existing data use slash
# keys only inside JSON content strings. Preserve original pointer convention.
env={'__file__':str(JOB/'prepare_reading.py'),'__name__':'five_reader'}
exec(compile(s,str(ROOT/READER),'exec'),env)
globals().update({k:v for k,v in env.items() if k not in {'__name__','__file__'}})
if __name__=='__main__':
 if not (JOB/'output-locks.json').exists() and '--verify' not in sys.argv:
  (JOB/'reader-compatibility.diff').write_text(''.join(difflib.unified_diff(original.splitlines(True),s.splitlines(True),fromfile=READER,tofile='invocation-local in-memory reader')),'utf8',newline='')
 env['main']()
