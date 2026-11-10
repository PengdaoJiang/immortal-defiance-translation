import sys,json,pathlib,hashlib
sys.path.insert(0,'scripts/optimized_translation')
from mainline_bridge import Snapshot
from scoped_source import read
R=pathlib.Path.cwd(); H='b028aaaf61de9e72b38df2ffe7457e8a376a5292'; P=R/'data/editorial/m6/v07/read-692-707-continuation-20261110'; S=Snapshot(R,H)
ids=['SU-'+v.zfill(6) for v in sys.argv[2:]]; mode=sys.argv[1]
x=read(S,'../pinned-source-index-v2.json','9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca',ids)
changes={r['target_segment_id']:r for r in json.loads((P/'changes.json').read_text())['changes']}
for u in ids:
 y=S.doc('translation/en/units/'+u+'.json'); zunit=next(r for r in x['units'] if r['source_unit_id']==u)
 print('UNIT',u,'ZH TITLE',zunit['heading_critical'],'LINE',zunit['source_line_start'],'EN TITLE',('Forming a New Body' if u=='SU-000704' else y['chapter_title_en']),'UNIT NOTES',y['notes'])
 for z,e in zip([r for r in x['paragraphs'] if r['source_unit_id']==u],y['segments']):
  if mode=='extra' and int(z['paragraph_id'].split('-P')[1]) not in json.loads((P/'input-locks.json').read_text())['actual_reading']['extra_source_scope'][u]: continue
  c=changes.get(e['target_segment_id'])
  print(z['paragraph_id'],z['zh_critical'] if mode in ['bi','extra'] else '')
  if mode in ['bi','extra']:
   print('BEFORE' if c else 'EN',e['en'])
   if c: print('AFTER',c['after'],'REASON',c['reason'])
   print('NOTES',json.dumps(e.get('notes','<ABSENT>'),ensure_ascii=False))
  else: print(c['after'] if c else e['en'])
