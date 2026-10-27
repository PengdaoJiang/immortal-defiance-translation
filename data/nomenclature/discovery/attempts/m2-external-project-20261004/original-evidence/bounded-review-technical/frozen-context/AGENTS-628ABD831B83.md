# Workspace rules

This repository is a traceable literary translation project for 《仙逆》. English is the user-confirmed target language. Do not start pilot translation until the complete Chinese alignment and Chinese nomenclature-research stages pass their separate gates.

## Current construction authorization — 2026-10-03

The user has authorized the construction main task `01a0b8cd-4168-7bb2-a7fd-afa33b150d85` to resume: inherit the completed TP3/TP4 materials, close the full M2 scope and necessary M1 work, then complete M3 only after M1 and M2 independently pass. This supersedes the 2026-09-20 pause for these activities, including necessary rework, independent review, adjudication and controlled merges. Stop after M3; M4/TP5, pilot translation and full translation are not authorized by this continuation. Existing acceptance states do not change merely because work resumes.

Use the “当前执行入口” in `docs/workflow/continuation-20260919.md`. The main task alone dispatches and merges; use up to eight temporary CLI helpers across all invocations, with no extra persistent coordination tasks, mailboxes, services or automation. Count any native helper against the same eight-helper capacity. Full scope means complete disposition of the existing inventory and TP inputs, not representative sampling or another full-book N0 reading campaign.

## Current division of responsibility — 2026-10-03 user correction

TP has completed the translation-oriented in-book preparation layer: finding and checking concepts, imagery, relationships and constraints worth knowing before translation. Adopt that completed work with its actual evidence and limits; do not demote it to a lead that must repeat the old N0 full-scope approval cycle. The old 2,093-scope N0 re-review/recovery obligation is no longer an M2 prerequisite. Preserve its useful findings and historical status without falsely marking that historical obligation complete.

M2 receives the existing entries plus TP materials, identifies which need external Chinese cultural/provenance connections, reuses or obtains the needed evidence, and attaches it to the relevant entry and in-book interpretation. Every input needs a defensible disposition, but not every input needs new external research or a new N1 dossier. Images, allusions and phrases can require external research even when they are not named entities. Multiple entries may share supported background; one TP entry may also retain non-nomenclature guidance for later translation. A justified decision that no additional external research is needed is not a claim of exhaustive source research.

Only a concrete conflict affecting meaning, an external claim or naming warrants local in-book repair. Do not resume chapter-by-chapter discovery, rebuild a plot network, re-audit the entire TP pool, or complete an old backlog merely to satisfy superseded quotas. M2 closes under the bounded screening and review policy below, with usable links and limits and controlled formal acceptance. Then M3 performs English correspondence, naming and usage checks. Updating this route does not itself accept M2 or authorize translation.

## Current M2 execution policy — 2026-10-04

The user accepts small blind spots in external-reference discovery. Cover every input in first-pass screening; do not promise exhaustive cultural recall or require proof that an excluded input has no possible upstream source. Use temporary CLI batches: GPT-6 Luna/max screening, GPT-6 Luna/max focused external research, then independent GPT-6 Astra/xhigh review of every external conclusion proposed for adoption. Reuse valid existing screening, research and reviews without restarting them. Keep the existing eight-helper ceiling, one main dispatcher and formal writer, and no new coordination infrastructure.

Excluded/no-additional-research inputs receive risk-based and limited spot checks, not a second exhaustive item-by-item review. Record the actual checked scope and remaining uncertainty honestly; batch/PROJECT acceptance does not certify independent rereading of every exclusion. Expand checks only for a concrete systematic problem and its affected class. Substantive merges, changed identities and positive cultural assertions are not exclusions and still require applicable independent review. All proposed external conclusions are reviewed for source support, applicability to this novel, translation value and limits; a true but unhelpful connection need not be adopted.

The main task reads the locked production/review chain, makes explicit batch dispositions and merges, without becoming a fourth researcher. Preserve three distinct real task identities for accepted literary chains; where the main task produced a conclusion, another task adjudicates it. End M2 when the full pool is screened, selected research is resolved or responsibly bounded, proposed conclusions are independently reviewed, and the accepted material is attached and formally received. Retire exhaustive negative screening review, zero-omission research and unrelated historical recovery obligations from active work; preserve their records. Do not reopen completed TP/N0 or delay independent literary batches for mechanical assembly. This policy supersedes older exhaustive-disposition-review wording, not M1/M3 quality requirements or stage order.

## Completed limited authorization — 2026-10-02 translation preparation specialization

The dedicated task completed TP1–TP4 in `docs/research/translation-preparation/milestones.md` and stopped. Its authorization covered translation-specific criteria, Chinese sample reading, full-book candidate selection, independent methodological checks, and Chinese-only consumption exercises. The restrictions in this section describe that completed research task, not the newly resumed construction above. Its completed in-book findings are upstream inputs under the current division above, not automatic acceptance of new M2 external claims or M3 English choices. Preserve the experiment's original limits and records without another TP approval layer.

Keep this work within `docs/research/translation-preparation/`, necessary reproducible inputs under `data/research/translation-preparation/`, and generated output under `build/translation-preparation/`. Reuse existing read-only tools first; only if an actual gap requires it, add minimal experimental helpers under `scripts/research/translation-preparation/` without altering the production pipeline. Do not edit the baseline, patches, formal nomenclature tables, receipt registry, gates, or locked artifacts. All existing source and formal acceptance rules remain in force.

The general project `[historical staging path omitted]` supplies reusable methods and read-only evidence, not the translation objective; do not rewrite it around this application's criteria. No new persistent coordination architecture, mailboxes, or automation. TP5 belongs inside M4 only after M1/M2 independently pass and M3 passes, with explicit authorization to resume the relevant construction. See the TP plan for completion and safe-stop conditions.

## Codex-only editorial responsibility

- Codex performs all project work: corpus preparation, alignment, textual criticism, research, literary analysis, translation, counter-review, adjudication, QA, and artifact maintenance.
- The user supplies goals, taste, constraints, and any genuinely necessary direction. Never assign the user production work, form filling, textual review, bilingual editing, sign-off, or workflow completion.
- Do not simulate human personnel. Editorial accountability uses real canonical Codex `task_id` values and the receipt contract in `data/governance/schema.md`, never invented names or role labels placed in free text.
- A literary artifact can be accepted only through a producer → counter-reviewer → adjudicator chain with three distinct Codex task IDs. The counter-reviewer must examine the producer's locked output; the adjudicator must examine the locked review chain and record an explicit disposition.
- Deterministic code may verify identity, hashes, anchors, coverage, linkage, staleness, and reproducibility. Codex literary reasoning decides meaning, provenance, correction, voice, naming, and translation quality, and records those judgments in readable dossiers.
- Do not create a gate that waits for human editorial labor. If a new user decision is genuinely required because it changes scope, authority, or intended taste, request direction without treating the user as a reviewer or project worker.

## Non-negotiable source rules

- `仙逆.txt` is the immutable, user-approved clean baseline. Never edit, reformat, rename, or overwrite it.
- `source-cleaning-log.md` is provenance evidence, not novel text. Never ingest it into the corpus.
- The desktop file named in the cleaning log is read-only provenance. Never copy content back from it unless the user explicitly asks.
- All Chinese corrections must be expressed in `data/editorial/patches.json` and generated into `build/`; a patch must assert the baseline hash and its exact anchor.
- Never invent missing prose or chapter boundaries. Composite and repeated chapter numbers are local-source facts unless internal full-text evidence or a new user-supplied local Chinese witness resolves them.

## Translation rules

- Translate only from the Chinese critical text generated by this repository.
- Researchers may read the whole book and explicitly record later evidence and supported interpretation. Disclosure and voice limits apply to proposed wording at its source location, not to what researchers may know. Do not import TP experiment call limits, sample quotas or artificial knowledge-release rules into construction.
- Every target passage must retain stable source paragraph IDs. Approved source changes make dependent translation stale.
- Record names, aliases, places, cultivation realms, techniques, artifacts, measurements, and allusions before allowing ad-hoc variants.
- Existing English editions and platform catalogs are entirely out of scope: do not consult, import, paraphrase, cite, compare, or use them for metadata, structure, nomenclature precedent, translation memory, or rights evidence.
- Complete M2 input screening and required Chinese external-reference research without relying on English candidates. Inherit the existing inventory and completed TP in-book layer; do not make a fresh full-scope N0 acceptance cycle a prerequisite. Only after M1/M2 pass may N2-N4 research professional English correspondences and design literary renderings.
- M2's default workload is external Chinese-source verification and cultural interpretation for later English naming: religious, historical, literary, folk, modern and internet/genre usage where supported. "Chinese-internal" does not mean novel-internal only. Retain the minimum local sense, word boundary, name structure, necessary co-reference and disclosure limit needed to use those references correctly.
- Reuse applicable, already-checked TP and earlier Chinese findings with their evidence, versions and limits; do not rediscover them merely because they enter M2. TP's 427 materials complement the existing entries, not replace their input set. M2 screens all these inputs; independent review fully covers proposed external conclusions and risk-checks exclusions under the current M2 execution policy, not a repeat of TP's in-book preparation.
- Before additional book-internal inquiry, identify the specific Chinese meaning, cultural conclusion or later naming decision that leaving it unresolved could change. An ordinary short task rationale suffices: no new field, score, checklist or approval gate. Without a concrete impact, do not dispatch or continue it. Complete biographies, object histories, power rankings, motive reconstruction and identity/plot networks are neither routine M2 work nor completion blockers. Preserve established evidence without reopening it to extend these histories.
- A fictional referent or transparent compound does not by itself waive relevant cultural-background research. Conversely, do not force an ancient source, earliest attestation or proof of the author's direct borrowing. Reuse supported word-family background; distinguish attested background, this novel's adaptation and uncertain association.
- Preserve locked research and review history unchanged. Remove out-of-scope internal-analysis follow-ups from the active M2 workload without counting them as completed research, auto-approving their claims or creating another backlog system. Do not revive them merely because a historical dossier lists them as unresolved.
- Confirmed Chinese surname-given-name structures default to standard pinyin with surname first. Nicknames and non-surname names follow the documented literary naming route.
- No English naming or translated unit is `approved` without distinct Codex bilingual counter-review, Codex adjudication, and automated QA. M1/M2 use the corresponding Chinese-only independent review and adjudication; do not introduce English candidates into Chinese research to satisfy an English-stage rule.

## Operational rules

- Generated files belong under `build/` and must be reproducible from tracked inputs.
- Prefer the standard-library pipeline in `scripts/novel_pipeline.py`; do not create one-off transformations that bypass its validation.
- Keep research claims linked to a URL/source ID and an access date.
- Record Codex production, counter-review, and adjudication in `data/governance/task-receipts.tsv`; keep the substantive reasoning in readable, hash-locked artifacts rather than reducing literary judgment to booleans.
- Do not publish, upload, push, or create a remote repository without explicit user authorization.
