"""Read-only verification entry for this bounded reading preparation."""
import sys
sys.dont_write_bytecode = True
from prepare_reading import verify, emit, JOB
verify()
if '--report' in sys.argv:
    assert not (JOB/'output-locks.json').exists(), 'Frozen output: verification is read-only.'
    import json
    qa = json.loads((JOB/'limited-qa.json').read_text('utf8'))
    emit('verification-report.json', {'mechanical_task_id':qa['mechanical_task_id'],
        'passed':True,'scopes':qa['scopes'],
        'checks':['all exact selected input bytes','complete pointer coverage including empty containers',
                  'every original leaf and embedded leaf equals its exact display mapping',
                  'all full string values displayed completely in bounded exact slices',
                  'every reading/context segment matches its declared bytes',
                  '96 current item hashes and full inherited chains map exactly',
                  'existing pipeline required keys and item membership',
                  'zero generated C judgments/signatures; C identity and verdicts null',
                  'complete BC rules and exact 1931/AA/source-return scopes'],
        'limit':'Mechanical QA only; no final P confirmation, literary reading/adoption, independent C/A or acceptance.'})
