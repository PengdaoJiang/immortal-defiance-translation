# M2 N0 coverage-status producer rework

Status: producer rework complete; independent counter-review and adjudication must be repeated for the six changed N0 batches.

Producer task: `/root/m3_contract_audit`

Date: 2026-08-26

## Root cause

The first repair builder appended owner IDs to seven source-unit coverage rows but retained the accepted projection's `inventory_status=no-new-items`. The N0 contract requires any scope with one or more `item_ids` to be `inventoried`. This was a producer-generation defect, not a new literary decision.

The reproducible builder now derives the status of every touched scope from its final owner set: non-empty `item_ids` becomes `inventoried`; an empty set becomes `no-new-items`. The structural audit independently rejects any `no-new-items` row that still contains an item ID.

## Corrected scopes

| Scope | Batch | Corrected status | Item IDs |
|---|---|---|---|
| SU-001320 | M2-N0-V09-17 | inventoried | NOM-001505 |
| SU-001387 | M2-N0-V09-23 | inventoried | NOM-001506 |
| SU-001400 | M2-N0-V09-24 | inventoried | NOM-001509; NOM-001510 |
| SU-001403 | M2-N0-V09-24 | inventoried | NOM-001511 |
| SU-001509 | M2-N0-V10-04 | inventoried | NOM-001512 |
| SU-001533 | M2-N0-V10-06 | inventoried | NOM-001513 |
| SU-001920 | M2-N0-V12-12 | inventoried | NOM-001525 |

## Producer artifact replacement

| Batch | Archived old SHA-256 | Corrected SHA-256 | Old subject SHA-256 | Corrected subject SHA-256 |
|---|---|---|---|---|
| M2-N0-V09-17 | 6F3EEFEFB27877CD67065919CA716443D8B0E9970BB43583498DAAFDE7223A91 | E25B771E53F0080645FF8EFB05E2114E47DB782C45050973A03A56A69D23556D | 7D95877946BE01471AA04A0063ABA5B73D4460AD8AD8CA83C103848E97DD9471 | 07B7D7FC0271F872B253217CCF94C9FAC585035D29FDF177202FF3F0DF6C363E |
| M2-N0-V09-23 | 1937A67A3FEB24A26ED36E90C96BF2C4917DA9F07DEA0C877A2943A4321BADBC | 180D9D2EED7CB1BD0482D6C511EB6CB100278D25427072D7A0F01BFB7163A21C | 1FF7380A99E28B799F702787E364AB783A29308230D2B80B2B135D4AA0348124 | 78579DB23C0D43CE829515670C9004C54C051EDD7F175BF2571D6DE7584131AA |
| M2-N0-V09-24 | 7519BC10C647836C8A2F8BF7EDDEE9B3D5A37E1DD9B3CD0B5ECD68F3B1434B6C | 4DA21F58643074D4E3367F2765D69E7AECF11BA1B5FD963BE1142BEA67E10019 | 225DCBF33087AA2E1CC41C3F0389442C34EE741B08F8C93B68781A145F6F3CD6 | 16BE9CD01DB96B2818581907C9DD2D2AB3337E551C8600D1077E5102DE4F2DF0 |
| M2-N0-V10-04 | 3DC76E028C12E90A1461DAC68EC8513B3B9250A94F6667B19A954BA163F90FCD | 7A55DBDC18E5675531112AA856350D01FB298E4A2D732079A7161242B2E7836B | 02AA2597238A7BF32D245D446D45EEC81F1D3092B6015CBC388AD71652B6D359 | E86E44D75A05B91F2A06588565BB2F7840F099F22A5FC6E3BE23F17E1ADFAEFF |
| M2-N0-V10-06 | 4E24A3704BDB220730D6483ADCB56111271C4B1D536DCF99596F51AF6EAE530B | A3CFE0C188869E1D7475635D728BC432AA0608F928BD0A94B2F2810B703CEFF7 | C7C35056C749E634C1511E8B42A17459F34F1272DE3EB5CFE53524EB19E89EB4 | 8F18FCDDFF1770A6558FAD64BDD57FE686A605A6342658738CA11734C413325F |
| M2-N0-V12-12 | 939EA86112A8F06E8F40252EB06FC11956F11C76960EA2C4507E847F5600A604 | 0D6D42DA110C1C2BE634AD5CA04272E1816E044E3B806CA54DDCE50C0BB55D65 | C2640F4D49A73132232299548DD053E3822A7DD5B7B77E64428A1CF7B30D8D50 | 47CA153CCEE2DFEA8C92BE9F98A9B901A47700F86A35936C35A9A21EDA503A0E |

The six old producer files are preserved byte-for-byte under `old-producers/`. Their hashes were verified before and after copying. The previous lock manifest and self-audit are preserved under `old-lock/` with SHA-256 values `E4BF687307BF66D6C514A4DE3FFBCF40B90F84F56B1BEFFFAF593083458E4F73` and `8B73F5A404AA58FB7583C1AF3E727F52A9314E94786B8C60CE1362065859A346` respectively.

All other 25 producer artifact hashes remain byte-identical to the previous lock.

## Downstream boundary

Existing counter-review and adjudication artifacts were not edited, deleted, or included in this producer lock. For the six corrected batches they refer to the superseded producer hashes and are therefore stale; distinct counter-review and adjudication must inspect the corrected producer bytes. No receipt row, formal nomenclature table, gate, or snapshot was changed by this rework.

