"""Unique-outlet ID reservations only; never actual receipts or signatures."""
from pathlib import Path
from prepare_use_association import sha, js, tsv, save, rel
from prepare_abilities_rework_v8 import files_lock
ROOT=Path(__file__).resolve().parents[3]
WORK=Path(__file__).resolve().parent
OUT=WORK/'receipt-reservations-2146-projects-20261015'


def main():
    assert not OUT.exists()
    registry=ROOT/'data/governance/task-receipts.tsv'
    actual=tsv(registry)
    reservation_paths=sorted((WORK/'all-scopes-v26').glob('receipt-id-reservations*.tsv'))
    reserved=[r for p in reservation_paths for r in tsv(p)]
    seen={r['receipt_id'] for r in actual}|{r['reserved_receipt_id'] for r in reserved}
    suffixes={int(r.split('-')[-1]) for r in seen}|set(range(6001,6134))
    records=[]
    for index,(stage,scope,role) in enumerate([
        ('M3','PROJECT-M3-INTEGRITY','producer'),
        ('M3','PROJECT-M3-INTEGRITY','counter-reviewer'),
        ('M3','PROJECT-M3-INTEGRITY','adjudicator'),
        ('M2','PROJECT','producer'),
        ('M2','PROJECT','counter-reviewer'),
        ('M2','PROJECT','adjudicator')],7001):
        rid=f'RCP-20261015-{index}'
        assert rid not in seen and index not in suffixes
        records.append({'stage':stage,'scope_id':scope,'role':role,'reserved_receipt_id':rid,
                        'reservation_only':True,'actual_task_id':None,'actual_output_path':None,
                        'actual_output_sha256':None,'issued':False})
    save(OUT/'reservations.json',{'mechanical_allocation_task_id':'/root/m3_final_combination_astra',
         'date':'2026-10-15','rows':records,
         'reason':'Root explicitly authorized two new genuine chains for current2146 integrity reopening and subsequent M2 PROJECT; unknown unverified futurePROJECT numbers are not treated as occupied. No new literary or receipt identity is fabricated.',
         'preserved':'All actual registry IDs; known6001-6133 issued/reserved packages; old5010-5012. No existing output or receipt rewritten.'})
    save(OUT/'input-locks.json',{'files':[{'path':rel(p),'sha256':sha(p)} for p in [registry,*reservation_paths]],
         'other_known_reserved_segment':'6001-6133 inclusive from current safe handoff and prepared culture-three-v27; explicit conservative exclusion',
         'script_sha256':sha(Path(__file__)),
         'check_scope':'Current actual registry and current inherited reservation files only, not an archival crawl. Numerical suffix7001-7006 and exact new IDs both absent.'})
    files_lock(OUT)
    print({'ids':[r['reserved_receipt_id'] for r in records],'output_lock_sha256':sha(OUT/'output-locks.json')})


if __name__=='__main__':main()
