"""Temporary fixture: signed evidence view never masks physical drift/reappearance."""
import json,subprocess,sys,tempfile
from pathlib import Path
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H/'s5-candidate'));from scripts import novel_pipeline as p
source=H/'new-m1-fixture';ref=json.loads((source/'data/nomenclature/manifest.json').read_bytes())['screening_evidence'];doc=json.loads(subprocess.check_output(['git','-C',str(source),'show','d7fa510a98bc9661c2ae27bdaaa23b2d2ad6dba4:'+ref['path']]))
with tempfile.TemporaryDirectory(prefix='m2-screen-evidence-',dir=H) as tmp:
 root=Path(tmp)/'root';subprocess.run(['git','clone','--shared','--no-checkout','--quiet',str(source),str(root)],check=True);p.ROOT=p.Path(root);view=p._m2_exact_screening_evidence_view(doc)
 grouprefs={r['path']:r for group in doc['dispositions'] for r in group['evidence'] if isinstance(r,dict) and set(r)=={'path','sha256'}};logical=next(name for name in view[1].paths if name in grouprefs);ref=grouprefs[logical];path=root/logical;absent=set()
 read,verify=p._m2_screening_evidence_reader(None,'B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0',{},doc,None,input_count=0,item_count=0,evidence_view=view,evidence_absent=absent);read(ref);raw=view[1].read_bytes(logical);path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw)
 try:verify()
 except p.PipelineError:print('same-byte physical path reappearance rejected',flush=True)
 else:raise AssertionError('reappearance accepted')
 path.unlink();absent2=set();read2,verify2=p._m2_screening_evidence_reader(None,'B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0',{},doc,None,input_count=0,item_count=0,evidence_view=view,evidence_absent=absent2);read2(ref);path.symlink_to('[historical staging path omitted]')
 try:verify2()
 except p.PipelineError:print('broken-link logical path reappearance rejected',flush=True)
 else:raise AssertionError('broken-link reappearance accepted')
 path.unlink();path.write_bytes(b'drifted')
 try:p._m2_exact_screening_evidence(ref,view,set())
 except p.PipelineError:print('existing physical drift not masked by Git',flush=True)
 else:raise AssertionError('physical drift masked')
 print('temporary fixture only; no M2 acceptance',flush=True)
