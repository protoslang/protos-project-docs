# I260 — Structural close and freeze receiver domains: publication and closure

Historical, non-normative implementation evidence for [I260 #2010](https://github.com/protoslang/protos/issues/2010). It implements owner-ratified [D330-A](../../decisions/language/D330_A_STRUCTURAL_CLOSE_AND_FREEZE_RECEIVERS_RATIFIED_2026_12_29.md).

## Publication

- [PR #2015](https://github.com/protoslang/protos/pull/2015): merged 2026-12-29 18:54:11 UTC.
- Baseline: [`3d01b2e190da71f4551563e9d4817b0a26229bc8`](https://github.com/protoslang/protos/commit/3d01b2e190da71f4551563e9d4817b0a26229bc8).
- Substantive commit and validated head: [`8b30e39befb6a6974e4cc3e75921bce53c86ab5c`](https://github.com/protoslang/protos/commit/8b30e39befb6a6974e4cc3e75921bce53c86ab5c).
- Finalized head: [`e40c3322a3b2bac452d8e417ce6877829364b5bd`](https://github.com/protoslang/protos/commit/e40c3322a3b2bac452d8e417ce6877829364b5bd), "Finalize integration metadata for 0.5.52".
- Integrated revision: [`eb3e8beee068d790ac17386765d68404fd459a08`](https://github.com/protoslang/protos/commit/eb3e8beee068d790ac17386765d68404fd459a08), 0.5.52-SNAPSHOT. Its tree, `eefd73476a245d4e9698ef198502b28c1b6a91f9`, is identical to the finalized head's tree.

## Change

- `spec/semantics/OBJECT_MODEL.md` §22 now carries the four exact D330-A paragraphs: the standard structural `close()` and `freeze()` behaviors signal an `Error` on Number values of every numeric family, String values, canonical `true`, canonical `false` and canonical `null`; repeated attempts signal again; the rule depends on the semantic value category, not the physical representation; ordinary descendants of these values remain ordinary; ordinary lookup and overriding are unchanged.
- New conformance source `protos/tests/conformance/reflection/immutable-structural-receivers.protos`, registered in the manifest: seven Tests covering both operations on every value family with fresh generic Error occurrences and extracted methods, ordinary descendants, standard prototypes, Closures and Range instances, ordinary overrides on scalar descendants, and `super` sends preserving the child receiver.
- `docs/guide/02-objects-delegation-and-composition.md` gains the "Structural API reference" section, with a cross-reference from `docs/guide/05-values-identity-equality-and-collections.md`.
- `protos/tutorials/02-objects/03-reflective-slots.protos` is extended and the runnable example `protos/examples/objects/structural-state.protos` is added; both README indexes are updated.
- The product and specification changelog fragments were consolidated by the 0.5.52 finalization.
- No production Java changed: the receiver checks of `ProtosStandardObjectProtocol.close` and `freeze` already rejected these receivers, verified in the candidate.

## Validation

Maintainer reported PASS, on the validated head before integration:

- `git diff --check`.
- Focal suite: `bin/protos test --file protos/tests/conformance/reflection/immutable-structural-receivers.protos`, 7 of 7 passed. The first run aborted four Cases as INFRA `NonTransferableValue`: their bodies ended in `for`, whose result Array cannot cross the Case-outcome transfer boundary; ending those bodies in `null` fixed it. The assertions had already run in every aborted Case.
- `bin/protos protos/examples/objects/structural-state.protos` (ends `still editable`) and `bin/protos protos/tutorials/02-objects/03-reflective-slots.protos` (ends `child is frozen`).
- Final `make check-all`: PASS, 1695 Protos tests, 0 failed.

Remote gates:

- [FULL `protos-pr-validation` run 52586949322](https://github.com/protoslang/protos/actions/runs/52586949322), attempt 1, on the validated head `8b30e39b`: success, 34 of 34 jobs.
- [`protos-pr-exhaustive` acceptance in run 52590407613](https://github.com/protoslang/protos/actions/runs/52590407613): success for the finalized head `e40c3322` against base `3d01b2e1` (PR #2015).

## Acceptance criteria

| Criterion | Result |
|---|---|
| The owning normative text matches the exact D330-A ratification, and relevant cross-document references are consistent | Met: `OBJECT_MODEL.md` §22 carries the approved paragraphs; fresh-occurrence Error semantics, shallow transitions and the resource-lifecycle `close()` contract are preserved |
| Focused conformance covers each receiver and both messages, repeat failures, fresh generic Error identity, ordinary descendants, numeric families and existing ordinary-object behavior | Met: the seven Tests of `immutable-structural-receivers.protos` |
| Guide, relevant tutorial, runnable example and public API documentation are updated and mutually consistent | Met: the guide's Structural API reference section, the guide cross-reference, the extended tutorial, the example and the README indexes. The API table lives in the object guide because the documentation extractor excludes Core by design |
| The complete affected regression set and applicable static checks pass with human-reported evidence | Met, maintainer reported |
| Final `make check-all` and the mandatory remote gates follow current policy | Met: local `make check-all` PASS; FULL run 52586949322 and acceptance run 52590407613 success |
| Required fragments and source license notices are present | Met: `changelog/pending/I260.md` and `spec/changelog/pending/I260.md`, consolidated into 0.5.52; APL Part 5 notices in the new Protos sources |
| After integration into `main`, record the exact product revision and required durable evidence, then reconcile the Issue | This record at the revision below; I260 #2010 closed |

## Limits and related surfaces

- No runtime behavior change: the specification and conformance now pin the behavior the production runtime already had.
- D330-A's closed value-identity set does not reject every immutable object: frozen Arrays, Closures, Range instances and standard prototypes keep their ordinary idempotent contracts, covered by the same conformance source.
- The `for`-final-value INFRA was an authoring defect of the new test source, not a Test Tool defect; the BUG039 classification behaved as specified. No follow-up work item is required.
