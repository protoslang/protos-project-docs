# WEB025 — Markdown projection without the NUL search: publication and measurements

Historical, non-normative implementation evidence for [WEB025 #1869](https://github.com/protoslang/protos/issues/1869).

## Result

The website no longer searches the text of a parsed Markdown document for NUL. On Protos 0.5.22 Native, the first projection of a 264 KB document, from tree to HTML nodes, went from 283 to 215 ms (-24%). The pages do not change.

## Publication

- Implementation: [`f4b4583`](https://github.com/protoslang/protos-website/commit/f4b45832e908b98d1f3f4cc08f881d3766dc6a69) on `main` of `protoslang/protos-website`.
- [Workflow run 52203272868](https://github.com/protoslang/protos-website/actions/runs/52203272868) built the image below from that commit and the official Protos 0.5.22 release, and verified it.

```text
ghcr.io/protoslang/protos-website@sha256:c2a358e417914730ea42f5c567fad14e9924c2559b62be4ef46d78e8a8954938
```

This record does not cover its deployment.

## Why the search was unnecessary

This comes from reading `std:markdown` at the revision of the release, [`30b1962`](https://github.com/protoslang/protos/tree/30b1962ebe3036132f4124c331e59b71af3bc73d/protos/lib/markdown/internal):

- `Source.protos` replaces NUL with U+FFFD while it decodes the source, before any parsing. It answers the original text only when there was no NUL.
- `Entities.protos` replaces numeric entities for NUL, such as `&#0;`, in the same way.

No text of a parsed tree can therefore contain NUL, including code blocks and raw HTML. Source files are highlighted without being parsed as Markdown, so the search stays there and they still show NUL as U+2400.

## Measurements

Development machine, 2026-12-28. Median (minimum to maximum) of 5 processes, in ms. Both sides use the same 0.5.22 runtime; only the website code differs. The baseline is [`2cab91f`](https://github.com/protoslang/protos-website/commit/2cab91f7daec7bb741da9014d15f18333276a807).

Documents, from Protos [`cca7de7`](https://github.com/protoslang/protos/commit/cca7de7b463c6e7783c8e7ea29ba7838c174e8ed): `spec/semantics/VALUES_AND_COLLECTIONS.md` (265,610 bytes) and `spec/PROTOS_LANGUAGE_SPEC.md` (26,278 bytes).

| Document | Phase | | Round 1 | Round 2 | Round 6 | Round 16 |
|---|---|---|---:|---:|---:|---:|
| Large | Projection | Before | 283.4 (278.5 to 290.0) | 207.8 (193.6 to 258.3) | 141.1 (133.7 to 148.7) | 99.4 (86.9 to 106.1) |
| | | After | 215.0 (209.2 to 234.7) | 169.9 (168.9 to 177.6) | 129.7 (110.8 to 149.0) | 91.6 (76.5 to 108.0) |
| | HTML serialization | Before | 381.3 (366.0 to 385.4) | 258.1 (228.0 to 297.4) | 145.4 (132.1 to 159.3) | 103.9 (98.7 to 112.8) |
| | | After | 392.4 (367.8 to 439.2) | 272.5 (224.5 to 296.0) | 139.7 (118.7 to 155.8) | 108.1 (103.6 to 113.1) |
| Small | Projection | Before | 50.5 (39.4 to 60.2) | 44.5 (44.1 to 48.7) | 28.0 (27.9 to 32.3) | 24.5 (22.1 to 25.2) |
| | | After | 45.2 (33.8 to 54.4) | 29.8 (28.4 to 40.2) | 26.2 (25.5 to 26.5) | 20.7 (19.6 to 24.9) |
| | HTML serialization | Before | 39.8 (38.0 to 43.5) | 36.6 (31.6 to 37.1) | 28.9 (26.2 to 29.4) | 22.1 (19.4 to 24.2) |
| | | After | 41.6 (37.9 to 42.0) | 41.5 (40.1 to 48.1) | 29.3 (25.6 to 33.1) | 19.8 (19.1 to 21.6) |

- The projection ranges do not overlap in rounds 1 and 2 of the large document, nor in rounds 2 and 6 of the small one. The other projection gains are not established.
- Serialization was not changed. In round 2 of the small document it was about 5 ms slower, with ranges apart. The cause is not known; the projection gained about 15 ms there.

[measure.py](measure.py) compares the pages and takes the times with [Main.protos](Main.protos). It expects to be in `tmp/web025` of the website checkout, next to a checkout of Protos and with the release unpacked in `tmp`.

## Validation on Protos 0.5.22

| Check | Result |
|---|---|
| `make check` | Passed |
| `make test` | 140 functional, 33 repository and 5 transport tests passed |
| HTML before and after, by SHA-256 | Identical for the 111 Markdown documents under `spec/` and `docs/`, and for one document with NUL |

Two new tests cover NUL, `&#0;` and `&#x0;` in the kinds of Markdown text, and NUL in a source file.

## What remains

The first projection of the large document still takes about 215 ms. The remaining code creates nodes with `Html.element`, builds heading identifiers, checks links and highlights Protos blocks. Its time was not divided between them. [PERF100 #1859](https://github.com/protoslang/protos/issues/1859) covers how much of it belongs to `std:html`.

## Limits of this evidence

- One development machine, and two documents for the times.
- The complete page was not timed, neither locally nor in production.

No normative text, public API, guide, tutorial or example changed.
