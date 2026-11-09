"""Bounded V04 sole-outlet reception; default check-only, never stage or commit.

Run only after the real presentation successor A freezes and authenticated
entry.py prepare succeeds. This helper creates no literary judgment. Parent
/root/continue_m6_translation alone may request its explicit install mode.
"""
import argparse
import copy
import datetime
import json
import pathlib
import re
import subprocess
import sys

HOME = pathlib.Path(__file__).resolve().parent
REPO = HOME / 'latest-main'
sys.dont_write_bytecode = True
sys.path.insert(0, str(REPO / 'scripts/optimized_translation'))
import mainline_bridge as b
import v04_presentation as v
from entry import verify_pipeline

OUTLET = '/root/continue_m6_translation'
INDEX_SHA = '9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca'
CONTINUATION = 'docs/workflow/continuation-20260919.md'
INSTALLATION = 'data/editorial/m6/v04/installation-209-216-presentation-20261110.md'
TECH = 'data/editorial/m6/technical-20261106/v04-reception-20261110'
SUMMARY = re.compile(r'^本轮本地累计(?P<units>[0-9]+)单元、(?P<paragraphs>[0-9]+)源段(?P<middle>[^\n]*?)按全书120697源段计落稿覆盖(?P<percent>[0-9]+\.[0-9]+)%；实际(?P<en_changes>[0-9]+)处en改动、(?P<notes_additions>[0-9]+)处完整notes新增。', re.M)
PROTECTED = ('仙逆.txt','data/editorial/patches.json','data/source/history','data/alignment/status.tsv','data/editorial/translation-work-packages.json','data/editorial/m5-full-draft-snapshot.json','data/editorial/history/M5-full-draft.zip','data/editorial/full-draft-approval.json','data/editorial/bilingual-edit-approval.json','data/governance/task-receipts.tsv','translation/en/metadata.json','data/editorial/m6/metadata','scripts','schemas',v.OLD_A)


def git(*args):
    return subprocess.check_output(['git','-C',str(REPO),*args],env=b.safe_git_env(),stderr=subprocess.PIPE).decode().strip()


def pinned(path, digest):
    b.need(type(digest) is str and re.fullmatch(r'[0-9a-f]{64}',digest), 'external lowercase SHA256 required')
    raw=pathlib.Path(path).read_bytes()
    b.need(b.sha(raw)==digest,'externally pinned file changed: '+str(path))
    return raw,b.strict_json(raw)


def census(before, after, changes):
    """Whole-scope inverse proof, including missing/null/empty notes semantics."""
    b.need(list(before)==v.SCOPE and set(after)==set(v.SCOPE),'exact eight-unit census scope')
    en_count=span_properties=span_count=paragraphs=missing_notes=present_notes=0
    actual_en=set();actual_presentation=set()
    for path,old in before.items():
        new=after[path];reverse=copy.deepcopy(new)
        b.need(type(old.get('segments')) is list and type(new.get('segments')) is list and len(old['segments'])==len(new['segments']),'unchanged segment count')
        paragraphs+=len(old['segments'])
        for index,(left,right) in enumerate(zip(old['segments'],new['segments'])):
            if left['en']!=right['en']:
                actual_en.add((path,'/segments/%d/en'%index));en_count+=1;reverse['segments'][index]['en']=left['en']
            b.need(('notes'in left)==('notes'in right) and ('notes'not in left or b.canonical(left['notes'])==b.canonical(right['notes'])),'complete segment notes and presence unchanged')
            if 'notes'in left:present_notes+=1
            else:missing_notes+=1
            if 'presentation'in right or 'presentation'in left:
                b.need(path==v.UNIT_PATH and index in (37,42) and 'presentation'not in left and 'presentation'in right,'only two exact new presentation properties')
                actual_presentation.add((path,'/segments/%d/presentation'%index));span_properties+=1;span_count+=len(right['presentation']['spans']);del reverse['segments'][index]['presentation']
        b.need(b.canonical(reverse)==b.canonical(old),'only exact en and carrier deltas; titles/notes/source/status unchanged')
        b.need(old['status']==new['status']=='draft','no status promotion')
    expected_en={(row['path'],row['pointer']) for row in changes if row['field_kind']=='en'}
    expected_presentation={(row['path'],row['pointer']) for row in changes if row['field_kind']=='presentation'}
    b.need(actual_en==expected_en and actual_presentation==expected_presentation,'all and only selected operation pointers')
    b.need(en_count==13 and span_properties==2 and span_count==4 and paragraphs==703 and len(changes)==15,'13 en plus two properties/four runs over703 paragraphs')
    b.need(missing_notes==703 and present_notes==0,'all703 missing segment notes preserved')
    return {'scope_units':8,'scope_paragraphs':703,'en_changes':13,'unchanged_en_paragraphs':690,'presentation_properties':2,'italic_runs':4,'preserved_missing_segment_notes':703,'preserved_present_segment_notes':0,'unit_titles_notes_bindings_status_preserved':True}


def checked_totals(snapshot, totals, continuation_raw):
    required={'format','base_commit','units','paragraphs','en_changes','notes_additions','scope_previously_counted','continuation_evidence'}
    b.need(type(totals)is dict and set(totals)==required and totals['format']=='v04-reception-totals/v1' and totals['base_commit']==snapshot.commit,'exact current externally pinned totals contract')
    b.need(totals['scope_previously_counted'] is False,'V04 new coverage must not have been counted')
    for key in ('units','paragraphs','en_changes','notes_additions'):
        b.need(type(totals[key])is int and totals[key]>=0,'integer current totals')
    row=totals['continuation_evidence'];b.need(type(row)is dict and row.get('path')==CONTINUATION,'totals current summary source')
    snapshot.verify(row)
    b.need(snapshot.read(CONTINUATION)==continuation_raw,'current continuation bytes')
    text=continuation_raw.decode('utf-8');matches=list(SUMMARY.finditer(text));b.need(len(matches)==1,'one authoritative current cumulative summary')
    match=matches[0]
    for key in ('units','paragraphs','en_changes','notes_additions'):
        b.need(int(match[key])==totals[key],'totals disagree with current summary: '+key)
    result={key:totals[key]+amount for key,amount in [('units',8),('paragraphs',703),('en_changes',13),('notes_additions',0)]}
    prefix='本轮本地累计%d单元、%d源段%s按全书120697源段计落稿覆盖%.2f%%；实际%d处en改动、%d处完整notes新增。'%(result['units'],result['paragraphs'],match['middle'],100*result['paragraphs']/120697,result['en_changes'],result['notes_additions'])
    updated=text[:match.start()]+prefix+text[match.end():]
    return result,updated


def validate_qa(qa):
    """Reject JSON booleans/floats wherever completed QA reports a count."""
    b.need(type(qa)is dict and qa.get('valid') is True and qa.get('new_approval') is False and qa.get('validation_only') is True and qa.get('production_authorized') is False and qa.get('entry_authorized') is False and qa.get('errors')==[] and qa.get('warnings')==[],'completed scoped validation-only QA flags')
    for key,expected in [('calls',1),('translation_files',8),('candidate_source_anchors_checked',15)]:
        b.need(type(qa.get(key))is int and qa[key]==expected,'strict integer QA count: '+key)
    for key in ('source_selected_bytes','source_index_bytes'):
        b.need(type(qa.get(key))is int and qa[key]>0,'strict positive integer QA byte count: '+key)
    b.need(type(qa.get('status_counts'))is dict and set(qa['status_counts'])=={'draft'} and type(qa['status_counts']['draft'])is int and qa['status_counts']['draft']==8,'strict integer draft-file QA count')
    ids=[pathlib.PurePosixPath(path).stem for path in v.SCOPE]
    files=qa.get('files')
    b.need(qa.get('scope_units')==ids and type(files)is list and len(files)==8 and all(type(row)is dict for row in files),'exact eight-unit QA scope')
    b.need([row.get('source_unit_id')for row in files]==ids,'exact ordered QA file identities')
    for row in files:
        for key in ('segments','source_paragraphs_covered','source_paragraphs_total','nonempty_english_segments','empty_english_segments'):
            b.need(type(row.get(key))is int and row[key]>=0,'strict nonnegative integer file QA count: '+key)
        b.need(row.get('status')=='draft' and row.get('complete_source_coverage') is True and row.get('title_translated') is True,'complete draft QA file flags')
        b.need(row['empty_english_segments']==0 and row['segments']>0 and row['nonempty_english_segments']==row['source_paragraphs_covered']==row['source_paragraphs_total']==row['segments'],'complete nonempty exact file QA segment census')
    b.need(sum(row['segments']for row in files)==703,'exact703 source paragraphs in QA')


def preflight(args):
    b.need(args.formal_outlet==OUTLET,'only actual assigned sole parent outlet')
    b.need(type(args.expected_head)is str and b.OID.fullmatch(args.expected_head),'exact expected HEAD')
    b.need(git('rev-parse','HEAD')==args.expected_head,'stale formal HEAD; reprepare')
    b.need(not git('diff','--name-only') and not git('diff','--cached','--name-only'),'clean tracked/index prestate')
    output=pathlib.Path(args.output).resolve();folder=pathlib.Path(args.prepared).resolve()
    b.need(not output.exists() and not output.is_relative_to(REPO),'fresh external operation output only')
    b.need(not (REPO/INSTALLATION).exists() and not (REPO/TECH).exists(),'new installation/technical reception addresses; inspect prior outcome first')
    s=b.Snapshot(REPO,args.expected_head,HOME/'pinned-source-index-v2.json',INDEX_SHA)
    prepared_raw,prepared=pinned(folder/'PREPARED.json',args.prepared_sha256)
    qa_raw,qa=pinned(folder/'QA.json',args.qa_sha256)
    plan_raw,plan=pinned(folder/'plan-1.json',args.plan_sha256)
    totals_raw,totals=pinned(args.totals,args.totals_sha256)
    b.need(prepared['base_commit']==s.commit and prepared['plan_sha256']==[args.plan_sha256] and prepared['qa_sha256']==args.qa_sha256,'exact one prepared successor plan and QA')
    b.need(prepared.get('published') is False and prepared.get('literary_approval_added') is False and prepared.get('formal_writer_required') is True,'prepared-only evidence, not approval/publication')
    b.need(prepared.get('source_index_sha256')==INDEX_SHA and b.canonical(prepared['pipeline_code'])==b.canonical(verify_pipeline(s)),'same authenticated source index and actual complete pipeline code')
    validate_qa(qa)
    b.need(plan.get('format')=='exact-v04-presentation-successor-plan/v1' and plan['scope_units']==v.SCOPE and plan.get('new_approval') is False and plan.get('formal_installation') is False,'exact bounded witnessed successor plan')
    b.recheck_plan(s,plan,args.plan_sha256)
    arow=plan['adjudication'];b.need(arow['path']==b.safe_path(args.final_a_lock),'selected actual final A root');s.verify(arow)
    a=s.doc(arow['path']);candidate_row=a['candidate_plan'];s.verify(candidate_row)
    rebound,expected_payloads=v.bind_successor(s,s.doc(candidate_row['path']),candidate_row['sha256'],arow['path'],HOME/'pinned-source-index-v2.json',INDEX_SHA)
    b.need(b.canonical(rebound)==plan_raw,'same exact actual P/C/A, direct code/source/base evidence and final plan')
    payloads={}
    for path,identity in plan['target_outputs'].items():
        raw=(folder/'payloads'/path).read_bytes()
        b.need(v.identity(raw)=={key:identity[key]for key in ('bytes','sha256','git_blob')} and raw==expected_payloads[path],'all final payload bytes/hashes and exact bounded recomputation')
        payloads[path]=raw
    b.need(set(payloads)==set(expected_payloads) and len(payloads)==6,'six changed unit files only')
    before={path:s.doc(path)for path in v.SCOPE};after={path:b.strict_json(payloads.get(path,s.read(path)))for path in v.SCOPE}
    proof=census(before,after,plan['changes'])
    b.need(all(row['segments']==len(before[path]['segments']) for row,path in zip(qa['files'],v.SCOPE)),'QA per-unit counts match exact selected candidate')
    tree=prepared['tree'];b.need(type(tree)is str and b.OID.fullmatch(tree) and git('cat-file','-t',tree)=='tree','existing authenticated prepared tree object')
    b.need(set(git('diff-tree','--no-commit-id','--name-only','-r',s.commit,tree).splitlines())==set(payloads),'prepared tree changes only exact six target files')
    for path,raw in payloads.items():b.need(git('rev-parse',tree+':'+path)==v.identity(raw)['git_blob'],'prepared tree exact payload blobs')
    b.need(set(prepared['changed_paths'])==set(payloads),'prepared changed-path correspondence')
    totals_after,updated=checked_totals(s,totals,s.read(CONTINUATION))
    protected={path:git('rev-parse',s.commit+':'+path)for path in PROTECTED}
    # Exact direct originals stay protected; target bases alone are the write set.
    for row in plan['direct_inputs']:
        if row['path']not in payloads and row['path']!=CONTINUATION:protected[row['path']]=row['git_blob']
    b.need(all(not (REPO/path).is_symlink() and (REPO/path).read_bytes()==s.read(path)for path in v.SCOPE+[CONTINUATION]),'unchanged current scoped worktree bytes')
    s.unchanged_head()
    return {'snapshot':s,'folder':folder,'output':output,'prepared_raw':prepared_raw,'qa_raw':qa_raw,'plan_raw':plan_raw,'totals_raw':totals_raw,'prepared':prepared,'plan':plan,'A':a,'patches':payloads,'before':before,'after':after,'proof':proof,'protected':protected,'totals_before':{key:totals[key]for key in ('units','paragraphs','en_changes','notes_additions')},'totals_after':totals_after,'updated_continuation':updated}


def install(args,state):
    """Parent-only explicit operation. Existing writer rolls back on verification failure."""
    s=state['snapshot'];plan=state['plan'];a=state['A'];out=state['output']
    when=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
    proof={**state['proof'],'base_commit':s.commit,'actual_formal_outlet':OUTLET,'successor_role_ids':{key:a[key]for key in ('producer_task_id','counter_reviewer_task_id','adjudicator_task_id')},'successor_A':plan['adjudication'],'inherited_text_A':plan['inherited_text_adjudication'],'prepared_sha256':args.prepared_sha256,'QA_sha256':args.qa_sha256,'plan_sha256':args.plan_sha256,'totals_input_sha256':args.totals_sha256,'totals_before':state['totals_before'],'totals_after':state['totals_after'],'protected_git_objects':state['protected'],'new_whole_volume_or_M6_approval':False,'M7_started':False,'QA_calls_added_at_install':0,'native_presentation_projection':'unavailable; authoritative current Git domain bytes only','remote_write':False,'commit_by_helper':False,'operation_time_UTC':when}
    payloads={REPO/path:raw for path,raw in state['patches'].items()}
    for name,raw in [('PREPARED.json',state['prepared_raw']),('QA.json',state['qa_raw']),('plan.json',state['plan_raw']),('TOTALS_INPUT.json',state['totals_raw']),('INSTALLATION_CHECKS.json',b.canonical(proof))]:payloads[REPO/TECH/name]=raw
    roles='; '.join('%s `%s`'%(label,a[key])for label,key in [('P','producer_task_id'),('C','counter_reviewer_task_id'),('A','adjudicator_task_id')])
    record=('''# M6 TR-V04 SU209-216 exact local reception\n\nActual sole formal outlet `%s` receives the real four-use presentation successor and inherits the unchanged original whole-slice text A. Operation UTC: %s. Actual new roles: %s. New A root `%s`; inherited text A root `%s`. The installer does not produce or adjudicate literary conclusions.\n\nEight new units /703 source paragraphs; exact thirteen inherited en changes,690 en retained, and only two segment presentation properties containing the four exact U088 italic title uses. Six unit files changed. All703 missing segment notes remain missing; complete unit notes, eight titles, source/TID bindings and draft status remain unchanged. The old A retains its original bytes and historical C-P1 obligation; only the real new successor's witnessed disposition closes the four-use presentation requirement for this exact carrier and inspected offline review. Original C-R1 disposition and all source/naming/voice/disclosure limits are inherited, not rejudged or expanded.\n\nPreparation base `%s`; plan SHA256 `%s`. Exact scoped QA covers8 units/703 paragraphs once, with zero errors/warnings. Installation reuses the identical authenticated code/source/candidate, adds no QA, full-source admission, cold scan or native rebuild. Evidence at `../technical-20261106/v04-reception-20261110/`. The existing pipeline evidence-handoff and atomic file-set writer verify exact final bytes and roll back process failures; this is not a multi-file power-loss transaction. Parent retains responsibility for the subsequent local Git commit/version boundary.\n\nChecked cumulative totals: %d units/%d paragraphs/%d en changes -> %d units/%d paragraphs/%d en changes; existing %d complete-note addition unchanged. These current inputs were pinned against the exact current continuation summary; no V02/V03 progress is overwritten or guessed. Source, M5, receipt registry, work packages, metadata, prior P/C/A and all existing approvals remain unchanged. No new whole-volume/M6 approval or M7 start. TXT/JSONL remain plain projections; unsupported presentation is unavailable in the en-only native store and no native-current claim is made. No remote write.\n'''%(OUTLET,when,roles,plan['adjudication']['path'],v.OLD_A,s.commit,args.plan_sha256,state['totals_before']['units'],state['totals_before']['paragraphs'],state['totals_before']['en_changes'],state['totals_after']['units'],state['totals_after']['paragraphs'],state['totals_after']['en_changes'],state['totals_before']['notes_additions'])).encode()
    payloads[REPO/INSTALLATION]=record
    extra='\n%s V04 SU209-216 reception: actual sole outlet `%s` received successor A `%s`, installed exact13 inherited en changes and2 presentation properties/4 italic runs across8 units703 paragraphs.690 en retained. Current cumulative %d units/%d source paragraphs/%d en changes; existing notes additions unchanged. Four-use C-P1 closure is limited to that actual successor/carrier/offline visual evidence, with old text A byte-identical. No new volume/M6 approval or M7. En-only native presentation unavailable; no cold/rebuild or false current claim. Exact installation evidence: `%s`. No GitHub/Drive write; parent still owns the local commit.\n'%(when,OUTLET,plan['adjudication']['path'],state['totals_after']['units'],state['totals_after']['paragraphs'],state['totals_after']['en_changes'],INSTALLATION)
    payloads[REPO/CONTINUATION]=(state['updated_continuation']+extra).encode('utf-8')
    b.need(not git('diff','--name-only') and not git('diff','--cached','--name-only'),'clean prestate immediately before sole writer')
    b.recheck_plan(s,plan,args.plan_sha256)
    for path,old in state['before'].items():b.need(b.canonical(s.doc(path))==b.canonical(old) and (REPO/path).read_bytes()==s.read(path),'same exact scoped prestate')
    b.need((REPO/CONTINUATION).read_bytes()==s.read(CONTINUATION),'totals summary unchanged before writing')
    out.mkdir();(out/'INTENT.json').write_bytes(b.canonical({'base':s.commit,'checks':proof,'payloads':[{'path':path.relative_to(REPO).as_posix(),'bytes':len(raw),'sha256':b.sha(raw)}for path,raw in payloads.items()],'git_index_ref_or_commit_writes':False}))
    sys.path.insert(0,str(REPO));from scripts import novel_pipeline
    def verify():
        s.unchanged_head()
        b.need(not git('diff','--cached','--name-only'),'index remains untouched')
        for path,raw in payloads.items():b.need(path.read_bytes()==raw,'exact installed byte verification')
        for path in v.SCOPE:b.need(b.canonical(b.strict_json((REPO/path).read_bytes()))==b.canonical(state['after'][path]),'entire eight-unit verification')
        b.need(not git('diff','--name-only',s.commit,'--',*state['protected']),'all protected originals/source/M5/receipts/packages/metadata/code unchanged')
        actual=set(git('diff','--name-only').splitlines())
        b.need(actual==set(state['patches'])|{CONTINUATION},'no unexpected tracked changes')
        for path in (INSTALLATION,TECH):b.need((REPO/path).exists(),'success record/evidence present with payloads')
    handoff=novel_pipeline._prepare_install_evidence_handoff(payloads,None)
    novel_pipeline._install_with_evidence_handoff(payloads,verify=verify,handoff=handoff)
    result={'status':'PASS_EXACT_LOCAL_WORKTREE_RECEPTION_AWAITING_PARENT_COMMIT','base_commit':s.commit,'proof':proof,'changed_paths':[path.relative_to(REPO).as_posix()for path in payloads],'index_ref_commit_unchanged':True,'remote_write':False}
    (out/'RESULT.json').write_bytes(b.canonical(result));print(json.dumps(result))


def parser():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('expected-head','prepared','prepared-sha256','qa-sha256','plan-sha256','final-a-lock','totals','totals-sha256','output','formal-outlet'):p.add_argument('--'+name,required=True)
    p.add_argument('--mode',choices=['check','install'],default='check')
    return p


def main():
    args=parser().parse_args();state=preflight(args)
    if args.mode=='install':install(args,state)
    else:print(json.dumps({'status':'PASS_READ_ONLY_PREFLIGHT_NO_INSTALL','base_commit':args.expected_head,'proof':state['proof'],'totals_before':state['totals_before'],'totals_after':state['totals_after'],'actual_P_C_A':state['plan']['role_ids'],'no_worktree_index_ref_commit_or_native_write':True}))


if __name__=='__main__':main()
