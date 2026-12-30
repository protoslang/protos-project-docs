# WEB028 — API addresses across Standard Library publications: publication and validation

Historical, non-normative implementation evidence for [WEB028 #1954](https://github.com/protoslang/protos/issues/1954).

## Result

The 14 historical API addresses no longer depend on the module names of one documentation publication. The change is in production, where all 14 answer 200 with the publication of 2026-10-02.

A newer publication was **not** selected. The API page still shows revision `14558fd9ea6758698ae4a8d4d38a273438212176`; see the last section.

## Publication

- Implementation: [`a7be9a9`](https://github.com/protoslang/protos-website/commit/a7be9a96703717c82d3d31e11b3d857cf9213969) on `main` of `protoslang/protos-website`.
- Runtime update to the official Protos 0.5.56 release: [`b0ca5ef`](https://github.com/protoslang/protos-website/commit/b0ca5ef7dd31fcc7801e39962267e01616ad3f5a), built from Protos [`bca9991c`](https://github.com/protoslang/protos/commit/bca9991c1edc2ab82554efde7da8bd2d5b965ddf).
- [Workflow run 52706620131](https://github.com/protoslang/protos-website/actions/runs/52706620131) succeeded. The labels of the image below name that website commit and that Protos release.

```text
ghcr.io/protoslang/protos-website@sha256:0f496998af192a311d00a9a08e6b4128bc2e7d1823c7eae044a55f03a677cb09
```

## Cause

`Site/LegacyRoutes.protos` gave each address one module name of the old publication, such as `std:math/Integer`. The modules now have names such as `std:math/integer`. With a current publication, the exact lookup would find nothing and answer 404.

## Change

Each address now lists its current module name first and its old name, when different, last. The first name present in the selected publication decides the answer:

| Selected publication | Addresses | Answer |
|---|---:|---|
| Old names | 14 | 200, module page |
| Current names, same address | 9 | 200, module page |
| Current names, renamed address | 5 | 308 to the current address |

The five renamed addresses are `cli/commandline/`, `collections/identityset/`, `io/processstreams/`, `network/ipaddresses/` and `network/ipendpoints/`.

## Validation on Protos 0.5.56

| Check | Result |
|---|---|
| `make check` | Passed |
| All tests | 146 functional, 33 repository and 5 transport passed |
| `make smoke`, local service | 366 checks passed, 0 failures |
| Smoke test against <https://www.protoslang.com>, with `--ingress` | 366 checks passed, 0 failures |

A new native test uses a synthetic publication with the current names. It checks the nine pages, the five redirects and that each redirect target answers 200.

## Limits of this evidence

- The owner ran the validation and reported the deployment. The public site does not show the image digest.
- The answers with the current names were checked only with the synthetic publication, not in production.

## Not done

The API documentation of a current revision was not published or selected. On 2026-12-30 the registry held only the publication of `14558fd9`. The owner did not accept the present way of generating this documentation and closed the work without this step.

Therefore these acceptance criteria of the Issue were not checked with a real publication: the 14 addresses, the complete API index, and the revision shown by the live page.
