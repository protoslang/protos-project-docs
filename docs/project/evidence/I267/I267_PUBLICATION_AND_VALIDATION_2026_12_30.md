# I267 canonical number text publication evidence

Date: 2026-12-30. Non-normative publication snapshot.

## Publication

- Owning Issue: [I267 #2029](https://github.com/protoslang/protos/issues/2029).
- Design: [D332 #2025](https://github.com/protoslang/protos/issues/2025), ratified candidate [D332-C](../../decisions/language/D332_C_NUMBER_TEXT_RATIFIED_2026_12_30.md).
- Product PR: [#2032](https://github.com/protoslang/protos/pull/2032), merged into main as [`b8912179`](https://github.com/protoslang/protos/commit/b8912179449811ba41ebf31544ebbc52f0277554), finalized as 0.5.56.
- PROTOS_REVISION: `b8912179449811ba41ebf31544ebbc52f0277554`.
- Finalized PR head: `58bdcd8aa125b3219a5868a312314c2ec2e33d88`.
- Substantive heads: `89c322a077c86f1d56c9930b7fa452aea45e9482` (implementation), `3d371a0a63b92c0872f9633c7c28824efa10597e` (private CLI print boundary audit), `baecc4ed2e2bd65c2561572c473dffc4b0f74d48` (PERF006-B gate repair).

The integrated change adds authority-free `std:text.numberText` with the exact D332-C contract: canonical base-10 Integer text, exact reduced Fraction text, strictly fewest-significant-digit binary64 Float text with the ratified fixed/scientific layout and specials, and literal-looking `Complex(real, imaginary)` composition. The standalone CLI print closure now executes numeric spelling and the write/await extent as ordinary Protos source (`std:text/internal/CliPrint.protos`); the Java facility only borrows the stdout TextWriter, supplies literal/numeric parts and installs the source-backed closure, with collection snapshots and diagnostic display policy host-owned. The change also reconciles `spec/semantics/VALUES_AND_COLLECTIONS.md`, `spec/io/IO_CORE.md` and `spec/runtime/ABSTRACT_RUNTIME.md` with the ratified contract, adds the guide's Text reference, the tutorial section, the runnable `basics/number-text` example, a strict-domain conformance source with an independent exact binary64 rounding-interval oracle, portable JVM/Native Image golden vectors (`number-text-vectors.tsv`) and `scripts/native-test.sh`. TOML, JSON, Logging and diagnostic formats remain unchanged.

## Validation

- [Finalized-head acceptance](https://github.com/protoslang/protos/actions/runs/52694358738): `protos-pr-exhaustive` success on the finalized PR head `58bdcd8a`, including the `classify` gate. The separately skipped `validation` job is the workflow's own skip rule, not a failure.
- The PR's first validation run failed one test: the durable PERF006-B closure gate `cliPrintBackpressureRemainsOnCPrimeContinuationPath` still asserted the pre-I267 Java continuation markers that the source-backed print closure had retired. The repair head `baecc4ed` realigned that single test with the new boundary (source-backed closure asserted positively; the retired Java continuation path asserted negatively) without touching production Java, and the exhaustive run above passed on the finalized head containing it.
- Human-reported local focal evidence in the active interaction on 2026-12-30: after the repair, `ProtosPerf006B6BFinalConformanceArchitectureTest` ran 6 with zero failures. No separate local `make check-all` run was reported for the finalized head; the remote exhaustive acceptance above is the closure validation of record.

## Closure boundary and omissions

- Explicit user parsing of the produced text remains deferred by D332-C; no parser, source-eval or serialization contract is claimed here.
- REPL/diagnostic/interop numeric spellings are separately owned and not made normative; they may retain their current spelling.
- No Float/String constructor conversion was added: `Integer(value)` and `Float(value)` still require semantic numeric input.
- This evidence-only publication changes no product source, normative semantics or license terms. No builds, tests or local checks were executed for this documentation record; remote gate links are the validation evidence.
