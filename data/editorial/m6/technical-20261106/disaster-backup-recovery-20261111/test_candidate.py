"""Tiny temporary Git fixtures only; never builds a production backup."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
import zipfile

spec=importlib.util.spec_from_file_location('candidate',Path(__file__).with_name('build_scoped_candidate.py'))
m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

class CandidateTests(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory(); self.root=Path(self.t.name); self.r=self.root/'repo'; self.r.mkdir()
        m.git(self.r,'init'); m.git(self.r,'config','user.name','Fixture'); m.git(self.r,'config','user.email','fixture@example.invalid')
        self.write('data/editorial/translation-work-packages.json',json.dumps({'packages':[{'scope_id':'TR-V01','m6':{'status':'approved'}},{'scope_id':'TR-META','m6':{'status':'approved'}}]}))
        self.write('data/editorial/bilingual-edit-approval.json','{"status":"not-started"}')
        self.write('data/editorial/delivery-gate.json','{"editorial_decisions":{"bilingual_edit_approved":false,"local_master_accepted":false}}')
        self.commit(); m.BASE=self.head(); m.PREV='fixture-drive'
        fs={n:b'fixture' for n in m.MEMBERS-{'CHECKPOINT.json'}}
        cp={'format':'scoped-m6-local-checkpoint/v1','local_head':m.BASE,'files':[{'path':n,'bytes':len(b),'sha256':m.sha(b)} for n,b in fs.items()]}
        fs['CHECKPOINT.json']=m.js(cp); self.prev=self.root/'previous.zip'
        with zipfile.ZipFile(self.prev,'w') as z:
            for n,b in fs.items(): z.writestr(n,b)
        m.PREVSHA=m.sha(self.prev.read_bytes())
        self.write('data/editorial/m6/fixture.txt','committed'); self.commit()
    def tearDown(self): self.t.cleanup()
    def write(self,path,text):
        p=self.r/path; p.parent.mkdir(parents=True,exist_ok=True); p.write_text(text)
    def commit(self): m.git(self.r,'add','.'); m.git(self.r,'commit','-m','fixture')
    def head(self): return m.git(self.r,'rev-parse','HEAD').decode().strip()
    def run_build(self,head=None): return m.build(self.r,head or self.head(),self.root/'out.zip',1,2,'Tiny fixture only.',self.prev)
    def test_exact_committed_bundle_and_wip_exclusion(self):
        h=self.head(); self.write('data/editorial/m6/fixture.txt','uncommitted'); self.write('secret.txt','untracked')
        result=self.run_build(h)
        self.assertEqual(result['current']['upload_status'],'not_uploaded')
        with zipfile.ZipFile(self.root/'out.zip') as z:
            self.assertEqual(set(z.namelist()),m.MEMBERS)
            manifest=json.loads(z.read('verification/committed-diff-manifest.json'))
            self.assertEqual(manifest[0]['sha256'],m.sha(b'committed'))
            bundle=self.root/'restore.bundle'; bundle.write_bytes(z.read('project.bundle'))
        recovered=self.root/'recovered'; m.git(self.root,'init',str(recovered))
        m.git(recovered,'fetch',str(self.r),m.BASE); m.git(recovered,'fetch',str(bundle),'HEAD')
        self.assertEqual(m.git(recovered,'show',h+':data/editorial/m6/fixture.txt'),b'committed')
        self.assertEqual(self.head(),h)
    def test_wrong_previous_hash(self):
        m.PREVSHA='0'*64
        with self.assertRaisesRegex(ValueError,'SHA'): self.run_build()
        self.assertFalse((self.root/'out.zip').exists())
    def test_full_sha_required(self):
        with self.assertRaisesRegex(ValueError,'immutable'): self.run_build('HEAD')
    def test_hidden_reverted_core_change(self):
        self.write('scripts/core.py','no'); self.commit(); m.git(self.r,'rm','scripts/core.py'); self.commit()
        with self.assertRaisesRegex(ValueError,'out-of-scope'): self.run_build()
    def test_thirteen_volume_boundary(self):
        self.write('data/editorial/translation-work-packages.json',json.dumps({'packages':[{'scope_id':f'TR-V{i:02}','m6':{'status':'approved'}} for i in range(1,14)]+[{'scope_id':'TR-META','m6':{'status':'approved'}}]})); self.commit()
        with self.assertRaisesRegex(ValueError,'final boundary'): self.run_build()
        self.assertFalse((self.root/'out.zip').exists())
    def test_object_size_cap(self):
        old=m.MAX_OBJECT; m.MAX_OBJECT=10
        try:
            with self.assertRaisesRegex(ValueError,'object-size'): self.run_build()
        finally: m.MAX_OBJECT=old
    def test_final_path_not_allowed(self):
        self.write('data/editorial/m6-bilingual-approved-snapshot.json','{}'); self.commit()
        with self.assertRaisesRegex(ValueError,'out-of-scope'): self.run_build()

if __name__=='__main__': unittest.main()
