# BUG089 — Conformance tests that passed because the name `Bytes` does not exist

Historical, non-normative publication and validation evidence, recorded on 2026-12-31 for [BUG089 #2050](https://github.com/protoslang/protos/issues/2050).

## Publication identities

| Identity | Exact value |
|---|---|
| Product PR | [protoslang/protos#2052](https://github.com/protoslang/protos/pull/2052), merged into main on 2026-12-31 |
| PROTOS_REVISION | `e5647b4726363fee783773d8245a6f1ad0e4e0e4` |
| Substantive PR head | `bd7d6813a6d1e1b5f7fb98398fe5ed2cac376c5f` |
| Finalized PR head | `7c00c95ad06ad0efa10b4795ee2bf16a9a85bba6` |
| Shared finalized and integrated tree | `95104b8d8b3ca21cb84c0f56640c31d5fb0b125a` |
| Validation base | `042cdfdc5b367eac191e9c5d049cb3b6df3d5b18` |
| Implementation version | `0.5.58-SNAPSHOT` |

## The defect of the Issue

Two conformance tests expected an `Error` from an expression that uses the name `Bytes`. The prelude does not have that name, so lookup signaled `SlotNotFound`, which is an `Error`. The tests passed before they reached what they test. The implementation was right in both cases.

- [aggregate-concat.protos](https://github.com/protoslang/protos/blob/e5647b4726363fee783773d8245a6f1ad0e4e0e4/protos/tests/conformance/string/aggregate-concat.protos): `concat` now receives Bytes made by `Encoding.UTF8.encode`, and must reject them.
- [required-core-bindings.protos](https://github.com/protoslang/protos/blob/e5647b4726363fee783773d8245a6f1ad0e4e0e4/protos/tests/conformance/core-surface/required-core-bindings.protos): `recognizes` is sent to the prototype of such Bytes, and the test expects `SlotNotFound`.

Both create the Bytes outside the block of `Assertions.signals`.

## A second defect, found in the CI of the same PR

`ProtosForeignCallbackTest` started in `java-parallel (2)` and never ended, so the job reached its limit of 30 minutes. It happened in both attempts of [run 52903824921](https://github.com/protoslang/protos/actions/runs/52903824921). In [run 52682322175](https://github.com/protoslang/protos/actions/runs/52682322175), of another branch and before this Issue, the same class was also unfinished when the job was cancelled.

- **Cause, as diagnosed.** The last test of the class installs the process-wide probe `ProtosActorBootstrapSuspension.probeForTesting` and requires that it sees no retained initialization. Test classes run at the same time, and the Actors of other classes reach the probe. The assertion that fails then skips the attachment of the Actor to its scheduler, and closing the fixture waits forever.
- **Correction.** The probe counts only the Actor of the test. The Actor is attached even when an assertion fails, so a failure is reported as a failure.
- **Limit of the diagnosis.** It comes from reading the code and the three CI logs. There is no thread dump, and the failing assertion was not observed directly.

The correction went in the same PR because the hang blocked it. [BUG060 #1585](https://github.com/protoslang/protos/issues/1585) corrected the same kind of interference in other classes.

## Impact

Tests only. The specification, production Java, the Standard Library, the public API, the guide, the tutorials and the examples do not change. No Truffle precedent applies, because no production Java changed.

## Validation

- Local, run by the maintainer, with the logs read by the agent: both conformance files, PASS (6 and 11 tests); `ProtosForeignCallbackTest` three times, in parallel with two classes that overlapped with it in CI, PASS (48 tests each time); `make check-all`, with 1713 Protos tests passing.
- [FULL run 52914135141, attempt 1](https://github.com/protoslang/protos/actions/runs/52914135141): 34 of 34 jobs succeeded. `java-parallel (2)` ended in 3 min 33 s. Artifact `18308748327`, digest `sha256:1b153661a6e12ce2454e26bdec48cce3744096eb70fa8e34057ad9d1d220a481`.
- [Acceptance run 52916035274, attempt 1](https://github.com/protoslang/protos/actions/runs/52916035274): `protos-pr-exhaustive` succeeded. Artifact `18309042684`.

## Acceptance

- [x] Neither file uses the name `Bytes` in code.
- [x] Both tests pass, without changes in the implementation.

## Licensing

The changed source files keep their APL 1.0 Part 5 notice. This record changes no product source.

_Prepared with AI assistance._
