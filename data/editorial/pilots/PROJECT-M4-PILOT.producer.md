# PROJECT-M4-PILOT producer dossier

producer_task_id: `/root/m4_pilot_producer`

subject_sha256: 1E5453ADC2825D6405EB698AFB943A91FAD1C959C874ED1836C5D12C1527B5B1

input_manifest_sha256: 8DA559BDD7B4B00A1EC47ABF0A0DB5CCB2125400E8046C9F455BDABC8828B652

## Canonical input manifest

The input hash is SHA-256 over the UTF-8 bytes, with no trailing newline, of the following lexicographically key-sorted compact JSON. Arrays retain the locked sample order `PILOT-001` through `PILOT-007`. Each `sample_governed_sha256` is the governed payload hash supplied for that sample; each `dossier_sha256` is the current producer-evidence byte hash. `pilot_governed_sha256` binds the stable governed pilot payload. Receipt IDs, dossier paths, and control-file `updated_at` metadata are administrative linkage rather than governed subject content and are intentionally excluded from this projection.

```json
{"candidate_sha256":"A610F12EBF45B372641465F8C9D0D1F76F83BB84206BF4A3BC1BFC7DD54A21D6","m3_snapshot_sha256":"7D69ED57D1B56E25061C7D4819B9B73D3636A1C607F2F8A6B57FC5C6452802E1","nomenclature_manifest_sha256":"E64DDB425B8703D6BA0671AD6C278EB6B0B5086B91570C3AEC9F61EEC9ED72AD","pilot_governed_sha256":"1E5453ADC2825D6405EB698AFB943A91FAD1C959C874ED1836C5D12C1527B5B1","producer_task_id":"/root/m4_pilot_producer","samples":[{"category":"normal-narrative","dossier_sha256":"5CB4933905F78CA93A05BD70F7198BE5A99882C1427E31786C08F5CE2EC063F6","sample_governed_sha256":"475FCA9C5570413E38D2D85EA1FC7FBB4E548445A9D20404B17585BA3E54366F","sample_id":"PILOT-001","source_unit_id":"SU-000058","source_unit_sha256":"020730599DF5FDDC9D672F5B0B450E8C5CB369EC16EA51D5C18318F9022995BE","target_segment_count":8},{"category":"combat-spatial","dossier_sha256":"2C2268FAC89254FF282816FD817467BBB5DF4D87A8213BE148810F187626FEFE","sample_governed_sha256":"6F921978215D6BC219DE57FA656DAE486B0C9792C70B6D6866F0785287A86918","sample_id":"PILOT-002","source_unit_id":"SU-000124","source_unit_sha256":"61464EEC9E6FCA4547F947E81AB07DF4E0F0A83E77EE18A8BA6CA490B1951E31","target_segment_count":5},{"category":"cultivation-exposition","dossier_sha256":"AAEDB6426F311528A53550ACA928CC19E81DDB6216A89145BFC017E982AD0C44","sample_governed_sha256":"7B3CD94AE96610B04F0B00611D42050E7846E9678800AC7C1B8DFC3772E7CFB6","sample_id":"PILOT-003","source_unit_id":"SU-000425","source_unit_sha256":"9EFF9F41AA4F0167E3CA3D666B295E4F64802939E895ACE143C0941B817D6F06","target_segment_count":6},{"category":"poetic-philosophical","dossier_sha256":"535F51FE9F1E4A874A15287CF3B852067610AE79CDC81B2BD92C344188E139F2","sample_governed_sha256":"6CDAD2494CD90BA34899598D2AAB2E16ED7848F6FE66B8F9E4BFF432E2222F1D","sample_id":"PILOT-004","source_unit_id":"SU-000268","source_unit_sha256":"D729FDFFCFA89A87556F1202101884547604A404D2F6296FFAC35AAEF5945777","target_segment_count":6},{"category":"classical-ritual","dossier_sha256":"7198BDD5FA58D37859A5A84E399381D49D549A342CC92547B1E54F0AE80C6104","sample_governed_sha256":"27AEAA45830E74DE6FF4F2228A30B1A741E8E4D07E1EAECD9082A2F6D1C39268","sample_id":"PILOT-005","source_unit_id":"SU-000799","source_unit_sha256":"0FFDD9198DA032EE48713BDE55576F8BDAE9A85396174F52F0CAD3D5B92DCBCC","target_segment_count":5},{"category":"dialogue","dossier_sha256":"4209E021E9B29B913BE08813348E4FB279A72EB16E5AD5E62E49DC603B50D188","sample_governed_sha256":"BFDCD5EAC948EEF110C79960155801D702C17E9EC6CBCBDAF012AB5A1591CFA9","sample_id":"PILOT-006","source_unit_id":"SU-000237","source_unit_sha256":"FA20DC744D2286837E4ADDA9AFDA13590CA2ECD7F435773EEA89F256EA6D43C0","target_segment_count":10},{"category":"name-types","dossier_sha256":"8CCE8DEDD69936D18BEADDC403A56D07404EF3EDAC385A53079EE6A56AC8D0B7","sample_governed_sha256":"0AE4D248C4EBA527DC5244E52C660C657D6F4EA70684EC48F355666DC0A0C41D","sample_id":"PILOT-007","source_unit_id":"SU-000951","source_unit_sha256":"F5AD7E4C01F101478B6E51FB4FF408DC96DDE2FF97025DF5B10AFC9C7AD19484","target_segment_count":9}],"schema_version":1,"scope":"PROJECT-M4-PILOT","source_critical_sha256":"852BFEA85BF31A74B95AC0E07D4322770B6046363FD6AB59607ADCBC2A60B835","style_guide_sha256":"01988A79F701C202DECD41AB2BD4F4C4D6596D2D1DC218E2C9B1C714FF8ECEC5","taste_profile_sha256":"97FD63C364191D705D94C8999FF87B9CAAF8CBFB9D136C00EA2B5EFC81748B7C","termbase_manifest_sha256":"6F0F66319A5177453D072795E1ACF0AB33FA527BE33806F4E3132027FB71ED3B"}
```

## Exact coverage and category map

The locked candidate contains exactly seven samples and 49 globally unique target segments. Every source paragraph ID appears once in its sample's target-segment coverage; the covered-ID set equals the declared source-ID set rather than merely being a subset.

| sample | category | source unit / unit hash | exact source paragraph IDs | exact target range | governed sample SHA | producer dossier SHA |
| --- | --- | --- | --- | --- | --- | --- |
| PILOT-001 | normal-narrative | `SU-000058` / `020730599DF5FDDC9D672F5B0B450E8C5CB369EC16EA51D5C18318F9022995BE` | `P0004,P0005,P0006,P0007,P0008,P0009,P0010,P0011` | `SU-000058-T0001..T0008` (8) | `475FCA9C5570413E38D2D85EA1FC7FBB4E548445A9D20404B17585BA3E54366F` | `5CB4933905F78CA93A05BD70F7198BE5A99882C1427E31786C08F5CE2EC063F6` |
| PILOT-002 | combat-spatial | `SU-000124` / `61464EEC9E6FCA4547F947E81AB07DF4E0F0A83E77EE18A8BA6CA490B1951E31` | `P0032,P0033,P0034,P0035,P0036` | `SU-000124-T0001..T0005` (5) | `6F921978215D6BC219DE57FA656DAE486B0C9792C70B6D6866F0785287A86918` | `2C2268FAC89254FF282816FD817467BBB5DF4D87A8213BE148810F187626FEFE` |
| PILOT-003 | cultivation-exposition | `SU-000425` / `9EFF9F41AA4F0167E3CA3D666B295E4F64802939E895ACE143C0941B817D6F06` | `P0008,P0009,P0010,P0011,P0012,P0013` | `SU-000425-T0001..T0006` (6) | `7B3CD94AE96610B04F0B00611D42050E7846E9678800AC7C1B8DFC3772E7CFB6` | `AAEDB6426F311528A53550ACA928CC19E81DDB6216A89145BFC017E982AD0C44` |
| PILOT-004 | poetic-philosophical | `SU-000268` / `D729FDFFCFA89A87556F1202101884547604A404D2F6296FFAC35AAEF5945777` | `P0042,P0043,P0044,P0045,P0046,P0047` | `SU-000268-T0001..T0006` (6) | `6CDAD2494CD90BA34899598D2AAB2E16ED7848F6FE66B8F9E4BFF432E2222F1D` | `535F51FE9F1E4A874A15287CF3B852067610AE79CDC81B2BD92C344188E139F2` |
| PILOT-005 | classical-ritual | `SU-000799` / `0FFDD9198DA032EE48713BDE55576F8BDAE9A85396174F52F0CAD3D5B92DCBCC` | `P0045,P0046,P0047,P0048,P0049` | `SU-000799-T0001..T0005` (5) | `27AEAA45830E74DE6FF4F2228A30B1A741E8E4D07E1EAECD9082A2F6D1C39268` | `7198BDD5FA58D37859A5A84E399381D49D549A342CC92547B1E54F0AE80C6104` |
| PILOT-006 | dialogue | `SU-000237` / `FA20DC744D2286837E4ADDA9AFDA13590CA2ECD7F435773EEA89F256EA6D43C0` | `P0022,P0023,P0024,P0025,P0026,P0027,P0028,P0029,P0030,P0031` | `SU-000237-T0001..T0010` (10) | `BFDCD5EAC948EEF110C79960155801D702C17E9EC6CBCBDAF012AB5A1591CFA9` | `4209E021E9B29B913BE08813348E4FB279A72EB16E5AD5E62E49DC603B50D188` |
| PILOT-007 | name-types | `SU-000951` / `F5AD7E4C01F101478B6E51FB4FF408DC96DDE2FF97025DF5B10AFC9C7AD19484` | `P0039,P0040,P0041,P0042,P0043,P0044,P0045,P0046,P0047` | `SU-000951-T0001..T0009` (9) | `0AE4D248C4EBA527DC5244E52C660C657D6F4EA70684EC48F355666DC0A0C41D` | `8CCE8DEDD69936D18BEADDC403A56D07404EF3EDAC385A53079EE6A56AC8D0B7` |

## Input-file and policy locks

- governed pilot payload: `1E5453ADC2825D6405EB698AFB943A91FAD1C959C874ED1836C5D12C1527B5B1`
- pilot control raw bytes observed at producer preflight, non-governed and not final-locked: `ED3C44B92ACAE804849C765F737BE6ACD436DB21E432437608F8A16EAE5E7BF8`
- producer candidate raw bytes: `A610F12EBF45B372641465F8C9D0D1F76F83BB84206BF4A3BC1BFC7DD54A21D6`
- critical-text governed projection: `852BFEA85BF31A74B95AC0E07D4322770B6046363FD6AB59607ADCBC2A60B835`
- M3 English naming snapshot: `7D69ED57D1B56E25061C7D4819B9B73D3636A1C607F2F8A6B57FC5C6452802E1`
- nomenclature manifest: `E64DDB425B8703D6BA0671AD6C278EB6B0B5086B91570C3AEC9F61EEC9ED72AD`
- termbase manifest: `6F0F66319A5177453D072795E1ACF0AB33FA527BE33806F4E3132027FB71ED3B`
- pilot-tested style-guide candidate bytes: `01988A79F701C202DECD41AB2BD4F4C4D6596D2D1DC218E2C9B1C714FF8ECEC5`
- pilot-tested taste-profile candidate bytes: `97FD63C364191D705D94C8999FF87B9CAAF8CBFB9D136C00EA2B5EFC81748B7C`

## Exclusion boundary

The seven samples were translated only from the repository's Chinese critical text. No existing English edition, novel site, platform catalog, fan glossary, translation memory, or external chapter structure was consulted. The samples do not begin M5 and do not authorize full-draft translation. Source passages that exposed unowned recurring artifacts or techniques were replaced before lock; ordinary lower-case descriptions were not promoted into undeclared canonical names. R3 was tested as a boundary and was not forced into the classical/ritual sample. No note was added merely to display research.

## Self-disproof and residual risks

The producer actively searched for failures rather than treating fluency as acceptance. The original combat and ritual selections were withdrawn when owner gaps were found. Every final sample records a plausible, near-neighbor rejected alternative and the rule it fails. Independent pre-lock review caused corrections to agency, spatial force, village geography, address, artifact ownership, realm grammar, invocation register, bodily description, gesture transparency, and source-bounded intensity.

An independent preflight counter finding then identified a producer-evidence defect in PILOT-002: source term TERM-0059 `阵法`, canonical `Formation Arts`, had been omitted from the owner table while “formation site” was incorrectly grouped with unregistered descriptions. This rework leaves the candidate, target text, sample subject, and PILOT-002 upstream input-manifest hash unchanged. It registers TERM-0059 and documents “formation site” as the reversible, controlled grammatical/local realization of `布置阵法之处`, not as a new nomenclature candidate. Exact pre-rework bytes remain preserved in `PILOT-002.preflight-rework.producer.md` and `PROJECT-M4-PILOT.preflight-rework.producer.md`; the canonical project input now binds the revised PILOT-002 dossier hash.

Mechanical self-checks found: seven required categories exactly once; 49 unique target IDs; exact source-set equality in every sample; current unit hashes matching the critical manifest; target wording synchronized between the candidate and rendered dossier text; final style/taste hashes synchronized everywhere; PILOT-002 TERM-0059 ownership explicitly bound without altering its approved target; no stale `SU-000117` or `SU-001003` selection; no old-session dependency; and no placeholder example text. Receipt IDs, dossier paths, and mutable control `updated_at` metadata are excluded from the governed subject, so later administrative linkage cannot drift this producer input projection. Residual literary risks remain explicitly bounded in the sample dossiers, especially the partial `亡／忘` echo, conventional distance hyperbole, `虎头虎脑`, relational forms of address, and the source-bounded title note for Scion of the Demonic Dao.

## Producer disposition

`LOCKED-SUBMIT-FOR-INDEPENDENT-COUNTER-REVIEW`. The producer finds the seven-sample package complete, source-exact, nomenclature-compliant, and fit for isolated bilingual counter-review. This is not self-approval: acceptance still requires a distinct counter-review task and root adjudication against these locked bytes and governed hashes.
