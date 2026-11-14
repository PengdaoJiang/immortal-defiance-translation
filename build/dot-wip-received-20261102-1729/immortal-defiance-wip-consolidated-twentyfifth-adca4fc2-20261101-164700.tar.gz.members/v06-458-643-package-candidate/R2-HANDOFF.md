# TR-V06 r2 exact input successor / root intake candidate

## Exact new input

- Candidate: `volume-input-manifest-r2.json`, **116151 B**, SHA **F3A03B1E3D0FB8A851ECA6725BB2EEAE628CB9EBFBC403B6B6D7D6BA07E383BE**.
- Formal intention: `data/editorial/m5/local-20261029/v06-642-643/volume-input-manifest-r2.json`.
- New governed M5 subject: **5B4BE013D14EB9DA5E1C765F64C28475F08B469CF5F45EB9BE0E301537D2CBD6**.
- Preserved original manifest: `volume-input-manifest.json`, 116148 B, SHA **F2530AB8A8A38D9D9FED5ACE29BCFA9FA5FE9BEA8FC449B93C9437CCB5ECAC55**, old subject **C0C2AC0E5A8C368EA22F90A7E33D29A2DC6D91264F0567DFDAD94816EF36415C**. Do not overwrite.
- Old exact unit/note bytes read with `git show 62e98e63d7d4cb66ca074f325e31274ae8c34cd8:EXACT_PATH`; all old identities match initial manifest. No old build reconstructed.

Counts remain **186 units /11434 paragraphs /185 required titles** (SU522 no source title). Actual P220 direct **58/3587**, inherited **128/7847**. Original P27056/3484, P21956/3402, P22816/961 retained. No whole-unit authors reassigned for partial successors.

## Exact bounded change for the actual producer

`manifest-r2-delta.json` contains full old/new seven English strings and all four appended note portions, with full old/new byte locks. Only seven `en` fields differ; every other JSON field is identical. Other **180 units, 20 notes, 14 common inputs, scoped status selection and all responsibility groups are unchanged**. Technical comparison is not a claim to have performed P220's reading or literary judgment.

| Unit/actual anchor | Old bytes / SHA | New bytes / SHA |
|---|---|---|
|SU-000461-P0047|21564 / `6C33E47E37A1C675418592337F1EFFE85373244107127634874B552C30A6695A`|21556 / `BDF9E4A8D10CB8D5D5340DE7438A4867F6AA1344916CBC09820B00A3F55B7C95`|
|SU-000498-P0002, SU-000498-P0036|18773 / `B2E2A8AF16E64B194F8598107A3B9DED66D8EDE71C74C5B6BA68FCB0F613F52E`|18766 / `D4A0B92A2F38F5494AC3E63D17EF3E7C704CF146FCC8D5362D804D5204A45038`|
|SU-000499-P0042|19677 / `28AB289F36E1DEC764B7171825C11B656E569029D4C91A47CBABACC3FEDF4C52`|19669 / `CD4FBA054A27D94DA95C76A5063129A1733B3AB42CF66AAC084FBDDE588B81D8`|
|SU-000501-P0064|21215 / `7F8521B7D1BBE6AC6D869AE890188FBD85AD4BEDD1726E1CF9100FBFFD73432A`|21216 / `F634BBAB9F06CD3EE636839DE2757C17A93831B89F3882E8CE988C17A6EB41BE`|
|SU-000562-P0002|20506 / `96EE894E19AAF5F1EFCF8A3EB26473E39F45F1D22319B47E9E6D017800011D97`|20517 / `DFC6C49B25A9E42ABF4136254A068BF64715E0AA283F1C3D8455CCAA6CDEA9A0`|
|SU-000584-P0070|21590 / `9C0A95FEFB95025D654A21473B03CFBAFD1363C00A73DBD45E147ECBDBB6690E`|21594 / `6E855314A7F7FE5ACC49B7F84E2F75B1125E785E7810633D20629105A505439B`|

Four production notes have byte-identical complete old prefixes and appended exact author responsibility only:

| Note range | Old bytes / SHA | New bytes / SHA |
|---|---|---|
|v06-458-465|27266 / `A7310702E2D475706F6851837D913D91FE917E2615643BFB7F121E3655343B80`|29853 / `F3FFB61A0937D0AB7B64568B0CBB9D9C4748527B4E8CF9EB640125CB526FEF6C`|
|v06-498-505|25411 / `4024DB799B8121A535A7DAB807E5D3159ECE1688BC9D93C0FEDE11269CD0E7DC`|28443 / `6CD48F12EEB26C1A9AE770E58FFED030C5B629E8EB0633E3E793C75631BFB479`|
|v06-562-569|25720 / `7404C42AB90D719207B1F9F0DF35FDD2DEFCDB4CA8020F6A966EBAD9F6090EDD`|28098 / `DCC59B6F4B9E5354C4F937C88E1432D82E8C78262062C26A537419A89D4E156F`|
|v06-578-585|43815 / `80783C61DF4692EEA7B33D3E30AAE14482A05B86BB0ACFAC52F8513DB09A1E30`|46253 / `AD2D0CF901E4BB686CCB102094B1DD8E8CC09BC2F36A8565F2E8062696E3EB7A`|

## Actual P and root boundary

P220 (`/root/complete_su220_draft`) reads these actual changes and freezes its own substantive dossier against **new manifest SHA and new subject**, retaining its true bounded reading/inherited authorship. No instruction to freshly reread the other180 chapters, and no technical substitute for P judgment. Intended dossier: `data/editorial/m5/local-20261029/v06-642-643/volume-producer-dossier.md`.

Required one exact declaration each: `task_id`, `role: producer`, `stage: M5`, `scope_id: TR-V06`, new `input_sha256`, new `subject_sha256`, `formal_target` and actual `confirmed_at_utc`. Existing parser accepts plain or `- key:` fields, optionally one backtick pair; duplicate same-value or conflicting fields are rejected. Hashes must be full uppercase64HEX; freeze actual UTC seconds. The preliminary22159-byte text is not silently promoted or signed by this helper.

## Narrow root intake tool

`install_v06_m5_producer.py` is **21709 B**, SHA **885135B0D9A7104B9472BA740427F59C2EF4F9C97DE4388AF9BF8D0C152D2A5F**. It imports exact existing V06 preview (SHA E8BFA9C1...) and V05/V01 native primitives. No code was applied to formal repo.

After root installs unchanged r2 and real frozen dossier, default read-only preflight:

```sh
python -B [historical staging path omitted] \
  --repo . \
  --producer-task-id /root/complete_su220_draft \
  --input-manifest-path data/editorial/m5/local-20261029/v06-642-643/volume-input-manifest-r2.json \
  --input-sha256 F3A03B1E3D0FB8A851ECA6725BB2EEAE628CB9EBFBC403B6B6D7D6BA07E383BE \
  --dossier-path data/editorial/m5/local-20261029/v06-642-643/volume-producer-dossier.md \
  --dossier-sha256 "$REAL_DOSSIER_SHA256" \
  --confirmed-at "$REAL_P_FREEZE_UTC" \
  --receipt-id "$ROOT_UNUSED_RECEIPT_ID"
```

These shell variables must be supplied from real P/root facts; no ID allocated or guessed here. Only root, after independent technical review and successful real preflight, may add explicit `--execute`. Default does not install. Existing native assembler writes only its temporary registry during preflight. Only the existing `_atomic_replace_file_set` can replace formal registry+control together with post-install verification/in-process rollback. The tool does not install/rewrite prose, manifest or dossier; never Git or upload.

Validation deliberately stays scoped: new V06 native unit QA and actual governed subject; real dossier exact fields/hash; existing native selected receipt validator for the seven producer outputs; exact original six receipt/manifest/dossier locks, supplemental real old literary dossiers, and metadata output; derived14-scope order/shape; all other control rows and all M6 identical. No old-volume unit QA or full all-volume package QA result is asserted or synthesized. Successful candidate structurally has7 produced scopes; M5 PROJECT incomplete, M6 untouched. Duplicate ID, existing V06 producer/scope, stale inputs, changed old binding, changed other active scope or M6 activity fail.

`v06-intake-technical-verification.json` records31 narrow positive/negative tests, current r2 freshness and direct code dependency hashes. Receipt fixture was only in memory; original native atomic writer was tested only on two disposable temp files, including forced verification failure restoring both original bytes. No real receipt assembler/intake main/execute transaction was run by this helper. Actual final transaction remains root-only after real P freeze and ID allocation.
