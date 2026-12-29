# BUG083 — Reusing completed parallel execution workers

This is non-normative publication and validation evidence for
[BUG083 #1975](https://github.com/protoslang/protos/issues/1975).

## Published identities

- Product: [PR #2006](https://github.com/protoslang/protos/pull/2006), merged on 2026-12-29.
- `PROTOS_REVISION`: [`35a74b936adc861a467d31031ddbd90a0f3a3d9b`](https://github.com/protoslang/protos/commit/35a74b936adc861a467d31031ddbd90a0f3a3d9b), integrated into `main`.
- Implementation version: `0.5.50-SNAPSHOT`; this is an integration, not a tagged release.
- Base: `2c0f639a6d66147bdc4eeaf32e4468c6562b8708`.
- Substantive head: `9db7ba2773c175e55349128201f78cb5fdd311cd`.
- Prospective validated commit: `c5a8cf176b6e9e8f209bbbebc75248066e6d2af3`.
- Published finalized head: `1c126c4a1ba3383d96c8e5f33461549fb09947b2`.
- Validated/finalized tree: `a3d750809c49f5a623cde9127f39ba847c8d7313`.

These are different commit identities. The successful acceptance record verifies
the prospective FULL evidence against the published finalized candidate. A
separate read of the integrated commit's Git tree confirmed the same tree SHA.

## Diagnosis and approved boundary

The [Native diagnostic](https://github.com/protoslang/protos/issues/1975#issuecomment-8185608540)
observed 46 live Java threads against 1,711 process OS threads before exhaustion.
Finished native threads accumulated faster than their OS exit chain drained.
The subsequent Java `Thread.join()` candidate failed on Native and was removed;
its passing JVM run is not evidence that it repaired the Native defect.

The owner approved [the exact A2 proposal and bounded normative reconciliation](https://github.com/protoslang/protos/issues/1975#issuecomment-8186203784),
following [the decision packet](https://github.com/protoslang/protos/issues/1975#issuecomment-8186148472).
The [PLAT086 record](../../decisions/platform/PLAT086_P3_STACK_PRESERVING_EXECUTION_RATIFIED_2026_12_20.md#amendment-a2--completed-p-worker-reuse-2026-12-29)
now records that amendment. Reconciliation stayed within BUG083; no separate
design or implementation Issue was allocated.

Completed isolated-parallel executions release their platform workers for later
P work in the same Context, after final unwind and cleanup. Suspended executions
retain exclusive workers and stacks. Workers are lazy, have no fixed pool cap,
and end after an idle timeout or Context shutdown. CPU admission stays bounded
separately. Actor, host and Task-free executions retain dedicated threads.
Workers never cross Contexts. P's exclusion of foreign authority is essential to
the reuse boundary; admitting such authority later requires a new audit.

## Product documentation, examples and public API

The following links name the exact integrated product revision:

- [Futures guide](https://github.com/protoslang/protos/blob/35a74b936adc861a467d31031ddbd90a0f3a3d9b/docs/guide/08-futures-and-structured-concurrency.md): suspension and physical worker lifetime.
- [Parallel guide](https://github.com/protoslang/protos/blob/35a74b936adc861a467d31031ddbd90a0f3a3d9b/docs/guide/09-isolated-parallel-execution.md): CPU admission, retained stacks and cooperative children.
- [Runnable parallel example](https://github.com/protoslang/protos/blob/35a74b936adc861a467d31031ddbd90a0f3a3d9b/protos/examples/concurrency/parallel-execution.protos).
- [New cooperative-parallel tutorial](https://github.com/protoslang/protos/blob/35a74b936adc861a467d31031ddbd90a0f3a3d9b/protos/tutorials/09-futures/05-cooperative-parallel-work.protos), linked from the tutorial index.
- [Normative parallel execution specification](https://github.com/protoslang/protos/blob/35a74b936adc861a467d31031ddbd90a0f3a3d9b/spec/concurrency/PARALLEL_EXECUTION.md), section 71.7: CPU carriers are distinct from threads retaining suspended stacks; bounded outstanding work must not accumulate threads without bound merely because earlier work has completed.

The public operations remain `future()`, `parallel(...)` and Future observation.
There is no public worker, scheduler or thread API. Future identity, structured
ownership, cancellation boundaries and isolated-domain behavior remain binding.
The implementation and specification changelogs include this publication.

## Validation and failed CI repair

- [Initial CI run](https://github.com/protoslang/protos/actions/runs/52533730333) failed four assertions: one CLI test and three real DAP variants expected the parallel example's old output. Actual output included the new final `[100, 100, 100, 100]` line, with no guest error or unexpected DAP stop in the reported failures.
- The repair updated both exact-output expectations and their stale comments; no assertion was removed. The maintainer reported 10 tests passing, zero failures/errors/skips, for the two complete affected JUnit classes.
- The maintainer reported `git diff --check` success and final `make check-all` success, including 1,688 Protos tests. These are human-executed local results, not a claim that the agent ran them.
- The [PR's pre-publication evidence](https://github.com/protoslang/protos/pull/2006) reports 27 focal tests passing on JVM and Native, and one-minute Native stress runs for simple and genuinely suspending children. The stress workload is opt-in and is not part of ordinary Surefire discovery. Those measurements were not repeated during this closure update.
- [FULL validation run 52570229191](https://github.com/protoslang/protos/actions/runs/52570229191), [aggregate job 162670637935](https://github.com/protoslang/protos/actions/runs/52570229191/job/162670637935): successful prospective validation of the commit and tree identified above.
- [Acceptance run 52573472564](https://github.com/protoslang/protos/actions/runs/52573472564), [required `protos-pr-exhaustive` job](https://github.com/protoslang/protos/actions/runs/52573472564/job/162671597181): `ACCEPTED`, citing FULL artifact `18166658233`, digest `sha256:1fe75fd7b83a11b3160e3ea5ed5b8bd34123b727ec0b2960dd748ceb66b45caa`.

Regression coverage includes completed-worker reuse with suspended children,
Context separation under a shared Engine, worker shutdown, Actor exclusion,
normal CLI execution and real DAP execution under all three exception filters.

The [post-merge Project synchronization](https://github.com/protoslang/protos/actions/runs/52573646507/job/162671975684)
passed closed formal-structure intake and recorded `PROJECT_STATUS: #1975 -> Done`.
The native parent query returned no parent, consistent with the original
top-level defect. This is snapshot evidence, not a second live status ledger.

## Limits

Many simultaneously suspended computations still retain many physical threads;
this change does not promise a fixed bound independent of live-stack demand.
The failure and stress repair were measured on Linux, not on every OS. No
throughput or latency improvement is claimed. Existing source APL notices were
preserved; this documentation update changes no license terms.
