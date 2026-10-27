"""Serialize this task's completed readings and editorial decisions.

This is not a validator or a classifier: its dispositions come from the authored
interface-decisions.json and the nine completed reading batches. It cannot be
used against a changed producer/report. The verification script is separate.
No new source claim, receipt, adjudication, or stage acceptance is generated.
"""
from inspect_review import *

P='data/nomenclature/discovery/m2-external-project-20261004.producer.json'
PH='9997E9A82429F59FAB12F58B9B78E06B1353196927ED362A361AFDD0AE816BC4'
VH='5EB9BCD5F7BDB6E8A3CE05C571E202A55D2BD064BCFBA55F232D21A01A4D4B0B'
TASK='01a105f1-b039-72b0-9eb6-d05cacd23d40'
def lock(path):
    path=Path(path)
    return {'path':path.relative_to(ROOT).as_posix(),'sha256':digest(path)}
def extract_scope(scope):
    lines=(ROOT/scope['artifact']['path']).read_text('utf-8-sig').splitlines()
    return '\n'.join(lines[scope['start_line']-1:scope['end_line']])
def literary_column(quote):
    # Display the exact judgment column of rows actually read, not an inference.
    if '\n' not in quote and quote.startswith('|'):
        cells=[x.strip() for x in quote.strip().strip('|').split('|')]
        if len(cells)>=4:
            return cells[-1]
    return quote

def main():
    assert digest(ROOT/P)==PH and digest(CAND/'validation.json')==VH
    dec=js(JOB/'interface-decisions.json')
    assert dec['task_id']==TASK
    approved_batches=dec['editorial_batch_dispositions_after_reading']
    def batch(g):
        for b in approved_batches:
            if g['group_id'].startswith('M2-SCREEN-'+b+'-'):return b
        return 'OTHER_IDENTITY'
    counts=collections.Counter(batch(GROUPS[gid]) for gid in REQUIRED)
    assert counts==collections.Counter({k:v['required_read'] for k,v in approved_batches.items()})
    name106={r['item_id']:r for r in rows(NAMEC/'name-fields-after.tsv')}
    name_lines={}
    for line_no,line in enumerate((NAMEC/'item-reviews.md').read_text('utf-8-sig').splitlines(),1):
        m=re.match(r'\| (NAME-\d+) / (NOM-\d+) /',line)
        if m:name_lines[m[2]]={'name_analysis_id':m[1],'line':line_no,'text':line,'reason':line.split('|')[3].strip()}
    assert len(name_lines)==106
    tp_path=ROOT/'build/cli-construction/resume-m2-tp96-counter-20261004-i/job-01/checked-inputs.md'
    tp_lines={}
    for line_no,line in enumerate(tp_path.read_text('utf-8-sig').splitlines(),1):
        m=re.match(r'\| (TP-\d+) \|',line)
        if m:tp_lines[m[1]]={'line':line_no,'text':line}
    current_names=collections.defaultdict(list)
    for r in TABLES['name-analysis']:
        if r['status']!='superseded':current_names[r['item_id']].append(r)
    judgments=[]; reading=[]
    for gid in sorted(REQUIRED|{'M2-SCREEN-M329-0310'}):
        g=GROUPS[gid]; input_id=g['input_ids'][0]
        iid=input_id[5:] if input_id.startswith('item:') else None
        chain=g.get('inherited_chain',{})
        scopes=[m['reviewed_scope'] for m in chain.get('members',[]) if m.get('reviewed_scope')]
        quotes=[extract_scope(s) for s in scopes]
        specific=[]
        if iid in dec['item_decisions']:specific.append(dec['item_decisions'][iid])
        if input_id in dec['tp_decisions']:specific.append(dec['tp_decisions'][input_id])
        # A TP input may also attach a currently selected NOM; apply the local
        # correction to that actual selected target, without adding checked IDs.
        for item_id in g.get('item_ids',[]):
            if item_id!=iid and item_id in dec['item_decisions']:
                specific.append('本输入实际挂接对象'+item_id+'：'+dec['item_decisions'][item_id])
        for item_id in g.get('item_ids',[]):
            for n in current_names.get(item_id,[]):
                if n['name_analysis_id'] in dec['name_decisions']:
                    specific.append(n['name_analysis_id']+'：'+dec['name_decisions'][n['name_analysis_id']])
        if quotes:
            inherited='；'.join(literary_column(q).rstrip('。') for q in quotes)
            reason='我同意本输入在当前投影中继续采用这一受限判断：'+inherited+'。本判断来自下列实际阅读的旧C定位；本次核对的是该判断在当前所选命题、来源和中文接口中的应用，未把旧C的外源访问或正文阅读记成本任务新完成。'
        elif input_id in tp_lines:
            inherited=literary_column(tp_lines[input_id]['text'])
            reason='我同意本TP输入按当前包装C的逐项判断采用：'+inherited+'。它由当前所选NOM claim承担，旧TP内容没有被全量改包为N1；来源与书内声源限制继续沿该锁定C/A。'
        else:
            assert specific, (gid,'missing actual literary rationale')
            reason='本次明确采用理由：'+' '.join(specific)
        if specific and (quotes or input_id in tp_lines):
            reason+=' 本次实际接口处置（优先于旧引文不相容部分）：'+' '.join(specific)
        # Carry current limitations intact, separate from the literal old quote;
        # no updated clause is misrepresented as an old C verbatim quotation.
        basis={'current_locked_producer':{'path':P,'sha256':PH},'reading_mode':'核当前采用投影；继承原实质研究，不重新访源或重读全书',
            'read_original_C_scopes':scopes,'read_original_C_text':quotes,
            'inherited_chain':{k:chain[k] for k in ['producer','counter_review','adjudication'] if k in chain},
            'applicable_locked_evidence':g.get('evidence',[]),
            'current_selected_claims':[{'claim_id':c,'record_sha256':pipeline.canonical_payload_sha256(INDEX['chinese-origins'][c]),'source_id':INDEX['chinese-origins'][c]['source_id']} for c in g.get('required_claim_ids',[])],
            'current_member_projections':[{'input_ids':m.get('input_ids',[]),'item_id':m.get('item_id'),'projection_sha256':m.get('projection_sha256'),'source_ids':m.get('source_ids',[])} for m in chain.get('members',[])],
            'mechanical_comparison':'mechanical-comparison.json；verification.json；reproduction-comparison.json。它们只证明映射，不替代本record的采用判断。'}
        if input_id in tp_lines:
            basis['current_TP96_C_item']={**tp_lines[input_id],'artifact':lock(tp_path)}
        if iid in name106:
            nr=name_lines[iid]; name_row=name106[iid]
            name_basis={
                'producer_task_id':'01a105a6-dfa1-78e1-a702-b268f04af314',
                'counter_review_task_id':'01a105c7-f574-79d3-8597-d18bc3818cc6',
                'adjudicator_task_id':'01a0b8cd-4168-7bb2-a7fd-afa33b150d85',
                'counter_review':lock(NAMEC/'counter-review.md'),
                'item_review':{'artifact':lock(NAMEC/'item-reviews.md'),**nr},
                'adjudication':lock(ROOT/'data/governance/incidents/m2-current-name106-20261004.adjudication.md'),
                'current_eight_fields':{k:name_row[k] for k in NAMEFIELDS},
                'verification':'本条八栏逐格等于锁C-after，当前PROJECT C实际承担此姓名接口的继承审核；原421锚是该专案C的阅读，不是本次重新阅读。'}
            basis['name106_current_independent_review']=name_basis
            reason+=' 姓名八栏另沿当前姓名专案C/A，而非旧文化C代签；我采用本条专案判断：'+nr['reason']
        disposition='pass' if gid=='M2-SCREEN-M329-0310' else approved_batches[batch(g)]['disposition']
        record={'group_id':gid,'record_sha256':pipeline.canonical_payload_sha256(g),'disposition':disposition,'checked_input_ids':list(g['input_ids']),
            'reason':reason,'current_adopted_limits':g.get('limits',''),'inheritance_basis':basis}
        judgments.append(record)
        reading.append({'group_id':gid,'input_ids':list(g['input_ids']),'required':gid in REQUIRED,'batch':batch(g) if gid in REQUIRED else 'EXTRA_FORM_DUPLICATE',
            'read_scope_locations':scopes,'read_current_limits':True,'individual_interface_note':bool(specific),'name106_actual_C_item_read':iid in name106})
    review={
        'schema_version':2,'stage':'M2','scope_id':'PROJECT','task_id':TASK,
        'producer_output_sha256':PH,'subject_sha256':'010B970CB10A7000070E92B26055D33D2997AEAF7A390B1A4AA5A866DABC0B00',
        'screening_sha256':'F7D0D2DB4D4141A8189C909598767CDDB975546F1747D20E899E42CA7D9B02CC',
        'chinese_projection_sha256':REPORT['chinese_projection_sha256'],
        'overall_disposition':'pass',
        'meaning_of_pass':'当前实际投影及其有限继承可交第三任务裁定；不是accepted，不是正式收据，不改变M2/M3阶段。781清空旧指针是本次明确同意的新提案，仍待第三A。',
        'actual_review_scope':{'required_rule':'validate_m2_external_project_artifacts: mode in {reuse,new-research} or identity_change, union identity_review_group_ids',
            'required_groups':len(REQUIRED),'required_input_count':1511,'group_reviews_count':len(judgments),
            'required_modes':dict(collections.Counter(GROUPS[g]['mode'] for g in REQUIRED)),
            'extra_checked_input_ids':['item:NOM-001921'],'inherited_original_negative_spot_checks':27,
            'historical_negative_unread_count_retained':1458,'negative_note':'原27有限查漏沿原链，不转署本次新检查。1458是原负向未逐项查的历史范围；本次茶境单项检查另记，不改写原账。',
            'current_name106':106,'current_name_fields_compared':848,'name106_original_C_anchors_inherited':421,
            'directly_read_current_novel_paragraph_ids':['SU-000359-P0058','SU-000379-P0048','SU-000831-P0033','SU-000831-P0035','SU-001281-P0020'],
            'external_urls_revisited':0,'not_claimed':'没有声称本次重读3765输入全部正文、1457项外源全文、822网页、427份TP、全部排除项或全书。'},
        'new_proposal_review':{'item_id':'NOM-000781','field':'canonical_owner_id','before':'TERM-0446','after':'','disposition':'pass','reason':dec['item_decisions']['NOM-000781'],'requires_third_task_adjudication':True},
        'mechanical_evidence':['input-lock-verification.json','mechanical-comparison.json','reproduction-run.json','reproduction-comparison.json','verification.json'],
        'group_reviews':judgments}
    save('counter-review.json',review)
    save('reading-ledger.json',{'task_id':TASK,'meaning':'实际阅读与继承定位账，不是新增门禁；机器全表读取仅作比对，不列本账文学实读。','batch_counts':dict(counts),'records':reading})
    emit({'records':len(judgments),'required':len(REQUIRED),'name106':sum('name106_current_independent_review' in x['inheritance_basis'] for x in judgments),'bytes':(JOB/'counter-review.json').stat().st_size})
if __name__=='__main__':main()
