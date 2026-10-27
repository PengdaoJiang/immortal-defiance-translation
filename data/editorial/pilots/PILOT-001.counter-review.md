# PILOT-001 isolated bilingual counter-review — normal narrative

counter_reviewer_task_id: `/root/m4_pilot_counter`

planned_counter_receipt_id: `RCP-20260827-1410`

immediate_upstream_producer_receipt_id: `RCP-20260827-1400`

locked_producer_sha256: `5CB4933905F78CA93A05BD70F7198BE5A99882C1427E31786C08F5CE2EC063F6`

context_policy: `isolated-context`

## Evidence actually read

I verified the locked bytes of `data/editorial/pilots/PILOT-001.producer.md`, then read `SU-000058-P0004` through `SU-000058-P0011` from `build/manifests/paragraphs.jsonl` rather than from an English intermediary. I compared all eight target segments in `data/editorial/pilots/m4-producer-candidate.json` with `data/editorial/pilot-approval.json` and the rendered producer dossier. I also checked the current approved owners in `data/termbase/terms.tsv` and `entities.tsv`, the M3 snapshot and nomenclature manifest, `data/nomenclature/rendering-candidates.tsv`, the translation style guide, taste profile, termbase policy, pilot schema, nomenclature schema, and receipt contract. No existing English edition, platform catalog, novel site, fan glossary, or translation memory was consulted.

## Segment-by-segment challenge

| target | bilingual challenge and finding |
| --- | --- |
| `SU-000058-T0001` | `化作一道长虹，挂空而遁` is not reduced to a generic “flew away”: the rainbow arc, open-sky flight, and instantaneous disappearance survive. “Across the open sky” is a defensible naturalization of `挂空`; it does not add a destination. |
| `SU-000058-T0002` | Both phases remain: the prone beasts first relax, then scatter. “Visibly relaxed” is slightly explicit but is anchored by `露出松懈的神情`; no fear or motive is invented. |
| `SU-000058-T0003` | Hengyue Peak, the oncoming fierce wind, the elevated viewpoint, and the rapid passage of ranges, forests, and villages are all recoverable. “Shrank below him” is perspectival in context and does not materially claim physical shrinkage. |
| `SU-000058-T0004` | The village enters sight before Wang Lin's bodily check and glance; “for the briefest instant” preserves `微顿`, and “without turning back” preserves the decisive final movement. The English does not turn the glance into a prolonged homecoming reflection. |
| `SU-000058-T0005` | Remote northern geography, village-dominated settlement, distance, direction, and superlative city status are all present. `li` remains canonical and unconverted. “Northern Zhao” is a reversible grammatical shortening of Zhao State. |
| `SU-000058-T0006` | The schoolteacher is the sole information source; `据说` remains hearsay, the troop count remains approximate, and childhood longing plus dreaming are not promoted into facts about the city. |
| `SU-000058-T0007` | The temporal frame correctly shifts to past perfect before entry into the Cultivation World. Examination success, capital, office, and bringing both parents are complete and in order. |
| `SU-000058-T0008` | The old thoughts, smile, unchanged speed, and southwest direction all remain. The target returns cleanly to past-tense forward motion. |

## Counter-pressure, examples, and boundaries

The producer's accepted `T0004` wording—“He checked his flight for the briefest instant and looked down; then he raced on without turning back”—passes reverse paraphrase: the action is a minute interruption inside continuing flight, not a landing, hesitation about leaving, or stumble. I independently reject “He stopped over the village to look back before leaving it behind.” That alternative is fluent but adds a full stop, a backward orientation, and a purposive farewell absent from `微顿，看了一眼`, failing S02 and S04.

I also tested the more familiar “over six thousand miles” at `T0005`; it is rejected because it manufactures a conversion and violates the approved `li` owner and the annotation boundary. No note is needed: the sentence supplies distance function without pretending at modern precision.

All canonical personal, place, world, artifact-class, and measure forms in the producer table match their approved owners. The eight candidate segments are byte-for-word present in the control and, after Markdown quote escaping is normalized, in the dossier. The source and target mapping is exactly eight declared paragraphs to eight unique segments, with no cross-sample source reuse.

## Disposition recommendation

disposition_recommendation: `accept`

Reason: all eight segments preserve semantic completeness, viewpoint uncertainty, chronology, direction, past-tense control, and R0 narrative movement while reading as natural US literary English. The accepted and rejected examples test a real degree-and-causality choice rather than a straw man. No canonical or annotation violation is present.

Remaining risk is low. `挂空而遁` and `罡风` are carried by natural descriptive English rather than marked glossary diction, so a future project-wide lexical decision could require a continuity check; nothing in the current M3 owners makes this sample stale.
