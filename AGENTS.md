# Completed-project maintenance rules

This is a traceable literary English translation of 《仙逆》. M7 is accepted and literary construction is stopped. Maintenance, a checkout, a host change or an old instruction does not authorize new translation, research, installation, dispatch or another milestone. Use the [maintenance entry](docs/workflow/continuation-20260919.md#当前执行入口) for current scope, not historical backlogs.

## Read and preserve the completed work

- Read the full text and glossary through [README.md](README.md). The three accepted delivery files live in `translation/en/master/`; structured originals remain in `translation/en/units/` and `translation/en/metadata.json`.
- From the repository root, `python -B scripts/restore_master.py --check` checks the delivery without writing. Omit `--check` only to restore missing delivery files; never overwrite drifted files or change frozen content to make a check pass.
- `build/` is disposable working space and must be empty at completed handoff. Ordinary reading, checking and restoring the finished delivery must neither require nor recreate it. Old frozen `build/master/` fields are historical provenance, not current paths to restore.
- Preserve exact locked originals, approvals, qualifications, unresolved disagreements and real task identities. Do not rewrite or re-sign evidence to change a path, host, format or version. A technical check, Git commit or transport operation is not literary acceptance.
- Read necessary domain originals or explicitly pinned Git bytes. Do not search globally by hash, revive old job trees, introduce another compatibility table, or copy whole chains and tables into every output. Historical logs need not have their old machine paths available.

## Source and literary boundaries

- `仙逆.txt` is the immutable user-approved baseline: never edit, reformat, rename or overwrite it. `source-cleaning-log.md` is provenance, not corpus text; the older desktop witness stays read-only and is not imported without explicit user instruction.
- Any separately authorized Chinese correction goes through `data/editorial/patches.json`, asserting the baseline hash and exact anchor. Translate only from the repository's generated critical text, keeping stable source paragraph IDs; real source changes invalidate affected translations. Never invent missing prose, chapter boundaries or a conjectural resolution of accepted source uncertainties.
- Never consult, import, paraphrase, compare, cite or otherwise use existing English editions or their platform catalogs, including for names, metadata, structure, translation memory or rights evidence.
- Research may read the whole book. Disclosure limits constrain wording at its source location, not research knowledge. Preserve voice, speaker, conditions, ambiguity and uncertainty; do not add artificial knowledge-release rules.
- Use the approved termbase and its actual sense, alias and usage limits. Confirmed surname–given-name structures use standard pinyin, surname first; other name structures follow the documented literary route.
- Supported religious, mythological, historical or literary correspondences may be adapted through professional English equivalents, derivatives or literary coinages. Non-identical doctrine or fictional reuse alone is not a reason to reject them or fall back to pinyin. Distinguish cultural correspondence from direct borrowing, keep concrete semantic/disclosure limits, and repair affected actual uses through their independent chain, not an unreviewed global replacement.
- Preserve useful external Chinese research and translation-oriented in-book findings with their distinct scope and uncertainty. Do not force ancient origins or reopen exhaustive negative screening, biographies or plot networks. Research sources retain their URL/source ID and access date.
- M1–M7 and TP conclusions are inherited with their real evidence and limits, not reopened by maintenance. Stage prerequisites and applicable Chinese-only/bilingual review requirements remain in the [milestone contract](docs/workflow/milestones.md).

## Independently authorized literary changes

- Codex performs editorial work; the user supplies goals, taste and genuinely necessary direction, not production, textual review, form filling or editorial sign-off. Do not invent human personnel.
- A new literary acceptance requires producer → counter-reviewer → adjudicator with three distinct real canonical Codex task IDs. The reviewer reads the locked producer output; the adjudicator reads the complete effective locked chain, addresses its conclusions and applicable actual uses, and records an explicit disposition. No self-review or self-adjudication.
- Keep readable reasoning and limits with the originals and actual receipts in `data/governance/task-receipts.tsv`, under `data/governance/schema.md`. Deterministic code checks mechanics; Codex reasoning decides meaning, provenance, wording and literary quality.
- Inherit valid unchanged work. Check actual changes and necessary dependencies, not every old package; do not reopen whole milestones for a local repair. Delegated adjudications retain their real responsibility and are not repeated by the formal merger. Partial handoffs never imply acceptance.
- Detailed source, naming, style and responsibility policies remain in [source policy](docs/editorial/source-policy.md), [termbase policy](docs/editorial/termbase-policy.md), [style guide](docs/editorial/translation-style-guide.md) and [editorial governance](docs/editorial/codex-governance.md). These are reference contracts, not standing dispatch.

## Storage and technical maintenance

- Use project-relative references, resolving the checkout root at runtime. Host relocation and regenerable cache changes do not invalidate unchanged literary acceptance. Legacy fields and packaging are not reasons to recreate valid work.
- Necessary originals belong in their existing domains: research under `data/research/` and `docs/research/`; nomenclature in its existing attempts; source/alignment in `data/alignment/` or `data/editorial/`; pilots and M5–M7 evidence under `data/editorial/`; durable target snapshots under `data/editorial/history/`; current prose under `translation/en/`. Do not create another generic build/job archive.
- Before new P/C/A work is frozen, place selected necessary originals and direct attachments in their domains and obtain producer confirmation. Reuse exact retained originals instead of copying the job tree. Before retiring temporary dependencies, verify the actual current readers and preserve necessary evidence; old nested path strings are not automatically new runtime dependencies.
- Prefer existing validated tools, including `scripts/novel_pipeline.py`; do not bypass validation with one-off transformations. Ordinary maintenance does not run whole-corpus cold admission, replay all history or rebuild full native packs. A genuinely changed basis retains its necessary validation.
- Use the existing semantic-capability adapters for platform mechanisms; absent required guarantees fail explicitly, never silently weaken. Do not serve an older technical projection as current. Tested scope and maintenance commands are in [technical guidance](docs/workflow/optimized-translation.md); historical native experiments and other projects are not prerequisites for reading this delivery.
- Keep this file and the maintenance entry short: current facts, durable constraints and necessary pointers only. Batch logs, past budget pauses, model allocations and obsolete handoffs belong in existing evidence and Git history. Add no coordination service, mailbox, persistent task, automation or new management layer.

## GitHub, authority and future coordination

- The private `PengdaoJiang/immortal-defiance-translation` repository is the multi-host exchange channel; Drive is backup, not a runtime or exchange dependency. Preserve necessary Git/LFS history and exclude credentials and machine-private state.
- Publishing, uploading, pushing, changing sharing permissions or creating a remote requires explicit user authorization. Private exchange does not authorize public publication, distribution or commercial use. Fetch and reconcile the remote tip before a mainline update; do not force-push over another host's work.
- Authorized documentation/technical coordinators may commit and, when authorized, push their scoped work without becoming literary producers or approvers. New literary installation, formal IDs and integration still have one authorized outlet across hosts, transferable rather than permanently bound to a machine or old task.
- For separately authorized future production, establish the real responsible task, scope and current Git baseline in the existing maintenance entry, confirming any previous writer has stopped; do not wake a stopped task merely to repeat reliable stop evidence. Never resume an obsolete mandate, impersonate a historical role or re-sign unchanged work.
- No construction helpers are dispatched by these rules. If production is later authorized, the existing sixteen-helper ceiling remains unless the user changes it; helpers receive only their necessary scope/inputs, do not spawn helpers or message one another. Old role/model allocations are not current assignments.
