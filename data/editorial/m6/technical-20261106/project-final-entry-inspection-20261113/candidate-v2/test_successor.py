"""Toy two-unit whole plus one-carrier successor, never actual V07 targets."""
import copy,json,unittest
from dataclasses import replace
import reuse_kernel as k

def raw(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
class Tests(unittest.TestCase):
 def setUp(self):
  self.ids=('SU-000873','SU-000874');self.old={f'translation/en/units/{u}.json':raw({'toy':u}) for u in self.ids}
  self.q={'valid':True,'errors':[],'translation_files':2,'status_counts':{'approved':2},'files':[{'source_unit_id':u,'status':'approved','complete_source_coverage':True,'empty_english_segments':0,'title_translated':True,'source_paragraphs_total':2,'source_paragraphs_covered':2} for u in self.ids]}
  self.base={'format':'reviewed-volume-reception-byte-set/v1','scope':{'scope_id':'TR-V07','kind':'volume','volume_id':'V07','source_unit_ids':list(self.ids)},'source_index':{'sha256':'a'*64},'pipeline_code':{'toy':'old'},'subject_sha256':'b'*64,'receipt_ids':['P','C','A'],'qa_calls':1,'qa_report_sha256':k.digest(raw(self.q)),'payloads':{p:{'bytes':len(v),'sha256':k.digest(v)} for p,v in self.old.items()}}
  self.bp=k.SelectedPins('TR-V07',k.digest(raw(self.base)),k.digest(raw(self.q)),'a'*64,raw({'toy':'old'}),self.ids,'b'*64,('P','C','A'))
  self.current=dict(self.old);self.path='translation/en/units/SU-000874.json';self.current[self.path]=b'{"toy":"revised"}'
  self.nq={'valid':True,'errors':[],'translation_files':1,'status_counts':{'approved':1},'files':[copy.deepcopy(self.q['files'][1])]}
  self.m={'format':'reviewed-approved-narrow-amendment-byte-set/v1','scope':copy.deepcopy(self.base['scope']),'source_index':{'sha256':'a'*64},'pipeline_code':{'toy':'new'},'base_subject_sha256':'b'*64,'subject_sha256':'c'*64,'retired_receipt_ids':['P','C','A'],'receipt_ids':['P2','C2','A2'],'inherited_whole_qa_sha256':self.bp.qa_sha256,'qa_report_sha256':k.digest(raw(self.nq)),'qa_calls':1,'amendment':{'source_unit_ids':['SU-000874']},'old_approved_target_identities':copy.deepcopy(self.base['payloads']),'payloads':{self.path:{'bytes':len(self.current[self.path]),'sha256':k.digest(self.current[self.path])},'data/editorial/translation-work-packages.json':{},'data/governance/task-receipts.tsv':{}}}
 def call(self):
  ap=k.SelectedPins('TR-V07',k.digest(raw(self.m)),k.digest(raw(self.nq)),'a'*64,raw({'toy':'new'}),self.ids,'c'*64,('P2','C2','A2'))
  return k.prepare_reuse(self.ids,[(self.bp,raw(self.base),raw(self.q))],self.current,source_index_sha256='a'*64,amendments={'TR-V07':(ap,raw(self.m),raw(self.nq))})
 def test_valid_single_qa_plus_inherited_whole(self):self.assertEqual(len(self.call()['files']),2)
 def test_untouched_unit_drift(self):
  self.current['translation/en/units/SU-000873.json']+=b' '
  with self.assertRaises(k.Rejected):self.call()
 def test_wrong_old_identity(self):
  self.m['old_approved_target_identities'][self.path]['sha256']='0'*64
  with self.assertRaises(k.Rejected):self.call()
 def test_does_not_claim_full_scope_qa(self):
  self.nq['translation_files']=2;self.nq['status_counts']={'approved':2};self.m['qa_report_sha256']=k.digest(raw(self.nq))
  with self.assertRaises(k.Rejected):self.call()
 def test_retirement_source_and_status(self):
  original=copy.deepcopy(self.m)
  for which in ('oldQA','status','retired','subject','source'):
   self.m=copy.deepcopy(original)
   if which=='oldQA':self.m['inherited_whole_qa_sha256']='0'*64
   if which=='status':self.m['payloads']['data/alignment/status.tsv']={}
   if which=='retired':self.m['retired_receipt_ids']=['wrong']*3
   if which=='subject':self.m['base_subject_sha256']='0'*64
   if which=='source':self.m['source_index']['sha256']='0'*64
   with self.assertRaises(k.Rejected):self.call()
if __name__=='__main__':unittest.main(verbosity=2)
