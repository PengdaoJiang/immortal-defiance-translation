import hashlib
import json
import subprocess
import tempfile
import unittest
from dataclasses import dataclass, asdict
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from scripts import novel_pipeline as p
from scripts import editorial_delta as editorial

@dataclass
class Row:
    key: str

class ExplicitProjectionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        subprocess.run(['git','init','-q',str(self.root)],check=True)
        old=SimpleNamespace(paragraphs=[Row('old')],units=[Row('unit')])
        self.old=old; self.current=SimpleNamespace(paragraphs=[Row('new')],units=[Row('unit')])
        self.refs={}
        for logical, attr in [('build/manifests/paragraphs.jsonl','paragraphs'),('build/manifests/source-units.jsonl','units')]:
            original='data/source/history/'+Path(logical).name
            raw=''.join(json.dumps(asdict(x),ensure_ascii=False)+'\n' for x in getattr(old,attr)).encode()
            target=self.root/original;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw)
            self.refs[logical]={'path':original,'sha256':hashlib.sha256(raw).hexdigest().upper()}
            current=self.root/logical;current.parent.mkdir(parents=True,exist_ok=True)
            current.write_text(''.join(json.dumps(asdict(x),ensure_ascii=False)+'\n' for x in getattr(self.current,attr)),encoding='utf-8')
        subprocess.run(['git','-C',str(self.root),'add','data'],check=True)
        subprocess.run(['git','-C',str(self.root),'-c','user.name=Test','-c','user.email=test@example.invalid','commit','-qm','fixture'],check=True)
        oid=subprocess.check_output(['git','-C',str(self.root),'rev-parse','HEAD'],text=True).strip()
        self.view=editorial.GitPinnedEditorialView(self.root,[dict(v,storage_path=v['path']) for v in self.refs.values()],commit_oid=oid)
        self.patch=patch.object(p,'ROOT',p.Path(self.root));self.patch.start()
    def tearDown(self):
        self.patch.stop();self.tmp.cleanup()
    def verify(self,**kw):
        return p._m2_source_generated_metadata(self.old,self.current,evidence_view=self.view,metadata_refs=kw.get('refs',self.refs))
    def test_git_originals_not_critical_siblings(self):
        result=self.verify()
        self.assertEqual([x['sha256'] for x in result],[self.refs[x['logical']]['sha256'] for x in result])
        self.assertFalse((self.root/'build/zh-critical.txt').exists())
    def test_wrong_signed_hash_is_rejected(self):
        refs={k:dict(v) for k,v in self.refs.items()};refs[next(iter(refs))]['sha256']='0'*64
        with self.assertRaises(p.PipelineError):self.verify(refs=refs)
    def test_missing_or_extra_metadata_ref_rejected(self):
        refs=dict(self.refs);refs.pop(next(iter(refs)))
        with self.assertRaises(p.PipelineError):self.verify(refs=refs)
    def test_current_metadata_extra_row_rejected(self):
        path=self.root/'build/manifests/paragraphs.jsonl';path.write_bytes(path.read_bytes()+b'{}\n')
        with self.assertRaises(p.PipelineError):self.verify()
    def test_different_root_view_rejected(self):
        with tempfile.TemporaryDirectory() as other:
            with patch.object(p,'ROOT',p.Path(other)):
                with self.assertRaises(p.PipelineError):self.verify()
    def test_predecessor_rejects_callback_in_place_of_pinned_view(self):
        with self.assertRaises(p.PipelineError):
            p._m2_source_predecessor_corpus(None,'x',{},({}, {}, {}),prior_critical_sha256='y',evidence_view=lambda *_: b'')

if __name__ == '__main__':unittest.main()
