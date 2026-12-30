# I269 — Matching, hash and the remaining sequential language in native code

Historical, non-normative evidence for [I269 #2040](https://github.com/protoslang/protos/issues/2040), which completes the parts of the language that need no concurrency in the native backend of [PLAT093 #1967](https://github.com/protoslang/protos/issues/1967).

## 1. Identity

| Part | Commit of protos-in-protos |
|---|---|
| Baseline (I268) | [`89f5d65fd7fa6f7474490809e2d5559ca1092622`](https://github.com/protoslang/protos-in-protos/commit/89f5d65fd7fa6f7474490809e2d5559ca1092622) |
| Matching | [`c654d45fd427dcf32ca25280b09d4d47de349d70`](https://github.com/protoslang/protos-in-protos/commit/c654d45fd427dcf32ca25280b09d4d47de349d70) |
| Standard `hash`, and own `==` | [`35f5dd30a56a5d4d58abaa0c11e729d5eb37cfdb`](https://github.com/protoslang/protos-in-protos/commit/35f5dd30a56a5d4d58abaa0c11e729d5eb37cfdb) |
| Keys of a Map with their own `hash` or `==` | [`7e877928a57d5f314ec6ef657032f0f14a40b10f`](https://github.com/protoslang/protos-in-protos/commit/7e877928a57d5f314ec6ef657032f0f14a40b10f) |
| Slots with the names of messages that run in place | [`a398877aae8b54f2f5d06bbb04a74d38f48aff05`](https://github.com/protoslang/protos-in-protos/commit/a398877aae8b54f2f5d06bbb04a74d38f48aff05) |
| Calls, construction with names, derived collections, UTF-16, slots of standard objects, `removeAt`, `ifNull` | [`ae11550e0748c21934055a9d05d298448dce5e6c`](https://github.com/protoslang/protos-in-protos/commit/ae11550e0748c21934055a9d05d298448dce5e6c) |
| Names that do not exist | [`74537c5a1bf06b5d0aa52e475ef89ae5682ee34a`](https://github.com/protoslang/protos-in-protos/commit/74537c5a1bf06b5d0aa52e475ef89ae5682ee34a) |

## 2. Design and precedents

Each choice in the generated code or in the runtime was checked in the source of a language with an LLVM backend.

| Choice | Precedent |
|---|---|
| Matching is ordinary messages, in Protos | Crystal 1.14.0, `Object#===` and `case`; Swift 6.0, `~=`; Rubinius, `Array#==` |
| `==` runs in place for simple values, and otherwise is sent | Rubinius 3.0, `vm/llvm/jit_visit.hpp:843` |
| The search of a key with its own `hash` is written in the language, computes one hash, and compares hashes before keys | Rubinius 3.0, `kernel/common/hash.rb:52`; Crystal 1.14.0, `src/hash.cr:1008` |
| The query is the receiver of `==` | hashbrown 0.15.0, `map.rs:220`; Julia 1.11, `dict.jl:249` |
| A count of the comparisons that run forbids changes of the Map | Rust 1.82.0, `RefCell`, `cell.rs:1401` and `:1424` |
| A message runs in place only while the program cannot give it another method | Crystal 1.14.0, `codegen/call.cr:424` |
| The literal arguments of a private function that does not escape are known | LLVM 20.1.0, `ValueLatticeUtils.cpp`, `canTrackArgumentsInterprocedurally` |
| The standard `call` and `construct` pass the names of the arguments, and `init` gives them their places | Pyston 0.6.1, `src/runtime/types.cpp:719` and `:1205`, which passes `keyword_names` from the call of a type to `__init__` |
| `removeAt` moves the octets after the removed one | Crystal 1.14.0, `Array#delete_at` |
| UTF-16 with pairs of surrogates | Crystal 1.14.0, `src/string/utf16.cr` |
| A name that does not exist compiles, and fails when it is read | Pyston 0.6.1, `src/codegen/irgen/irgenerator.cpp:1200` and `src/runtime/objmodel.cpp:7430` |

Rust's counter is used here for a rule of Protos: none of the tables that were read forbids changes with it. Crystal replaces an invalid surrogate and Protos signals `EncodingError`, as `TEXT_IO.md` says.

The names of the arguments travel in a global that the called method takes before anything else. LLVM removes it from the programs that give no names.

## 3. Results

| Check | Result |
|---|---|
| `make test` | 132 passed, 0 failed |
| `make test-native`, `make test-native-library`, `make test-native-self` | Pass |
| `make test-conformance-native` | 1286 pass, 177 without support, 2 with another result and 4 files that do not load |

| Conformance after | Pass | Without support |
|---|---:|---:|
| Baseline | 1121 | 340 |
| Matching | 1156 | 305 |
| Standard `hash` and own `==` | 1185 | 278 |
| Own keys of a Map | 1200 | 263 |
| Names of messages that run in place | 1208 | 255 |
| Calls, construction, collections, UTF-16 and standard slots | 1263 | 200 |
| Names that do not exist | 1286 | 177 |

The two different results need `Vector` and `Matrix`, as before. The results of each part were compared by test with those of the previous one: no test that passed before fails.

In the areas of the milestone, 128 tests stopped at something without support, and now none does.

The conformance of the last part ran on the sources of its commit.

## 4. Benchmarks

Best time of five runs, on one machine. Each part was compared with the previous one.

- Equality went from 0.438 s to 0.271 s with the second part, and to about 0.15 s with the third.
- Names of messages that run in place: from -9.6 % to +9.6 %. The extreme is `Files`, with 0.2 % more instructions and 7 % more cycles; with its functions aligned to 64 octets the difference disappears, so it comes from where the code is.
- Calls, construction, collections and UTF-16: from -5.0 % to +8.3 %. The extreme is `Objects`; measured again with counters, it takes less than 1.2 % more cycles. `Construction` takes 2.8 % more cycles, with 0.2 % more instructions.
- That part makes each executable 19 to 28 KB larger, because the prelude has more methods.
- Names that do not exist: not measured, because the compiler writes the same LLVM IR for the 19 benchmarks.

`Errors` was 8.6 % slower after the third part, with the same instructions; [the Issue](https://github.com/protoslang/protos/issues/2040) has the analysis.

## 5. Related defects

The work found that Protos accepted an answer of `==` that is not a Boolean. [BUG088 #2043](https://github.com/protoslang/protos/issues/2043) corrects it. Native code follows the specification.

Two conformance tests of Bytes pass only because the name `Bytes` does not exist. [BUG089 #2050](https://github.com/protoslang/protos/issues/2050) tracks them.

Still missing: in a program, `object.x` is rejected when nothing creates a slot `x`, instead of failing when it runs. The README says so.

## 6. Maintained documentation

The README of `protos-in-protos` says what works and what is missing. The specification already defined all this behavior, so it needs no change, and neither do the public API, guides, tutorials and examples of Protos.
