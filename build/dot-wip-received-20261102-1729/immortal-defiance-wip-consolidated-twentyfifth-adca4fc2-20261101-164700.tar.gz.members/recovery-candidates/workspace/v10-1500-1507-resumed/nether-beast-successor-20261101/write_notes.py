from pathlib import Path
import hashlib,json,datetime
r=Path('.');o=r.parent/'v10-1500-1507-resumed/nether-beast-successor-20261101';base='data/editorial/m5/local-20261031/v10-1500-1507/'
h=lambda b:hashlib.sha256(b).hexdigest().upper()
proof=json.loads((o/'1505-1506-nether-beast-exact-spans.json').read_text())
text='''# SU1505–1506: four bounded inherited-spelling corrections

Actual producer: `/root/resume_1331_1338_drafts`, continuing my original literary responsibility. New record dated 2026-11-01, 05:07 UTC; it does not rewrite old signatures or claim another author's original reading. This is execution of the already accepted SPECIES/29 spelling, not a proposed new species, rendering or independent A. Root is the sole formal writer and installer.

## Exact scope and actual reading

Root explicitly assigned SU1505 P54 and SU1506 P16/P20, then expressly included SU1505 P1 at 05:05 after I reported that additionally encountered occurrence before modifying a candidate. The final scope is those four English spans only. The two specified units were enumerated for this one actual spelling; no whole-book search, replacement, new M1–M4 decision or M6/M7 work was performed. SU1510 and SU1523 belong to other producers and are not part of this output.

At 05:05–05:06 I read the exact current SPECIES/29 item, complete selection, owner/promotion and candidate records through `scripts.editorial_delta.read_evidence_selection`, plus the applicable current C/A rows and the original retained full decisions described below. The historical reader resolved the inherited item/candidates; I did not infer the owner from a neighboring row or reconstruct retired build files. I then checked the four complete Chinese/English carriers and necessary local contexts: SU1505 P1–2/P53–55 and SU1506 P14–17/P19–21. The four local source records were mechanically compared with the immutable current generated paragraph registry before producing the successor. Their exact complete source strings, lines, hashes and patch arrays are in the accompanying proof. All four have patch_ids[]. This does not change the different existing chapter patches at 1505P6 and 1506P72.

The already completed full bilingual self-comparisons and separate continuous English reads of the original chapters remain effective and credited to their original actual times. They were not repeated or newly claimed here. At 05:07 I read the four resulting whole English carriers again, retaining the surrounding continuity just checked. A word-boundary space changes neither pronouns, punctuation, voice, scope, rhythm of spoken words nor the comic fear/confidence sequence. No annotation was introduced to explain an ordinary spelling correction.

## Precise positive accepted edge

All paths in this section have base `data/nomenclature/batches/attempts/`.

- Current P `M3-N2N4-20261011-SPECIES.cultural-20261022.producer.json`, 2448636 B / `ABF978416DFB7437D24FFDD558CAC5FCDE2CCC5D5A735AEB60D9D3322F8902BA`, read through the corresponding `.producer.reading.json` (1947311 B / `5B4B5D773860E527B2348423C178DB64E519071D25EBA6F76B37E3E8CD8CFF06`). Exact pointers: `/item_records/29/exact_current_projection/{item,selection,promotion,rendering_candidates}` and `/item_records/29/effective_inherited_literary_chain`. NOM-000759 幽冥兽, owner TERM-0436, selected REND-004828: **nether beast**. The selection's conditional-constructions/limit fields are empty, matching alias/variant arrays are empty, and the owner preferred form is the same two-word spelling. These empty fields alone are not a proof of universal absence; the positive full choice and retained applicable use limits govern here.
- Current C `M3-N2N4-20261011-SPECIES.cultural-20261022-counter/counter-review.json`, 31097 B / `075E52C8D4C69802E9A17C3A20EE564223F5D7FB514A665C2436A9B1402B6087`, `/item_reviews/29`: unchanged-effective-chain inherited, accepted recommendation. Actual C `/root/m4_bilingual_counter_astra`.
- Current A `M3-N2N4-20261011-SPECIES.cultural-20261022-adjudication/adjudication.json`, 78387 B / `3CBE25BA5BE93CBF831334B6912045769D6CAC559289F252AED653529F4DA9D3`, `/item_adjudications/29`: accepted REND-004828, owner TERM-0436, unchanged-effective-adjudication inherited. Actual A `/root/m3_final_places_wanglin_a_20261018`. These current bindings do not claim fresh whole-book literary reading.
- Original P `M3-species-20261007-complete/decisions-inherited.md`, 42619 B / `51B40B013E0ADB7330A8D54D8421CFC72ACD8DA14CC26B8BE75898F049CEC984`, full L40: main **nether beast**, plural **nether beasts**, local **inside the beast**, underworld beast rejected; a living carrier of interior space, not a location or assertion of hell. `decisions-final.md`, 15082 B / `F900FFF6F16BAD9AB62E6704F70FDA6BA412D1BD3E40E478A51DF4BBFF9958E8`, actual introduction/priority and retained-main clauses preserve that original table rather than create a closed spelling.
- Original `producer-inherited.md`, 122921 B / `0675DAA0D930A61DE68C9A5A44572EE26EA183FA0EECF186445315A24001674A`, complete L273 explicitly covers SU1504–1506: courage beside Wang Lin, fear when separated, child/cat similes not species changes, and Nanyunzi's suggested observation of the golden storm not an established general rule. The full applicable L271 was also read: its process prose has an isolated `netherbeast` in a warning, but its own exact short forms elsewhere use **nether beast**. An incidental unseparated token in explanatory prose is not an explicitly selected variant and cannot override L40/current selection. I do not turn that old typo into a new spelling license.
- Successor P `producer.md`, 48814 B / `255F004B32CFEE16D723A1C519B2563B5FA4DAC5A4479F22C7F098F5AF9A32E7`, complete applicable L19/L51 retain title/local short forms with **Nether Beast / nether beast**, soul-versus-mouth distinctions and the 1504 reversal. Title capitalization does not authorize closing the word space in these four ordinary narrative/dialogue noun phrases.
- Original C `item-review.md`, 18507 B / `2E89571B087B709F6C7D985E1411031CD2911DAA973B5EAE32DEB429BF0057BA`, full L38 supports **nether beast**, dark name without an infernal location claim, early timidity/later state differences, conditional swallowing/storm/space-stone use. The complete `counter-review.md`, 11809 B / `22856D944FEF458D0A556DECB885F96486E06B5E94A029DE3AE1321655D7FE1A`, was read for priority, local conditions and limits; its general allowance for expressly judged morphological choices is not an item-specific grant of this closed form.
- Complete original `adjudication.md`, 6654 B / `0C09020A68CF94B37A2DEC0A3A88CA942721D7AD18521A7DC11C8790A0322163`, accepts the effective P/C choices with their real local conditions. Its L15 summary `Nether Beast` retains the same separation and temporal/disclosure limits. Original inherited P `01a11480-8300-72c0-8663-34fd066c3cb8`, successor P `01a1154b-068d-76c3-b8f9-0298ea83972b`, C `01a1157b-60bf-7d20-864f-097978ad96f2`, A `01a0b8cd-4168-7bb2-a7fd-afa33b150d85` keep their own responsibility. I have not re-adjudicated their root or converted their earlier reading into mine.

**Application:** all four source strings expressly say 幽冥兽 and continue this same beast: narrator's bristling/bravado at 1505P1, narrator's frightened return at P54, the remembered comparison and requested observation in 1506P16, and the beast put away with Lingdong and Zhou Jin at P20. P16 does not establish a new species or a new fully proven effect. Ordinary recollection, similes and distinct human companions stay unchanged. No truly accepted closed-form construction for these uses was found in the exact effective edge just read. The correction therefore applies the positive selected **nether beast**, not an exhaustive historical negative claim.

## Exact successor and preservation

The original production notes had already promised lowercase **nether beast** (notably L90/L255), but the four actual formal English tokens violated that spelling. I acknowledge that discrepancy; I do not retrospectively call the old tokens authorized. The original frozen notes and full JSON bytes are preserved. This record corrects present execution, not old reading/signature history.

Only four ASCII spaces are inserted: `netherbeast` → `nether beast` once in each listed carrier. Full original and successor carrier strings, source anchors, UTF-8 locks, zero-based raw-file offsets and exact byte reconstruction are in `technical/1505-1506-nether-beast-exact-spans.json` under this batch. There is no global replacement beyond the four source-bound occurrences.

'''
for row in proof['units']:
 text+=f"- `{row['source_unit_id']}`: original {row['old_lock']['bytes']} B / `{row['old_lock']['sha256']}` → successor {row['new_lock']['bytes']} B / `{row['new_lock']['sha256']}`; {row['paragraph_count']} segments, two inserted spaces.\n"
text+='''
Raw reconstruction confirms every other byte is identical, including both titles, source hashes, ordered segment IDs, status, unit-level first notes reference and all annotation states. SU1505 has no segment annotation; SU1506 P37's complete accepted east-motion annotation remains byte-identical. Neither that earlier A nor any other local A is asserted to have reviewed a new full sentence here. Both files remain **draft**, and this revision creates **zero new source-paragraph coverage**.

Native standard-library validation was actually run at 05:07 on the two exact candidate files with their inherited current source units/paragraph records: 135/135 complete nonempty aligned segments, valid, zero errors, zero warnings; validation_only=true and entry_authorized=false as appropriate for a helper's scratch candidate. This is mechanical validation, not independent literary acceptance. Original 483-paragraph full checks are inherited, not rerun. No claim is made about other units' current spelling.

Root must preserve the exact old formal versions and then perform its own four-span raw reconstruction before any atomic replacement. I will cmp the newly placed producer record/cumulative append/proof/QA and then the actual formal successor bytes. Until root's installation, these are candidates only. No formal project file was written by this producer.
'''
pp=o/'1505-1506-nether-beast-spelling-successor.md';assert not pp.exists();pp.write_text(text)
before=(r/(base+'production-notes.md')).read_bytes();assert len(before)==96460 and h(before)=='2912B913D6D7B0E4F55F67584D695DFB3A6E1581D2C9231B4D101144674291A9'
append=f'''

## 09 — bounded nether beast spelling successor, 2026-11-01 05:07 UTC

Actual original producer `/root/resume_1331_1338_drafts`. The full prior 96460 B / `2912B913D6D7B0E4F55F67584D695DFB3A6E1581D2C9231B4D101144674291A9` remains an exact byte prefix, including all prior claims/signatures and eight complete drafts' original checks. Those historical locks are not silently relabeled current after this correction.

Current record: `{base}local-issues/producer/1505-1506-nether-beast-spelling-successor.md`, {pp.stat().st_size} B / `{h(pp.read_bytes())}`. I actually read the precise current SPECIES/29 item/selection/owner and applicable original P/C/A conditions, then four complete source/English carriers and necessary local context. Positive choice **nether beast** controls; incidental `netherbeast` in old explanatory prose is not an accepted variant. My original notes promised the two-word form, while these actual four prose tokens failed that promise; this successor repairs that discrepancy without rewriting the first notes or original signatures.

Only SU1505 P1/P54 and SU1506 P16/P20 are changed, each by inserting one ASCII space in `netherbeast`. Root expressly included the additionally observed P1 before candidate production. No other unit was scanned for this new assignment. No sense, speaker, owner, punctuation, source, chapter title, metadata or annotation changes: both original unit notes continue pointing here; SU1506 P37's full mandatory note is preserved. The four resulting whole English carriers were locally read at 05:07; earlier complete bilingual and continuous-English checks are inherited, not repeated. This is a spelling-inheritance correction, not a newly adjudicated name or whole-chapter approval.

'''
for row in proof['units']:
 append+=f"- `{row['source_unit_id']}` original {row['old_lock']['bytes']} B / `{row['old_lock']['sha256']}`; candidate successor {row['new_lock']['bytes']} B / `{row['new_lock']['sha256']}`.\n"
for fn in ['1505-1506-nether-beast-exact-spans.json','1505-1506-nether-beast-qa.json']:
 bb=(o/fn).read_bytes();append+=f"- Proof/QA: `{base}technical/{fn}`, {len(bb)} B / `{h(bb)}`.\n"
append+='''
The proof reproduces all four source-bound raw replacements and confirms all remaining bytes and fields identical. Actual native candidate validation: two complete drafts, 62 + 73 = 135 paragraphs, zero errors/warnings. New coverage is zero. Root alone places/freezes/installs; the producer will confirm placed bytes and final formal cmp. No M6/M7 or new assigned chapter range is started, and no frozen prior P/C/A is amended.
'''
nb=before+append.encode();np=o/'production-notes-09-nether-beast.md';assert not np.exists();np.write_bytes(nb)
for p in [pp,np,o/'1505-1506-nether-beast-exact-spans.json',o/'1505-1506-nether-beast-qa.json']:
 print(p.name,p.stat().st_size,h(p.read_bytes()))
print('PREFIX',nb[:len(before)]==before)
