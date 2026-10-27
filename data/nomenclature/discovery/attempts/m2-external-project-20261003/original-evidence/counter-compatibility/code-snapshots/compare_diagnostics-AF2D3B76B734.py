"""Explain the bounded source-induced validator delta using standard pipeline."""
import collections
import json
import sys
from pathlib import Path
from unittest import mock
from candidate_loader import JOB, ROOT, install_write_guard

sys.dont_write_bytecode=True
sys.path.insert(0,str(ROOT))
install_write_guard()
from scripts import novel_pipeline as p

config=p.load_config()
_,_,lines,_=p.read_and_validate_baseline(config)
before_root=ROOT/'build/cli-construction/root-m1-merge-20261003-a/before'
patches=p.load_json(before_root/'data/editorial/patches.json')
original=p.load_json
def historical(path):
    return patches if path==ROOT/config['patches_path'] else original(path)
with mock.patch.object(p,'load_json',side_effect=historical):
    records,_=p.apply_patches(lines,config)
    old_corpus=p.segment_corpus(records,lines,config)
old_sha=p.sha256_bytes(('\r\n'.join(row.text for row in records)+'\r\n').encode('utf-8'))
old=p.validate_nomenclature(old_corpus,old_sha,receipt_path=before_root/'data/governance/task-receipts.tsv')
prior=p.load_json(p.M2_ACCIDENTAL_PREWRITE_CONTINUATION_PATH)['current_invalid_report']
assert old_sha==p.load_json(p.M2_ACCIDENTAL_PREWRITE_CONTINUATION_PATH)['critical_transition']['to_sha256']
assert len(old['errors'])==prior['error_count']
assert p.sha256_text('\n'.join(sorted(old['errors'])))==prior['sorted_errors_sha256']
assert old['chinese_projection_sha256']==prior['chinese_projection_sha256']
print('Historical diagnostic reproduced exactly',flush=True)
_,_,_,_,corpus,sha=p._current_corpus_for_assembly()
new=p.validate_nomenclature(corpus,sha)
old_errors=collections.Counter(old['errors']); new_errors=collections.Counter(new['errors'])
added=list((new_errors-old_errors).elements()); removed=list((old_errors-new_errors).elements())
result={'old_critical_sha256':old_sha,'new_critical_sha256':sha,
    'old_count':len(old['errors']),'old_sorted_errors_sha256':prior['sorted_errors_sha256'],
    'new_count':len(new['errors']),'new_sorted_errors_sha256':p.sha256_text('\n'.join(sorted(new['errors']))),
    'old_diagnostic_reproduced_exactly':True,'added_errors':sorted(added),'removed_errors':sorted(removed),
    'formal_inputs_changed':False,'corpus_pipeline':'read_and_validate_baseline -> apply_patches -> segment_corpus -> validate_nomenclature',
    'historical_inputs':'exact before patches and registry; unchanged M2 formal inputs, current standard validator'}
(JOB/'diagnostic-delta.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'old':result['old_count'],'new':result['new_count'],'added':len(added),'removed':len(removed)}),flush=True)
