"""Focused local checks, in addition to the real pipeline screening run.

Read-only for repository inputs. Does not masquerade as full-pool QA or receipt
acceptance. Run before freezing; use --out fresh-child after reproducing there.
"""
import argparse
from collections import Counter
from datetime import date
import importlib.util
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
from build_payload import HERE, ROOT, sha, dump, clean, markdown_links


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',default='.')
    args=parser.parse_args()
    folder=(HERE/args.out).resolve()
    assert folder.is_relative_to(HERE)
    assert not (folder/'freeze.json').exists(), 'Do not change frozen artifacts'
    def read(name):
        return json.loads((folder/name).read_text(encoding='utf-8'))
    sys.path.insert(0,str(ROOT))
    spec=importlib.util.spec_from_file_location('m391_verification_pipeline',ROOT/'scripts/novel_pipeline.py')
    p=importlib.util.module_from_spec(spec)
    sys.modules[spec.name]=p
    spec.loader.exec_module(p)
    sources=p._read_exact_tsv_rows(folder/'payload/sources.tsv',p.RESEARCH_SOURCE_HEADER,label='M391 source fragment',require_rows=True)
    origins=p._read_exact_tsv_rows(folder/'payload/chinese-origins.tsv',p.NOMENCLATURE_TABLE_SCHEMAS['chinese-origins'],label='M391 origins fragment',require_rows=True)
    payload=read('payload/input-dispositions.fragment.json')
    selections=read('selection-audit.json')
    specs=read('source-audit.json')
    groups=payload['dispositions']
    source_by_id={s['source_id']:s for s in sources}
    origin_by_id={s['claim_id']:s for s in origins}
    assert len(sources)==len(source_by_id)==len(specs)==167
    assert len(origins)==len(origin_by_id)==423
    ids=[i for g in groups for i in g['input_ids']]
    assert len(ids)==len(set(ids))==391
    assert sum(i.startswith('item:') for i in ids)==372
    assert sum(i.startswith('TP-') for i in ids)==19
    assert len(selections)==391 and len({a['input_id'] for a in selections})==391
    assert set(ids)=={('item:' if a['input_id'].startswith('NOM-') else '')+a['input_id'] for a in selections}
    assert all(s['language']=='zh' for s in sources)
    # Same enum constants and tier contracts as the current registry reader.
    contracts={
        'primary-source':({'classical-text','scripture-edition','critical-edition'},{'primary'}),
        'authoritative-reference':({'dictionary','critical-edition','institutional-reference'},{'scholarly','institutional'}),
        'peer-reviewed-research':({'journal-article'},{'scholarly'}),
        'scholarly-monograph':({'monograph'},{'scholarly'}),
        'institutional-terminology':({'terminology-database','institutional-reference'},{'institutional'}),
    }
    for s in sources:
        assert all(s.values())
        assert s['tier'] in p.RESEARCH_SOURCE_TIERS
        assert s['source_kind'] in p.RESEARCH_SOURCE_KINDS
        assert s['source_kind'] in contracts[s['tier']][0]
        assert s['authority_level'] in contracts[s['tier']][1]
        date.fromisoformat(s['accessed_at'])
        assert s['source_kind']!='critical-edition'
        assert s['tier']!='peer-reviewed-research'
    mmap=json.loads((ROOT/'data/nomenclature/discovery/r1-20261004-middle195.attachment-map.json').read_text(encoding='utf-8'))
    fmap=json.loads((ROOT/'data/nomenclature/discovery/r1-20261004-fivefamilies196.attachment-map.json').read_text(encoding='utf-8'))
    middle={r['source_definition_key']:r for r in mmap['sources']}
    verified_rows=set()
    verified_locks=set()
    for key,s in specs.items():
        parent=s['parent_key']
        review=(ROOT/s['review_path']).read_text(encoding='utf-8')
        if parent in middle:
            row=middle[parent]
            lines=review.splitlines()
            assert clean(lines[row['definition_line']-1])==clean(row['definition_row_verbatim']),parent
            verified_rows.add((s['review_path'],row['definition_line']))
        elif parent in fmap['sources']:
            for record in fmap['sources'][parent]['locator_qualification_and_adjudicated_bounds_verbatim']:
                assert clean(record['text']) in clean(review), (parent,record['line'])
                verified_rows.add((s['review_path'],record['line']))
        url=s['urls'][0]
        if parent!='buddhist-stages:S10-inherited':
            # Exact URL including balanced parentheses; substrings are unsafe.
            exact_urls={u for _,u in markdown_links(review)}
            assert url in exact_urls, (key,url)
        else:
            old=json.loads((ROOT/'data/nomenclature/batches/M2-N1-0046.producer.json').read_text(encoding='utf-8'))
            old_record=next(x for x in old['item_records'] if x['item_id']=='NOM-000913')
            old_claim=next(x for x in p._read_exact_tsv_rows(ROOT/'data/nomenclature/chinese-origins.tsv',p.NOMENCLATURE_TABLE_SCHEMAS['chinese-origins'],label='historical claims') if x['claim_id']=='ZHOR-001027')
            assert 'B13n0079_003' in old_record['search_scope']
            assert old_claim['locator'].split(' | ',1)[0]==url
            assert s['accessed_at']=='2026-08-10'
        matches=[r for r in sources if r['locator']==url and ('来源键：'+parent+'；') in r['notes']]
        assert len(matches)==1,(key,len(matches))
        r=matches[0]
        assert r['accessed_at']==s['accessed_at']
        assert r['title']==s['title']
        for field in ('tier','source_kind','authority_level'):
            assert r[field]==s['policy'][field]
    selected=set()
    for g in groups:
        # Frozen files, not map declarations alone, establish evidence locks.
        for ref in g['evidence']:
            token=(ref['path'],ref['sha256'])
            if token not in verified_locks:
                assert sha(ROOT/ref['path'])==ref['sha256']
                verified_locks.add(token)
        for cid in g['required_claim_ids']:
            assert cid in origin_by_id
        chain=g.get('inherited_chain')
        if chain:
            assert chain['schema_version']==2
            tasks=[chain[role]['task_id'] for role in ('producer','counter_review','adjudication')]
            assert len(set(tasks))==3
            for member in chain['members']:
                assert member['name_analysis_ids']==[]
                assert member['input_ids']==g['input_ids']
                assert 'reviewed_scope' in member
                selected.update(member['source_ids'])
                for claim in member['external_claims']:
                    assert claim['source_id'] in member['source_ids']
                    assert claim['accessed_at']==source_by_id[claim['source_id']]['accessed_at']
    assert selected==set(source_by_id), 'No unadopted/orphan source rows'
    for c in origins:
        assert c['source_id'] in source_by_id
        s=source_by_id[c['source_id']]
        assert c['locator']==s['locator'] and c['accessed_at']==s['accessed_at']
    by_input={g['input_ids'][0]:g for g in groups}
    for number in (1189,1199,1729):
        g=by_input[f'item:NOM-{number:06d}']
        assert g['identity_change'] and not g['required_claim_ids'] and 'inherited_chain' not in g
    assert not any(k.startswith('buddhist-stages:S9@') for k in specs)
    assert by_input['item:NOM-001476']['inherited_chain']['members'][0]['source_ids']==[
        next(s['source_id'] for s in sources if 'oldid=2407344' in s['locator'])]
    checks=read('standard-local-report.json')
    assert checks['valid'] and checks['complete'] and checks['disposed_inputs']==391
    receipts=p.validate_task_receipts()
    assert receipts['valid'],receipts['errors']
    report=dict(scope='限定391输入机械挂接；补充来源字段及锁稿定位检查，不是全池或正式接受',
                valid=True,inputs=391,nom_inputs=372,tp_inputs=19,source_rows=len(sources),origin_claims=len(origins),
                source_qualification_records=len(verified_rows),locked_evidence_files=len(verified_locks),
                source_kinds=dict(Counter(s['source_kind'] for s in sources)),
                access_dates=dict(Counter(s['accessed_at'] for s in sources)),
                official_receipt_registry=dict(valid=receipts['valid'],receipt_count=receipts['receipt_count'],errors=receipts['errors']),
                identity_interfaces=[1189,1199,1729],pipeline_sha256=sha(ROOT/'scripts/novel_pipeline.py'))
    dump(folder/'verification-report.json',report)
    print(json.dumps(report,ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()
