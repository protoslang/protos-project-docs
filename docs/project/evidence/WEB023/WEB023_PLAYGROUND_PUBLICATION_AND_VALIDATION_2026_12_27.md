# WEB023 — Web playground: publication, validation and closure

Historical, non-normative implementation evidence for [WEB023 #1838](https://github.com/protoslang/protos/issues/1838).

## Result

<https://www.protoslang.com/playground/> lets a visitor edit and run a small Protos program. The website shows the page, and a separate container runs the programs.

## Publication

All commits are on `main` of `protoslang/protos-website`.

| Commit | Change |
|---|---|
| [`75419f8`](https://github.com/protoslang/protos-website/commit/75419f8) | Playground service, page, container image and checks |
| [`243601d`](https://github.com/protoslang/protos-website/commit/243601d) | Images on Protos 0.5.7 |
| [`fafa25e`](https://github.com/protoslang/protos-website/commit/fafa25ecf78f1f09defb04192c81eb6515a0d090) | The workflow also publishes the playground image |
| [`a7c5a83`](https://github.com/protoslang/protos-website/commit/a7c5a83) | Versioned addresses for the site script and stylesheets |
| [`9c30f3f`](https://github.com/protoslang/protos-website/commit/9c30f3fa435193320ec936f90db151973f698538) | Images on Protos 0.5.22 |

[Workflow run 52112461730](https://github.com/protoslang/protos-website/actions/runs/52112461730) built both images from `9c30f3fa435193320ec936f90db151973f698538` and the official Protos 0.5.22 Native archive. It also verified anonymous download, platform and provenance labels.

```text
ghcr.io/protoslang/protos-website-playground@sha256:fc3fdf8c7dc4733af6a0cc827feae91d0cf4e71bad7d12a071f035107d12e335
ghcr.io/protoslang/protos-website@sha256:371005ad3aaa274f1efc5100b91c84a63dae49289226ed3ad4cd8053fdcae344
```

## Differences from the first design

- **`--restricted` instead of no flags.** Without options, `protos` grants a local program every host capability. Each program therefore runs in a new `protos --restricted` process. That option is not a sandbox; the container is the isolation boundary.
- **One program at a time instead of two.** The owner chose one program and a 256 MB container because of the memory available on the server.

Each program has 5 seconds, 32 KiB of output per stream and a 64 MB heap. The issue text was corrected on 2026-12-27.

## Validation on Protos 0.5.22

Run by the maintainer on a development machine:

| Check | Result |
|---|---|
| `make check` | 33 passed, 0 failed |
| `make test-native` | 135 passed, 0 failed |
| `make test-transport` | 5 passed, 0 failed |
| `make smoke`, with no playground running | 0 failures |
| `make smoke-playground`, against the container | 30 passed, 0 failures |

- The container ran in Podman without gVisor, with the documented limits. Its peak memory was 218,476,544 bytes of 256 MB, with no out-of-memory kills.
- The playground smoke check covers infinite loops, unbounded output and allocation, unbounded parallel work, refused imports, missing capabilities and rejected requests. After each kind of exhaustion the server still works.

## Production checks

Requests to the public website on 2026-12-27, after deployment:

| Request | Result |
|---|---|
| Example program of the page | `Rex` and `true` |
| Program that prints its environment | Four variables: `PATH`, `PROTOS_HOME`, `PWD` and the Protos version, 0.5.22 |
| Infinite loop | Stopped, outcome `time-limit`, 5.06 s |
| Next program after the loop | Finished |
| `network`, `execution` and `filesystem` | Not available |
| `import("/etc/passwd")` | Refused |
| Form content type; `GET` | HTTP 415; HTTP 405 |
| Home, playground, live docs, license, health and sitemap | HTTP 200 |

## Limits of this evidence

- The gVisor check ran on the production host. The owner reported that it went well; its output and memory peak are not retained here.
- The public checks show the Protos version but not the image digest or the container runtime.
- The exhaustion checks, other than the infinite loop, were not repeated against production.

## Follow-up

- [WEB024 protos-website#18](https://github.com/protoslang/protos-website/issues/18): share rendered pages between the website Workers.
- [PERF099 #1849](https://github.com/protoslang/protos/issues/1849): reduce the time to render large Markdown documents.

Neither blocks WEB023. No normative text, public API, guide, tutorial or example changed.
