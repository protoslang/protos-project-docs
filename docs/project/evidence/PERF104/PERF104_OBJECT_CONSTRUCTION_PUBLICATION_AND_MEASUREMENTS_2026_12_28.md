# PERF104 — Standard object construction

Historical, non-normative evidence for [PERF104 #1897](https://github.com/protoslang/protos/issues/1897), which this record closes. Section 6 lists the limits.

Creating an object by calling its prototype is several times faster. On Native, `Object()` went from about 1619 to 169 ns and `Map()` from 1011 to 120 ns. On the JVM, they went from 693 to 150 ns and from 574 to 110 ns. Every figure includes about 95 ns of the measuring loop.

## 1. Identity

| | |
|---|---|
| Pull Request | [#1900](https://github.com/protoslang/protos/pull/1900), merged 2026-12-28 10:22:57 UTC |
| Integrated revision | [`97f0e724edc237d9e14f32063c2e93d48cdf1108`](https://github.com/protoslang/protos/commit/97f0e724edc237d9e14f32063c2e93d48cdf1108), 0.5.29-SNAPSHOT |
| Substantive head | `cef95b9610985cf9c7bcc4f4342313c590c3cabf` |
| FULL validation of that head | [CI 52272524071](https://github.com/protoslang/protos/actions/runs/52272524071): 34 of 34 jobs |
| Finalized head | `92894018224c0e0d03ee6b8b9383c4b1d12921c7` |
| Acceptance (`protos-pr-exhaustive`) | [CI 52274942478](https://github.com/protoslang/protos/actions/runs/52274942478) |
| Tree, equal in the finalized and integrated revisions | `50d6419b80e42837fd20e2a27685c08afdecc5df` |
| Baseline of the measurements | `cca7de7b463c6e7783c8e7ea29ba7838c174e8ed`, 0.5.27-SNAPSHOT |

## 2. Cause

Calling a prototype sends three messages: `call`, `construct` and `init`. The first two were expensive, about 800 ns each on Native. The default `init` cost little.

- `Object.call` built an activation and a structured invocation, entered a second root and selected `construct` without a cache on every call. The call site also selected `call` without a cache.
- `Object.construct` ran behind a compilation boundary and called `init` through the uncached dispatcher.
- `Map()` paid only for `Object.call`, because `Map.construct` was already a builtin kernel. `Array()` and `%{}` have their own bytecode operations and paid for neither.

## 3. Change

- `Object.call` and `Object.construct` are builtin kernels that use the existing cached nodes for selection and calls. Each construction site has its own copy of both.
- The call of an ordinary object selects its `call` through the cached selection.
- `Map.construct` compares with the Map prototype that the Prelude already holds, instead of reading the `Map` binding by name.
- A builtin kernel can call another builtin without building an activation. Recovery of the caller from the stack already supported this case.
- The structured route of `Object.call` is removed: three classes fewer, two node classes more.

Truffle precedent:

| Part | Precedent |
|---|---|
| `Object.construct` | `ClassNodes.NewNode` in TruffleRuby: allocates, sends `initialize` with the same arguments through a `@Cached DispatchNode`, ignores its result. Its comment recommends always splitting `new`. |
| `Object.call` | `TypeBuiltins.CallNode` and `CreateInstanceNode` in GraalPy |
| Cached `call` of an ordinary object | `CallNode.doGeneric` in GraalPy, with `GetCachedTpSlotsNode` and `CallSlotTpCallNode` |

The changes to `Map.construct` and to the caller of a kernel adapt existing Protos code. They have no external precedent of their own, as the Pull Request states.

`construct` stays in Java because it must forward named arguments to `init`, which a Closure written in Protos cannot do. `Object.init` is still written in Protos.

## 4. Before and after

Linux x86-64 with 16 processors, 2026-12-28. Median (minimum to maximum) of 3 processes, in ns per call. Each process reports, for each case, the best of 100 rounds of 5,000 calls. The binaries are the baseline and the baseline with this change, before rebasing onto PERF103 and before the version was finalized.

| Case | Native before | Native after | JVM before | JVM after |
|---|---:|---:|---:|---:|
| Empty action | 93 (90 to 93) | 96 (95 to 96) | 93 (92 to 94) | 95 (94 to 99) |
| Method of an object | 89 (89 to 90) | 92 (91 to 100) | 99 (97 to 103) | 100 (98 to 103) |
| `{}` | 223 (221 to 223) | 219 (217 to 219) | 170 (154 to 364) | 160 (148 to 396) |
| `%{}` | 100 (99 to 102) | 108 (108 to 108) | 104 (99 to 104) | 97 (96 to 100) |
| `Array()` | 109 (104 to 110) | 113 (111 to 113) | 108 (106 to 108) | 98 (97 to 100) |
| **`Map()`** | 1011 (997 to 1047) | 120 (115 to 122) | 574 (572 to 577) | 110 (106 to 111) |
| **Prototype with its own `construct`** | 845 (845 to 905) | 108 (107 to 113) | 636 (471 to 647) | 101 (96 to 103) |
| `sub.construct()` | 858 (837 to 1030) | 222 (222 to 223) | 413 (400 to 436) | 143 (141 to 144) |
| `child.init()` | 105 (105 to 106) | 216 (216 to 217) | 138 (70 to 144) | 137 (136 to 141) |
| **`sub()`** | 1622 (1431 to 1656) | 225 (224 to 225) | 585 (571 to 713) | 169 (147 to 174) |
| **`Object()`** | 1619 (1617 to 1639) | 169 (169 to 175) | 693 (692 to 702) | 150 (145 to 152) |
| **`init` without arguments** | 1235 (1213 to 1253) | 90 (90 to 90) | 736 (718 to 763) | 110 (106 to 110) |
| **`init` that creates a slot** | 2036 (1826 to 2057) | 285 (284 to 285) | 930 (928 to 942) | 236 (208 to 373) |
| **`Error()`** | 1737 (1732 to 1764) | 129 (128 to 133) | 764 (759 to 860) | 69 (67 to 169) |
| `closure.call()` | 375 (274 to 379) | 48 (47 to 49) | 227 (144 to 232) | 42 (41 to 44) |

[Construction.protos](Construction.protos) contains all the cases. The outputs are [before.log](before.log) and [after.log](after.log).

On Native, `child.init()` is higher after the change when all the cases run in one process. Each case was therefore also run alone, in 2 processes. There, `child.init()` took 177 and 177 ns before and 183 and 182 ns after. The difference looks like an effect of the order of the cases, but its cause is not confirmed.

Whole-process times of the 8 programs in `protos/examples/algorithms` were compared on Native, 5 runs each. The medians differ by 5 ms or less, between 23 and 42 ms in total. Most of that time is process startup.

## 5. Validation

After rebasing onto PERF103, `make check-all` passed: 40 Java smoke tests, 1,646 Core Protos tests, the PE guards and the Native runtime compilation analysis.

Before the rebase:

| Check | Result |
|---|---|
| Core Protos suite | 1,643 passed, 0 failed |
| Protos library suites | 7,558 passed, 0 failed |
| Java library tests | 547 passed, 0 failed |
| Java Core tests, parallel lane | 7,694 run, 3 failed; see below |
| Java serial lane, with the corrected classes | 111 passed, 0 failed |
| External foreign providers and Native regression suite | passed |

The 3 failures were structural inventories that still counted the removed route or the old number of kernels. They were corrected before the Pull Request, and FULL CI passed on the final change.

Two conformance cases are new. In one, the same construction site observes `call`, `construct` and `init` being created, changed and removed. In the other, one site receives eight different prototypes.

There is no change to `spec/`, semantics or public API. Guides, tutorials and examples need no change: objects are created as before.

## 6. Limits

- A site that constructs from more than a few prototypes still falls back to slower selection. Its cost was not measured.
- Creating a slot in `init` still has a visible cost.
- The effect on [`protos-in-protos`](https://github.com/protoslang/protos-in-protos), where this cost was found ([PERF102 #1895](https://github.com/protoslang/protos/issues/1895)), was not measured.
- One machine. The measurements were not repeated on a build of the integrated revision.
