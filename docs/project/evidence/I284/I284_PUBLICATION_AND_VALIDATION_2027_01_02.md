# I284 — External execution name validation: publication and validation

This is non-normative publication evidence for [I284 #2083](https://github.com/protoslang/protos/issues/2083).

## Exact product publication

- Pull Request: [#2090](https://github.com/protoslang/protos/pull/2090), merged into main on 2027-01-02 at 04:45:33 UTC.
- PROTOS_REVISION: `b8edf8f6bc6ca5513b029c22c5ce79b62d47a27b` ([integrated commit](https://github.com/protoslang/protos/commit/b8edf8f6bc6ca5513b029c22c5ce79b62d47a27b)).
- Finalized PR head: `a5dd3c62e8a15f8ec0cce833549651117967622d`.
- Product version: `0.5.63-SNAPSHOT`; consolidated specification revision: `0.1.567`, verified at the integrated product revision.

## Delivered contract and coverage

The owner decision recorded in I284 selects the existing behavior: an empty executable String, an empty working-directory String, an empty environment name, and an environment name containing `=` each fail with `InvalidIOArgument`.

[EXTERNAL_PROCESS.md §3.6 at the published revision](https://github.com/protoslang/protos/blob/b8edf8f6bc6ca5513b029c22c5ce79b62d47a27b/spec/io/EXTERNAL_PROCESS.md#36-validation) now names these four values. Section 2 applies this admission contract to both `start` and `startGroup`: a fresh failed Future with a fresh Error occurrence, no child and no acquired endpoint.

[ProtosExternalExecutionNameValidationTest](https://github.com/protoslang/protos/blob/b8edf8f6bc6ca5513b029c22c5ce79b62d47a27b/src/test/java/com/protoslang/protos/embedding/ProtosExternalExecutionNameValidationTest.java) covers all four values for both operations, checks distinct Future and Error identities, and verifies zero calls to the rejecting host process handler. The group cases also demonstrate that semantic validation precedes unsupported group-provider admission.

No production Java or runtime behavior changed. The new test source retains the APL 1.0 Part 5 notice.

## Documentation and public API review

The process-I/O guide, Java embedding guide and commands guide were updated. Command descriptions continue to check types and copy data; native admission remains at launch. The external-command tutorial and external-execution example use valid launch values and required no change. COMMANDS.md and the module API comments already preserve the construction/launch boundary. Both pending changelog fragments were consolidated by integration finalization.

## Validation and provenance

- Maintainer-reported focused validation: `mvn -Dtest=ProtosExternalExecutionNameValidationTest,ProtosI166ExternalExecutionEmbeddingTest test` returned BUILD SUCCESS.
- Maintainer-reported final local `make check-all`: 1754 passed, 0 failed.
- Agent read-only `git diff --check`: passed before publication. No successful test logs were read.
- [CI run 53249888172](https://github.com/protoslang/protos/actions/runs/53249888172), bound to the finalized PR head: completed successfully. The `protos-pr-exhaustive` job succeeded, including its “Verify exact FULL evidence of the finalized candidate” step. This is verified acceptance metadata; the agent did not independently rerun FULL validation or read its logs.
- GitHub PR metadata independently confirms the main merge and exact integrated commit. The published specification, version, specification changelog and test were re-read at PROTOS_REVISION.

## Closure

All four Issue acceptance criteria are satisfied. GitHub closed I284 on integration. At the owner's explicit request, its stale `status:in-progress` label was replaced with `status:closed`; P2 and the existing assignee were preserved. No review state or separate normative-reconciliation Issue is needed.

This evidence records completed publication; live Issue and Project state remains authoritative in GitHub. Its exact project-record revision is supplied by the containing commit and linked from the Issue closure comment.

AI assistance: substantial.
