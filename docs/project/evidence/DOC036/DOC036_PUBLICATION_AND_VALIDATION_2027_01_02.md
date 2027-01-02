# DOC036 — Default command-line permissions in the documentation: publication and validation

This is non-normative publication evidence for [DOC036 #2100](https://github.com/protoslang/protos/issues/2100). Normative authority remains in the published specification.

## Exact product publication

- Pull Request: [#2102](https://github.com/protoslang/protos/pull/2102), merged into main on 2027-01-02 at 13:26:21 UTC.
- PROTOS_REVISION: `6cb02e2c12ba6cdeb5fdd441c4b61502534c56e2` ([integrated commit](https://github.com/protoslang/protos/commit/6cb02e2c12ba6cdeb5fdd441c4b61502534c56e2)).
- Integration base: `c76fb211e794b604e264c9c41191ca5203ca4493`.
- Substantive PR head: `71d69357e152c612eaf8e2cb00345d82375e97aa`.
- Prospective validated revision, from the name of the CI aggregate artifact: `b2c8b1409c297239dbfc0d1bbca2bb7087f64a14`.
- Finalized PR head: `afd77aece7a674fcf8dd8bd3c8c0ce9582ca8b78`.
- Finalized and integrated tree: `705f73d73cfd848f3958c70e9ae827b991119ddf`, compared through commit metadata.
- Product version: `0.5.66-SNAPSHOT`. The specification stays at `0.1.569`.

## Delivered scope and authority

The governing text is [PROCESS_IO.md at PROTOS_REVISION](https://github.com/protoslang/protos/blob/6cb02e2c12ba6cdeb5fdd441c4b61502534c56e2/spec/io/PROCESS_IO.md), "Standalone CLI default application grants". It is unchanged. An ordinary command-line program that selects no capability receives `filesystem` over the invocation directory, `network`, `resolver`, `entropy`, `clock`, `timing`, `execution` and `hostPaths`.

The texts named in the Issue were corrected:

- `docs/guide/library/http.md` states that the command line gives `network` and `resolver` by default.
- `protos/examples/io/http-get.protos` is documented as a command-line program that needs no options.
- `protos/examples/io/http-loopback-hosting.protos` and `protos/tutorials/13-http/03-host-and-client-over-tcp.protos` need a Java embedding because the host must install their `app:` handler module, not because of Network.
- `protos/examples/README.md` separates the examples that run with the default permissions from those that need an embedding.

The search of the remaining guides, examples and tutorials found the same kind of statement about other capabilities. It was corrected in chapter 11, Try Protos, the library index, the TLS, crypto, CLI and Futures guides, the tutorial index, and the comments of the affected examples and lessons.

Only comments changed in the `.protos` files. No Java, permission or program behavior changed, and the APL Part 5 notices are unchanged.

## Validation and provenance

- `git diff --check`: no diagnostics.
- Maintainer-run focal tests: `ProtosCliLearningMaterialsTest` (170), `ProtosSystemResourceEndToEndConformanceTest` (7) and `ProtosHttpLearningMaterialIntegrationTest` (3). All 180 passed; the agent read the log.
- Maintainer-run `scripts/source_style_guard.py --base main --head HEAD`: PASS, 18 files scanned.
- [Prospective FULL run 53302148991](https://github.com/protoslang/protos/actions/runs/53302148991), attempt 1, succeeded on the substantive head. All 34 jobs succeeded.
- Its aggregate artifact is `aggregate-b2c8b1409c297239dbfc0d1bbca2bb7087f64a14-1`, artifact ID `18466899733`, with API-reported digest `sha256:3d5dab7f052c96b4f7f97d45cd48057de8650aedd06eeff228c66e63e34fecb5`. The agent did not download it.
- [Acceptance run 53303622732](https://github.com/protoslang/protos/actions/runs/53303622732), attempt 1, succeeded on the finalized head. Its [protos-pr-exhaustive job 165074867486](https://github.com/protoslang/protos/actions/runs/53303622732/job/165074867486) includes the successful step "Verify exact FULL evidence of the finalized candidate".
- The exit status 0 of `http-get.protos` without options is the observation recorded in the Issue at the integration base. No separate result for the DOC036 branch was reported. Only comments of that program changed.

## Closure and limitations

Both acceptance criteria of the Issue are satisfied. GitHub closed the Issue on merge.

Some comments about `execution` still speak of an "explicit" grant. They do not deny the default and were left unchanged.

AI assistance: substantial.
