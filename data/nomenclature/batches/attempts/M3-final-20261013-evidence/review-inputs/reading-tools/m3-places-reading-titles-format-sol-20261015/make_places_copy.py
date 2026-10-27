"""Bounded PLACES parameter compatibility for the frozen two-scope reader."""
from pathlib import Path
import difflib
JOB=Path(__file__).resolve().parent
ROOT=Path('.')
SOURCE=ROOT/'build/cli-construction/m3-next-reading-format-two-scopes-sol-20261013/job-01/prepare_reading.py'
assert not (JOB/'output-locks.json').exists()
original=SOURCE.read_text('utf8');s=original
start=s.index('SPECS = {');end=s.index('def file_ref',start)
s=s[:start]+"""from places_scope import prepare_scope, scoped_checks, PRODUCER, P_SHA
SPECS = {'PLACES': ('standard-package-places-v20', P_SHA)}
SCOPED_VIEWS = {}

"""+s[end:]
start=s.index('def scoped_checks(');end=s.index('def verify():',start)
s=s[:start]+s[end:]
start=s.index('    for scope, (version, expected) in SPECS.items():',s.index('def main():'))
end=s.index('        # Pure add()',start)
s=s[:start]+"""    for scope, (version, expected) in SPECS.items():
        (JOB / scope).mkdir(exist_ok=True)
        pref,p,prefix,archive_ref,sources,chains,technical,exceptions,scoped_views = prepare_scope(lock, read_object, file_ref)
        pp = pref['path']
        SCOPED_VIEWS.update(scoped_views)
        emit(scope+'/scoped-source-views.json', scoped_views)
"""+s[end:]
# Signed original P is the input, without waiting for formal archive installation.
s=s.replace('exact_unsigned_P','exact_signed_P')
s=s.replace("prefix = m['exact_signed_P']['path'].removesuffix('.producer.json')", "prefix = m['current_attachment_prefix']")
s=s.replace("view = {'exact_signed_P': pref,", "view = {'exact_signed_P': pref, 'current_attachment_prefix': prefix,")
s=s.replace("    for scope in SPECS:\n        m =", "    for scope in SPECS:\n        SCOPED_VIEWS.update(json.loads((JOB/scope/'scoped-source-views.json').read_bytes()))\n        for path,selected in SCOPED_VIEWS.items():\n            original_obj = original_read_object(path)\n            for row in selected['exact_original_records']:\n                assert at(original_obj,row['original_json_pointer']) == row['record']\n        m =")
# Keep the established exact-value/embedded-value reader and display format.
pos=s.index('def mechanical(value):')
s=s[:pos]+"""original_read_object = read_object
def read_object(path):
    key = str(path).replace('\\\\','/')
    return SCOPED_VIEWS[key] if key in SCOPED_VIEWS else original_read_object(path)

"""+s[pos:]
s=s.replace("value.startswith(('build/', 'data/', 'scripts/', 'C:/', 'C:\\\\', '/root/'))", "(value.startswith(('build/', 'data/', 'docs/', 'scripts/', 'C:/', 'C:\\\\', '/root/')) and bool(re.fullmatch(r'[^\\s|<>]+',value)))")
# No hard-coded historical identities or invented per-item counter-review rows.
s=s.replace("'original_complete_chain':chains[0], 'effective_local_successor_chains':chains[1:],", "'original_complete_chain':chains[0], 'effective_local_successor_chains':chains[1:],\n                'full_historical_A_row_exact':arows.get(item['item_id']),")
s=s.replace("        crows = {}\n", "        crows = {}\n        arows = {x['id']:x for x in read_object('data/nomenclature/batches/attempts/M3-places-20261011-delegated-final/item-form-adjudication.tsv')}\n")
s=s.replace("'status':'awaiting-real-C-and-exact-signed-P'", "'status':'unfilled mechanical predecessor bound to exact signed original P; awaiting real independent C'")
s=s.replace("'preparation_limit':'Unsigned-P format predecessor only; nulls are deliberate and do not form a valid completed C. Main task must match the actual P confirmation, metadata and exact bytes before dispatch. No receipt or signature is generated.'", "'reserved_receipts_only_exact':p['reserved_receipts_only'],\n            'inherited_records_asset':file_ref(JOB/scope/'inherited-records.jsonl'),\n            'preparation_limit':'Exact signed-original-P format predecessor only. All new C identity/reason/recommendation and actual receipt remain null. C6041/A6042 are existing reservations only; no allocation or signature is generated.'")
s=s.replace("'unsigned_P':True", "'signed_original_P':True")
s=s.replace('机械准备，P 未签；本稿没有任何 C 采用记录','机械准备，准确原P已签；本稿没有任何新 C 采用记录')
s=s.replace('Unsigned exact P cannot be dispatched as a signed P.','Accurate original signed P is bound; no C/A acceptance is implied.')
s=s.replace("'use':'Main task matches original P actual confirmation, exact signed file/hash and all metadata before real C dispatch. Unchanged item records/attachments may reuse this view; changed literary fields require only the actual difference plus its necessary full context. New confirmation reasoning must itself be read. No unsigned bytes become signed by this record.'", "'use':'Exact original signed P and its full confirmation are bound. No dependency on future formal installation. Changed literary bytes need their actual difference and necessary full context; old signatures do not approve future bytes.'")
s=s.replace("'exact_attachment_files':p['attachments'],", "'exact_attachment_files':p['attachments'],")
s=s.replace('field-context-S\\d{2}-\\d{3}', 'field-context-S\\d{2,}-\\d{3}')
# The existing field/empty-container reconstruction and formatting verification
# remain, and bounded source checks are supplied by places_scope.py.
(JOB/'prepare_places.py').write_text(s,'utf8',newline='')
(JOB/'places-reader-compatibility.diff').write_text(''.join(difflib.unified_diff(original.splitlines(True),s.splitlines(True),fromfile=SOURCE.relative_to(ROOT).as_posix(),tofile='prepare_places.py')),'utf8',newline='')
