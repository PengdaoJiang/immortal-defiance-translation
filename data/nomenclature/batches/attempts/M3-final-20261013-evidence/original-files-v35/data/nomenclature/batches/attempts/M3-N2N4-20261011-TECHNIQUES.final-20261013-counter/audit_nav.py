import json, pathlib, hashlib, sys, collections, re
ROOT=pathlib.Path(r'.')
JOB=pathlib.Path(__file__).resolve().parent
P_PATH='data/nomenclature/batches/attempts/M3-N2N4-20261011-TECHNIQUES.final-20261013.producer.json'
def sha(b): return hashlib.sha256(b).hexdigest().upper()
def read(path):
    p=ROOT/path
    b=p.read_bytes()
    return b.decode('utf-8-sig')
P=json.loads(read(P_PATH))
ARCH=json.loads(read(P['complete_literary_evidence_archive']['candidate_local_path']))
def resolve(path, expected=None):
    p=ROOT/path
    if p.is_file() and (not expected or sha(p.read_bytes())==expected): return path
    for row in ARCH['files']:
        if (row.get('original_path')==path or row.get('formal_target_path')==path) and (not expected or row['sha256']==expected):
            return row['candidate_local_path']
    raise FileNotFoundError(path)
def attachment(name):
    a=next(x for x in P['attachments'] if x['formal_target_path'].endswith('/'+name))
    return a['candidate_local_path']
USES=[json.loads(x) for x in read(attachment('actual-use-current.jsonl')).splitlines()]
def compact(v):
    if isinstance(v,dict):
        return {k:compact(x) for k,x in v.items() if x not in ('',None,[],{}) and not any(t in k for t in ('sha256','receipt_id','source_key','source_tuple')) and k not in {'source_path','source','effective_A','selection_source','selection_locator','effective_A_path','candidate_local_path','formal_target_path','source_row_sha256','line_1based','line_number','source_line','source_file_sha256','anchor_manifest_path','raw_record_path','current_record_path','aggregate_line_1_based','source_entry_anchor','standard_rendering_id','associated_rendering_ids','associated_english_mains','effective_use_index_limit_retained','application_limit','mechanical_preparation','candidate_state','selection_state','research_status','status'}}
    if isinstance(v,list): return [compact(x) for x in v]
    return v
def emit(v): print(json.dumps(v,ensure_ascii=False,separators=(',',':')))
if __name__=='__main__':
    action=sys.argv[1]
    if action=='structure':
        for n in (0,445,890,904):
            u=USES[n]; emit({'line':n+1,'projection':u['current_projection']})
    elif action=='read':
        path=resolve(sys.argv[2]); lines=read(path).splitlines(); a=int(sys.argv[3]) if len(sys.argv)>3 else 1; b=int(sys.argv[4]) if len(sys.argv)>4 else len(lines)
        print('FILE',path,'LINES',len(lines),'SHA',sha((ROOT/path).read_bytes()))
        for n in range(a-1,min(b,len(lines))): print(f'{n+1}: {lines[n]}')
    elif action=='bindings':
        bs=[json.loads(x) for x in read('build/native-construction/m3-p-culture-techniques-20261013/final-standard-inspection-v12-20261013/effective-literary-archive-bindings.jsonl').splitlines()]
        for i,x in enumerate(bs): print(i,x['original_path'],(ROOT/resolve(x['original_path'],x['sha256'])).stat().st_size)
    elif action=='check':
        rows=[{'path':P_PATH,'sha256':'51EEEA60290C2F1CEB057847EC2943C5759D31854241E7F35488A46B9823182C'}]
        rows += [{'path':a['candidate_local_path'],'sha256':a['sha256']} for a in P['attachments']]
        rows += [{'path':P['complete_literary_evidence_archive']['candidate_local_path'],'sha256':P['complete_literary_evidence_archive']['sha256']}]
        rows += P['actual_producer_confirmation']['confirmation_and_interpretation_artifacts']
        for row in rows:
            row['actual_sha256']=sha((ROOT/row['path']).read_bytes()); row['matches']=row['actual_sha256']==row['sha256']
        (JOB/'initial-input-check.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
        emit({'checked':len(rows),'mismatches':[x for x in rows if not x['matches']]})
    elif action=='itemview':
        a,b=map(int,sys.argv[2:4]); shared={}; outputs=[]
        for i,z in enumerate(P['item_records'][a:b],a):
            q=z['exact_current_projection']; item=q['item']; base=q['rendering_candidates'][0]['english_form']; head=base.split()[-1]
            variables={'ID':z['item_id'],'ZH':item['zh_form'],'ANCHOR':item['context_anchor'],'BASE':base,'HEAD':head}
            view={'index':i,'item':compact(item),'selection':compact(q['selection']),'N2':compact(z['n2_correspondence']),'N4':compact(z['n4_system_review']),'candidates':[],'promotion':compact(q['promotion']),'precedents':compact(q['english_precedents']),'linked_sources':compact(q['linked_sources'])}
            for c in q['rendering_candidates']:
                d={k:v for k,v in c.items() if k in ('rendering_id','english_form','strategy','status')}; others={}
                for k,v in c.items():
                    if k in d or k in ('item_id','review_receipt_id') or not v: continue
                    for key,value in sorted(variables.items(),key=lambda t:-len(t[1])):
                        if len(value)>2: v=v.replace(value,'{'+key+'}')
                    if v not in shared: shared[v]='T'+str(len(shared)+1)
                    others[k]=shared[v]
                if others: d['literal_templates']=others
                view['candidates'].append(d)
            view['template_variables']=variables
            view['uses']=[]
            for u in USES:
                cp=u['current_projection']; pl=cp['payload']
                if cp.get('item_id')==z['item_id']:
                    w=compact(pl)
                    # Repeated A row and source row are preserved in full here; navigation only is elided.
                    view['uses'].append(w)
            outputs.append(view)
        print('EXACT LITERAL TEMPLATES: substitute listed variables, no paraphrase')
        for v,k in shared.items(): print(k,v)
        for v in outputs: emit(v)
    elif action=='slim':
        a,b=map(int,sys.argv[2:4])
        for i,z in enumerate(P['item_records'][a:b],a):
            q=z['exact_current_projection']; it=q['item']; s=q['selection']
            print(f'[{i}] {z["item_id"]} {it["zh_form"]} @ {it["context_anchor"]} => {s["english_main"]}')
            print('中文界限:',it['notes'])
            print('候选:',[(c['rendering_id'],c['english_form'],c['strategy'],c['status']) for c in q['rendering_candidates']])
            print('OWNER:',[(v.get('zh'),v.get('en_preferred'),v.get('en_forbidden'),v.get('notes')) for v in q['promotion']['owner_rows']])
            for u in USES:
                cp=u['current_projection']; pl=cp['payload']
                if cp.get('item_id')!=z['item_id']: continue
                if 'zh_critical' in pl: print('原文:',pl['zh_critical'])
                else:
                    pu=pl['package_specific_actual_use_payload']; ar=pu.get('effective_A_disposition_row',{})
                    print('当前/历史:',pl['english_main_after_exact_A_operations'],pl['selected_english_before_local_A_operations'])
                    print('完整用法:',ar.get('effective_local_limit'),ar.get('inherited_parts'),ar.get('pending_or_installation_limit'))
                    other={k:v for k,v in pu.items() if k not in ('effective_A_disposition_row','effective_P_selection_row')}
                    if other: emit(compact(other))
                    if pl.get('applicable_local_after_payloads'): emit(compact(pl['applicable_local_after_payloads']))
                    if pl.get('current_P_composition'): emit(pl['current_P_composition'])
            if q['name_analysis']: emit(q['name_analysis'])
            if any(q['promotion'].get(k) for k in ('matching_alias_rows','matching_variant_rows','entity_relation_rows')): emit(compact(q['promotion']))
