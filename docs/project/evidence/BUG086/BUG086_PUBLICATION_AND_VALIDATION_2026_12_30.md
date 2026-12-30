# BUG086 — Closure receivers in standard construction

Historical, non-normative publication and validation evidence, recorded on 2026-12-30 for [BUG086 #1988](https://github.com/protoslang/protos/issues/1988).

## Publication identities

| Identity | Exact value |
|---|---|
| Product PR | [protoslang/protos#2028](https://github.com/protoslang/protos/pull/2028), merged into main on 2026-12-30 |
| PROTOS_REVISION | `40f014228a069b8db9743ee22cc847f2deb6fe8b` |
| Substantive PR head | `69317668d6609b9f5964aff97f02ea59f95f248d` |
| Finalized PR head | `59dd320956af1ab0f117c2b369e200a3975b635d` |
| Validated prospective commit | `6906b8ab5c99d386bd9173d9a2ee24c2167597ea` |
| Shared validated, finalized and integrated tree | `2099edeb1ecaffc17af2aa134dcde383f72851ea` |
| Validation base | `869d15872b70501f3f9139738a9e0dd6f920e587` |
| Implementation version | `0.5.54-SNAPSHOT` |
| Closure backend implementation | [protoslang/protos-in-protos@d419f8abddae2837d4e7c91a98cfb26afb0f66b8](https://github.com/protoslang/protos-in-protos/commit/d419f8abddae2837d4e7c91a98cfb26afb0f66b8), delivered under [I261 #2011](https://github.com/protoslang/protos/issues/2011) |

## Behavior and acceptance coverage

The standard `Object.construct` now rejects a Closure receiver with an `Error` before allocating an object or sending `init`. The shared ordinary-construction receiver predicate explicitly excludes `ProtosClosureValue`, covering positional and named calls.

Five conformance Tests in [object-construct-and-factories.protos](https://github.com/protoslang/protos/blob/40f014228a069b8db9743ee22cc847f2deb6fe8b/protos/tests/conformance/call/object-construct-and-factories.protos) cover direct calls, positional and named arguments, an extracted or copied standard `construct`, a Closure with its own slots, `super.construct`, absence of `init` side effects, and one call site alternating between ordinary objects and Closures. Calling a Closure and constructing from an ordinary object that delegates to a Closure retain their behavior. The guide's chapter 3 documents the rule and an example; the published changelog records BUG086 under 0.5.54.

The closure backend's `src/closures/Standard.protos` rejects a Closure in `newInstance`; `tests/ProgramTest.protos` covers the corresponding cases. Its existing [I261 evidence at exact project-record revision 43c274ff72726ed45eaad2e7e883a4295332ba2e](https://github.com/protoslang/protos-project-docs/blob/43c274ff72726ed45eaad2e7e883a4295332ba2e/docs/project/evidence/I261/I261_PROTOS_IN_PROTOS_NATIVE_LOOPS_AND_STRUCTURE_2026_12_29.md) supplies the backend implementation and validation history. That historical record's statement that BUG086 remained open describes its earlier recording time.

## Validation evidence and limits

- The [merged PR description](https://github.com/protoslang/protos/pull/2028) reports PASS for four focal Java test classes, the conformance file with five new Tests, and `make check-all`. These are maintainer-reported local results, not tests rerun during this reconciliation.
- [FULL run 52666074204, attempt 1](https://github.com/protoslang/protos/actions/runs/52666074204), including [protos-pr-validation job 162991497004](https://github.com/protoslang/protos/actions/runs/52666074204/job/162991497004), completed successfully. All 34 jobs were read and reported success.
- [Acceptance run 52667989881, attempt 1, protos-pr-exhaustive job 162992362997](https://github.com/protoslang/protos/actions/runs/52667989881/job/162992362997) completed successfully. Its `tools/merge_metadata/evidence.py accept` output gives verdict `ACCEPTED` and binds the FULL run to the exact base, substantive head, validated commit, finalized head and common tree above. FULL artifact: `18205853317`, digest `sha256:591aba5658a4a4cfd28a4d13aa28a79ee3da56575367df93998802b61a5fd357`. Acceptance artifact: [18206227431](https://github.com/protoslang/protos/actions/runs/52667989881/artifacts/18206227431).
- Read-only local Git inspection confirmed the integrated commit and finalized head share the recorded tree. The validated commit is a separate identity taken from the successful acceptance output, not relabeled as the integrated revision.
- Backend results and their limitations are attributed to the revision-bound I261 record above; no new backend run or benchmark is claimed.
- Markdown structure and exact links were reviewed by inspection. No local build, test, program or check was executed in this reconciliation, under the human-executor instruction; `git diff --check` was not run.

## Authority, licensing and scope

[CALLABLES.md at PROTOS_REVISION](https://github.com/protoslang/protos/blob/40f014228a069b8db9743ee22cc847f2deb6fe8b/spec/semantics/CALLABLES.md), Standard `Object.construct`, already requires an Error outside the ordinary construction receiver domain (D239-C1). No normative specification or API change is introduced. The PR records its Truffle allocation-rejection precedent; this reconciliation introduces no production code.

The modified Java file retains the APL 1.0 Part 5 notice and `LICENSE.TXT` remains present. This publication adds only this non-normative Markdown evidence; it does not change licensing terms or product source.

Live lifecycle, labels, assignment and scheduling remain owned by the Issue, not this snapshot. No parent is declared; the live native parent endpoint reported no parent. The exact publication commit of this document is recorded in the Issue closure comment, avoiding a self-referential commit identifier inside the file.

_Prepared with AI assistance._
