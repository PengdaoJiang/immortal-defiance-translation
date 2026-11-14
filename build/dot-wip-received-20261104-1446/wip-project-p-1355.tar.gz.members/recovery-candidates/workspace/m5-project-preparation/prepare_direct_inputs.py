from pathlib import Path
import json,csv,hashlib,subprocess
repo=Path('.')
out=Path('[historical staging path omitted]')
def item(p,consumption):
 b=(repo/p).read_bytes(); return {'path':p,'sha256':hashlib.sha256(b).hexdigest().upper(),'bytes':len(b),'consumption':consumption}
packages=json.loads((repo/'data/editorial/translation-work-packages.json').read_text())['packages']
receipts={r['receipt_id']:r for r in csv.DictReader((repo/'data/governance/task-receipts.tsv').open(),delimiter='\t')}
selected=[]
for p in packages:
 r=receipts[p['m5']['producer_receipt_id']]; x=item(r['output_path'],'Complete effective package producer output read; literary conclusions and limits inherited, not fresh chapter audit.')
 assert x['sha256']==r['output_sha256'],p['scope_id']
 x.update({'scope_id':p['scope_id'],'producer_receipt':r}); selected.append(x)
substantive=[
'data/editorial/m5/local-20261028/v01-eight/volume-producer-dossier.md',
'data/editorial/m5/local-20261028/v03-180-184/volume-producer-dossier.md',
'data/editorial/m5/local-20261028/v04-366-373/volume-producer-dossier.md',
'data/editorial/m5/local-20261102/v11-1780-1784/volume-producer-dossier.md']
base='data/editorial/m5/local-20261102/v13-2072-2079/recovery-SU2073-2074/'
local=[base+p for p in [
'local-source-issues.json','receipt.md','2073-P4/producer-response.md','2073-C/counter-review-C3.md','2073-A/adjudication-A3.md','2073-A/local-reception-applicability.md','2073-A/p4-metadata-applicability.md',
'2074-P5/producer-response.md','2074-C/counter-review-C3.md','2074-A/adjudication-A2.md','2074-A/procedural-addendum-m5-local.md']]
local += ['data/alignment/batches/attempts/m1-v13-07-recovery-source-issues-20261104/2073-A/procedural-classification-addendum.md','data/alignment/batches/attempts/m1-v13-07-recovery-source-issues-20261104/2074-A/procedural-addendum-m5-local.md']
controls=['AGENTS.md','docs/workflow/translation-production.md','data/governance/schema.md','docs/editorial/codex-governance.md','docs/editorial/translation-style-guide.md','docs/editorial/taste-profile.md','data/editorial/translation-volume-plan.tsv','data/editorial/translation-work-packages.json']
manifest={
'purpose':'Unfrozen direct-input preparation for actual M5 PROJECT P; not a receipt, final subject, complete stage freeze or acceptance.',
'producer_task_id':'/root/prepare_full_draft_acceptance','stage':'M5','scope_id':'PROJECT','context_policy':'full-context',
'observed_head':subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo,text=True).strip(),
'selected_package_producers':selected,
'necessary_substantive_predecessors':[item(p,'Complete substantive producer reasoning read; selected thin successor qualifies only its changed scope.') for p in substantive],
'local_interpretation_reception':[item(p,'Read this selected effective responsibility or local reception record; inherit unchanged prior literary chain, not new source or whole-chapter adjudication.') for p in local],
'formal_targeted_content':[item('translation/en/units/SU-002073.json','Actual P0029/P0034 en and complete visible notes inspected, plus metadata/source binding; no new full-unit review.'),item('translation/en/units/SU-002074.json','Actual P0001 en and complete visible note inspected, plus metadata/source binding; no new full-unit review.')],
'contracts_and_control_inputs':[item(p,'Read for current M5 scope, editorial constraints, responsibility or package identity; no new acceptance conferred.') for p in controls],
'pending_stage_inputs':['Actual frozen data/editorial/m5-full-draft-snapshot.json and its target-tree/archive identities and M4 upstream evidence digest.','Determined governed payload of proposed data/editorial/full-draft-approval.json, including final notes.','Actual applicable native freeze/QA result and exact formal dossier/input-manifest target.'],
'limits':['All 2079 complete original draft units are inherited from true authors and selected lawful successors.','No claim of a new full-book bilingual reread, new M1-M4 acceptance, independent whole-book review, reader-edition note-rendering verification, or M6/M7 work.','SU2073/2074 source characters remain unresolved; complete accepted English/source-note presentations remain inseparable.','Receipt registry is consumed through selected current rows only; later receipt additions are not literary input drift.','The native stage snapshot is the only 2083-file tree inventory; this manifest does not duplicate the tree or recursively mirror upstream chains.']}
p=out/'direct-inputs-unfrozen.json'; p.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n'); print(json.dumps({'path':str(p),'bytes':p.stat().st_size,'selected_package_count':len(selected),'all_selected_receipt_outputs_match':True,'direct_file_count':len(selected)+len(substantive)+len(local)+len(controls)+2}))
