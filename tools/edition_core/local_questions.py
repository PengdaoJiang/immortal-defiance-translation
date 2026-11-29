"""Bounded explicit local judgment records; not semantic completeness or acceptance."""
from common import *
PREFIX='local-question:'
MAX_QUESTIONS=128
MAX_SCOPE=64

def closure(ids,graph):
    result=set(ids);queue=list(ids)
    while queue:
        for j in graph.get(queue.pop(),[]):
            if j not in result:result.add(j);queue.append(j)
    return result

def apply_questions(state,plan,head,oldrows,rows,graph,reviewed,unknowns,changed,graph_changed=False):
    opens=plan.get('open_local_questions',[]);resolves=plan.get('resolve_local_questions',[])
    if any(x.startswith(PREFIX) for x in plan.get('unknowns',[])):raise Pending('local question markers are managed, not caller unknown strings')
    if not isinstance(opens,list) or not isinstance(resolves,list):raise Pending('question actions must be lists')
    if not opens and not resolves and (not state.get('local_questions') or (not changed and not graph_changed)):return unknowns
    if (opens or resolves) and not plan.get('experiment'):raise Pending('local judgment operations are experiments, not acceptance')
    if len(opens)+len(resolves)>MAX_QUESTIONS:raise Pending('local question action budget exceeded')
    records=copy.deepcopy(state.get('local_questions',{}));unresolved=list(unknowns);seen=set()
    # A previous local judgment cannot silently cover later edits to its rows.
    # Only inspect bounded registered scopes against the existing changed set.
    for key,q in list(records.items()):
        scope=set(q['row_basis'])
        if q['status']=='resolved' and (scope.intersection(changed) or (graph_changed and closure(scope,graph)!=scope)):
            scope=closure(scope,graph)
            if len(scope)>MAX_SCOPE:raise Pending('changed resolved scope exceeds bounded pilot')
            records[key]={'kind':q['kind'],'question':q['question'],'status':'open','opened_from_view':view_identity(head),'row_basis':{i:rowsha(rows[i]) for i in sorted(scope)},'previous_resolution_digest':sha(enc(q['resolution']).encode())}
            unresolved.append(PREFIX+key)
    for action in resolves:
        key=action.get('id');q=records.get(key)
        if key in seen or q is None or q.get('status')!='open':raise Pending('question absent, repeated, or already resolved')
        seen.add(key)
        if action.get('view_identity')!=view_identity(head):raise Conflict('resolution view is stale')
        scope=set(q['row_basis'])
        if any(i not in oldrows or rowsha(oldrows[i])!=digest for i,digest in q['row_basis'].items()):raise Conflict('question basis changed; re-evaluation/rebase not implemented')
        if set(action.get('ids',[]))!=scope or closure(scope,graph)!=scope:raise Pending('resolution scope/dependencies incomplete')
        if action.get('conflicts') or action.get('scope_complete') or action.get('accepted') or action.get('coverage'):
            raise Pending('conflicting judgment or unsupported completeness/acceptance claim')
        if not isinstance(action.get('decision_basis'),str) or not action['decision_basis'].strip():raise Pending('specific local judgment basis required')
        disposition=action.get('disposition');changed=any(not same_json_value(oldrows[i],rows[i]) for i in scope)
        if disposition not in ('retain','revise') or (disposition=='retain' and changed) or (disposition=='revise' and not changed):raise Pending('judgment disposition does not match actual changes')
        for i in scope:
            if reviewed.get(i)!=rowsha(rows[i]):raise Pending('each final scoped row must be explicitly reviewed')
        evidence=action.get('evidence',[]);covered=set();evidence_summary=[]
        if not isinstance(evidence,list) or not evidence or len(evidence)>MAX_SCOPE*2:raise Pending('bounded exact current-text evidence required')
        for item in evidence:
            i=item.get('id');field=item.get('field');quote=item.get('quote')
            if i not in scope or field not in ('zh_critical','en') or not isinstance(quote,str) or not quote or len(quote)>4096:raise Pending('unsupported/missing evidence excerpt')
            text='\n'.join(oldrows[i]['zh_critical']) if field=='zh_critical' else oldrows[i]['en']
            if quote not in text or item.get('row_sha256')!=q['row_basis'][i] or item.get('quote_sha256')!=sha(quote.encode()):raise Conflict('evidence anchor/content mismatch')
            covered.add(i);evidence_summary.append(dict(item))
        if covered!=scope:raise Pending('evidence does not cover every scoped row')
        marker=PREFIX+key
        if marker not in unresolved:raise Conflict('question status marker missing')
        unresolved.remove(marker)
        records[key]={**q,'status':'resolved','resolution':{'view_identity':view_identity(head),'decision_basis':action['decision_basis'],'disposition':disposition,'evidence':evidence_summary,'result_row_hashes':{i:rowsha(rows[i]) for i in sorted(scope)},'authority':'caller local judgment only; not full coverage or literary acceptance'}}
    for action in opens:
        key=action.get('id');ids=action.get('ids',[]);question=action.get('question')
        if not isinstance(key,str) or not key or len(key)>80 or not all(c.isalnum() or c in '-_' for c in key):raise Pending('bounded simple question ID required')
        if key in seen or key in records or PREFIX+key in unresolved:raise Conflict('question ID already used')
        if action.get('kind')!='local-judgment' or not isinstance(question,str) or not question.strip() or len(question)>2048:raise Pending('explicit finite local question required')
        if not isinstance(ids,list) or not ids or len(ids)>MAX_SCOPE or len(ids)!=len(set(ids)) or any(i not in rows for i in ids):raise Pending('bounded existing row scope required')
        scope=closure(ids,graph)
        if set(ids)!=scope:raise Pending('question scope must include current dependencies')
        if any(reviewed.get(i)!=rowsha(rows[i]) for i in scope):raise Pending('question-opening scope must have current review hashes')
        records[key]={'kind':'local-judgment','question':question,'status':'open','opened_from_view':view_identity(head),'row_basis':{i:rowsha(rows[i]) for i in sorted(scope)}}
        unresolved.append(PREFIX+key);seen.add(key)
    if len(records)>MAX_QUESTIONS:raise Pending('bounded pilot question registry full; no automatic history purge')
    if len(enc(records).encode())>262144:raise Pending('local judgment registry exceeds 256 KiB pilot budget')
    state['local_questions']=records
    return unresolved
