# I285 — Native compiler foreign libraries: publication and validation

This is non-normative publication evidence for [I285 #2086](https://github.com/protoslang/protos/issues/2086). Normative authority remains in the published specification.

## Exact product publication

- Pull Request: [#2091](https://github.com/protoslang/protos/pull/2091), merged into main on 2027-01-02 at 05:39:48 UTC.
- PROTOS_REVISION: `c76fb211e794b604e264c9c41191ca5203ca4493` ([integrated commit](https://github.com/protoslang/protos/commit/c76fb211e794b604e264c9c41191ca5203ca4493)).
- Integration base: `e4dcc3d05387a61df648c320b058cbfb474338bd`.
- Substantive PR head: `2c446705f3d3d81fd86ac0f2ba4ecc1d2dc40d8f`.
- Prospective validated revision recorded by the CI aggregate artifact: `b406db4ceb51854763d19cf1382afdf930b9795b`. This is distinct from the published finalized head and the integrated revision.
- Finalized PR head: `cc0ad2935f169336cfc931d17525a00f322f1093`.
- Finalized and integrated tree: `16e581734180fb21ec02bdeceaa9483201f43fb7`, independently compared through GitHub commit metadata.
- Product version: `0.5.65-SNAPSHOT`; consolidated specification revision: `0.1.569`, verified in the integrated commit's metadata changes.

## Delivered scope and authority

The exact normative text approved in I285 was published under [ratified PLAT096](https://github.com/protoslang/protos-project-docs/blob/09e32a1956e09d49f61b971b7029cbf1073410ae/docs/project/decisions/platform/PLAT096_NATIVE_BACKEND_FOREIGN_LIBRARIES_WITH_LIBFFI_RATIFIED_2027_01_01.md). The implementation belongs to [I281 #2078](https://github.com/protoslang/protos/issues/2078), which was already complete; this publication changes specification and documentation, not executable behavior.

[FFI.md at PROTOS_REVISION](https://github.com/protoslang/protos/blob/c76fb211e794b604e264c9c41191ca5203ca4493/spec/semantics/FFI.md) includes executables compiled by `protos-llvm` as the third native execution profile. Their own provider is available even with an empty library table, native allocation needs no authorized library, and every valid declaration is admitted. Native Image retains its finite physical-signature registration rule.

[PROCESS_IO.md at PROTOS_REVISION](https://github.com/protoslang/protos/blob/c76fb211e794b604e264c9c41191ca5203ca4493/spec/io/PROCESS_IO.md) documents repeatable `--allow-library alias=target` before the application entry, with the same syntax and configuration errors. The authorization table is fixed at compilation and embedded in the executable; executable arguments and environment cannot change it.

## Public documentation, tutorials and examples

The publication updates:

- CLI and interoperability guides, including the FFM backend/profile distinction.
- Public FFI and SQLite guides, including runtime library loading, empty-table behavior and signature admission.
- Public `std:ffi` module documentation.
- The FFI example catalog, SQLite version and durable SQLite example comments.
- Public bindings, owned-output and SQLite tutorials, and the terminal/UI tutorial setup.

Both pending changelog fragments were consolidated by integration finalization. No production Java or executable logic changed. The required APL Part 5 notices were preserved; the missing word in two touched tutorial notices was restored.

## Validation and provenance

- Maintainer-reported `git diff --check`: no diagnostics.
- Maintainer-reported local `make check-all`: 1754 passed, 0 failed. The publication handoff also required `git diff --check` and `make check-all` on the separate I285 branch before commit; the PR records these as passed.
- Initial [CI run 53249991221](https://github.com/protoslang/protos/actions/runs/53249991221) failed on the earlier substantive head `d40a51ec3a23262dedeb4b5d1656deb3d478fc42`. The failed Java partition timed out in `ProtosParallelEmbeddingTest.endlessSuspendingJobsDoNotKeepAnotherOneFromRunning` during `Context.close(true)`. That runtime/test was unchanged by I285. The timeout was recorded in the Issue; this record does not claim that its cause was repaired.
- Final [prospective FULL run 53253387368](https://github.com/protoslang/protos/actions/runs/53253387368), attempt 1, succeeded on substantive head `2c446705f3d3d81fd86ac0f2ba4ecc1d2dc40d8f`. All 34 jobs succeeded, including [aggregate job 164921154135](https://github.com/protoslang/protos/actions/runs/53253387368/job/164921154135).
- Its aggregate artifact is `aggregate-b406db4ceb51854763d19cf1382afdf930b9795b-1`, artifact ID `18447543434`, with API-reported digest `sha256:ab7526278d666970b925eef0d6c18a5446938a5596d8f9a5ca2e35d2f993d886`.
- Final [acceptance run 53255245521](https://github.com/protoslang/protos/actions/runs/53255245521), attempt 1, succeeded on finalized head `cc0ad2935f169336cfc931d17525a00f322f1093`. Its [protos-pr-exhaustive job 164921660072](https://github.com/protoslang/protos/actions/runs/53255245521/job/164921660072) succeeded, including the step "Verify exact FULL evidence of the finalized candidate".
- These are verified GitHub run/check/step and artifact metadata. The agent did not independently rerun the evidence verifier, download and validate the aggregate ZIP, or read successful test logs. The CI acceptance job performed the exact-candidate evidence verification.
- The merged specification sections were re-read at PROTOS_REVISION. Product and specification versions, merge identity and finalized/integrated tree equality were checked through immutable commit metadata.

## Closure and limitations

All three Issue acceptance criteria are satisfied by the published artifacts and validation above. GitHub automatically closed I285 on merge. The stale `status:in-progress` label was replaced with `status:closed` at the owner's request, preserving P2 and the existing assignee.

Two unrelated documentation inconsistencies discovered during review remain recorded in the Issue: the FFI example README's old exclusion of structs/variadic functions and the outdated SQLite bind-type description in `sqlite-copied-values.protos`. This publication does not claim to resolve them.

The owner explicitly requested this durable evidence record. Its containing commit supplies PROJECT_RECORD_REVISION, linked from the Issue closure comment. Live Issue and Project coordination remains in GitHub; this record is not a scheduling ledger or a new semantic decision.

AI assistance: substantial.
