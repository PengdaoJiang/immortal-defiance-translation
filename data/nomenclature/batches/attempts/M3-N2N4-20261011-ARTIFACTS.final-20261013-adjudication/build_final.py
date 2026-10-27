"""Package this adjudicator's already-authored decisions; no literary inference."""
import csv, io, json, pathlib
from review_reader import ROOT, JOB, PP, CP
if (JOB/'output-locks.json').exists():raise SystemExit('Frozen output exists; do not rewrite this adjudication.')
def load(p):return json.loads((ROOT/p).read_text(encoding='utf-8-sig'))
def dump(n,x):(JOB/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
p=load(PP);c=load(CP+'counter-review.json')
aid='01a13484-7f6b-74d1-bffc-193e7e813594'
notes={}
for r in csv.DictReader((JOB/'a-notes.tsv').read_text(encoding='utf-8-sig').splitlines(),delimiter='\t'):
    notes[r['item_id']]={'disposition':r['disposition'],'reason':r['reason']}
for fn in ('notes-052-136.txt','notes-137-236.txt','notes-237-315.txt'):
    for line in (JOB/fn).read_text(encoding='utf-8-sig').splitlines():
        num,reason=line.split('\t',1);iid=f'NOM-{int(num):06d}'
        assert iid not in notes
        is_rework=reason.startswith('REWORK')
        reason=reason.removeprefix('REWORK').lstrip(' :：')
        notes[iid]={'disposition':'rework-required' if is_rework else 'accepted','reason':reason}
assert len(notes)==316
findings=[
 {'finding_id':'A-F01','counter_finding_id':'C-F01','item_id':'NOM-000068','disposition':'adopt-counter-finding-rework-required','current_pointers':['/item_records/5/exact_current_projection/english_precedents/1','/item_records/5/exact_current_projection/english_precedents/0/locator','/item_records/5/exact_current_projection/linked_sources/1/notes'],'reason':'LOC源只获准支持拼音，不能证明jade tablet；当前attested/verified语义外证关系无据。Warwick当前定位也没有承接BR已核的印本89–91/PDF91–93、图PDF92续93。','minimal_same_producer_rework':'解除或准确降格ENPR-000101的不实外证关系；ENPR-000100.locator和Warwick当前notes承上述既有定位。不换来源、不新查全文；准确新字节另经C/A。','retained':'jade slip主名、信息及储物的本书用法、已接受中文及原访问历史。','authoritative_reasoning':'adjudication.md#A-F01'},
 {'finding_id':'A-F02','counter_finding_id':'C-F02','item_id':'NOM-000753','disposition':'adopt-counter-finding-rework-required','current_pointers':['/item_records/64/exact_current_projection/promotion/owner_rows/0/first_source_unit','/item_records/64/exact_current_projection/promotion/owner_rows/0/description'],'reason':'786血化虚幻长剑已被捏散成雾；1276破峰所得掌大血剑为本项的有效实物锚。本人读两个连续窗口，没有同物依据；不能用blood sword同形造成持有史。','minimal_same_producer_rework':'仅使ENT-0315当前first_source_unit/description承SU-001276及P0026与AY有效后揭，去掉786错误实物起点。','retained':'blood sword / 明确后揭Blood-Bane Sword；1652、1653各自有效边界；旧历史和中文接受结果。','authoritative_reasoning':'adjudication.md#A-F02'},
 {'finding_id':'A-F03','counter_finding_id':'C-F03','item_id':'NOM-002290','disposition':'adopt-counter-finding-rework-required','current_pointers':['/item_records/192/exact_current_projection/promotion/owner_rows/0/description'],'reason':'772漩外在白发者向清水质问中；780白凡于九大封印之上布阵在炎雷子叙旧中。owner仍写清水两次说明并拼空间，与已生效中文后继冲突。','minimal_same_producer_rework':'仅重写ENT-1237当前description，保两声源、时点、外/上及条件；不强判同件或异件、不改已接受中文。','retained':'Sealing Vortex、当前item.notes及DS/DY/final A、A06/A07有效局部附件和旧锁史。','authoritative_reasoning':'adjudication.md#A-F03'}
]
items=[]
for pr,cr in zip(p['item_records'],c['item_reviews']):
    iid=pr['item_id'];n=notes[iid]
    x={'item_id':iid,'item_subject_sha256':pr['item_subject_sha256'],'disposition':n['disposition'],'selected_rendering_id':pr['selected_rendering_id'],'reason':n['reason'],'counter_review_disposition':'adopt-recommendation-and-bounded-reasoning','scope':'Exact current item/N2/N3/N4, forms and applicable actual-use chain; historical alternatives and source limits retain their explicit dispositions.','finding_ids':[f['finding_id'] for f in findings if f['item_id']==iid]}
    if iid=='NOM-002451':
        x['counter_review_disposition']='adopt-current-item-recommendation-limit-one-counter-sentence'
        x['counter_reason_limit']='C末句不把99错误移给符境剑不能否定1140有效Ninety-Nine Fujing Swords；两组各自数目保留，不并物，不产生第四finding。'
    if x['disposition']=='rework-required':x['selected_rendering_boundary']='Current selected English form may be retained; selected ID is recorded for exact binding and does not approve the defective current item subject or future replacement bytes.'
    items.append(x)
assert sum(x['disposition']=='rework-required' for x in items)==3
a={'schema_version':1,'dossier_type':'m3-n2-n4-naming-adjudication','stage':'M3','batch_id':p['batch_id'],'producer_receipt_id':'RCP-20261013-6016','review_receipt_id':'RCP-20261013-6017','review_output_sha256':'9D1B616955DCC6AD743E38B0FDB6B8EF22DAA0F9161D8639673EC49C9BD277AF','subject_sha256':p['subject_sha256'],'disposition':'rework-required','item_adjudications':items,'adjudicator_task_id':aid,'producer_task_id':p['producer_task_id'],'counter_reviewer_task_id':c['counter_reviewer_task_id'],'producer_output_sha256':'E17D2F151A291AC4D15029E323C40CEB5ADC2771521BAE037C4D56F9312952B8','input_manifest_sha256':p['input_manifest_sha256'],'adjudication_receipt_id_reserved_only':'RCP-20261013-6018','context_policy':'full-context','model':'gpt-6-astra','effort':'xhigh','attempt_status':'closed-rework-required','disposition_counts':{'accepted':313,'rework-required':3,'unresolved':0},'findings':findings,'closure':'Close exact E17D P / 9D1B C attempt as rework-required. Same original P to submit only the three specific current-field successors; unaffected valid adjudications remain inherited. No conditional acceptance and no signature on future bytes.','acceptance_boundary':'313 item literary dispositions do not confer formal batch/M3 acceptance or authorize installation of the defective old candidate. Receipt IDs remain reservations.','reading_boundary_path':'reading-boundary.md','readable_adjudication_path':'adjudication.md','item_opinions_path':'item-opinions.tsv','identity_path':'identity.json','qa_path':'qa.json','formal_registry_written':False,'future_bytes_accepted':False}
dump('adjudication.json',a);dump('findings.json',{'adjudicator_task_id':aid,'producer_output_sha256':a['producer_output_sha256'],'review_output_sha256':a['review_output_sha256'],'findings':findings})
s=io.StringIO(newline='');w=csv.writer(s,delimiter='\t',lineterminator='\n');w.writerow(['item_id','zh_form','item_subject_sha256','selected_rendering_id','disposition','counter_disposition','reason','finding_ids'])
for pr,x in zip(p['item_records'],items):w.writerow([x['item_id'],pr['exact_current_projection']['item']['zh_form'],x['item_subject_sha256'],x['selected_rendering_id'],x['disposition'],x['counter_review_disposition'],x['reason'],';'.join(x['finding_ids'])])
(JOB/'item-opinions.tsv').write_text(s.getvalue(),encoding='utf-8')
print(json.dumps({'items':len(items),'accepted':313,'rework_required':3,'author':aid}))
