# PERF102 — Execution time of programs in Protos in Protos

Historical, non-normative evidence for [PERF102 #1895](https://github.com/protoslang/protos/issues/1895). It covers the whole work, closed on 2026-12-28. Section 6 documents the remaining cost.

`fib(18)` went from about 346 to 24 ms, 93 % less time. It is still about 295 times slower than directly in Protos, `Words` about 255 times, and the parser of the Standard Library about 70 to 80 times.

## 1. Identity

| | |
|---|---|
| Repository | [`protoslang/protos-in-protos`](https://github.com/protoslang/protos-in-protos) |
| Starting revision | [`d3056dc2a6639e36d66e7b3a4f56b38ce21a3c49`](https://github.com/protoslang/protos-in-protos/commit/d3056dc2a6639e36d66e7b3a4f56b38ce21a3c49) |
| Final revision | [`fd248280bfe6176c5b42a67bb113bfefca254013`](https://github.com/protoslang/protos-in-protos/commit/fd248280bfe6176c5b42a67bb113bfefca254013) |
| Host of section 2 | Protos 0.5.27-SNAPSHOT+25dba78448ec, Native, Linux x86-64 |
| Host of sections 3 and 5 | Protos 0.5.30-SNAPSHOT+e9a652f6227d, Native, Linux x86-64, built from [`214b7de`](https://github.com/protoslang/protos/commit/214b7dee635b83929e1941725279ac115ba46cef) |

## 2. Changes on Protos 0.5.27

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

## 3. Changes on Protos 0.5.30

[PERF103 #1896](https://github.com/protoslang/protos/issues/1896), [PERF104 #1897](https://github.com/protoslang/protos/issues/1897) and [PERF105 #1898](https://github.com/protoslang/protos/issues/1898) reduced three costs of Protos itself that this work found. With the same compiler, [`4341d9d`](https://github.com/protoslang/protos-in-protos/commit/4341d9df83b7bd036e8cf3450849220eec57573f), going from 0.5.27 to 0.5.30 reduced `fib(18)` from 104.9 to 50.2 ms and parsing the 13 sources of the compiler from 33.9 to 17.1 s.

Then the compiler changed. Each row compares consecutive versions that alternate, with medians of 3 or 5 processes. The rows come from different sessions, so the end of one and the start of the next differ a little. The parser parses `src/Maps.protos` and is warm, except in the rows marked with \*, which parse the 13 sources once.

| Change | Revision | `fib(18)` | Parser |
|---|---|---:|---:|
| Blocks without variables have no context of their own | [`56e8fc3`](https://github.com/protoslang/protos-in-protos/commit/56e8fc3e1c667501ed6806b69029d180bed4a5ac) | 50.6 to 44.4 ms | 17.4 to 15.3 s \* |
| Plain parameters stored directly, and the closure of `^` only where it is used | [`8545694`](https://github.com/protoslang/protos-in-protos/commit/8545694e9a2a89f860090272da23063124c4d910) | 44.3 to 40.1 ms | no clear difference \* |
| Conditionals without closures for their branches | [`41b8d72`](https://github.com/protoslang/protos-in-protos/commit/41b8d72a3291c93a41c4de9c13afb9e16138c77f) | 40.1 to 35.5 ms | 14.6 to 14.2 s \* |
| Actions of loops without a packet of arguments | [`9f6561b`](https://github.com/protoslang/protos-in-protos/commit/9f6561b8f9b09ed0ecf6d2f0c85338cddd218d03) | no change | no change |
| Fixed positions for the variables of functions | [`acf7176`](https://github.com/protoslang/protos-in-protos/commit/acf7176e5ba1438eec7de026a4469f1799e1f5b7) | 35.9 to 34.0 ms | 833 to 716 ms, very variable |
| Calls without a packet of arguments | [`d8bc996`](https://github.com/protoslang/protos-in-protos/commit/d8bc996c5991e49f363e019079c072c8b934fcac) | 34.5 to 25.2 ms | 753 to 640 ms |
| Standard Arrays created directly | [`fd24828`](https://github.com/protoslang/protos-in-protos/commit/fd248280bfe6176c5b42a67bb113bfefca254013) | no clear difference | no clear difference |

The changes to loops and to Arrays do not improve these programs. They were kept because they reduce the cost of the operation itself: an element of an almost empty `for` went from 5.3 to 3.9 µs, and `[1, 2]` from 3.4 to 1.4 µs.

The owner approved the fixed positions as a design. Modules, objects and functions that use `context` keep a Map of slots, because programs can create and remove those slots.

## 4. Changes that were not kept

- Creating the closure of `^` only for code that contains `^`, on 0.5.27: no gain then. It was tried again on 0.5.30 and kept (section 3).
- One shared empty Map for the objects without slots: it worked, but creating a Closure or an Array took the same time.

## 5. Final measurement

Revision [`fd24828`](https://github.com/protoslang/protos-in-protos/commit/fd248280bfe6176c5b42a67bb113bfefca254013). Medians of three processes. Directly in Protos, each program ran at least 1,000 times before the times were taken.

| Program | With this compiler | Directly in Protos | Factor |
|---|---:|---:|---:|
| `fib(18)`, best round | 24.2 ms | 0.082 ms | about 295 |
| `Words`, best round | 5.5 ms | 0.022 ms | about 255 |
| Parser with `src/Maps.protos`, warm | 551 ms | 6.8 ms best, 7.9 ms median | about 70 to 80 |

Loading the compiler with itself took 3.58, 3.50 and 4.94 s, and a small program run by the compiler run by itself took 0.50, 0.55 and 1.01 s. The third process was slower, probably because of other work on the machine.

The 56 tests pass. `make test-library` passes, and the trees of the 14 sources are equal to those of the host parser. The benchmarks also check their results.

## 6. Remaining cost and limits

- The time of the parser is spread over many operations. One parse of `src/Maps.protos` makes about 51,000 calls, 89,000 conditionals and 363,000 reads of variables.
- The parser does not get much faster after about 10 parses: in 80, the best time of each group of 10 went from 545 to 506 ms. GraalVM reported no failed compilation.
- The same calls cost 35 to 60 % more when they go to 1,000 distinct functions than to one. Each piece of a program is a separate closure in memory, which is probably the reason.
- Creating fewer and larger closures would reduce that cost. It was not done: it needs many special cases, and a native backend would not use them.
- The time to load a program is not part of this work. [PERF106 #1915](https://github.com/protoslang/protos/issues/1915) follows it.
- Earlier comments of the Issue give lower factors for the parser, from 21 to 32, and for `Words`. Their direct times were taken before Protos had warmed up. Section 5 replaces them.
- One machine, shared with other work. Small differences are not reliable.
