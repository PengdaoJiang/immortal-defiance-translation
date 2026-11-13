"""Isolated synthetic tests only. No pipeline import, real target, or real acceptance row."""
import ast, copy, hashlib, json, pathlib, re, subprocess
ROOT = pathlib.Path(__file__).resolve().parents[5]
OLD = '676cd0d2361d45efea7d6967ba5e46fd247fc569'
current = (ROOT/'scripts/novel_pipeline.py').read_text()
historical = subprocess.check_output(['git','show',OLD+':scripts/novel_pipeline.py'], cwd=ROOT, text=True)
a, b = ast.parse(current), ast.parse(historical)
def func(tree,name):
    return next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name==name)
def constant(tree,name):
    return next(n.value for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in n.targets))
checks=[]
def check(name,condition):
    assert condition,name
    checks.append(name)
for name in ('_milestone_row','_stage_machine_facts'):
    check(name+'_historical_current_AST_identical',ast.dump(func(a,name))==ast.dump(func(b,name)))
namespace={'Any':object,'json':json,'sha256_text':lambda s:hashlib.sha256(s.encode()).hexdigest().upper()}
exec(compile(ast.Module(body=[func(a,'_milestone_row')],type_ignores=[]),'<isolated-function>','exec'),namespace)
f=namespace['_milestone_row']
definition=dict(milestone_id='TOY',title_zh='合成测试',depends_on=['TOY_PARENT'],machine_profile='toy-only',decision_names=['toy_accept'])
args=dict(machine_checks={'toy_a':True,'toy_b':True},progress={'current':3,'total':3,'unit':'toys'},dependency_rows={'TOY_PARENT':{'state':'accepted','evidence_digest':'NOT_REAL'}},decisions={'toy_accept':True},artifact_locks={'verified':{'toy_accept':True},'states':{'toy_accept':'verified'}},has_work=True)
row=f(definition,**args)
manual={'milestone_id':'TOY','title_zh':'合成测试','state':'accepted','dependencies':{'TOY_PARENT':'accepted'},'machine_profile':'toy-only','machine_checks':{'toy_a':True,'toy_b':True},'machine_pass':True,'decisions':{'toy_accept':True},'lock_state':'verified','lock_groups':{'toy_accept':'verified'},'progress':{'current':3,'total':3,'unit':'toys'},'blockers':[]}
manual['evidence_digest']=namespace['sha256_text'](json.dumps(manual,ensure_ascii=False,sort_keys=True,separators=(',',':')))
check('independent_toy_canonical_row_reconstruction',row==manual)
for label, mutate in (
 ('machine',lambda x:x['machine_checks'].update(toy_b=False)),
 ('decision',lambda x:x['decisions'].update(toy_accept=False)),
 ('lock',lambda x:x['artifact_locks']['verified'].update(toy_accept=False)),
 ('dependency',lambda x:x['dependency_rows']['TOY_PARENT'].update(state='blocked')),
 ('progress',lambda x:x['progress'].update(current=2))):
    changed=copy.deepcopy(args); mutate(changed)
    result=f(definition,**changed)
    check(label+'_changes_digest',result['evidence_digest']!=row['evidence_digest'])
    if label!='progress': check(label+'_cannot_retain_accepted',result['state']!='accepted')
changed=copy.deepcopy(args);changed['dependency_rows']['TOY_PARENT']['evidence_digest']='DIFFERENT_NOT_REAL'
check('dependency_digest_is_not_an_input',f(definition,**changed)==row)
oldkeys=ast.literal_eval(constant(b,'TRANSLATION_SEGMENT_KEYS'));newkeys=ast.literal_eval(constant(a,'TRANSLATION_SEGMENT_KEYS'))
check('old_keys_exclude_presentation','presentation' not in oldkeys)
check('new_keys_only_add_presentation',newkeys-oldkeys=={'presentation'} and not oldkeys-newkeys)
oldvalidator=ast.unparse(func(b,'validate_translation_units'))
check('old_validator_contains_extra_key_guard','set(segment) - TRANSLATION_SEGMENT_KEYS' in oldvalidator)
pattern=re.compile(r'[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]')
for i,s in enumerate(['','abc','甲乙A\n㐀豈','𠀀🙂中文', '一'*19]):
    check('HAN_count_toy_'+str(i),len(pattern.findall(s))==pattern.subn('',s)[1])
print(json.dumps({'scope':'SYNTHETIC_ONLY_NO_REAL_ACCEPTANCE','checks_passed':len(checks),'checks':checks,'limitations':['No runtime adapter exists or was executed','No real M5 row or digest emitted','No source or target corpus read','AST/predicate tests are not full validator equivalence']},ensure_ascii=False,indent=2))
