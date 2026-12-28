# I244 — Futures in Protos in Protos

Historical, non-normative evidence for [I244 #1937](https://github.com/protoslang/protos/issues/1937).

The compiler of [`protoslang/protos-in-protos`](https://github.com/protoslang/protos-in-protos) runs programs with Futures: `future`, `value`, `then`, `cancel` and `Future.all`. No test that was run fails any longer because Futures are missing. One known case depends on a defect of Protos itself, [BUG078 #1941](https://github.com/protoslang/protos/issues/1941).

## 1. Identity

| Item | Value |
|---|---|
| `future`, `value` and `then` | [`e5a21bb`](https://github.com/protoslang/protos-in-protos/commit/e5a21bb25f9e592999a5daa11bdcba8f07e617ed) |
| `Future.all` | [`3896752`](https://github.com/protoslang/protos-in-protos/commit/3896752927c2bc24dddb795946bb51ac711c4e37) |
| `cancel` | [`b1dd271`](https://github.com/protoslang/protos-in-protos/commit/b1dd271b3dbdd2ca9a972f229226058b892fbb29) |
| Suspension tests, README and `make test-conformance` | [`975a3cc`](https://github.com/protoslang/protos-in-protos/commit/975a3cc3f56f2eb53dbf1dbe5b1a2bed7a624062) |
| Baseline for speed | [`ca85157`](https://github.com/protoslang/protos-in-protos/commit/ca8515789e4837b5825bd7fccb4ee767973e58ad) |
| Conformance tests | [`e56bc325`](https://github.com/protoslang/protos/commit/e56bc325d5830cd9145388aa0d02792029660fa3), and the branch of I245 as section 5 says |
| Host | Protos 0.5.34-SNAPSHOT+c902c2887658, Native, Linux x86-64 |

## 2. Design

The project owner approved the design on 2026-12-28, after the prototype, and later the conversion of the Array of `Future.all`.

- Each Future of the program has a Future of the host. The host keeps its state, runs its task, suspends whoever waits, cancels, and waits for the children. The compiler has no scheduler. No Java was written.
- When a task answers a Future of the program, the host receives the Future of the host, so the host adopts the outcome and finds the cycles.
- `Future.all` of the host resolves with a host Array. The first observer converts it to an Array of the program, which is kept in the host Array, so every observer receives the same one. A `then` inside `Future.all` was rejected: the aggregate would belong to the task that calls it, and `FUTURES_AND_TASKS.md` §24E says that it has no task and no owner.

## 3. What the prototype had to check

| Question | Result |
|---|---|
| Can a suspended task disturb the state of the compiler? | No. That state is only used while a module is compiled, and nothing suspends there |
| `^` towards a method of another task | `InvalidReturn` |
| Identity of Futures | A Future of the host never reaches the program, so no table is needed |
| Identity of Errors | **Defect found and fixed.** A failure of the host, such as `1 / 0`, became a new Error each time that it was observed |
| Restriction of a Map while a comparison is suspended | It holds, and cancellation releases it |
| Two tasks that import the same module | **Defect found and fixed.** Reading the file suspends, and both tasks could load the module |

## 4. Results

| Check | Result |
|---|---|
| `make test` | 95 passed, 0 failed. It had 75 tests before this Issue |
| Language, with the tests of `e56bc325` | 1,213 of 1,233. In I242 it was 1,125 of 1,217, without the 16 tests of `future` |
| Area `future` | 16 of 16 |
| Standard Library, 31 files that involve Futures | 292 of 299 |
| `make test-library`, `make test-parser` | pass |
| `make benchmark-self` | the compiler still runs itself |

The 1,213 come from two runs: the whole language with the tests of the branch of I245, and `collections` and `call` again with those of `e56bc325`. The other areas have the same tests in both revisions.

### Language: the 20 tests that do not pass

| Reason | Tests | Files |
|---|---:|---|
| `parallel` | 12 | `regression/parallel-worker-prelude-and-results` |
| `Path` and other names of input and output | 3 | `collections/identity-map-core`, `collections/map-key-semantics`, `core-surface/required-core-bindings` |
| `Vector` and `Matrix` | 2 | `control/for-contextual-syntax` |
| The specification contradicts the test: [BUG077 #1934](https://github.com/protoslang/protos/issues/1934) | 1 | `collections/map-key-semantics` |
| [D329 #1935](https://github.com/protoslang/protos/issues/1935), which [I245 #1938](https://github.com/protoslang/protos/issues/1938) implements | 2 | `call/call-resolution-and-method-extraction`, `collections/array-construction-and-identity` |

### Standard Library: the 7 tests that do not pass

| Reason | Tests | Files |
|---|---:|---|
| `parallel` | 4 | `observable/TransferTest` (3), `collections/range-prelude-and-module` (1) |
| Actors | 3 | `i18n/identity-and-isolation` (2), `xml/identity-and-isolation` (1) |

The files are those of `observable`, `io/commands` and `xml`, the text adapters of `json`, `i18n/identity-and-isolation` and `collections/range-prelude-and-module`. Each one ran in its own process. All the tests of `io/commands` (80) and of the text adapters of `json` and `xml` (18) pass.

## 5. Tests of I245

The copy of `protoslang/protos` changed to the branch of [I245 #1938](https://github.com/protoslang/protos/issues/1938) during this work. Its 18 new tests are not in the figures above. Five pass and 13 do not, in `call/call-resolution-and-method-extraction` and `collections/factory-receivers`. The change that they need in this compiler is part of I245.

## 6. Speed

Five rounds that alternate both versions, with programs without Futures. Median, in milliseconds. For the parser, each round gives the best of ten.

| Program | Before | After |
|---|---:|---:|
| Fibonacci | 22.1 | 22.0 |
| Words | 5.3 | 5.5 |
| Parser, `src/Maps.protos` | 456 | 453 |

There is no clear loss of speed.

## 7. Limits

- Cancelling a Future that adopts another one has no effect, because Protos itself ignores the request: [BUG078 #1941](https://github.com/protoslang/protos/issues/1941). This compiler does not work around it.
- `import` suspends while `src/Main.protos` reads a file, so other tasks can run then.
- `xml/resource-limits` was not run. In I242 it did not finish in 15 minutes.
- The tests of the Standard Library that open files, and those of `collections/array-parallel-*`, were not run. They need paths and `parallel`, which are out of scope.

## 8. Documentation

The README of `protos-in-protos` no longer lists Futures as missing. The specification, guides, tutorials and examples of Protos need no change, because its behavior did not change.
