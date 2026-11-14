# Storage-pouch regression preflight — candidate only

- Current shared installer remains unchanged: 3034 B, SHA256 `E43B3457C0084A03A49F03A37E1B1E1862D28EEBF50B868E70B1AF9244F8B6A2`.
- Candidate `install_frozen_m5_batch.py`: 3957 B, SHA256 `52F24E28F66ABD593DDF1B1F04C61554B4D2571C1F2BD9C3B1DBE2ADE1A72ACE`.
- Exact diff: `storage-pouch-preflight.patch`.
- Test evidence: `verification.json`; all 15 small tests pass.

The only added rule rejects `bag of holding` / `bags of holding` (case-insensitive, whole English word boundaries; whitespace between words may vary) **only if the same English body segment's exact source-paragraph IDs contain 储物袋**. The diagnostic gives unit, segment, matching source anchors and the matched phrase, returning the text to its original producer. It does not rewrite anything.

Existing source-hash/schema/ordered-coverage checks remain in both paths. Hook calls at candidate lines49/60 occur before the unchanged native atomic writer at line68. A local source lookup is constructed only for the unit already under validation; no historical unit, notes, title or other word-family search is added. Ordinary `bag`, unrelated source segments and notes are untouched. Titles are explicitly outside this body-segment-only scope.

Tests extract only the actual pure helper from the candidate AST; they do **not** import or run installer main. The call-site test verifies both actual wrapper hooks follow existing checks and precede atomic installation. Fixtures do not represent real producer work or receipt/admission evidence. The wrapper was never executed, and no formal file/receipt/index/Git was changed.

Root alone may replace the shared installer after review, checking the unchanged base SHA above. This candidate does not grant literary acceptance, replace original producer repair, or repair existing 798–803 drafts.

Test command:

```sh
python -B [historical staging path omitted] -v
```
