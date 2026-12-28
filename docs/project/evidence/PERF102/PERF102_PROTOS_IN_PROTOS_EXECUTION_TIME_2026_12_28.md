# PERF102 — Execution time of programs in Protos in Protos

Historical, non-normative evidence for [PERF102 #1895](https://github.com/protoslang/protos/issues/1895), which stays open. It covers the work up to 2026-12-28. The programs will be measured again when PERF103, PERF104 and PERF105 are all in `main`. Section 5 documents the remaining cost.

`fib(18)` went from about 346 to 105 ms, 70 % less time. It is still about 1,300 times slower than directly in Protos.

## 1. Identity

| | |
|---|---|
| Repository | [`protoslang/protos-in-protos`](https://github.com/protoslang/protos-in-protos) |
| Starting revision | [`d3056dc2a6639e36d66e7b3a4f56b38ce21a3c49`](https://github.com/protoslang/protos-in-protos/commit/d3056dc2a6639e36d66e7b3a4f56b38ce21a3c49) |
| Last change that affects speed | [`3a57b260c4a84a2679840767d148397be05bd986`](https://github.com/protoslang/protos-in-protos/commit/3a57b260c4a84a2679840767d148397be05bd986) |
| Last revision of this work | [`ff1a6e22823cbc73a7ff6716980260f7ff0e218e`](https://github.com/protoslang/protos-in-protos/commit/ff1a6e22823cbc73a7ff6716980260f7ff0e218e), which only moves the benchmarks out of `src` |
| Host | Protos 0.5.27-SNAPSHOT+25dba78448ec, Native, Linux x86-64 |

## 2. Changes that were kept

Each process reports the best of 40 rounds. The times are the range of three processes, or the median of five that alternate both versions.

| Change | Revision | `fib(18)` before | After |
|---|---|---:|---:|
| Map literals and `if` in the compiler itself | [`f50e1c6`](https://github.com/protoslang/protos-in-protos/commit/f50e1c6d6f782391ca5810d317ee95ce56c4a8f1) | 343 to 351 ms | 312 to 317 ms |
| Direct Integer operations | [`56aa6ff`](https://github.com/protoslang/protos-in-protos/commit/56aa6ffed7c4cebe6bd1de0a130fbc42cab7df04) | 312 to 317 ms | 209 to 216 ms |
| Direct branches of `if` | [`d24faa6`](https://github.com/protoslang/protos-in-protos/commit/d24faa6fcc9603b9a946f8d80ef07722ddbf005c) | 209 to 216 ms | 129 to 133 ms |
| Direct search of lexical contexts | [`8658572`](https://github.com/protoslang/protos-in-protos/commit/865857278043ef702159fe2be29abd6bc199ea61) | 129 to 133 ms | 101 to 102 ms |
| Standard messages inline unless overridden | [`d3a6871`](https://github.com/protoslang/protos-in-protos/commit/d3a6871f71057308f0ac613f50ae9c935a66e41f) | 100.4 ms | 112.6 ms |
| No Array for zero or one argument | [`3a57b26`](https://github.com/protoslang/protos-in-protos/commit/3a57b260c4a84a2679840767d148397be05bd986) | 112.6 ms | 104.9 ms |

The fifth change made `fib(18)` 12 % slower and was accepted for its general rule. It replaced shortcuts by name with one mechanism: every standard method runs directly, and creating a slot with the name of a message invalidates the places that depended on it. It reduced a second program, `Words`, with loops, Strings, Arrays and Maps, from 11.3 to 9.7 ms.

## 3. Changes that were not kept

- Creating the closure of `^` only for code that contains `^`: 343 to 359 ms in five processes, no gain over 343 to 351 ms.

## 4. Validation

`make test` passed after every change, with 42 tests and later 43. The benchmarks also check the result of every round.

## 5. Remaining cost and limits

- Direct Protos takes 0.082 ms per `fib(18)` when warm, so the remaining factor is about 1,300. Names are still searched on every read, because programs can create and remove the slots of their contexts. How the rest is distributed was not measured.
- In work of another kind the factor is lower: the parser of the Standard Library, compiled here, took 50 to 90 times longer than directly, without warming up either side ([I238 #1903](https://github.com/protoslang/protos/issues/1903)).
- Three costs were found in Protos itself. [PERF103 #1896](https://github.com/protoslang/protos/issues/1896) (0.5.28-SNAPSHOT) and [PERF104 #1897](https://github.com/protoslang/protos/issues/1897) (0.5.29-SNAPSHOT) are integrated, but their effect on these programs was not measured. [PERF105 #1898](https://github.com/protoslang/protos/issues/1898) is open.
- Direct Protos took about 2.2 ms instead of 0.12 ms in a few processes. The cause is not known. The times of the compiler do not show it.
- One machine.
