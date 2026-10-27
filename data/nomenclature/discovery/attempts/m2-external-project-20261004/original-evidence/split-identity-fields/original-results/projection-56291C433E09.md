# 813 → 514 identity projection proposal

**State:** producer proposal for independent counter-review; not accepted, not a receipt, and not a PROJECT control. This is limited to the current M1-corrected 813/514 projection. The timed-out mixed-field task `01a10380-b016-7240-8d80-38068b2d6360` supplied no deliverable; its other 92 fields and 18 exits are out of scope and are not restarted.

## Decision proposed

Retire `NOM-000813` into `NOM-000514` as the same person, with no independent active `夜无忧` surface. The active name is `叶无忧` under 514. Keep 813's stable ID and its pre-M1 spelling evidence as superseded history; do not preserve `夜无忧` as a current alias or form.

This is the narrow missing M2 identity projection. The bounded-exclusions adjudication expressly left 813's formal exit and 813→514 projection open. Its accepted scope permits reuse of the M1 correction and the old-form screening interface, but does not itself accept a merge. The earlier night-and-two-lords adjudication accepts a strong unresolved same-person relation, not an alias, a completed merge, or a finding that there are two people. This proposal supplies the concrete projection for independent review; it does not backdate either decision.

## Minimal evidence and source boundary

- Current critical snapshot: `D7587CC49EF6DF29944F00F8FA821E2333D02A842CB28B13CF98A38037958D00`.
- The accepted and implemented M1 correction changes seven occurrences of `夜无忧` to `叶无忧` in `SU-000899-P0039` (2), `P0040` (1), `P0041` (3), and `P0043` (1), using patches `PATCH-M1-R1-L56849`, `L56850`, `L56851`, and `L56853`. `P0046` is not a repair passage. The current 899 passages therefore support the corrected surface; no M1 re-review is proposed.
- The accepted M1 reasoning connects the 899 recollection with the person named `叶无忧` in the surrounding narrative. The older adjudication preserves the uncertainty and knowledge limits in the recollection; this projection does not infer authorial cause, a hidden second name, or a separate bearer.
- The active 514 record already has the precise current local anchor `SU-000409-P0044`. Its supported local-use claim is `ZHOR-002994` in the formal tables and successor `ZHOR-006545` in the old staging candidate; both quote Wang Lin's “看在叶无忧的份上”. Their claim text also cites `SU-000425-P0025`, which explicitly identifies first-generation Vermilion Bird Ye Wuyou. Keep those roles distinct: P0044 is the active claim locator; P0025 is its explicit identity corroboration. Neither is replaced by the corrected 899 recollection.

## Proposed row projection

### `items.tsv`

For `NOM-000813`, propose these exact changes in the reviewed successor projection:

| Field | Current formal / old candidate | Proposed value | Treatment |
| --- | --- | --- | --- |
| `zh_form` | `夜无忧` | `叶无忧` | Correct the retired row's surface to what its current P0039 anchor now says. The obsolete spelling remains in the historical claims and name-analysis rows below, not as a live form. |
| `research_status` | `rendering-review` | `deprecated` | Retire 813 from active identity/input coverage and link its retirement to `NOM-000514`. Keep the ID; do not delete or recycle it. |
| `notes` | Existing text | Append the retirement cross-reference and state that `夜无忧` is a pre-M1 source reading retained only in superseded history, not a current spelling or alias. | Preserve all existing notes. |
| `first_source_unit`, `context_anchor` | `SU-000899`, `SU-000899-P0039` | unchanged | After the surface correction, P0039 attests the current spelling. |
| `source_status`, `alignment_issue_ids` | `clean`, empty | unchanged | The accepted M1 correction is implemented; do not invent a new unresolved issue. |
| `canonical_owner_id` | `ENT-0348` | no transfer in this proposal | See the bounded owner-release suggestion below. Do not assign `ENT-0199` to 813. |

Keep the `NOM-000514` active item row and its `叶无忧`, `SU-000409-P0044`, and `ENT-0199` values unchanged. Do not broaden its biography, techniques, or other relations.

### Claims and names

- On the formal table, change only `ZHOR-003605.status`: `supported` → `superseded`. Preserve its ID, source, P0039 locator, captured pre-M1 excerpt, claim text, access date, and receipt pointer. Append a note that this is the former critical-text reading and is no longer evidence for the current D758 text or an active alias.
- In the old staging candidate, make the equivalent lifecycle change only to `ZHOR-007079.status`: `supported` → `superseded`, with the same historical explanation. It is candidate-only, not a formal row. Do not promote the old staging file.
- Keep `ZHOR-000922` and `ZHOR-001719` superseded with their existing history. In staging, `ZHOR-003605` is already superseded; retain it as history. Do not overwrite or redirect any of these rows to make them active under 514.
- Keep 514's currently supported local-use row (`ZHOR-002994` formal; `ZHOR-006545` in staging) under 514 and at `SU-000409-P0044`, with the existing P0025 corroboration in its claim text. The older 514 claim `ZHOR-000604` remains superseded.
- Keep `NAME-000157` and `NAME-000353` for 813 superseded; their old `姓夜` analysis and `Ye Wuyou` field do not become current structure or a spelling variant. Keep 514's `NAME-000081` in its existing superseded state. This task creates or approves no new name-analysis or English form.

### Forms and dossier lifecycle

- Neither formal nor staging `forms.tsv` has a row for 813 or 514. Add no row for `夜无忧`, `alias-surface`, or `orthographic-variant`; after the M1 repair it has no current exact anchor as a name form.
- Formal M2 dossier `DOS-001570` and M3 dossier `DOS-002596` for 813 are already `superseded`; preserve their receipt history. The staging candidate's M2 row `DOS-007322` is marked `accepted` but belongs to the old candidate. In a successor candidate it must become `superseded`, retaining its receipt pointers and recording that 813 has been retired; it cannot remain the active dossier of a deprecated item. The older candidate dossier `DOS-004056` is already superseded.
- Keep 514's supported local-use claim and active M2 dossier (`DOS-007105` in staging) with 514. Its older `DOS-002297` M3 dossier is already superseded and stays historical.

## Owner and acceptance limits

The old M3 pointer `NOM-000813 → ENT-0348` may need clearing because 813 is proposed for retirement. Suggest only that exact stale pointer be handled through the currently authorized owner-cleanup list, if it is listed there. This proposal does not clear it, add it to that list, or redirect it to `ENT-0199`; the 514 pointer remains untouched. The independent counter and later controlled writer decide the applicable formal handling.

No formal table, M2 snapshot, receipt, owner, PROJECT control, or source file is changed here. The item retirement, active-claim lifecycle, and any owner cleanup still require the applicable independent review, adjudication, and controlled formal route. This proposal claims no English decision, external research, full 514 review, or stage acceptance.

## Input locks

| Input | SHA-256 |
| --- | --- |
| `data/nomenclature/discovery/r1-20261004-bounded-exclusions.adjudication.md` | `80DF839E555D2A01B01CF68F47EF5AA9D3BAEB53135379A99B20A87A4D5AA519` |
| `data/nomenclature/discovery/r1-20261004-bounded-exclusions.counter-review.md` | `CB43D47E864333A0632F14BFB0A37137EC070E022CCF1CB5624F1B5062CEC7DD` |
| `data/nomenclature/discovery/r1-20260919-yewuyou-m1-repair.producer.md` | `8DADDCFABFE449F19261188B1CF0BDB59A172F2275CE951CE3C13E282330298A` |
| `data/nomenclature/discovery/r1-20260919-yewuyou-m1-repair.counter-review.md` | `E332C0E07A3433E7950685C205AEF59D13AFB4FB18FF746F34594046EA4EC6FF` |
| `data/nomenclature/discovery/r1-20260919-yewuyou-m1-repair.adjudication.md` | `3C1C4EF176F6CE28B328835498BE4F08D12949A5D3E56164613BA1B580C5A1CD` |
| `data/nomenclature/discovery/r1-20260919-night-and-two-lords-rework.adjudication.md` | `8F8B3DEBEB7D931B4AE68244F78832CE1C2CCBC0E9CCC2EA1B5629390F1C9C9A` |
| `data/nomenclature/schema.md` | `46C402F0B2E15BAFE3C82E7E5D2AD600E956D3B47297CB46BD1041458D8C5273` |
| `data/nomenclature/items.tsv` | `72ACEAC00A61C131B08EDC2E6A11D80F6FB79BF9706DC5CEB0732B663CC3DB7F` |
| `data/nomenclature/forms.tsv` | `F3B0E4C186266D3DD126D66B13389C687141492FA9C7358EFB5DEACB00BB75EC` |
| `data/nomenclature/name-analysis.tsv` | `A4C7CE2464DC1FC81FBA66B28179A0B3B54395F27A2432774FBB2E90BFE429D8` |
| `data/nomenclature/dossiers.tsv` | `2EE8478B4D99057F0B972BE71E1ED942C036A4E4E9B729F522B87482D70A9EFC` |
| `data/nomenclature/chinese-origins.tsv` | `1C91EB38DD0B87D1913ADAC2D7B5EE3579BF0D680CCC1EF7390D361C188676A2` |
| `build/staging/m2-repair-20260828-candidate/nomenclature/items.tsv` | `A47C164CD62E64C4E46A5F843E80A66B28F9D628A7A68D76B303B8EA21DB7048` |
| `build/staging/m2-repair-20260828-candidate/nomenclature/forms.tsv` | `7FA69A4DEA1F02F751C5D914B30E3748390345D9ECDCA8E8E525B2BD16AEF26A` |
| `build/staging/m2-repair-20260828-candidate/nomenclature/name-analysis.tsv` | `FAA46258EA412F82A0651BF4C9D2702541B547ED0E4CD95E88F7E557E9623A8C` |
| `build/staging/m2-repair-20260828-candidate/nomenclature/dossiers.tsv` | `C06343A60DA85CFDA157609ACC7686E20DC2B053C752407D5ABE83235F4C3BAC` |
| `build/staging/m2-repair-20260828-candidate/nomenclature/chinese-origins.tsv` | `A90018740A2E475041C18C6D2AC60E1844398900F3E587443DF4CF5829EA9000` |
