"""Exact known 30 changed carriers only; never install or scan old translations."""
import argparse
import ast
import copy
import hashlib
import json
from pathlib import Path
import re
import sys
from types import SimpleNamespace

def main():
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('--repo',required=True,type=Path)
 parser.add_argument('--batch',required=True,type=Path)
 parser.add_argument('--output',required=True,type=Path)
 args=parser.parse_args();root=args.repo.resolve();batch=args.batch.resolve()
 sys.path.insert(0,str(root))
 from scripts import novel_pipeline as n,editorial_delta as e
 script=Path(__file__).with_name('install_frozen_m5_batch.py')
 names=['_tianyun_school_regression_preflight','_tianyunzi_regression_preflight']
 ns={'re':re}
 for node in ast.parse(script.read_text()).body:
  if isinstance(node,ast.FunctionDef) and node.name in names:
   exec(compile(ast.Module(body=[node],type_ignores=[]),str(script),'exec'),ns)
 manifest_path=batch/'tianyun-root-successor.json';manifest_raw=manifest_path.read_bytes()
 assert e._sha(manifest_raw)=='3AEF038FC91B6C8415B1FDC039D603401CAD92B764318261CDD3BEB9475E581C'
 manifest=e._json(manifest_raw)
 source=root/'data/source/history/zh-critical-B180D6461297.txt';raw=source.read_bytes()
 assert e._sha(raw)=='B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0'
 structure=n._current_critical_structure(raw)
 old_units={};new_units={};source_units={}
 for f in manifest['files']:
  unit=f['unit'];oldraw=(batch/(unit+'.json')).read_bytes();newraw=(batch/f['candidate']).read_bytes()
  assert len(oldraw)==f['old_bytes'] and e._sha(oldraw)==f['old_sha256']
  assert len(newraw)==f['new_bytes'] and e._sha(newraw)==f['new_sha256']
  old_units[unit]=e._json(oldraw);new_units[unit]=e._json(newraw)
  unit_hash,paragraphs=n._current_critical_unit(structure,int(unit[3:]))
  assert unit_hash==old_units[unit]['source_critical_sha256']==new_units[unit]['source_critical_sha256']
  source_units[unit]=paragraphs
 results=[]
 for change in manifest['changes']:
  pid=change['source_paragraph_id'];unit=pid.rsplit('-P',1)[0];ordinal=int(pid[-4:])
  old=old_units[unit]['segments'][ordinal-1];new=new_units[unit]['segments'][ordinal-1]
  assert old['source_paragraph_ids']==new['source_paragraph_ids']==[pid]
  assert old['en']==change['before_en'] and new['en']==change['after_en']
  zh=source_units[unit][ordinal-1]
  ps=[SimpleNamespace(paragraph_id=pid,zh_critical=zh)]
  docs={generation:{'source_unit_id':unit,'segments':[copy.deepcopy(segment)]}
        for generation,segment in [('old',old),('new',new)]}
  row={'source_paragraph_id':pid,'source_sha256':e._sha(zh.encode()),'old':{},'new':{}}
  for generation,document in docs.items():
   before=copy.deepcopy(document)
   for name in names:
    try:ns[name](document,ps)
    except ValueError as exc:row[generation][name]='reject';row.setdefault('old_error',{})[name]=str(exc)
    else:row[generation][name]='pass'
   assert document==before
  assert all(value=='pass' for value in row['new'].values())
  expected_school='reject' if pid in ['SU-000981-P0002','SU-000981-P0027'] else 'pass'
  expected_person='pass' if pid in ['SU-000981-P0002','SU-000981-P0027','SU-000982-P0053'] else 'reject'
  assert row['old'][names[0]]==expected_school and row['old'][names[1]]==expected_person
  results.append(row)
 assert len(results)==30
 report={'kind':'bounded-known-batch-guard-fixtures','result':'passed',
         'guard_candidate_sha256':e._sha(script.read_bytes()),
         'scope':'Only the 30 frozen changed carriers in the four producer successors; no full-batch or old-book scan.',
         'manifest':{'path':manifest_path.name,'bytes':len(manifest_raw),'sha256':e._sha(manifest_raw)},
         'summary':{'old_school_rejected':2,'old_person_rejected':27,'old_combined_rejected':29,
                    'new_all_30_pass':True,'known_deliberate_combined_miss':['SU-000982-P0053'],
                    'known_person_only_skips':['SU-000981-P0002','SU-000981-P0027','SU-000982-P0053']},
         'results':results,'formal_files_written':False}
 args.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps(report['summary'],ensure_ascii=False))
 print(args.output.name,len(args.output.read_bytes()),e._sha(args.output.read_bytes()))

if __name__=='__main__':main()
