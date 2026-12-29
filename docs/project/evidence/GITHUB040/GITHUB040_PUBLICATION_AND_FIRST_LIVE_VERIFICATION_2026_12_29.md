# GITHUB040 — Pending coordinator jobs are no longer replaced: publication and first live verification

Historical, non-normative implementation evidence for [GITHUB040 #1961](https://github.com/protoslang/protos/issues/1961). All times are 2026-12-29 UTC. This is not a closure record: the Issue requires live evidence from several integrations, and this record covers the first one.

## Publication

| PR | Merged | Integrated revision | Version |
|---|---|---|---|
| [#1965](https://github.com/protoslang/protos/pull/1965) | 05:48:00 | [`423152745e89657557d7e6c64365636ddd4acae6`](https://github.com/protoslang/protos/commit/423152745e89657557d7e6c64365636ddd4acae6) | 0.5.45-SNAPSHOT |

## Problem

The jobs of `.github/workflows/auto-rebase.yml` share the concurrency group `auto-rebase-main`. By default, GitHub keeps only one pending job per group, and a newer one cancels it. A merge starts several runs within seconds, so the run of the integrated commit could be cancelled before its first step. The commit then showed a failed check, although nothing had failed.

Example: [52452010069](https://github.com/protoslang/protos/actions/runs/52452010069), the `push` run of `a0c1b987bea2237a8fe2f8e6b9532a653c1ebb2d` (#1951), was cancelled with no steps.

## Result

- The group now uses `queue: max`, with `cancel-in-progress: false` as before. Pending jobs wait for their turn.
- Triggers, eligibility conditions, permissions and mutation guards did not change.
- `CONTRIBUTING.md` describes the limit of 100 pending jobs, the recovery and the checks to make after publication.

## Validation

- Before publication: `test_merge_coordination.py`, 49 tests passed. The PR states that the maintainer completed `make check-all`.
- FULL validation of head `1f570cbf54df7cd83bdb5c720fcb21cc83d341b0`: [52456934923](https://github.com/protoslang/protos/actions/runs/52456934923), success.
- Acceptance of finalized head `41cd2240519ba3a4c9301649d799658be594a037`: [52459105469](https://github.com/protoslang/protos/actions/runs/52459105469), success.
- The integrated tree is identical to the accepted tree: `1b0cc0666a14c17049f70bc239256bce443021a3`.

## First live integration

The merge of #1965 produced three overlapping coordinator runs:

| Run | Event | Job created | Job started | Job ended | Conclusion |
|---|---|---|---|---|---|
| [52459227100](https://github.com/protoslang/protos/actions/runs/52459227100) | `workflow_run` | 05:48:00 | 05:48:08 | 05:48:24 | success |
| [52459235975](https://github.com/protoslang/protos/actions/runs/52459235975) | `pull_request_target` | 05:48:03 | 05:48:37 | 05:48:55 | success |
| [52459236073](https://github.com/protoslang/protos/actions/runs/52459236073) | `push` | 05:48:03 | 05:49:02 | 05:49:15 | success |

- While the first job ran, the other two were pending together. Neither replaced the other.
- The jobs did not overlap in execution. Each one ended with `No eligible Auto-merge PR; nothing to do.`
- At 06:24, the only check run on the integrated revision was the successful `push` job. There was no CI run on that revision, so no FULL validation ran after the merge.

## Limits

- Only one integration has run with the correction. There were no other open Pull Requests, so progress of a later queued PR was not observed live. Regression tests cover it.
- The queue limit was not exercised.
- Earlier cancelled checks stay as historical evidence. They were not run again.

## Separate finding: the periodic recovery has never run

All 15 `schedule` runs of this workflow, from 2026-12-25 19:27 to 2026-12-29 03:41, ended in `startup_failure`; the latest is [52442966650](https://github.com/protoslang/protos/actions/runs/52442966650). [GITHUB037 #1743](https://github.com/protoslang/protos/issues/1743) added the schedule in `4b5610b04`, before this correction.

The repository Actions policy 31758 applies to this workflow and allows only `pull_request_target`, `push`, `workflow_dispatch` and `workflow_run`. `schedule` is not in that list, which explains the failures. `CONTRIBUTING.md` asks the owner to add `workflow_run` to the policy, but does not mention `schedule`. The policy was read and not changed. Manual dispatch is allowed by the policy.
