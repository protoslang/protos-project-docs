# WEB024 — Shared rendered pages: publication, measurements and closure

Historical, non-normative implementation evidence for [WEB024 protos-website#18](https://github.com/protoslang/protos-website/issues/18).

## Result

The website keeps each rendered document once, in a bounded cache owned by the RootActor. After one HTTP Worker has rendered a document, the other one serves the same bytes. Before, each Worker rendered it, so the second visitor waited almost as long as the first.

## Publication

- Implementation: [`403bddc`](https://github.com/protoslang/protos-website/commit/403bddc9f180c327536a78a0493ffc1b41400bae) on `main` of `protoslang/protos-website`.
- [Workflow run 52140073620](https://github.com/protoslang/protos-website/actions/runs/52140073620) built the image below from [`2cab91f`](https://github.com/protoslang/protos-website/commit/2cab91f7daec7bb741da9014d15f18333276a807), which contains that commit and adds only a development tool, and the official Protos 0.5.22 release.

```text
ghcr.io/protoslang/protos-website@sha256:98a10df2b37f64d21aaed0fed7215c98acd3e2e90fc08be4510a910cb02e2e7b
```

## Design

- The shared cache holds at most 16 MiB and 128 entries. Each Worker keeps its own cache of 8 MiB and 64 entries.
- The key contains the exact revision, path, blob and catalog state, so every page still identifies the commit it was rendered from.
- Rendering stays in the Workers. The RootActor only stores and returns bytes.
- Two Workers that miss the same page at the same time can still render it once each.

## Cause

With the shared cache disabled, one run logged exactly two renders for each of the four documents. The log does not identify the Worker.

## Measurements

Development machine, Protos 0.5.22 Native, 2026-12-27. Median of three cold starts, in seconds:

| Document | 1st before | 1st after | 2nd before | 2nd after |
|---|---:|---:|---:|---:|
| `spec/semantics/VALUES_AND_COLLECTIONS.md` | 2.159 | 2.160 | 1.723 | 0.004 |
| `protos/lib/html/internal/Rules.protos` | 0.580 | 0.544 | 0.401 | 0.004 |
| `protos/lib/html/internal/Serializer.protos` | 0.250 | 0.276 | 0.138 | 0.004 |
| `protos/lib/io/files/module.protos` | 0.133 | 0.114 | 0.039 | 0.003 |

Peak memory of the website process:

| Load | Before | After |
|---|---:|---:|
| Four documents, three runs | 750–852 MiB | 695–781 MiB |
| Eight more documents, two runs | 1370–1475 MiB | 954–1048 MiB |

Removing the per-Worker cache made no clear difference. The owner kept it, and set the shared limits.

## Validation on Protos 0.5.22

| Check | Result |
|---|---|
| `make check` | Passed |
| `make test` | 138 functional, 33 repository and 5 transport tests passed |
| `make smoke` | 0 failures |

Three new tests cover sharing between Workers, overlapping requests in one Worker, and the byte and entry limits.

## Production checks

Requests to <https://www.protoslang.com> on 2026-12-27, after deployment. Each one used a new connection; times are in seconds and include network and TLS:

| Document | 1st | 2nd | 3rd to 6th |
|---|---:|---:|---:|
| `spec/semantics/VALUES_AND_COLLECTIONS.md` | 5.001 | 0.039 | 0.047–0.079 |
| `protos/lib/html/internal/Rules.protos` | 1.415 | 0.033 | 0.035–0.043 |
| `protos/lib/html/internal/Serializer.protos` | 0.848 | 0.043 | 0.038–0.044 |
| `protos/lib/io/files/module.protos` | 0.388 | 0.031 | 0.042–0.053 |

Before the change, the Issue recorded 5.7 s, 4.6 s and then under 0.1 s for the first document. All responses were HTTP 200, and `/healthz` answered normally.

## Limits of this evidence

- The production figures are one run before and one after.
- The owner reported the deployment. The public site does not show the image digest.

## Outside this work

The first visit to a page is still slow. [PERF099 #1849](https://github.com/protoslang/protos/issues/1849) reduced the Markdown parse time on Protos `main`; the website will receive it with a later Protos release.

No normative text, public API, guide, tutorial or example changed. The website README describes the shared cache.
