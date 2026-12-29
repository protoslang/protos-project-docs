# BUG084 — Native scheduler configuration at run time: publication and closure

Historical, non-normative implementation evidence for [BUG084 #1976](https://github.com/protoslang/protos/issues/1976).

## Publication

- [PR #2009](https://github.com/protoslang/protos/pull/2009): merged 2026-12-29 17:59:46 UTC.
- Baseline: [`35a74b936adc861a467d31031ddbd90a0f3a3d9b`](https://github.com/protoslang/protos/commit/35a74b936adc861a467d31031ddbd90a0f3a3d9b).
- Substantive commit and validated head: [`4ee030b1c69bd5fa161a264e49f3cdf1497271f4`](https://github.com/protoslang/protos/commit/4ee030b1c69bd5fa161a264e49f3cdf1497271f4).
- Finalized head: [`09e27123444f9f18fceaaa513744aab6bce1a27b`](https://github.com/protoslang/protos/commit/09e27123444f9f18fceaaa513744aab6bce1a27b).
- Integrated revision: [`3d01b2e190da71f4551563e9d4817b0a26229bc8`](https://github.com/protoslang/protos/commit/3d01b2e190da71f4551563e9d4817b0a26229bc8), 0.5.51-SNAPSHOT. Its tree, `2d37edc2ac054b842a31c3033550cb8fdd9f0824`, is identical to the finalized head's tree.

## Cause and repair

The Native build ran the static initializers of the `com.protoslang.protos.execution` and `com.protoslang.protos.runtime` packages at image-build time. Two of them captured machine-dependent values there:

- `ProtosParallelRuntime.CarrierConfiguration.LIMIT`, which reads the `protos.parallel.carriers` property and `availableProcessors()`;
- `ProtosActorScheduler.DEFAULT_PARALLELISM`, which reads `availableProcessors()`.

A published executable therefore sized its schedulers from the machine that built it, ignoring both the processors of the machine that ran it and the property.

- Both classes now appear in the `--initialize-at-run-time` exception list that `scripts/native-generate-init-args.sh` generates, beside the POSIX process handler, the confined Filesystem bridge and the Unicode case tables. Their static initializers run at executable startup, on the running machine.
- The Actor scheduler had the same defect through `DEFAULT_PARALLELISM` and is repaired the same way.
- No production Java changed. The regression `ProtosNativeGeneratedStructurePolicyTest` now expects both classes in the generated list, and the APL Part 5 notice of the modified test was verified.

## Validation

Maintainer reported PASS, on the candidate before integration:

- `git diff --check`.
- `mvn -Dtest=ProtosNativeGeneratedStructurePolicyTest test`: 8 tests, no failures, errors or skips.
- `make build-native`.
- `bash scripts/native-test.sh`.
- Final `make check-all`.

Remote gates:

- [FULL `protos-pr-validation` run 52576033640](https://github.com/protoslang/protos/actions/runs/52576033640), attempt 1, on the validated head `4ee030b1`: success, 34 of 34 jobs.
- [`protos-pr-exhaustive` acceptance in run 52580495776](https://github.com/protoslang/protos/actions/runs/52580495776): success for the finalized head `09e27123` against base `35a74b936` (PR #2009).

## Acceptance criteria

| Criterion | Result |
|---|---|
| On Native, the number of threads for `parallel` follows the processors of the machine that runs the program, and the property when it is given | Met by construction: `CarrierConfiguration` initializes at executable startup, and the regression verifies the generated policy |
| It is established whether the Actor scheduler has the same problem, and it is repaired if so | Met: `DEFAULT_PARALLELISM` captured the build machine the same way; `ProtosActorScheduler` is deferred to run time too |
| A Native regression test covers it | Met: `ProtosNativeGeneratedStructurePolicyTest` expects both classes in the run-time list |
| Any production Java change follows the verified Truffle precedent of `src/AGENTS.md` | Not applicable: no production Java changed; the change is Native build configuration and a test |
| Focal tests and `make check-all` pass | Met, maintainer reported |

## Limits and related surfaces

- The regression verifies the initialization policy, not the carrier count of a running executable. A direct Native measurement of the effective carrier limit was not performed; the owner closed the Issue accepting the policy regression as the coverage.
- The observation in the Issue (a third computation running with `-Dprotos.parallel.carriers=2`) belonged to the defect of [BUG082 #1963](https://github.com/protoslang/protos/issues/1963) and was taken before its repair.
- No specification, guide, tutorial, example or public API change: the property and the scheduler behavior are unchanged, only when their defaults are computed.
