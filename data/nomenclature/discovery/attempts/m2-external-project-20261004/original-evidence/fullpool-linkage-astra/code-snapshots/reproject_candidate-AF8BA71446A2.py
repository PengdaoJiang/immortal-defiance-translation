"""Compute exact, uninstalled governance-only member fingerprint deltas.

No data file is mutated. Main task may apply these before locking PROJECT P;
never rewrite the historical P/C/A that the groups continue to reference.
"""
import copy
import csv
import json
from pathlib import Path
import sys
import types
import candidate_edits

ROOT=candidate_edits.BASE.parent.parent
sys.path.insert(0,str(ROOT))
from scripts import novel_pipeline as original
candidate=types.ModuleType('reprojection_candidate');candidate.__file__=str(candidate_edits.BASE)
sys.modules[candidate.__name__]=candidate
exec(compile(candidate_edits.load(),str(candidate_edits.BASE),'exec'),candidate.__dict__)
DRAFT=ROOT/'build/cli-construction/root-m2-combined-20261004-m'

def projected(document, tables, sources):
    doc=copy.deepcopy(document);changes=[]
    claims={r['claim_id']:r for r in tables['chinese-origins']}
    names={r['name_analysis_id']:r for r in tables['name-analysis']}
    for g in doc['dispositions']:
        for m in g.get('inherited_chain',{}).get('members',[]):
            if not m['name_analysis_ids']: continue
            selected={'chinese-origins':[claims[k] for k in m['claim_ids']], 'name-analysis':[names[k] for k in m['name_analysis_ids']]}
            old=original.canonical_payload_sha256(original._m2_external_inherited_member_projection(g,m,tables=selected,source_metadata=sources))
            assert old==m['projection_sha256'],g['group_id']
            new=candidate.canonical_payload_sha256(candidate._m2_external_inherited_member_projection(g,m,tables=selected,source_metadata=sources))
            if new!=old:
                changes.append(dict(group_id=g['group_id'],item_id=m['item_id'],name_analysis_ids=m['name_analysis_ids'],before=old,after=new))
                m['projection_sha256']=new
    return doc,changes

def inputs():
    def tab(p):
        with p.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f,delimiter='\t'))
    doc=json.loads((DRAFT/'nomenclature/input-dispositions.json').read_text(encoding='utf-8'))
    tables={k:tab(DRAFT/f'nomenclature/{k}.tsv') for k in ('chinese-origins','name-analysis')}
    sources={r['source_id']:r for r in tab(DRAFT/'research/sources.tsv')}
    return doc,tables,sources

if __name__=='__main__':
    doc,tables,sources=inputs();new,changes=projected(doc,tables,sources)
    print(json.dumps(dict(reason='Only review_receipt_id is excluded from inherited name projection; all Chinese fields/status/limits remain governed.',input_sha256=original.sha256_bytes((DRAFT/'nomenclature/input-dispositions.json').read_bytes()),changes=changes),ensure_ascii=False,separators=(',',':')))
