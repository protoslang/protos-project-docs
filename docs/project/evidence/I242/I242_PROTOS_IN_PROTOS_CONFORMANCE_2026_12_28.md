# I242 — The conformance tests of Protos in Protos in Protos

Historical, non-normative evidence for [I242 #1929](https://github.com/protoslang/protos/issues/1929).

The compiler of [`protoslang/protos-in-protos`](https://github.com/protoslang/protos-in-protos) runs the conformance tests of Protos. It passes 1,125 of the 1,217 tests of the language, and 5,302 of the 5,500 tests of the Standard Library that finished. All the others are listed below with their reason.

## 1. Identity

| Item | Value |
|---|---|
| Compiler and test program | [`ca8515789e4837b5825bd7fccb4ee767973e58ad`](https://github.com/protoslang/protos-in-protos/commit/ca8515789e4837b5825bd7fccb4ee767973e58ad) |
| Tests and Standard Library | a checkout of `protoslang/protos`, from [`905773c2`](https://github.com/protoslang/protos/commit/905773c23) to [`e56bc325`](https://github.com/protoslang/protos/commit/e56bc325d5830cd9145388aa0d02792029660fa3) |
| Host | Protos 0.5.34-SNAPSHOT+c902c2887658, Native, Linux x86-64 |

## 2. Method

`make test-conformance` reads `manifest.tsv` and runs each file as a program of the compiler. A test that fails runs again alone, because the tests of a file share its modules. A file that cannot be loaded counts as one failed test, so the number of tests in those files is not known.

The project owner ran the language areas. The files of the Standard Library ran in one process each, with the same sources of the compiler. Some areas of the manifest were not run, because they are about input and output or Futures: `future`, `network`, `path`, `text-reader` and `text-writer`.

The reasons come from a copy of the compiler that records the name of the last missing slot of each failure.

## 3. What was fixed

- Objects that delegate to a Number, a String or `null`.
- `Encoding.Latin1`, `Encoding.UTF16LE` and `Encoding.UTF16BE`.
- Thirteen standard Errors, such as `EncodingError` and `IOError`.
- `import.resolve`, `import.isReference`, imports of a reference, and paths such as `./a/../S.protos`.
- What the runtime provides to `std:math/math`, `std:runtime`, `std:text`, `std:text/style`, `std:text/styled_text` and `std:text/ansi`.

## 4. Language: 1,125 of 1,217

| Reason | Tests | Files |
|---|---:|---|
| Futures and `parallel` | 84 | `boolean`: `callback-dispatch-and-control` (1), `receiver-preserving-if-else` (3). `call`: `object-construct-and-factories` (1). `collections`: `indexed-protocol-selection` (1). `control`: `ensure-cancellation-outcomes` (8), `ensure-cancellation-structure` (6), `ensure-suspension` (7), `future-detach-removed-semantics` (5), `loop-standard-polarities` (5), `null-aware-control` (1), `until-contextual-syntax` (3), `while-basic-and-validation` (1), `while-binding-and-transfer` (1), `while-contextual-syntax` (4), `while-future-ownership` (3), `while-loop-results` (6), `while-suspension-and-cancellation` (8). `error`: `handle` (1). `execution-context`: `reflective-slot-creation-and-update` (1). `matching`: `case-of` (1). `object`: `construction-body-control` (1). `regression`: `nonlocal-and-escaped-return` (2), `parallel-worker-prelude-and-results` (12). `surface-sugar`: `contextual-return` (1), `named-arguments` (1) |
| `Path` and the other missing names of input and output | 3 | `collections`: `identity-map-core` (1), `map-key-semantics` (1). `core-surface`: `required-core-bindings` (1) |
| `Vector` and `Matrix`, which the runtime provides to `std:math/linear_algebra` | 2 | `control`: `for-contextual-syntax` (2) |
| The specification contradicts the test: [BUG077 #1934](https://github.com/protoslang/protos/issues/1934) | 1 | `collections`: `map-key-semantics` (1) |
| The specification does not say it: [D329 #1935](https://github.com/protoslang/protos/issues/1935) | 2 | `call`: `call-resolution-and-method-extraction` (1). `collections`: `array-construction-and-identity` (1) |

`regression/deep-recursive-closure-call-stack-capacity` is not in these figures. Its 10,000 nested calls overflow the stack of the host, which ends the whole process with an internal error. `make test-conformance` leaves it out.

## 5. Standard Library: 5,302 of 5,500

249 of the 251 files of the areas `library` and `maturity` finished.

| Reason | Tests | Files |
|---|---:|---|
| Futures and `parallel` | 151 | `collections`: `array-parallel-*` (36), `range-prelude-and-module` (2). `i18n`: `identity-and-isolation` (1). `io/commands`: all its files (63). `json`: `text-adapter-reader` (5), `text-adapter-writer` (4). `observable` (10). `xml` (30) |
| The part of `std:io/paths` that the runtime provides, which `std:ui` imports | 41 | `io/files` and `io/paths` (2), `ui` (39) |
| Actors | 3 | `i18n`: `identity-and-isolation` (2). `xml`: `identity-and-isolation` (1) |
| Unicode properties for `std:regex/regex` | 1 | `text/TextTest`, which cannot be loaded |
| `TextReader` | 1 | `text/one-shot-and-wrappers` |
| `std:terminal/screen` | 1 | `ui/ImportContractTest` |

- `xml/resource-limits` and `markdown/resource-limits` did not finish in 15 minutes, so their results are unknown.
- Seven more files are slow and needed between 139 and 584 seconds, with other processes running at the same time.
- Every test of these areas passes in the files that finished: `html`, `inspect`, `llvm`, `markdown`, `runtime`, `source`, `test`, `toml` and `maturity`.

## 6. Validation

| Check | Result |
|---|---|
| `make test` | 75 passed, 0 failed |
| `make test-library` | passes directly and with the compiler |
| `make test-parser`: trees of the 13 files of `src` | equal to those of the host parser |
| `make benchmark-self` | the compiler still runs itself |

Speed, against the previous commit `c2522fe`. Three rounds that alternate both versions, best of each process, in milliseconds:

| Program | Before | After |
|---|---|---|
| Fibonacci | 23.3, 22.2, 35.9 | 22.6, 21.6, 22.3 |
| Words | 9.5, 6.0, 9.1 | 5.7, 5.1, 6.1 |
| Parser, `src/Maps.protos` | 462, 451, 441 | 436, 444, 454 |

There is no loss of speed. The high figures of the previous version are noise of the machine, not a gain. The first two rounds ran before the modules of styled text were added.

## 7. Documentation

The README of `protos-in-protos` says how to run the tests and what is missing. The specification, guides, tutorials and examples of Protos need no change, because Protos itself did not change.
