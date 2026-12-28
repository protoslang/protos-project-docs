# WEB027 — Encoded slashes and dots in query values: publication and validation

Historical, non-normative implementation evidence for [WEB027 #1867](https://github.com/protoslang/protos/issues/1867).

## Result

The website accepts an encoded slash or dot in query values. The legacy URL that Google Search Console reported with a 4xx error now redirects with 308 to its canonical document in production, and the document answers 200.

Search Console has not been checked yet; see the last section.

## Publication

- Implementation: [`b762b6c`](https://github.com/protoslang/protos-website/commit/b762b6c03628f29869259df446b6b14274dd4e15) on `main` of `protoslang/protos-website`.
- [Workflow run 52205438965](https://github.com/protoslang/protos-website/actions/runs/52205438965) built the image below from that commit and the official Protos 0.5.22 release, and verified it.

```text
ghcr.io/protoslang/protos-website@sha256:092745ea4c90bf5e86ff794e3c974f5eaa966edf197e7d8a66a5404e136d6806
```

The same image contains WEB025 ([#1869](https://github.com/protoslang/protos/issues/1869)) and WEB026 ([#1868](https://github.com/protoslang/protos/issues/1868)).

## Cause

One percent-decoder in `Site/Http.protos` served path segments and query parameters. Its refusal of an encoded slash, dot, backslash or percent, meant for paths, also applied to the query.

## Change

`%2F` and `%2E`, in both hexadecimal cases, are admitted in query values only. Parameters are separated before decoding, and each value is decoded once.

| Encoded character | Path | Parameter name | Query value |
|---|---|---|---|
| Slash, dot | Refused | Refused | **Admitted** |
| Backslash, percent | Refused | Refused | Refused |
| Controls, non-ASCII | Refused | Refused | Refused |

Refusing an encoded percent also excludes double encoding. The parameters each route accepts, the refusal of duplicates and the size limits did not change.

A decoded document path must still match the grammar of its family and an exact entry of the admitted catalog. It cannot select another file, revision or redirect target.

## Validation on Protos 0.5.22

| Check | Result |
|---|---|
| `HttpTest` and `RoutesTest`, run first | 8 and 39 passed |
| `make check` | Passed |
| All tests | 145 functional, 33 repository and 5 transport passed |
| `make smoke`, local service | 366 checks passed, 0 failures |

Two old assertions required the wrong behavior and were corrected. Two new tests cover decoding and its limits, and the legacy redirect with GET and HEAD, including attempts to leave the catalog. The smoke test gained the reported URL, its variants, and refused cases.

## Production checks

Requests to <https://www.protoslang.com> on 2026-12-28 (UTC) for the reported URL:

```text
/docs/live/?family=tutorials&path=protos%2Ftutorials%2F03-closures%2F03-return-home.protos
```

| User-Agent | Before deployment, 01:53 | After, 01:57 | After, following the redirect |
|---|---:|---:|---:|
| `curl` | 400 | 308 | 200 |
| Googlebot | 400 | 308 | 200 |

The redirect goes to `/docs/document/protos/tutorials/03-closures/03-return-home.protos` on the same origin.

The complete smoke test also ran against production with `--ingress`: 366 checks passed, 0 failures. With GET and HEAD, it covers the variants with literal slashes, mixed encoding, lowercase hexadecimal, and encoded hyphen and dot.

## Limits of this evidence

- The owner reported the deployment. The public site does not show the image digest.
- The Googlebot requests only used its User-Agent; they did not come from Google.

## Pending when this record was written

The inspection of the URL in Search Console and the start of the validation of the exclusion. The later decision of Google about the index is external to this work.

No normative text, public API, guide, tutorial or example changed. The website README describes the rule for query values.
