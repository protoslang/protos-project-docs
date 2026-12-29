# I246 — `parallel` in Protos in Protos

Historical, non-normative evidence for [I246 #1948](https://github.com/protoslang/protos/issues/1948).

The compiler of [`protoslang/protos-in-protos`](https://github.com/protoslang/protos-in-protos) runs programs with `parallel`, with real parallelism. It also follows [D329 #1935](https://github.com/protoslang/protos/issues/1935), the part that [I245 #1938](https://github.com/protoslang/protos/issues/1938) left for its next release.

## 1. Identity

| Item | Value |
|---|---|
| Extracted Closures and receivers of factories (D329) | [`1817691`](https://github.com/protoslang/protos-in-protos/commit/1817691471bed546d5f5f74c2ceca592f919ed9a) |
| `parallel`, its tests, README and `make test-conformance` | [`1f4158e`](https://github.com/protoslang/protos-in-protos/commit/1f4158edc278b8886beafd52715e26558052a1de) |
| Baseline | [`975a3cc`](https://github.com/protoslang/protos-in-protos/commit/975a3cc3f56f2eb53dbf1dbe5b1a2bed7a624062) |
| Conformance tests | [`14ec3995`](https://github.com/protoslang/protos/commit/14ec3995c4948cee253427d9a0234a13ae202d32), and section 5 |
| Host | Protos 0.5.41-SNAPSHOT, Native, Linux x86-64, 16 logical processors |

The tests ran in the working copy that became `1f4158e`. After the last complete run, only a comment line was removed, and `make test` ran again.

## 2. Design

The project owner approved the design on 2026-12-29, after the prototype. No Java was written.

- Each `parallel` of the program uses one of the host.
- The host cannot take compiled code to another domain, because it loses what it captured. The Closures cross as their canonical tree, and the worker loads the compiler and compiles them again.
- Objects cross as one graph that keeps cycles, shared references, delegation parents and state. Standard objects cross by their position in a list that every domain builds in the same order.
- Futures, contexts and resolved modules signal `NonParallelValue`: at once for the input, and through the Future for the result.
- A key of a Map keeps its hash, and its `hash` is not called again, as in Protos. A hash that depends on the identity of the object is computed again.
- A worker cannot read files. It imports from the texts that the program has already read. When one is missing, the caller reads it and starts the computation again. The computation is isolated, so only its time changes.
- `cancel` reaches both the computation and the task that waits for it.

The other candidate was a task of the same domain over a copy of the graph. It was not built: it would not use several cores, and a long computation would block the rest of the program.

## 3. Results

| Check | Before | After |
|---|---:|---:|
| `make test` | 95 of 95 | 104 of 104 |
| Language, with the tests of `14ec3995` | 1,222 of 1,254 | 1,249 of 1,254 |
| `library/collections/array-parallel-*` | not run | 41 of 41 |

D329 accounts for 15 of the 27 new passes in the language, and `parallel` for 12.

`make test-library`, `make test-parser` and `make benchmark-self` pass, so the compiler still runs itself. In the prototype, 19 programs gave the same output as directly in Protos.

The tests of the Standard Library that I244 listed under `parallel` pass too: `observable` gives 84 of 84 and `collections/range-prelude-and-module` 17 of 17. The 3 tests of `i18n` and `xml` that need Actors still do not pass.

### The 5 tests of the language that do not pass

| Reason | Tests | Files |
|---|---:|---|
| `Path` and other names of input and output | 3 | `collections/identity-map-core`, `collections/map-key-semantics`, `core-surface/required-core-bindings` |
| `Vector` and `Matrix` | 2 | `control/for-contextual-syntax` |

## 4. Speed

Programs without `parallel`, seven rounds that alternate both versions. The baseline is `1817691`. Median, in milliseconds.

| Program | Before | After |
|---|---:|---:|
| Fibonacci | 22.9 | 22.6 |
| Words | 5.7 | 5.8 |
| Whole process that prints a number | 94 | 104 |

The parser, with two rounds of each version, gave 437 and 473 ms before, and 442 and 580 ms after. The machine was not idle, and there is no clear loss of speed. Starting takes about 10 ms more.

With `parallel`, measured with the prototype:

- each computation costs about 20 ms, because its worker loads the compiler;
- eight `fib(22)` take 1.5 s, and 2.7 to 3.6 s one after another.

## 5. Tests of BUG078

The copy of `protoslang/protos` had changes in progress for [BUG078 #1941](https://github.com/protoslang/protos/issues/1941), with 4 new tests of cancellation during adoption. They are not in the figures above. One passes. The other 3 do not, also with the previous compiler, because they need a host with that repair.

## 6. Limits

- A computation that was cancelled can keep running to its end, because the host does not stop it: [BUG079 #1950](https://github.com/protoslang/protos/issues/1950). This compiler does not work around it. A program with an endless computation does not finish.

## 7. Documentation

The README of `protos-in-protos` no longer lists `parallel` as missing. The specification, guides, tutorials and examples of Protos need no change, because its behavior did not change.
