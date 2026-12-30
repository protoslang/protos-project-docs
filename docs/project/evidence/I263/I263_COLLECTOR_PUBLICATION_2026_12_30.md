# I263 public collector publication evidence

Date: 2026-12-30. Non-normative publication snapshot.

## Publication

- Owning Issue: [I263 #2016](https://github.com/protoslang/protos/issues/2016).
- Design: [D331 #2004](https://github.com/protoslang/protos/issues/2004), with its [ratified contract](../../decisions/language/D331_D_STD_COLLECTIONS_COLLECTOR_RATIFIED_2026_12_29.md).
- Product PR: [#2024](https://github.com/protoslang/protos/pull/2024), merged into main at 2026-12-30T03:23:41Z.
- PROTOS_REVISION: `0c19dde6127f585a5044343b14ea5081541dad42`.
- Finalized PR head: `2f11cd82a690af5382bd36952938d13ae4e2fe02`.
- Substantive head: `b02822667b9a34579b465d162bac295fa7e16cc1`.

The integrated commit adds `std:collections/collector`, its normative section, conformance registration, public documentation, tutorial and examples. Its public operations are `add`, `size` and `toArray`; Arrays retain fixed size. Consumers migrated include text processing, memory logging, Test Tool accumulators and append-only source/terminal lists. Product and specification changelogs were consolidated in the integration metadata.

## Validation and measurements

- [Prospective FULL aggregate](https://github.com/protoslang/protos/actions/runs/52668225667/job/162999621121): success on the substantive PR head. This identifies the workflow evidence, not the identity of its internally materialized prospective commit.
- [Finalized-head acceptance](https://github.com/protoslang/protos/actions/runs/52670435584/job/163000353174): `protos-pr-exhaustive` success.
- [Final human-reported focal evidence](https://github.com/protoslang/protos/issues/2016#issuecomment-8207505863): collections, source, text and logging suites passed; focused tests ran 41 with zero failures and two skipped; `make check-all` reported 1706 passed and zero failed on `869d1587`. These are earlier focal results, not a new local run on the integrated revision.
- The same comment corrects the earlier invalid import measurements. Built-checkout measurements used eight alternated processes per state: text import 82 to 77 ms, parser import 409 to 400 ms, first parse 1753 to 1834 ms, warm parse 117 to 119 ms and warm Text.lines 1.3 to 0.9 ms. Parsing variation was within reported noise; a small regression cannot be excluded. No blanket performance improvement is claimed.

## Closure boundary and omissions

The owner explicitly requested closure after integration in the active interaction. Closure records the published collector and migrated consumers; it does not assert that every originally proposed migration shipped.

The Issue's last implementation update leaves the native compiler migration, CLI one-use adaptation and conditional CSV, Markdown, TOML, XML and i18n migrations unimplemented. Unicode and EditorProjection retain indexed private builders. No evidence is supplied here for those migrations. Terminal examples log-viewer and scrollable-content were not exercised interactively in the focal report.

This evidence-only publication changes no product source, normative semantics or license terms. No new source notice is required. Existing product source-license verification is not independently repeated by this record. No builds, tests or local checks were executed for this documentation record.
