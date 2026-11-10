"""Bounded fixed-Git JSON inspection only, not a replay of the real A reader."""
import argparse,collections,hashlib,json,pathlib,subprocess
p=argparse.ArgumentParser();p.add_argument('--repository',required=True);p.add_argument('--proposal',required=True);p.add_argument('--output',required=True);a=p.parse_args()
r=pathlib.Path(a.repository).resolve();c=pathlib.Path(a.proposal).resolve();o=pathlib.Path(a.output).resolve();assert not o.exists() and not o.is_relative_to(r)
h='ebeb1e88a76b5088b9d53142773bc9957bde04f2'
def read(path):return subprocess.check_output(['git','-C',str(r),'show',h+':'+path])
def doc(path):return json.loads(read(path))
def check(row):
    raw=read(row['path']);assert len(raw)==row['bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'].lower();return json.loads(raw)
aroot='data/editorial/m6/v08/adjudication-907-922-continuation-20261110/output-locks.json'
aobj=doc(aroot);components=aobj['candidate']['components'];assert len(components)==1
co=components[0];proot=check(co['producer_output_lock']);croot=check(co['counter_output_lock'])
body=check(co['change_file'])['changes'];title=check(co['title_change_file'])['changes']
assert co['accepted_change_pointers']==['/changes/'+str(i) for i in range(len(body))]
assert co['accepted_title_change_pointers']==['/changes/0'] and len(title)==1
counts=collections.Counter('notes' if row['pointer'].endswith('/notes') else 'en' for row in body)
assert counts=={'en':13,'notes':1}
assert title[0]['patch_ids']==[] and title[0]['source_unit_id']=='SU-000912'
note=next(row for row in body if row['pointer'].endswith('/notes'))
assert note['path']=='translation/en/units/SU-000914.json' and note['pointer']=='/segments/53/notes'
airow=next(row for row in aobj['outputs'] if row['path'].endswith('/input-locks.json'))
ai=check(airow);assert len(ai['target_bases'])==16
roles=[aobj['adjudicator_task_id'],co['producer_task_id'],co['counter_reviewer_task_id']]
obs=json.loads((c/'REAL_A_READER_OBSERVATION.json').read_bytes());assert roles==obs['roles'] and len(set(roles))==3
output_paths={row['path'] for row in body+title};assert output_paths==set(obs['target_output_identities']) and len(output_paths)==10
result={'result':'PASS: real A exact selection independently counted without executing its reader',
        'head':h,'roles':roles,'body_changes':len(body),'body_field_counts':dict(counts),'title_changes':len(title),
        'total_selected_operations':len(body)+len(title),'target_bases':16,'changed_target_files':10,
        'title_metadata':title[0]['patch_ids'],'title_after_sha256':hashlib.sha256(title[0]['after'].encode()).hexdigest(),
        'complete_note_after_sha256':hashlib.sha256(note['after'].encode()).hexdigest(),
        'real_A_reader_replayed':False,'formal_QA':0,'formal_prepare':0,'tree_or_install':0}
o.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(json.dumps(result,ensure_ascii=False))
