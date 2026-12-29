# GITHUB041 — Active Issues need a Priority chosen by the owner: publication and live verification

Historical, non-normative evidence for [GITHUB041 #1991](https://github.com/protoslang/protos/issues/1991). All times are 2026-12-29 UTC.

## Publication

| PR | Merged | Integrated revision | Version |
|---|---|---|---|
| [#1994](https://github.com/protoslang/protos/pull/1994) | 11:35:38 | [`2c0f639a6d66147bdc4eeaf32e4468c6562b8708`](https://github.com/protoslang/protos/commit/2c0f639a6d66147bdc4eeaf32e4468c6562b8708) | 0.5.49-SNAPSHOT |

## Problem

`Project status sync` rejects a formal Issue in `status:in-progress` or `status:needs-decision` that has no explicit or inherited Priority. Issues were often created that way, and 16 of the 18 failed runs of the workflow examined, from 2026-12-25 to 2026-12-29, ended with that error. Example: [52505374774](https://github.com/protoslang/protos/actions/runs/52505374774).

The check was correct. `AGENTS.work/COORDINATION.md` required the Priority in one section, and called it optional without exceptions in another.

## Decision and result

The owner chose to keep the requirement ([record](https://github.com/protoslang/protos/issues/1991#issuecomment-8183587444)). The instructions now state that:

- a formal Issue without a chosen or inherited Priority starts as `status:ready`, or another accurate status that does not require one;
- the owner is asked for the Priority before the Issue moves to one of the two statuses; and
- a Priority is never chosen only to make the synchronization pass.

The script, its self-tests and the workflow did not change.

## Validation

- FULL validation of head `6c5025187d9c62cb654b4ee83a5f448f9117cc71`: [52509239072](https://github.com/protoslang/protos/actions/runs/52509239072), success.
- Acceptance of finalized head `343845003ff2ad1ad17815d0517603579f906144`: [52511903160](https://github.com/protoslang/protos/actions/runs/52511903160), success.

## Live verification

Run [52513516986](https://github.com/protoslang/protos/actions/runs/52513516986) used the integrated revision. It synchronized [I257 #1996](https://github.com/protoslang/protos/issues/1996), an open Issue in `status:in-progress` with `priority:p2`, and succeeded. It added the Issue to the Project with Status `In progress` and Priority `P2`, according to its log. The self-tests of both scripts passed in the same run.

The owner chose `priority:p1` for [I255 #1990](https://github.com/protoslang/protos/issues/1990), the Issue that started this work. It was already closed when it was synchronized, so it does not verify the rule.

## Limits

- [I256 #1992](https://github.com/protoslang/protos/issues/1992) was created before the integration, in `status:in-progress` without Priority. Its synchronization keeps failing until the owner chooses one.
- The rule depends on whoever creates the Issue. The check still reports each omission as a failed run.
