import json,time,tempfile
from pathlib import Path
import test_system_store as fixtures
from edition_outlet import EditionOutlet
from session import Session
from test_edition_many import concurrent_trial
f=fixtures.SystemTests();f.setUp()
try:
 e=f.e;root=Path(f.t.name);o=EditionOutlet.create(root/'edition');Session(e,True).install_isolated(o,expected_edition=None);names=['UNACCEPTED/master.en.txt','UNACCEPTED/dictionary/terms.tsv']
 t=time.perf_counter()
 for _ in range(20):bundle=o.read_many(names,inspect_draft=True)
 elapsed=time.perf_counter()-t
 report={'scope':'small synthetic concurrent process experiment on the current platform, not large-book contention SLA','twenty_bundle_reads_seconds':elapsed,'mean_bundle_read_seconds':elapsed/20,'bundle_returned_bytes':sum(map(len,bundle['members'].values())),'concurrency':concurrent_trial(e,o,f.plan(),root)}
 Path('read-many-results.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8');print(json.dumps(report,indent=2))
finally:f.tearDown()
