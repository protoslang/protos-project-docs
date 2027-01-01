# I277 — The whole conformance suite as native code

Historical, non-normative evidence for [I277 #2071](https://github.com/protoslang/protos/issues/2071). Every conformance test of `protos/tests/conformance` passes as native code. It is the first step for `protos-llvm` to do the same as `protos`.

## 1. Identity

| Part | Commit of protos-in-protos |
|---|---|
| Baseline (I274) | [`b595cbfeaf1c90900ddf55575f08014789c9a0b3`](https://github.com/protoslang/protos-in-protos/commit/b595cbfeaf1c90900ddf55575f08014789c9a0b3) |
| Language and standard objects | [`4c9308620f632afd96ab44ce00c29aa378feb77f`](https://github.com/protoslang/protos-in-protos/commit/4c9308620f632afd96ab44ce00c29aa378feb77f) |
| Facilities, Unicode, the suite and the README | [`9fa930bf461999e25d8a50a3fcc33a991731cfa4`](https://github.com/protoslang/protos-in-protos/commit/9fa930bf461999e25d8a50a3fcc33a991731cfa4) |

LLVM 23.1.7, Linux x86-64, AMD Ryzen 7 3700X. The Standard Library and the conformance tests are those of the local copy of `protoslang/protos` at `6bde58650f83042752af7cef7f3894bf7e319b45`. The reference program is Protos 0.5.56.

## 2. Results

An agent ran these checks with the authorization of the owner.

| `make test-conformance-native` | Baseline | Now |
|---|---:|---:|
| Files | 428 | 431 |
| Tests that pass | 7009 | 7833 |
| Without support | 31 | 0 |
| With another result | 5 | 0 |
| Files that do not load | 30 | 0 |

The three new files are those of `process/`, whose manifest the Makefile did not read. No test was changed, removed or left out.

`make test` (134 passed), `test-native`, `test-native-library`, `test-native-self`, `test-native-launcher`, `test-library` and `test-files` pass.

The tests of `process/` need three fixed arguments, a fixed environment and two more Processes, which are of the runner of the tests. Here they run in an Actor, because one of them requires that a test cannot choose the status of the program. The two other Processes are the real one, and the test that needs an empty Process runs without arguments or environment.

## 3. Design

- What only some modules of the Standard Library need is in optional files of the prelude, in Protos. A program has them only when it imports one of those modules, and only the module that owns a private facility can see it.
- Square roots, linear algebra, IP addresses, styles, terminal Futures and regular expressions are in Protos. The new LLVM IR reads the environment, the version of LLVM and the remembered positions of a String.
- The data of Unicode 17 is a Protos file that `tools/UnicodeTables.protos` writes from the official files.
- `std:runtime` answers what the owner decided: `"Protos"`, `"NATIVE_IMAGE"` and the version of LLVM.

| Choice | Precedent |
|---|---|
| A String that is not ASCII remembers where each 64 scalars start | Swift, `stdlib/public/core/StringBreadcrumbs.swift`, at `6228f6664b2322eb531f7f50b416650618600585` |
| Unicode tables written by a program in the same language | Crystal, `scripts/generate_unicode_data.cr`, at `02b45c8c61e28aa4607b3e9e0a5b26f50e1fe404` |
| The environment is read through `environ` | Crystal 1.14.0, `src/crystal/system/unix/env.cr`, `Env.each` |

## 4. Errors found on the way

- **Memory was overwritten by `std:regex/regex`.** The first version of the ranges added elements to an Array without reserving their place, and a program that only imported the module ended with a segmentation fault. The conformance suite did not show it. The new `tests/native/Regexes.protos` does, and compares 45 categories and properties with the reference.
- **Four properties of Unicode were too wide,** because the table split a range between two lines. The same test found it.
- The launcher needed `awk` for a while; it does not now.
- `text[i]` of a String that is not ASCII walked from its start. A test of `library/ui/EditorTest` with texts of 1 MB did not end in 4 minutes, and now passes within the limit of 10 seconds.

## 5. Cost

User time in seconds, median of 9 runs of each version, alternating both on one processor, and size of the executable in bytes.

| Benchmark | Before | After | Change | Size before | Size after |
|---|---:|---:|---:|---:|---:|
| `Fibonacci` | 0.447 | 0.457 | +2.1 % | 616,896 | 634,008 |
| `Strings` | 0.300 | 0.317 | +6.0 % | 612,768 | 633,984 |
| `Objects` | 0.388 | 0.387 | -0.1 % | 612,800 | 634,008 |
| `Maps` | 0.568 | 0.568 | +0.1 % | 617,040 | 638,248 |
| `Parallel` | 0.623 | 0.600 | -3.7 % | 621,048 | 646,352 |
| `Parser` | 0.224 | 0.216 | -3.5 % | 2,153,576 | 2,178,888 |

The other benchmarks were not measured, nor was the cause of the two losses studied: speed is not a goal of this Issue.

## 6. Limits

The suite does not cover all that `protos` does. The 291 files of the public examples and tutorials ran with both, without input: **222 give the same output and status, and 69 do not.**

| What the 69 need | Files |
|---|---:|
| A terminal, through `ffi:libc`. Without one they also fail in `protos`, with another message | 20 |
| HTTP, TCP and name resolution | 13 |
| Other private facilities: HMAC (4), logs (2), Argon2 (1) | 7 |
| Clock, deadlines and timing | 6 |
| Operations of a Filesystem | 5 |
| External processes and streams between them | 6 |
| `print` of an Array or another object | 4 |
| A `module.protos` as the program (2), `print` as a value (1) | 3 |
| Entropy (1), the slots of the test tool (2), regular expressions without case (1) | 4 |

The remaining file, `runtime-introspection/info`, prints the version of the engine, which has to differ.

- The scripts of Unicode and matching without case are without support, and a Pattern or a Match cannot go to another domain.
- A large program of the terminal takes about 77 s to compile, with 5 at once.

## 7. Specification and maintained documentation

- The specification needs no change.
- Updated: the README of `protos-in-protos`.
- The guides, examples and tutorials describe `protos`, and do not mention `protos-llvm`, so they do not change.
