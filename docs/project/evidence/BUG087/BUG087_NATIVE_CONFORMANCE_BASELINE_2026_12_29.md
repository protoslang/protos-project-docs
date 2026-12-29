# BUG087 — Native conformance baseline

Evidence snapshot: 2026-12-29. Non-normative; live coordination belongs to [BUG087 #2005](https://github.com/protoslang/protos/issues/2005).

## Published delivery

The published `protos-in-protos` revision is [`d5eb4a26b1175a66905dc2fe32c51bc3fca0ab05`](https://github.com/protoslang/protos-in-protos/commit/d5eb4a26b1175a66905dc2fe32c51bc3fca0ab05). Its changes are limited to `Makefile`, `README.md` and `tests/conformance/Native.protos`.

It adds `make -j8 test-conformance-native`, using the same `LIBRARY`, `CONFORMANCE` and `AREAS` as `make test-conformance`. One executable is compiled per suite file; each test runs in a separate process, so unsupported operations do not stop the remaining tests. The summary distinguishes passing tests, unsupported operations, unexpected results and files that cannot load.

## Reported measurement

The [maintainer's published result](https://github.com/protoslang/protos/issues/2005#issuecomment-8187567066) uses Protos `0.5.48-SNAPSHOT+5587fa7d0fb8` and reproduces the initial measurement:

| Category | Count |
|---|---:|
| Passing tests | 649 |
| Tests ending because an operation is unsupported | 784 |
| Tests with another result | 6 |
| Files that cannot load | 6 |

These are maintainer-reported results, also documented in the [revision-bound README](https://github.com/protoslang/protos-in-protos/blob/d5eb4a26b1175a66905dc2fe32c51bc3fca0ab05/README.md). No build or test was rerun for this record. The original observation used conformance sources at [`2c0f639a6d66147bdc4eeaf32e4468c6562b8708`](https://github.com/protoslang/protos/commit/2c0f639a6d66147bdc4eeaf32e4468c6562b8708); the later comment does not independently pin its conformance source revision.

## Acceptance boundary

This delivery implements work points 2 and 3: the repeatable native measurement and its README documentation. It does not contain corrections to `Integer(...)` or Path equality. The maintainer explicitly records both defects as still pending. Four unexpected results belong to those defects; two require `Vector` and `Matrix`, which BUG087 excludes.

There is no published evidence here that the regression acceptance checks or `make test`, `make test-native`, `make test-native-library` and `make test-native-self` pass after both fixes. This snapshot therefore does not justify closing BUG087 or announcing either defect as fixed. No matching BUG087 pull request was found in the accessible organization search; the integrated commit is the publication identity used here.

## Documentation and public surfaces

- Documentation: the README explains the new command, process isolation, result categories, baseline counts and approximately 500 MB of output under `target`.
- Tutorials and examples: no language usage changes are introduced by this delivery; no tutorial or example changes are present in its diff.
- Public language and Standard Library API: unchanged by this delivery. The pending defects concern conformance with existing behavior, not a new API.
- Normative specification: unchanged; no normative reconciliation or new implementation issue is required for this measurement delivery.
- Licensing: the added Protos runner contains the repository's APL notice. This evidence record adds no executable source.

Prepared with assistance from Codex.
