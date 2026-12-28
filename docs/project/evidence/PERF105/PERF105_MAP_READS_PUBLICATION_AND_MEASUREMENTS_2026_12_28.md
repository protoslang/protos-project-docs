# PERF105 — Map reads with String and Integer keys

Historical, non-normative evidence for [PERF105 #1898](https://github.com/protoslang/protos/issues/1898), which this record closes. Section 6 lists the limits.

Reading an existing String or Integer key of a `Map` is several times faster. With one entry, `map["x"]` went from about 416 to 130 ns on Native and from 292 to 118 ns on the JVM. `map[0]` went from 444 to 53 ns and from 317 to 127 ns. Every figure includes the measuring loop.

## 1. Identity

| | |
|---|---|
| Pull Request | [#1905](https://github.com/protoslang/protos/pull/1905), merged 2026-12-28 11:05:53 UTC |
| Integrated revision | [`214b7dee635b83929e1941725279ac115ba46cef`](https://github.com/protoslang/protos/commit/214b7dee635b83929e1941725279ac115ba46cef), 0.5.30-SNAPSHOT |
| Substantive head | `ed6ffcdf80eb0a254acd7d1ff4a60b88a617940f` |
| FULL validation of that head | [CI 52279156357](https://github.com/protoslang/protos/actions/runs/52279156357): 34 of 34 jobs |
| Finalized head | `d39cad85df478b04b7653b2acd40c59a469e4306` |
| Acceptance (`protos-pr-exhaustive`) | [CI 52281684992](https://github.com/protoslang/protos/actions/runs/52281684992) |
| Tree, equal in the finalized and integrated revisions | `d79cead02c1aeefd84aa59c46c52d0122eee85bc` |
| Baseline of the measurements | `9f484710f57d970ffa1f4e5735bed31639aeb565`, 0.5.28-SNAPSHOT |

## 2. Cause

The search in the table was not the problem. A read costs about the same with 1, 10 and 1000 entries, and the standard `hash` and `==` of a String add at most about 20 ns on Native.

The time went into what surrounds the search. Every read created a full activation and entered a second root, which prepares the search so that a customized `hash` or `==` can run guest code and suspend. Standard String and Integer keys need none of that.

## 3. Change

- `GetEntryNode` finds the entry of a String or Integer key without running guest code. It is used only when the `hash` and `==` selected for the key are the standard ones.
- `BinarySubscript` has a `Map` specialization, used only when the selected `at` is the standard one.
- `containsKey` and `atIfAbsent` have builtin kernels that use the same node. Any other key, receiver or argument count takes the existing structured path, and so does an absent key in `atIfAbsent`.
- A builtin root with a kernel always runs it, and the kernel decides when to enter the structured path. `isStructuredBody` had no other use and is removed.

There is no identity shortcut before `==`, because the specification forbids it.

Truffle precedent:

| Part | Precedent |
|---|---|
| `Map` specialization in `BinarySubscript` | `PyObjectGetItem.doDict` in GraalPy: guard on the builtin type, `@InliningCutoff`, delegation to the lookup node |
| `GetEntryNode` | `HashingCollectionNodes.GetItemNode`, `PyObjectHashNode` and `ObjectHashMap.KeysEqualNode` in GraalPy, with `TruffleString.HashCodeNode` and `EqualNode` |
| `containsKey` kernel | `DictBuiltins.ContainsNode` in GraalPy (`@GenerateNodeFactory`), through `GetItemNode.hasKey` |
| `atIfAbsent` kernel | `HashStoreLibrary.lookupOrDefault` in TruffleRuby: returns the value if found, otherwise runs the default |

GraalPy and TruffleRuby call a customized `hash` or `==` from the same node. Here those calls keep the existing structured path, because they can suspend.

## 4. Before and after

Linux x86-64, 2026-12-28. Median (minimum to maximum) of 3 processes, in ns per call. Each process reports, for each case, the best of 100 rounds of 5,000 calls. The binaries are the baseline and the baseline with this change, before updating to PERF104 and before the version was finalized.

| Case | Native before | Native after | JVM before | JVM after |
|---|---:|---:|---:|---:|
| Empty action | 94 (81 to 95) | 95 (82 to 96) | 83 (79 to 84) | 81 (77 to 90) |
| String hash | 91 (91 to 97) | 91 (91 to 92) | 92 (90 to 765) | 92 (86 to 97) |
| String == | 112 (112 to 113) | 110 (108 to 111) | 259 (96 to 265) | 265 (264 to 267) |
| Array read | 101 (100 to 101) | 99 (99 to 100) | 91 (83 to 261) | 91 (86 to 95) |
| Map size | 258 (258 to 258) | 259 (258 to 261) | 210 (209 to 220) | 223 (211 to 345) |
| IdentityMap containsKey | 303 (301 to 304) | 304 (302 to 304) | 187 (182 to 205) | 193 (184 to 202) |
| **String read, 1 entry** | 416 (413 to 420) | 130 (125 to 131) | 292 (287 to 297) | 118 (107 to 122) |
| **String read, 10 entries** | 420 (417 to 421) | 128 (127 to 140) | 287 (281 to 293) | 126 (126 to 127) |
| **String read, 1000 entries** | 431 (418 to 433) | 129 (128 to 139) | 279 (192 to 292) | 111 (107 to 119) |
| **String containsKey, 1 entry** | 421 (418 to 423) | 150 (149 to 150) | 280 (267 to 290) | 120 (115 to 149) |
| **String containsKey, absent** | 378 (373 to 378) | 60 (60 to 132) | 209 (139 to 237) | 116 (108 to 118) |
| **String atIfAbsent, present** | 332 (331 to 335) | 86 (84 to 131) | 299 (288 to 315) | 125 (122 to 140) |
| **Integer read, 1 entry** | 444 (444 to 445) | 53 (53 to 54) | 317 (214 to 324) | 127 (44 to 128) |
| **Integer read, 10 entries** | 449 (445 to 449) | 54 (53 to 54) | 309 (212 to 326) | 106 (98 to 793) |
| **Integer read, 1000 entries** | 432 (427 to 445) | 54 (54 to 54) | 213 (209 to 302) | 100 (46 to 111) |
| **Integer containsKey, 1 entry** | 422 (421 to 426) | 68 (66 to 68) | 306 (214 to 312) | 120 (67 to 126) |

The cost of the loop is not constant: several reads measure less than the empty action. It therefore cannot be subtracted, and small differences mean little.

[MapReads.protos](MapReads.protos) contains all the cases. The outputs are [before.log](before.log) and [after.log](after.log).

## 5. Validation

After updating to PERF104 (`97f0e724edc237d9e14f32063c2e93d48cdf1108`):

| Check | Result |
|---|---|
| `make check-all` | passed: 40 Java smoke tests, 1,649 Core Protos tests, the PE guards and the Native runtime compilation analysis |
| Focal Java tests: Map, indexed operations, builtin roots, shared engines | 309 passed, 0 failed |

Before the update, the Core Protos suite (1,647 tests) and the affected Java tests (936) also passed. The complete Java suite and the Standard Library suites were not run locally. FULL CI passed on the final change.

Three conformance cases are new. They cover warmed reads that then meet mixed key types, keys with their own `hash` and `==`, and Maps that redefine `at` or `containsKey`.

There is no change to `spec/`, semantics or public API. Guides, tutorials and examples need no change: Maps are read as before.

## 6. Limits

- Keys with their own `hash` or `==` are not faster. On the JVM they cost the same as before (742 to 756 ns against 733 to 762 ns). On Native they measured about 5% slower. So did `map[key] = value` with such a key, whose code path this change does not modify. This suggests an effect of the compiled binary, but the cause is not confirmed.
- `atPut`, `remove` and `atIfAbsent` with an absent key keep their previous path.
- `Map.size()` and `IdentityMap.containsKey` were measured only as references. They still take about 260 and 300 ns on Native.
- The effect on [`protos-in-protos`](https://github.com/protoslang/protos-in-protos), where this cost was found, was not measured. That belongs to [PERF102 #1895](https://github.com/protoslang/protos/issues/1895).
- One machine. The measurements were not repeated on a build of the integrated revision.
